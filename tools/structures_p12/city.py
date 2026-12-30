#!/usr/bin/env python3
"""Fase 12 — Cidade Moderna Abandonada (ascension:abandoned_modern_city).

História: a cidade foi evacuada às pressas. A defesa civil montou um posto médico e uma
barreira na praça cívica, os moradores fugiram pelas avenidas de saída (que ficaram
travadas de carros nos dois sentidos), um trecho de avenida desabou sobre a galeria de
esgoto e uma torre de escritórios perdeu um canto. Anos depois o mato rompe o asfalto,
as árvores do canteiro central tomaram as calçadas e as janelas estão quebradas.

Montagem por jigsaw (todas as peças rígidas, piso das ruas e lotes na camada G = 0):
  praça cívica (início) → avenidas do centro (lotes do centro) → cruzamento com semáforos
  → avenidas do anel misto (lotes mistos) + ruas transversais mistas → funil avenida/rua
  e cruzamentos menores → ruas residenciais (lotes residenciais) → terminais (barreiras,
  retorno, pracinha). Galerias de esgoto e o cofre do banco são peças filhas penduradas
  abaixo das ruas e do banco por jigsaws verticais, para que a adaptação beard_thin
  trate o chão (camada 0) como o nível do terreno.
"""
from __future__ import annotations

import random

from nbt_lib import StructureCanvas

from .common import URBAN_FLAT_BIOMES, place_jigsaw
from .loot import _bonus_pool as _lbonus, _pool as _lpool
from .interiors import Room, corridor_dressing, furnish, place_room_loot, plan_corridor, wall_fill
from .kit import (AIR, CW, CCW, H4, OPP, VEC, BRICK_TOWNHOUSE, CIVIC_STONE, HOSPITAL_WHITE, INDUSTRIAL_STEEL,
                  MODERN_OFFICE, Building, S, car, door, fill, finish, get, get_props, hvac, inb, is_air, lantern,
                  leaves, loot, overgrow_ground, plant, protect, protected, put, ring, scatter_plants, shrub, slab,
                  stair, street_lamp, trapdoor, tree, truck, walls, water_tank, weather, FLOWERS_TEMPERATE)

NS = "ascension:"
G = 0                      # chão de todas as peças (rua, calçada, térreo)
ASPH = "tfmg:asphalt"
PAVE = "mcwpaths:andesite_running_bond"
PAVE_SQ = "mcwpaths:andesite_square_paving"
PLAZA_PAVE = "mcwpaths:diorite_basket_weave_paving"
CURB = "minecraft:smooth_stone"
MED_CURB = "minecraft:polished_andesite"
GRASS = "minecraft:grass_block"
STONE_BRICK_MIX = ("minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:mossy_stone_bricks",
                   "minecraft:cracked_stone_bricks")
CAR_COLORS = ("red", "white", "black", "blue", "gray", "light_gray", "green", "yellow", "cyan", "brown", "orange")

AV_W, ST_W = 19, 13        # largura de avenida e de rua
SEG, SEG_RES = 25, 17      # comprimento dos trechos (centro/misto e residencial)
LOT_DT = (25, 29)          # testada x profundidade dos lotes
LOT_MX = (25, 23)
LOT_RES = (17, 19)


# =============================================================================
# Jigsaw helpers
# =============================================================================

def _pool(name):
    return name if ":" in name else NS + name


def jig(c, x, z, facing, name, target, pool="minecraft:empty", y=1, final="minecraft:air"):
    place_jigsaw(c, x, y, z, f"{facing}_up", NS + name, NS + target, _pool(pool), final)


def jig_down(c, x, z, pool, final):
    """Encaixe vertical para a peça subterrânea (esgoto, cofre). Junta alinhada: mesma rotação."""
    place_jigsaw(c, x, 0, z, "down_south", NS + "city_under_link", NS + "city_under", _pool(pool), final)


def jig_up(c, x, z, final="minecraft:stone_bricks"):
    place_jigsaw(c, x, c.sy - 1, z, "up_south", NS + "city_under", NS + "city_under_link", "minecraft:empty", final)


def street_ends(c, kind, cx, nxt, back=True):
    """Encaixes de entrada (norte) e saída (sul) de uma peça de via."""
    if back:
        jig(c, cx, 0, "north", f"city_{kind}", f"city_{kind}")
    if nxt:
        jig(c, cx, c.sz - 1, "south", f"city_{kind}_out", f"city_{kind}", nxt)


def lot_sockets(c, z, pool, sides=("west", "east")):
    for side in sides:
        x = 0 if side == "west" else c.sx - 1
        jig(c, x, z, side, "city_lot_socket", "city_lot", pool)


# =============================================================================
# Street furniture and props
# =============================================================================

def placard(c, x, y, z, facing, color="white"):
    put(c, x, y, z, S(f"createdeco:{color}_placard", face="wall", facing=facing, powered=False, waterlogged=False))


def traffic_light(c, x, z, arm_dir, length=2, face=None, rng=None):
    """Poste de semáforo com braço sobre a pista e foco virado para quem chega."""
    pole = S("minecraft:polished_deepslate_wall")
    fill(c, x, 1, z, x, 4, z, pole)
    dx, dz = VEC[arm_dir]
    for k in range(1, length + 1):
        put(c, x + dx * k, 5, z + dz * k, pole)
    put(c, x, 5, z, pole)
    face = face or CW[arm_dir]
    put(c, x + dx * length, 4, z + dz * length, S("tfmg:traffic_light", facing=face))


def hydrant(c, x, z):
    put(c, x, 1, z, S("minecraft:red_nether_brick_wall"))


def bin_(c, x, z, facing, rng):
    if rng.random() < 0.5:
        put(c, x, 1, z, S("refurbished_furniture:recycle_bin", facing=facing, open=rng.random() < 0.4))
    else:
        put(c, x, 1, z, S("jurassicreborn:trash_can", facing=facing))


def af_bench(c, x, z, facing, n=2, wood="spruce", dx=0, dz=0):
    """Banco Another Furniture; (dx, dz) é o passo entre os módulos."""
    for k in range(n):
        h = "single" if n == 1 else ("left" if k == 0 else "right" if k == n - 1 else "middle")
        put(c, x + dx * k, 1, z + dz * k, S(f"another_furniture:{wood}_bench", back=True, facing=facing,
                                            horizontal_1=h, horizontal_2=h))


def power_pole(c, x, z, arm_axis="x", h=7, transformer=False):
    fill(c, x, 1, z, x, h, z, S("minecraft:stripped_spruce_log", axis="y"))
    ax, az = (1, 0) if arm_axis == "x" else (0, 1)
    for k in (-1, 1):
        put(c, x + ax * k, h - 1, z + az * k, S("minecraft:spruce_fence"))
        put(c, x + ax * k * 2, h - 1, z + az * k * 2, S("minecraft:spruce_fence"))
        put(c, x + ax * k * 2, h, z + az * k * 2, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    if transformer:
        put(c, x + az, h - 3, z + ax, "factory_blocks:metalbox")


def manhole(c, x, z, open_=False):
    put(c, x, 0, z, trapdoor("minecraft:iron_trapdoor", "north", "top", open_))


def bus_stop(c, x1, z1, z2, side, rng, wood="spruce"):
    """Abrigo de ônibus numa calçada: costas de vidro do lado do lote, teto e banco."""
    back = x1
    front = x1 + (1 if side == "west" else -1)
    for z in range(z1, z2 + 1):
        fill(c, back, 1, z, back, 2, z, "minecraft:light_gray_stained_glass_pane" if rng.random() > 0.3 else AIR)
        put(c, back, 3, z, slab("minecraft:smooth_stone_slab", "top"))
        put(c, front, 3, z, slab("minecraft:smooth_stone_slab", "top"))
    for z in (z1, z2):
        fill(c, back, 1, z, back, 2, z, S("minecraft:iron_bars"))
        fill(c, front, 1, z, front, 2, z, S("minecraft:iron_bars"))
    facing = "east" if side == "west" else "west"
    for z in range(z1 + 1, z2):
        put(c, front, 1, z, S(f"another_furniture:{wood}_bench", back=True, facing=facing,
                              horizontal_1="middle", horizontal_2="middle"))
    placard(c, front, 2, z1, facing, "yellow")
    put(c, front, 2, z2, S("supplementaries:notice_board", facing=facing, has_book=False))


def jersey(c, x1, z1, x2, z2, rng, gaps=0.0):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if rng.random() >= gaps:
                put(c, x, 1, z, S("tfmg:concrete_wall"))


def sandbags(c, x1, z1, x2, z2, rng, h=2):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for y in range(1, h + 1):
                if y == 1 or rng.random() < 0.7:
                    put(c, x, y, z, S("supplementaries:sack", open=False))


def caution_line(c, x1, z1, x2, z2, y=1):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            put(c, x, y, z, S("tfmg:yellow_caution_block", facing="north"))


def suitcase(c, x, z, rng):
    if is_air(c, x, 1, z) and not get(c, x, 0, z).endswith(("trapdoor",)):
        put(c, x, 1, z, S("cluttered:briefcase_blank", facing=rng.choice(H4), waterlogged=False) if rng.random() < 0.6
            else rng.choice([S("supplementaries:sack", open=True), "minecraft:white_carpet", "minecraft:brown_carpet"]))


def bus(c, x, z, facing, rng, color="yellow"):
    """Ônibus urbano, 3 de largura por 11 de comprimento."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    for L in range(-5, 6):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            if abs(L) in (3, 4) and W != 0:
                put(c, px, 1, pz, "minecraft:black_concrete")
            else:
                put(c, px, 1, pz, f"minecraft:{color}_concrete")
            if W == 0 and abs(L) < 5:
                put(c, px, 2, pz, AIR if rng.random() < 0.8 else "minecraft:gray_carpet")
            else:
                glass = "minecraft:light_gray_stained_glass" if rng.random() > 0.35 else AIR
                put(c, px, 2, pz, glass if abs(L) < 5 or W == 0 else f"minecraft:{color}_concrete")
            put(c, px, 3, pz, "minecraft:white_concrete")
    # porta aberta do lado direito
    for L in (2, 3):
        put(c, x + fdx * L + rdx, 1, z + fdz * L + rdz, AIR)
        put(c, x + fdx * L + rdx, 2, z + fdz * L + rdz, AIR)


def wear_road(c, rng, x1, z1, x2, z2, p=0.08, saplings=0):
    """Rachaduras no asfalto com mato e, às vezes, uma árvore nova no meio da pista."""
    spots = []
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            name = get(c, x, 0, z)
            if name not in (ASPH, PAVE, PAVE_SQ, CURB, PLAZA_PAVE) or not is_air(c, x, 1, z):
                continue
            if (x, 0, z) in protected(c) or (x, 1, z) in protected(c):
                continue
            r = rng.random()
            if r < p:
                pick = rng.choice(["minecraft:coarse_dirt", "minecraft:coarse_dirt", "minecraft:moss_block", "minecraft:gravel",
                                   "minecraft:tuff", GRASS, "minecraft:rooted_dirt"])
                put(c, x, 0, z, pick)
                if pick in ("minecraft:coarse_dirt", GRASS, "minecraft:moss_block", "minecraft:rooted_dirt") and rng.random() < 0.6:
                    plant(c, x, 1, z, rng.choice(["minecraft:short_grass", "minecraft:short_grass", "minecraft:fern",
                                                  "minecraft:dandelion", "regions_unexplored:clover"]))
                    spots.append((x, z))
    for _ in range(saplings):
        if not spots:
            break
        x, z = spots.pop(rng.randrange(len(spots)))
        if all(is_air(c, x + dx, 2, z + dz) for dx in (-2, 0, 2) for dz in (-2, 0, 2)):
            put(c, x, 0, z, GRASS)
            c.blocks.pop((x, 1, z), None)
            tree(c, x, 1, z, rng.choice(["birch", "oak"]), rng, h=rng.randint(4, 6))


def debris(c, rng, x1, z1, x2, z2, n=6):
    items = [slab("minecraft:cobblestone_slab"), slab("minecraft:andesite_slab"), "minecraft:white_carpet",
             "minecraft:gray_carpet", S("supplementaries:sack", open=True), "minecraft:moss_carpet"]
    for _ in range(n):
        x, z = rng.randint(x1, x2), rng.randint(z1, z2)
        if is_air(c, x, 1, z) and (x, 1, z) not in protected(c) and get(c, x, 0, z) not in (AIR, "minecraft:water"):
            put(c, x, 1, z, rng.choice(items))


def ransack(c, rng, box=None, p=0.45):
    """Saque e fuga: gavetas e armários abertos, cadeiras viradas, papéis no chão."""
    x1, y1, z1, x2, y2, z2 = box or (0, 0, 0, c.sx - 1, c.sy - 1, c.sz - 1)
    for (x, y, z), (name, pt, nbt) in list(c.blocks.items()):
        if not (x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2) or nbt:
            continue
        props = dict(pt)
        changed = False
        if "open" in props and not any(w in name for w in ("door", "trapdoor", "gate", "barrel", "chest", "shulker")):
            if props["open"] == "false" and rng.random() < p:
                props["open"] = "true"
                changed = True
        if name.endswith("_chair") and "facing" in props and rng.random() < p * 0.6:
            props["facing"] = rng.choice(H4)
            changed = True
        if changed:
            c.blocks[(x, y, z)] = (name, tuple(sorted(props.items())), None)
    # papéis espalhados nos pisos internos
    floors = [(x, y, z) for (x, y, z), (n, _, _) in c.blocks.items()
              if x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2 and y + 1 < c.sy and is_air(c, x, y + 1, z)
              and n.endswith(("_planks", "polished_andesite", "polished_diorite", "smooth_quartz", "smooth_stone"))]
    rng.shuffle(floors)
    for (x, y, z) in floors[: max(1, int(len(floors) * 0.02 * p))]:
        if (x, y + 1, z) not in protected(c) and is_air(c, x, y + 2, z):
            put(c, x, y + 1, z, rng.choice(["minecraft:white_carpet", "minecraft:white_carpet", "minecraft:light_gray_carpet",
                                            "minecraft:brown_carpet"]))


# =============================================================================
# Underground pieces: sewers and utility galleries
# =============================================================================

def _sewer(sx, sz, tunnels, seed, ladders=(), lights=True, lines=True):
    """Galeria de esgoto em tijolo: piso y0, vão livre y1..3, teto y4 (logo abaixo da rua).
    tunnels: (eixo, centro, início, fim) do vão de 5 de largura. ladders: (x, z) de poços de visita."""
    rng = random.Random(seed)
    c = StructureCanvas(sx, 5, sz)
    inner, center = set(), set()
    for axis, cc, a, b in tunnels:
        for t in range(a, b + 1):
            for w in range(cc - 2, cc + 3):
                inner.add((t, w) if axis == "x" else (w, t))
            center.add((t, cc) if axis == "x" else (cc, t))
    wall = set()
    for (x, z) in inner:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                p = (x + dx, z + dz)
                if p not in inner and 0 <= p[0] < sx and 0 <= p[1] < sz:
                    wall.add(p)
    for (x, z) in wall:
        for y in range(5):
            put(c, x, y, z, rng.choice(STONE_BRICK_MIX))
    for (x, z) in inner:
        put(c, x, 0, z, "minecraft:water" if (x, z) in center else rng.choice(("minecraft:stone_bricks", "minecraft:stone_bricks",
                                                                                  "minecraft:mossy_stone_bricks", "minecraft:andesite")))
        fill(c, x, 1, z, x, 3, z, AIR)
        put(c, x, 4, z, rng.choice(STONE_BRICK_MIX))
    if lines:
        for axis, cc, a, b in tunnels:
            for t in range(a, b + 1):
                pa = (t, cc - 2) if axis == "x" else (cc - 2, t)
                pb = (t, cc + 2) if axis == "x" else (cc + 2, t)
                put(c, pa[0], 3, pa[1], "factory_blocks:large_pipes")
                put(c, pb[0], 3, pb[1], "factory_blocks:cables")
    if lights:
        for axis, cc, a, b in tunnels:
            for t in range(a + 3, b + 1, 7):
                px, pz = (t, cc) if axis == "x" else (cc, t)
                if rng.random() < 0.8:
                    put(c, px, 3, pz, lantern(True))
    for (x, z) in ladders:
        wx = x - 1 if (x - 1, z) in wall else x + 1
        facing = "east" if wx < x else "west"
        fill(c, x, 1, z, x, 4, z, S("minecraft:ladder", facing=facing, waterlogged=False))
        protect(c, *[(x, y, z) for y in range(1, 5)])
        put(c, x, 3, z, S("minecraft:ladder", facing=facing, waterlogged=False))
    # sujeira e lodo
    for (x, z) in inner:
        if (x, z) not in center and rng.random() < 0.06 and is_air(c, x, 1, z) and (x, 1, z) not in protected(c):
            put(c, x, 1, z, rng.choice(["minecraft:moss_carpet", slab("minecraft:cobblestone_slab"), "minecraft:brown_carpet"]))
        if rng.random() < 0.03 and get(c, x, 3, z) == AIR and (x, 3, z) not in protected(c):
            put(c, x, 3, z, "minecraft:cobweb")
    return c, rng


def build_city_sewer_25() -> StructureCanvas:
    """7x5x25 — Galeria reta de esgoto sob trechos de avenida e rua, com poço de visita e cabos."""
    c, rng = _sewer(7, 25, [("z", 3, 0, 24)], 2101, ladders=[(1, 4)])
    jig_up(c, 3, 12)
    return finish(c)


def build_city_sewer_25m() -> StructureCanvas:
    """13x5x25 — Galeria com sala de manutenção lateral, bancada, painel e escada até o quiosque da calçada."""
    c, rng = _sewer(13, 25, [("z", 3, 0, 24)], 2102, ladders=[(1, 4)])
    # sala lateral x7..12, z7..17
    walls(c, 6, 0, 7, 12, 4, 17, "minecraft:stone_bricks")
    fill(c, 7, 0, 8, 11, 0, 16, "minecraft:polished_andesite")
    fill(c, 7, 1, 8, 11, 3, 16, AIR)
    fill(c, 7, 4, 8, 11, 4, 16, "minecraft:stone_bricks")
    fill(c, 6, 1, 11, 6, 2, 12, AIR)
    put(c, 5, 3, 11, "factory_blocks:large_pipes")
    # escada até a calçada (sobe para o norte; termina em z=10 na peça da rua)
    for k, z in enumerate((15, 14, 13, 12)):
        put(c, 11, 1 + k, z, stair("minecraft:stone_brick_stairs", "north"))
        for y in range(2 + k, 5):
            put(c, 11, y, z, AIR)
        for y in range(1, 1 + k):
            put(c, 11, y, z, "minecraft:stone_bricks")
        protect(c, (11, 1 + k, z), (11, 2 + k, z), (11, 3 + k, z) if 3 + k < 5 else (11, 1 + k, z))
    fill(c, 11, 1, 16, 11, 3, 16, AIR)
    fill(c, 10, 1, 12, 10, 4, 15, "minecraft:stone_bricks")
    fill(c, 12, 1, 11, 12, 4, 16, "minecraft:stone_bricks")
    put(c, 11, 4, 11, AIR)
    # bancada de manutenção, painéis e o depósito de peças
    put(c, 7, 1, 8, S("refurbished_furniture:workbench", facing="east", powered=False))
    put(c, 8, 1, 8, "factory_blocks:metalbox")
    put(c, 8, 2, 8, "factory_blocks:circuit")
    put(c, 9, 1, 8, S("minecraft:barrel", facing="up", open=True))
    fill(c, 7, 1, 16, 9, 1, 16, "factory_blocks:pgcircuit")
    fill(c, 7, 2, 16, 9, 2, 16, "factory_blocks:wireframe")
    put(c, 7, 3, 16, S("factory_blocks:fan", facing="north", on=False))
    loot(c, 9, 1, 15, "p12_city_substation", facing="north")
    put(c, 7, 1, 14, S("supplementaries:sack", open=True))
    put(c, 8, 3, 12, lantern(True))
    jig_up(c, 3, 12)
    weather(c, rng, 0.4, vegetation=False, roof_holes=False)
    return finish(c)


def build_city_sewer_11() -> StructureCanvas:
    """7x5x11 — Galeria sob o funil avenida/rua."""
    c, rng = _sewer(7, 11, [("z", 3, 0, 10)], 2104)
    jig_up(c, 3, 5)
    return finish(c)


def build_city_sewer_x_av() -> StructureCanvas:
    """19x5x13 — Câmara de cruzamento sob a avenida, com as galerias transversais da rua."""
    c, rng = _sewer(19, 13, [("z", 9, 0, 12), ("x", 6, 0, 18)], 2105, ladders=[(7, 1)])
    jig_up(c, 9, 6)
    return finish(c)


def build_city_sewer_cap13() -> StructureCanvas:
    """13x5x13 — Fim da galeria na entrada do bairro: poço de visita, grade e transbordo."""
    c, rng = _sewer(13, 13, [("z", 6, 0, 8)], 2107, ladders=[(4, 7)])
    for x in range(5, 8):
        put(c, x, 1, 8, S("minecraft:iron_bars"))
    put(c, 8, 1, 7, S("minecraft:barrel", facing="up", open=True))
    jig_up(c, 6, 6)
    return finish(c)


def build_city_sewer_sink() -> StructureCanvas:
    """7x5x25 — Galeria desabada: o teto cedeu sob a avenida e um carro caiu no canal."""
    c, rng = _sewer(7, 25, [("z", 3, 0, 24)], 2108, lights=False)
    fill(c, 0, 4, 9, 6, 4, 16, AIR)
    for x in range(0, 7):
        for z in range(9, 17):
            if x in (0, 6) and rng.random() < 0.5:
                put(c, x, 4, z, AIR)
    # entulho: monte de pedra, lajes quebradas, água empoçada
    for x in range(1, 6):
        for z in range(9, 17):
            h = max(0, 3 - abs(z - 12) // 2 - abs(x - 3) // 2 - rng.randint(0, 1))
            for y in range(1, 1 + h):
                put(c, x, y, z, rng.choice(["minecraft:cobblestone", "minecraft:gravel", "minecraft:andesite",
                                            "minecraft:cobbled_deepslate", "tfmg:asphalt"]))
            if is_air(c, x, 1 + h, z) and rng.random() < 0.5:
                put(c, x, 1 + h, z, rng.choice([slab("minecraft:cobblestone_slab"), slab("tfmg:asphalt_slab"),
                                                "minecraft:moss_carpet"]))
    fill(c, 1, 0, 17, 5, 0, 19, "minecraft:water")
    # carro tombado no fundo
    for x, y, z in ((2, 1, 18), (3, 1, 18), (4, 1, 18), (2, 2, 18), (3, 2, 18), (2, 1, 19), (3, 1, 19), (4, 1, 19)):
        put(c, x, y, z, "minecraft:red_terracotta")
    put(c, 4, 2, 18, "minecraft:tinted_glass")
    put(c, 3, 2, 19, slab("minecraft:blackstone_slab"))
    put(c, 3, 1, 20, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=True, powered=False, waterlogged=False))
    put(c, 5, 3, 10, S("factory_blocks:large_pipes"))
    put(c, 1, 2, 13, "minecraft:water")
    jig_up(c, 3, 22)
    weather(c, rng, 0.6, vegetation=True, roof_holes=False)
    return finish(c)


def build_city_sewer_plaza() -> StructureCanvas:
    """45x5x45 — Câmara central de manutenção sob a praça, pilares, galerias para as quatro avenidas e escada de acesso."""
    c, rng = _sewer(45, 45, [("z", 22, 0, 44), ("x", 22, 0, 44)], 2109, lines=True)
    # câmara 13x13 com pilares
    walls(c, 15, 0, 15, 29, 4, 29, "minecraft:stone_bricks")
    fill(c, 16, 0, 16, 28, 0, 28, "minecraft:polished_andesite")
    fill(c, 16, 1, 16, 28, 3, 28, AIR)
    fill(c, 16, 4, 16, 28, 4, 28, "minecraft:stone_bricks")
    for t in (20, 21, 22, 23, 24):
        for (x, z) in ((t, 15), (t, 29), (15, t), (29, t)):
            fill(c, x, 1, z, x, 3, z, AIR)
            put(c, x, 0, z, "minecraft:stone_bricks")
    for x, z in ((19, 19), (25, 19), (19, 25), (25, 25)):
        fill(c, x, 1, z, x, 3, z, "minecraft:polished_andesite")
    # reservatório central com grade
    fill(c, 21, 0, 21, 23, 0, 23, "minecraft:water")
    for x in range(20, 25):
        for z in range(20, 25):
            if x in (20, 24) or z in (20, 24):
                put(c, x, 1, z, S("minecraft:iron_bars"))
    fill(c, 22, 1, 20, 22, 1, 20, AIR)
    # escada para o pavilhão da praça (sobe para leste em z=26)
    walls(c, 28, 0, 25, 34, 4, 27, "minecraft:stone_bricks")
    fill(c, 29, 1, 26, 33, 3, 26, AIR)
    fill(c, 28, 1, 26, 28, 3, 26, AIR)
    for k, x in enumerate((29, 30, 31, 32)):
        put(c, x, 1 + k, 26, stair("minecraft:stone_brick_stairs", "east"))
        for y in range(1, 1 + k):
            put(c, x, y, 26, "minecraft:stone_bricks")
        for y in range(2 + k, 5):
            put(c, x, y, 26, AIR)
        protect(c, *[(x, y, 26) for y in range(1 + k, 5)])
    put(c, 33, 4, 26, AIR)
    # posto de manutenção e depósito
    put(c, 17, 1, 17, S("refurbished_furniture:workbench", facing="south", powered=False))
    fill(c, 17, 1, 27, 20, 1, 27, "factory_blocks:pgcircuit")
    fill(c, 17, 2, 27, 20, 2, 27, "factory_blocks:wireframe")
    put(c, 27, 1, 17, S("minecraft:barrel", facing="up", open=True))
    put(c, 26, 1, 17, S("supplementaries:sack", open=False))
    loot(c, 27, 1, 18, "p12_city_substation", facing="west")
    for x, z in ((18, 22), (26, 22), (22, 18), (22, 26)):
        put(c, x, 3, z, lantern(True))
    jig_up(c, 22, 22, "minecraft:polished_andesite")
    weather(c, rng, 0.4, vegetation=False, roof_holes=False)
    return finish(c)


# =============================================================================
# Streets
# =============================================================================

def _sidewalk_cell(c, x, z, rng, pave=PAVE):
    put(c, x, 0, z, pave if rng.random() > 0.05 else PAVE_SQ)


def _avenue_ground(c, rng, z1, z2, median=True):
    for z in range(z1, z2 + 1):
        for x in range(AV_W):
            if x <= 1 or x >= 17:
                _sidewalk_cell(c, x, z, rng)
            elif x in (2, 16):
                put(c, x, 0, z, CURB)
            elif 8 <= x <= 10 and median:
                put(c, x, 0, z, GRASS if x == 9 else MED_CURB)
            else:
                put(c, x, 0, z, ASPH)
        if median:
            for x in (8, 10):
                put(c, x, 1, z, slab("minecraft:smooth_stone_slab"))
    for z in range(z1, z2 + 1, 4):
        for x in (5, 13):
            for dz in (0, 1):
                if z + dz <= z2 and get(c, x, 0, z + dz) == ASPH:
                    put(c, x, 0, z + dz, "minecraft:white_concrete")


def _avenue(seed, nxt, lots, sewer="city_sewer_25", lot_z=12, length=SEG, trees="oak", h=13):
    """Trecho de avenida: calçadas de 3, duas pistas de 5 e canteiro central arborizado."""
    rng = random.Random(seed)
    c = StructureCanvas(AV_W, h, length)
    _avenue_ground(c, rng, 0, length - 1)
    for x in (8, 9, 10):
        put(c, x, 0, 0, MED_CURB)
        put(c, x, 0, length - 1, MED_CURB)
        c.blocks.pop((x, 1, 0), None)
        c.blocks.pop((x, 1, length - 1), None)
    # canteiro central: árvores e postes duplos
    for z in (5, 19):
        tree(c, 9, 1, z, trees, rng, h=rng.randint(5, 6))
    for z in (12,):
        for part, y in (("base", 1), ("bottom", 2), ("middle", 3), ("top", 4)):
            put(c, 9, y, z, S("mcwlights:double_street_lamp", facing="east", lit=rng.random() < 0.3, part=part))
    for z in range(1, length - 1):
        if get(c, 9, 1, z) == AIR and rng.random() < 0.35:
            plant(c, 9, 1, z, rng.choice(FLOWERS_TEMPERATE))
    # calçadas: árvores em canteiros, postes, lixeiras e hidrantes
    for x, lamp_x in ((1, 2), (17, 16)):
        for z in (3, 21):
            put(c, x, 0, z, "minecraft:coarse_dirt")
            tree(c, x, 1, z, rng.choice(["oak", "birch"]), rng, h=rng.randint(4, 5))
        street_lamp(c, lamp_x, G, 9, lit=rng.random() < 0.3)
        street_lamp(c, lamp_x, G, 16, lit=rng.random() < 0.3) if lamp_x == 16 else None
    bin_(c, 2, 14, "east", rng)
    hydrant(c, 16, 7)
    lot_sockets(c, lot_z, lots)
    street_ends(c, "av", 9, nxt)
    jig_down(c, 9, length // 2, sewer, GRASS)
    manhole(c, 7, 4)
    return c, rng


def _avenue_finish(c, rng, intensity=0.45, cracks=0.06, saplings=0):
    wear_road(c, rng, 0, 0, c.sx - 1, c.sz - 1, cracks, saplings)
    weather(c, rng, intensity, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_av_dt_a() -> StructureCanvas:
    """19x13x25 — Avenida do centro com canteiro central, abrigo de ônibus, poste duplo e semáforo de pedestres."""
    c, rng = _avenue(3101, "city_x_dt", "city_lots_dt")
    bus_stop(c, 18, 15, 19, "east", rng)
    put(c, 17, 1, 13, S("create:red_postbox", facing="west", open=False, waterlogged=False))
    car(c, 5, G, 18, "south", rng.choice(CAR_COLORS), rng)
    car(c, 13, G, 7, "south", rng.choice(CAR_COLORS), rng)
    for z in (22, 23):
        suitcase(c, 4, z, rng)
    return _avenue_finish(c, rng, 0.4)


def build_city_av_dt_jam() -> StructureCanvas:
    """19x13x25 — Avenida de saída travada: carros nos dois sentidos rumo à saída, ônibus, malas largadas."""
    c, rng = _avenue(3102, "city_x_dt", "city_lots_dt")
    for z in (3, 10, 17):
        car(c, 5, G, z, "south", rng.choice(CAR_COLORS), rng)
    bus(c, 13, 6, "south", rng, "white")
    car(c, 13, G, 17, "south", rng.choice(CAR_COLORS), rng)
    for x, z in ((3, 7), (7, 14), (11, 13), (15, 21), (4, 21), (12, 22)):
        suitcase(c, x, z, rng)
    loot(c, 5, 2, 1, "p12_city_evac", barrel=True)
    loot(c, 13, 2, 15, "p12_city_evac", barrel=True)
    debris(c, rng, 3, 0, 15, 24, 8)
    return _avenue_finish(c, rng, 0.45)


def build_city_av_dt_access() -> StructureCanvas:
    """19x13x25 — Avenida com quiosque de acesso à galeria de manutenção e banca de jornal."""
    c, rng = _avenue(3103, "city_x_dt", "city_lots_dt", sewer="city_sewer_25m")
    # escada da galeria: topo em (17, 0, 10); vãos em z=11..12
    for z in (11, 12):
        put(c, 17, 0, z, AIR)
        put(c, 17, 1, z, AIR)
    put(c, 17, 0, 10, stair("minecraft:stone_brick_stairs", "north"))
    protect(c, (17, 0, 10), (17, 1, 10), (17, 2, 10), (17, 1, 11), (17, 2, 11), (17, 1, 9), (17, 2, 9))
    for z in range(10, 14):
        put(c, 16, 1, z, S("minecraft:iron_bars"))
        put(c, 18, 1, z, S("minecraft:iron_bars"))
    put(c, 17, 1, 13, S("minecraft:iron_bars"))
    for x, z in ((16, 9), (18, 9), (16, 13), (18, 13)):
        fill(c, x, 1, z, x, 2, z, "minecraft:polished_deepslate")
    fill(c, 16, 3, 9, 18, 3, 13, slab("minecraft:smooth_stone_slab"))
    put(c, 16, 2, 11, S("immersiveengineering:warning_sign_attention", facing="west"))
    c.blocks.pop((16, 1, 9), None)
    c.blocks.pop((16, 1, 16), None)
    # banca de jornal na calçada oeste
    fill(c, 0, 1, 14, 1, 2, 17, "minecraft:green_terracotta")
    fill(c, 1, 1, 15, 1, 1, 16, S("mcwfurnitures:spruce_counter", facing="east"))
    fill(c, 1, 2, 15, 1, 2, 16, AIR)
    fill(c, 0, 3, 13, 2, 3, 18, slab("minecraft:dark_oak_slab"))
    put(c, 1, 2, 15, "supplementaries:book_pile")
    car(c, 13, G, 19, "south", rng.choice(CAR_COLORS), rng)
    return _avenue_finish(c, rng, 0.45)


def build_city_av_mx_a() -> StructureCanvas:
    """19x13x25 — Avenida do anel misto, mais gasta: mato nas rachaduras e um carro batido no poste."""
    c, rng = _avenue(3201, "city_taper", "city_lots_mx", trees="birch")
    car(c, 13, G, 10, "south", rng.choice(CAR_COLORS), rng)
    car(c, 5, G, 19, "south", rng.choice(CAR_COLORS), rng)
    bus_stop(c, 0, 14, 18, "west", rng)
    return _avenue_finish(c, rng, 0.55, 0.1, saplings=2)


def build_city_av_mx_jam() -> StructureCanvas:
    """19x13x25 — Continuação do engarrafamento: caminhão atravessado, carros com portas abertas."""
    c, rng = _avenue(3202, "city_taper", "city_lots_mx")
    truck(c, 13, G, 12, "south", "orange", rng, cargo="createdeco:red_shipping_container")
    for z in (4, 11, 18):
        car(c, 5, G, z, "south", rng.choice(CAR_COLORS), rng)
    car(c, 13, G, 21, "south", rng.choice(CAR_COLORS), rng)
    for x, z in ((3, 15), (7, 8), (11, 4), (15, 3)):
        suitcase(c, x, z, rng)
    loot(c, 5, 2, 2, "p12_city_evac", barrel=True)
    return _avenue_finish(c, rng, 0.55, 0.1, saplings=1)


def build_city_av_mx_sink() -> StructureCanvas:
    """19x13x25 — Avenida desabada: cratera sobre a galeria de esgoto, cercada de barreiras e cones."""
    c, rng = _avenue(3203, "city_taper", "city_lots_mx", sewer="city_sewer_sink")
    for x in range(6, 13):
        for z in range(9, 17):
            for y in (0, 1):
                c.blocks[(x, y, z)] = (AIR, (), None)
            for y in range(2, c.sy):
                if get(c, x, y, z).endswith(("_log", "_leaves", "lamp")):
                    c.blocks[(x, y, z)] = (AIR, (), None)
    for x in (5, 13):
        for z in range(9, 17):
            if rng.random() < 0.6:
                put(c, x, 0, z, slab("tfmg:asphalt_slab"))
                c.blocks.pop((x, 1, z), None)
    for z in (8, 17):
        for x in range(6, 13):
            if rng.random() < 0.5:
                put(c, x, 0, z, slab("tfmg:asphalt_slab"))
    jersey(c, 3, 7, 15, 7, rng, gaps=0.25)
    jersey(c, 3, 18, 15, 18, rng, gaps=0.25)
    caution_line(c, 4, 7, 4, 7)
    caution_line(c, 14, 18, 14, 18)
    car(c, 13, G, 21, "south", rng.choice(CAR_COLORS), rng)
    return _avenue_finish(c, rng, 0.55, 0.1, saplings=1)


def _crossing_marks(c, x1, z1, x2, z2, along):
    """Faixa de pedestres: listras paralelas ao tráfego."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if get(c, x, 0, z) == ASPH and ((x if along == "z" else z) % 2 == 1):
                put(c, x, 0, z, "minecraft:white_concrete")


def build_city_x_av_st() -> StructureCanvas:
    """19x13x13 — Cruzamento da avenida com rua transversal: faixas de pedestres, semáforos e ilhas no canteiro."""
    rng = random.Random(3301)
    c = StructureCanvas(AV_W, 9, ST_W)
    for x in range(AV_W):
        for z in range(ST_W):
            corner = (x <= 2 or x >= 16) and (z <= 2 or z >= 10)
            if corner:
                put(c, x, 0, z, CURB if (x in (2, 16) or z in (2, 10)) else PAVE)
            elif 8 <= x <= 10 and (z <= 1 or z >= 11):
                put(c, x, 0, z, MED_CURB)
            else:
                put(c, x, 0, z, ASPH)
    _crossing_marks(c, 3, 0, 15, 1, "z")
    _crossing_marks(c, 3, 11, 15, 12, "z")
    _crossing_marks(c, 0, 3, 2, 9, "x")
    _crossing_marks(c, 16, 3, 18, 9, "x")
    for x in range(3, 16):
        if get(c, x, 0, 2) == ASPH:
            put(c, x, 0, 2, "minecraft:white_concrete") if x in (3, 4, 5, 6, 7) else None
        if get(c, x, 0, 10) == ASPH and x >= 11:
            put(c, x, 0, 10, "minecraft:white_concrete")
    traffic_light(c, 2, 2, "east", 3, face="north")
    traffic_light(c, 16, 10, "west", 3, face="south")
    traffic_light(c, 16, 2, "south", 1, face="east")
    traffic_light(c, 2, 10, "north", 1, face="west")
    for x, z in ((0, 0), (18, 12)):
        street_lamp(c, x, G, z, lit=False)
    hydrant(c, 17, 1)
    bin_(c, 1, 11, "east", rng)
    car(c, 12, G, 6, "east", rng.choice(CAR_COLORS), rng)  # carro que furou o sinal
    street_ends(c, "av", 9, "city_av_mx")
    jig(c, 0, 6, "west", "city_st_out", "city_st", "city_st_mx")
    jig(c, AV_W - 1, 6, "east", "city_st_out", "city_st", "city_st_mx")
    jig_down(c, 9, 6, "city_sewer_x_av", ASPH)
    manhole(c, 7, 1)
    wear_road(c, rng, 0, 0, c.sx - 1, c.sz - 1, 0.05)
    weather(c, rng, 0.45, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_taper() -> StructureCanvas:
    """19x11x11 — Funil avenida → rua: fim do canteiro, calçadas que alargam e portal verde do bairro residencial."""
    rng = random.Random(3302)
    c = StructureCanvas(AV_W, 11, 11)
    _avenue_ground(c, rng, 0, 2)
    for x in (8, 9, 10):
        put(c, x, 0, 0, MED_CURB)
        put(c, x, 0, 2, MED_CURB)
        c.blocks.pop((x, 1, 0), None)
    for z in range(3, 11):
        rx1, rx2 = (4, 14) if z <= 6 else (6, 12)
        for x in range(AV_W):
            if rx1 <= x <= rx2:
                st = ASPH
            elif x in (rx1 - 1, rx2 + 1):
                st = CURB
            elif z >= 7 and (x <= 2 or x >= 16):
                st = GRASS
            else:
                st = PAVE
            put(c, x, 0, z, st)
    for z in range(4, 11, 3):
        put(c, 9, 0, z, "minecraft:yellow_concrete")
    # portal do bairro: canteiros, árvores e placas
    for x in (1, 17):
        tree(c, x, 1, 8, "oak", rng, h=6)
    for x in (0, 2, 16, 18):
        for z in (7, 10):
            put(c, x, 1, z, S("mcwfences:oak_hedge"))
    overgrow_ground(c, 0, 7, 18, 10, G, rng, 0.35)
    fill(c, 3, 1, 6, 3, 2, 6, "minecraft:stone_bricks")
    fill(c, 15, 1, 6, 15, 2, 6, "minecraft:stone_bricks")
    placard(c, 3, 2, 7, "south", "green")
    placard(c, 15, 2, 7, "south", "green")
    street_lamp(c, 3, G, 4)
    street_lamp(c, 15, G, 4)
    street_ends(c, "av", 9, None)
    jig(c, 9, c.sz - 1, "south", "city_st_out", "city_st", "city_st_res")
    jig_down(c, 9, 5, "city_sewer_11", ASPH)
    wear_road(c, rng, 0, 0, c.sx - 1, c.sz - 1, 0.08)
    weather(c, rng, 0.5, roof_holes=False, cobwebs=False)
    return finish(c)


def _street(seed, nxt, lots, length=SEG, res=False, sewer=None, h=11):
    """Trecho de rua de 13: calçadas, pista de 7 com faixa amarela tracejada."""
    rng = random.Random(seed)
    c = StructureCanvas(ST_W, h, length)
    for z in range(length):
        for x in range(ST_W):
            if x in (2, 10):
                st = CURB
            elif 3 <= x <= 9:
                st = ASPH
            elif res and x in (1, 11):
                st = GRASS
            else:
                st = PAVE
            put(c, x, 0, z, st)
    for z in range(1, length, 4):
        for dz in (0, 1):
            if z + dz < length:
                put(c, 6, 0, z + dz, "minecraft:yellow_concrete")
    if res:
        for x in (1, 11):
            for z in range(2, length - 2, 7):
                tree(c, x, 1, z + 1, rng.choice(["oak", "birch", "oak"]), rng, h=rng.randint(4, 6))
        power_pole(c, 1, length - 4, "z", 7, transformer=True)
        overgrow_ground(c, 0, 0, ST_W - 1, length - 1, G, rng, 0.4)
    else:
        for x in (2, 10):
            street_lamp(c, x, G, 4 if x == 2 else length - 5, lit=rng.random() < 0.3)
    lot_sockets(c, length // 2, lots)
    street_ends(c, "st", 6, nxt)
    if res:
        # bairro residencial: só bocas de lobo; a rede de esgoto principal fica no anel misto
        for z in (3, length - 4):
            put(c, 3, 0, z, "factory_blocks:grate")
            put(c, 9, 0, z, "factory_blocks:grate")
    else:
        jig_down(c, 6, length // 2, sewer or "city_sewer_25", ASPH)
        manhole(c, 4, 4)
    return c, rng


def _street_finish(c, rng, intensity=0.5, cracks=0.08, saplings=0):
    wear_road(c, rng, 0, 0, c.sx - 1, c.sz - 1, cracks, saplings)
    weather(c, rng, intensity, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_st_mx_a() -> StructureCanvas:
    """13x11x25 — Rua comercial do anel misto com carros estacionados e caçamba de entulho."""
    c, rng = _street(3401, "city_x_st", "city_lots_mx")
    car(c, 4, G, 9, "north", rng.choice(CAR_COLORS), rng)
    car(c, 8, G, 18, "south", rng.choice(CAR_COLORS), rng)
    fill(c, 3, 1, 19, 4, 1, 22, "minecraft:yellow_terracotta")
    fill(c, 3, 2, 19, 4, 2, 22, slab("minecraft:cobblestone_slab"))
    hydrant(c, 10, 13)
    bin_(c, 2, 16, "east", rng)
    af_bench(c, 1, 9, "east", 2, dz=1)
    return _street_finish(c, rng, 0.5)


def build_city_st_mx_b() -> StructureCanvas:
    """13x11x25 — Rua mista com feira abandonada: barracas de lona, caixotes e frutas podres."""
    c, rng = _street(3402, "city_x_st", "city_lots_mx")
    for z0, color in ((6, "red"), (15, "blue")):
        for x in (3, 5):
            for z in (z0, z0 + 3):
                fill(c, x, 1, z, x, 2, z, S("minecraft:spruce_fence"))
        for z in range(z0, z0 + 4):
            fill(c, 3, 3, z, 5, 3, z, f"minecraft:{color}_wool" if (z - z0) % 2 == 0 else "minecraft:white_wool")
        fill(c, 4, 1, z0 + 1, 4, 1, z0 + 2, slab("minecraft:spruce_slab", "top"))
        put(c, 4, 2, z0 + 1, S("refurbished_furniture:spruce_crate", open=True))
        put(c, 3, 1, z0 + 1, S("minecraft:barrel", facing="up", open=True))
    put(c, 8, 1, 10, S("cluttered:cardboard_box_open", facing="north", open_state="empty", waterlogged=False))
    car(c, 8, G, 20, "south", rng.choice(CAR_COLORS), rng)
    street_lamp(c, 10, G, 12)
    return _street_finish(c, rng, 0.5)


def build_city_st_res_a() -> StructureCanvas:
    """13x11x17 — Rua residencial com calçada verde, árvores e poste de energia com transformador."""
    c, rng = _street(3501, "city_res_next", "city_lots_res", length=SEG_RES, res=True)
    car(c, 4, G, 9, "north", rng.choice(CAR_COLORS), rng)
    hydrant(c, 11, 4)
    return _street_finish(c, rng, 0.6, 0.1, saplings=1)


def build_city_st_res_b() -> StructureCanvas:
    """13x11x17 — Rua residencial com bicicletas largadas, caixa de correio e mato alto."""
    c, rng = _street(3502, "city_res_next", "city_lots_res", length=SEG_RES, res=True)
    for z in (5, 6):
        put(c, 12, 1, z, S("refurbished_furniture:oak_mail_box", enabled=False, facing="west"))
    car(c, 8, G, 11, "south", rng.choice(CAR_COLORS), rng)
    for x, z in ((5, 3), (7, 14)):
        suitcase(c, x, z, rng)
    return _street_finish(c, rng, 0.65, 0.14, saplings=2)


def build_city_st_res_end() -> StructureCanvas:
    """13x11x17 — Último trecho residencial, que leva a um terminal."""
    c, rng = _street(3503, "city_term_st", "city_lots_res", length=SEG_RES, res=True)
    car(c, 4, G, 6, "north", rng.choice(CAR_COLORS), rng)
    return _street_finish(c, rng, 0.65, 0.12, saplings=1)


def _junction(seed, exits, pool_out, sewer, res=False):
    """Cruzamento ou T de ruas de 13 com faixas de pedestres e cantos de calçada."""
    rng = random.Random(seed)
    c = StructureCanvas(ST_W, 9, ST_W)
    for x in range(ST_W):
        for z in range(ST_W):
            corner = (x <= 2 or x >= 10) and (z <= 2 or z >= 10)
            closed = "south" not in exits and z >= 10
            if corner or closed:
                put(c, x, 0, z, CURB if (x in (2, 10) or z in (2, 10)) and not (closed and not corner and z > 10) else PAVE)
            else:
                put(c, x, 0, z, ASPH)
    _crossing_marks(c, 3, 0, 9, 1, "z")
    if "south" in exits:
        _crossing_marks(c, 3, 11, 9, 12, "z")
    _crossing_marks(c, 0, 3, 1, 9, "x")
    _crossing_marks(c, 11, 3, 12, 9, "x")
    if "south" not in exits:
        put(c, 6, 1, 12, AIR)
        af_bench(c, 5, 12, "north", 3, dx=1)
        for x in (1, 11):
            tree(c, x, 1, 11, "oak", rng, h=5)
            put(c, x, 0, 11, GRASS)
    traffic_light(c, 2, 2, "east", 2, face="north")
    traffic_light(c, 10, 10, "west", 2, face="south") if "south" in exits else street_lamp(c, 10, G, 10)
    street_lamp(c, 0, G, 0, lit=False)
    hydrant(c, 12, 1)
    if res:
        overgrow_ground(c, 0, 0, 12, 12, G, rng, 0.4)
    else:
        manhole(c, 4, 7)
    jig(c, 6, 0, "north", "city_st", "city_st")
    for side in exits:
        x, z = {"south": (6, ST_W - 1), "west": (0, 6), "east": (ST_W - 1, 6)}[side]
        jig(c, x, z, side, "city_st_out", "city_st", pool_out)
    if sewer:
        jig_down(c, 6, 6, sewer, ASPH)
    wear_road(c, rng, 0, 0, c.sx - 1, c.sz - 1, 0.08 if not res else 0.12)
    weather(c, rng, 0.5, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_x_st() -> StructureCanvas:
    """13x9x13 — Cruzamento de ruas que abre o bairro residencial em três direções."""
    return _junction(3601, ("south", "west", "east"), "city_st_res", "city_sewer_cap13")


def build_city_t_st() -> StructureCanvas:
    """13x9x13 — Entroncamento em T com banco e árvores no lado fechado."""
    return _junction(3602, ("west", "east"), "city_st_res", "city_sewer_cap13")


def build_city_x_res() -> StructureCanvas:
    """13x9x13 — Cruzamento residencial que leva aos trechos finais."""
    return _junction(3603, ("west", "east"), "city_res_tail", None, res=True)


def _terminal(seed, width, kind, depth):
    rng = random.Random(seed)
    c = StructureCanvas(width, 10, depth)
    cx = width // 2
    av = width == AV_W
    for z in range(depth):
        if av:
            _avenue_ground(c, rng, z, z, median=z < 2)
        else:
            for x in range(width):
                put(c, x, 0, z, CURB if x in (2, 10) else ASPH if 3 <= x <= 9 else PAVE)
    return c, rng, cx, av


def build_city_term_av() -> StructureCanvas:
    """19x10x9 — Fim de avenida bloqueado: barreiras de concreto, sacos de areia, viatura e asfalto arrancado."""
    c, rng, cx, av = _terminal(3701, AV_W, "barrier", 9)
    jersey(c, 2, 3, 16, 3, rng)
    c.blocks.pop((9, 1, 3), None)
    put(c, 9, 1, 3, S("mcwfences:iron_cheval_de_frise"))
    sandbags(c, 4, 4, 7, 4, rng)
    sandbags(c, 11, 4, 14, 4, rng)
    caution_line(c, 8, 4, 10, 4)
    for z in range(5, 9):
        for x in range(AV_W):
            if rng.random() < 0.5 + (z - 5) * 0.12:
                put(c, x, 0, z, rng.choice([GRASS, "minecraft:coarse_dirt", GRASS]))
    put(c, 3, 2, 3, S("immersiveengineering:warning_sign_attention", facing="north"))
    street_lamp(c, 17, G, 2, lit=False)
    overgrow_ground(c, 0, 4, AV_W - 1, 8, G, rng, 0.5, trees=1)
    street_ends(c, "av", 9, None)
    weather(c, rng, 0.55, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_term_av_rubble() -> StructureCanvas:
    """19x10x9 — Fim de avenida soterrado por entulho de um viaduto que caiu."""
    c, rng, cx, av = _terminal(3702, AV_W, "rubble", 9)
    for x in range(AV_W):
        for z in range(2, 9):
            h = max(0, int(4 - abs(x - 9) * 0.35 - abs(z - 6) * 0.6 + rng.random() * 1.5))
            for y in range(1, h + 1):
                put(c, x, y, z, rng.choice(["minecraft:cobblestone", "minecraft:andesite", "tfmg:concrete",
                                            "minecraft:gravel", "minecraft:cobbled_deepslate"]))
            if h and rng.random() < 0.4:
                put(c, x, h + 1, z, rng.choice([slab("minecraft:cobblestone_slab"), "minecraft:moss_carpet",
                                                "minecraft:moss_carpet"]))
    for x in (4, 14):
        fill(c, x, 1, 7, x, 5, 7, "tfmg:concrete")
        put(c, x, 6, 7, slab("tfmg:concrete_slab"))
    fill(c, 4, 5, 8, 14, 5, 8, "tfmg:concrete")
    for x in range(5, 14):
        if rng.random() < 0.4:
            c.blocks.pop((x, 5, 8), None)
    put(c, 6, 1, 1, S("minecraft:iron_bars"))
    street_ends(c, "av", 9, None)
    weather(c, rng, 0.6, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_term_st() -> StructureCanvas:
    """13x9x7 — Rua fechada por barreira de concreto, placas e mato avançando."""
    c, rng, cx, av = _terminal(3703, ST_W, "barrier", 7)
    jersey(c, 2, 3, 10, 3, rng)
    c.blocks.pop((6, 1, 3), None)
    put(c, 6, 1, 3, S("tfmg:yellow_caution_block", facing="north"))
    put(c, 3, 2, 3, S("immersiveengineering:warning_sign_attention", facing="north"))
    for z in range(4, 7):
        for x in range(ST_W):
            if rng.random() < 0.6:
                put(c, x, 0, z, GRASS)
    overgrow_ground(c, 0, 4, ST_W - 1, 6, G, rng, 0.6)
    street_ends(c, "st", 6, None)
    weather(c, rng, 0.55, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_term_stub() -> StructureCanvas:
    """13x10x2 — Toco de rua: barreira de concreto, placa de atenção e mato onde a rua bate em outra quadra."""
    c, rng, cx, av = _terminal(3706, ST_W, "stub", 2)
    jersey(c, 1, 1, 11, 1, rng)
    put(c, 6, 2, 1, S("immersiveengineering:warning_sign_attention", facing="north"))
    for x in (0, 12):
        put(c, x, 0, 1, GRASS)
    overgrow_ground(c, 0, 1, ST_W - 1, 1, G, rng, 0.5)
    street_ends(c, "st", 6, None)
    weather(c, rng, 0.5, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_term_culdesac() -> StructureCanvas:
    """13x10x13 — Retorno em balão com ilha arborizada, caixas de correio e carro abandonado."""
    rng = random.Random(3704)
    c = StructureCanvas(ST_W, 10, ST_W)
    for x in range(ST_W):
        for z in range(ST_W):
            d = ((x - 6) ** 2 + (z - 7) ** 2) ** 0.5
            if z <= 1 and 3 <= x <= 9 or 2.2 < d <= 5.6:
                put(c, x, 0, z, ASPH)
            elif d <= 2.2:
                put(c, x, 0, z, GRASS)
            elif d <= 6.5 or z <= 1:
                put(c, x, 0, z, CURB if d <= 6.5 and z > 1 else PAVE)
            else:
                put(c, x, 0, z, GRASS)
    tree(c, 6, 1, 7, "oak", rng, h=6)
    car(c, 9, G, 8, "north", rng.choice(CAR_COLORS), rng)
    street_lamp(c, 1, G, 2)
    for x in (2, 10):
        put(c, x, 1, 12, S("refurbished_furniture:oak_mail_box", enabled=False, facing="north"))
    overgrow_ground(c, 0, 0, 12, 12, G, rng, 0.45)
    jig(c, 6, 0, "north", "city_st", "city_st")
    wear_road(c, rng, 0, 0, 12, 12, 0.1)
    weather(c, rng, 0.6, roof_holes=False, cobwebs=False)
    return finish(c)


def build_city_term_pocket() -> StructureCanvas:
    """13x10x11 — Pracinha no fim da rua: gangorra, escorregador, bancos e árvores tomando conta."""
    rng = random.Random(3705)
    c = StructureCanvas(ST_W, 10, 11)
    for x in range(ST_W):
        for z in range(11):
            put(c, x, 0, z, ASPH if z <= 1 and 3 <= x <= 9 else PAVE if z <= 2 else GRASS)
    for x in range(ST_W):
        put(c, x, 1, 3, S("mcwfences:oak_picket_fence"))
    for x in (5, 6, 7):
        c.blocks.pop((x, 1, 3), None)
    for z in range(4, 11):
        put(c, 0, 1, z, S("mcwfences:oak_picket_fence"))
        put(c, 12, 1, z, S("mcwfences:oak_picket_fence"))
    # escorregador
    fill(c, 2, 1, 6, 2, 3, 6, S("minecraft:yellow_concrete"))
    put(c, 2, 4, 6, slab("minecraft:smooth_stone_slab"))
    for k in range(3):
        put(c, 3 + k, 3 - k, 6, stair("minecraft:quartz_stairs", "west"))
    put(c, 1, 1, 6, S("minecraft:ladder", facing="west", waterlogged=False))
    put(c, 1, 2, 6, S("minecraft:ladder", facing="west", waterlogged=False))
    put(c, 1, 3, 6, S("minecraft:ladder", facing="west", waterlogged=False))
    # gangorra e caixa de areia
    fill(c, 8, 1, 6, 11, 1, 6, slab("minecraft:spruce_slab"))
    fill(c, 8, 0, 8, 10, 0, 9, "minecraft:sand")
    af_bench(c, 6, 9, "north", 2, dx=1)
    tree(c, 2, 1, 9, "oak", rng, h=5)
    overgrow_ground(c, 1, 4, 11, 10, G, rng, 0.5)
    jig(c, 6, 0, "north", "city_st", "city_st")
    weather(c, rng, 0.65, roof_holes=False, cobwebs=False)
    return finish(c)


# =============================================================================
# Civic plaza (start piece)
# =============================================================================

def _tent(c, x1, z1, rng, w=5, d=5, cross=True, color="white"):
    """Barraca de lona da defesa civil (A, cumeeira ao longo de z)."""
    wool = f"minecraft:{color}_wool"
    cx = x1 + w // 2
    for z in range(z1, z1 + d):
        for dx in range(-(w // 2), w // 2 + 1):
            h = w // 2 - abs(dx)
            x = cx + dx
            put(c, x, 1 + h, z, wool)
            if z in (z1, z1 + d - 1) and abs(dx) < w // 2:
                for y in range(1, 1 + h):
                    put(c, x, y, z, wool if not (dx == 0 and z == z1 + d - 1) else AIR)
    fill(c, cx, 1, z1 + d - 1, cx, 2, z1 + d - 1, AIR)
    if cross:
        put(c, cx, 3, z1, "minecraft:red_wool")
        put(c, cx, 2, z1, "minecraft:red_wool")


def build_city_plaza() -> StructureCanvas:
    """45x24x45 — Praça cívica central (peça inicial): anel viário, fonte com obelisco, posto médico de
    emergência em barracas, barreira militar, coreto, pavilhão de acesso à galeria e quatro avenidas."""
    rng = random.Random(4001)
    N = 45
    c = StructureCanvas(N, 24, N)
    C = N // 2   # 22
    for x in range(N):
        for z in range(N):
            ring_d = min(x, z, N - 1 - x, N - 1 - z)
            mouth = 13 <= x <= 31 or 13 <= z <= 31
            if ring_d <= 2:
                st = PAVE if not (mouth and ring_d <= 2 and (13 <= x <= 31 and (z <= 2 or z >= 42) or 13 <= z <= 31 and (x <= 2 or x >= 42))) else None
                if st is None:
                    # boca da avenida: pista e canteiro continuam até o anel
                    t = x - 13 if (z <= 2 or z >= 42) else z - 13
                    st = PAVE if t <= 1 or t >= 17 else CURB if t in (2, 16) else MED_CURB if t in (8, 10) else GRASS if t == 9 else ASPH
                put(c, x, 0, z, st)
            elif ring_d == 3 and not mouth:
                put(c, x, 0, z, ASPH)
            elif ring_d <= 7:
                put(c, x, 0, z, ASPH)
            elif ring_d == 8:
                put(c, x, 0, z, CURB)
            else:
                put(c, x, 0, z, PLAZA_PAVE)
    # meio-fio externo do anel (onde não há boca de avenida)
    for t in range(N):
        for (x, z) in ((t, 2), (t, 42), (2, t), (42, t)):
            if not (13 <= t <= 31):
                put(c, x, 0, z, CURB)
    # faixas de pedestres no anel, alinhadas às avenidas
    for a, b in ((3, 7), (37, 41)):
        for t in range(a, b + 1):
            for u in range(19, 26):
                if u % 2 == 1:
                    put(c, u, 0, t, "minecraft:white_concrete")
                    put(c, t, 0, u, "minecraft:white_concrete")
    # gramados nos quatro cantos da praça interna
    for qx, qz in ((9, 9), (28, 9), (9, 28), (28, 28)):
        fill(c, qx, 0, qz, qx + 7, 0, qz + 7, GRASS)
        ring(c, qx, 1, qz, qx + 7, qz + 7, S("mcwfences:oak_hedge"))
        for k in (3, 4):
            c.blocks.pop((qx + k, 1, qz), None)
            c.blocks.pop((qx + k, 1, qz + 7), None)
            c.blocks.pop((qx, 1, qz + k), None)
            c.blocks.pop((qx + 7, 1, qz + k), None)
    # fonte com obelisco no centro
    for x in range(C - 4, C + 5):
        for z in range(C - 4, C + 5):
            d = ((x - C) ** 2 + (z - C) ** 2) ** 0.5
            if d <= 4.5:
                put(c, x, 0, z, "minecraft:polished_diorite")
                if 3.5 < d <= 4.5:
                    put(c, x, 1, z, slab("minecraft:smooth_quartz_slab"))
                elif d <= 3.5:
                    put(c, x, 0, z, "minecraft:water" if d > 1.2 else "minecraft:polished_andesite")
    fill(c, C, 1, C, C, 8, C, S("minecraft:quartz_pillar", axis="y"))
    put(c, C, 9, C, "minecraft:chiseled_quartz_block")
    put(c, C, 10, C, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for d in H4:
        dx, dz = VEC[d]
        put(c, C + dx, 1, C + dz, stair("minecraft:quartz_stairs", d))
        put(c, C + dx, 8, C + dz, stair("minecraft:quartz_stairs", OPP[d], "top"))
    # ---- posto médico de emergência (quadrante NE da praça) com barracas
    _tent(c, 29, 10, rng)
    _tent(c, 10, 10, rng, color="light_gray")
    for x in (30, 32):
        put(c, x, 1, 12, S("minecraft:white_bed", facing="north", part="foot", occupied=False))
        put(c, x, 1, 11, S("minecraft:white_bed", facing="north", part="head", occupied=False))
        protect(c, (x, 1, 12), (x, 1, 11))
    loot(c, 31, 1, 11, "p12_city_plaza", facing="south")
    loot(c, 11, 1, 11, "p12_city_plaza", facing="south", barrel=True)
    put(c, 13, 1, 11, S("supplementaries:sack", open=True))
    put(c, 12, 1, 12, S("minecraft:light_blue_bed", facing="north", part="foot", occupied=False))
    put(c, 12, 1, 11, S("minecraft:light_blue_bed", facing="north", part="head", occupied=False))
    # mesa de triagem e caixas de suprimento ao lado das barracas
    fill(c, 30, 1, 16, 33, 1, 16, S("mcwfurnitures:birch_table", north=False, south=False, east=False, west=False))
    put(c, 31, 2, 16, S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
    put(c, 32, 2, 16, "supplementaries:jar")
    for x, z in ((29, 17), (34, 17), (34, 15)):
        put(c, x, 1, z, S("refurbished_furniture:oak_crate", open=rng.random() < 0.5))
    put(c, 33, 1, 17, S("minecraft:barrel", facing="up", open=True))
    for y in range(1, 6):
        put(c, 34, y, 9, S("minecraft:spruce_fence"))
    put(c, 34, 6, 9, S("supplementaries:flag_white"))
    put(c, 34, 4, 10, S("supplementaries:speaker_block", facing="south", ye_olde=False))
    # ---- barreira militar no anel norte e caminhão
    sandbags(c, 14, 4, 18, 4, rng)
    sandbags(c, 26, 6, 30, 6, rng)
    jersey(c, 13, 6, 13, 7, rng)
    truck(c, 39, G, 15, "north", "green", rng, cargo="createdeco:blue_shipping_container")
    car(c, 5, G, 28, "south", "white", rng)
    car(c, 39, G, 30, "north", rng.choice(CAR_COLORS), rng)
    for x, z in ((20, 5), (24, 39), (5, 20), (39, 25)):
        put(c, x, 1, z, S("tfmg:yellow_caution_block", facing="north"))
    # ---- coreto (sudoeste) e banca
    for x, z in ((10, 29), (15, 29), (10, 34), (15, 34)):
        fill(c, x, 1, z, x, 3, z, S("minecraft:spruce_fence"))
    fill(c, 10, 4, 29, 15, 4, 34, slab("minecraft:spruce_slab"))
    fill(c, 11, 5, 30, 14, 5, 33, slab("minecraft:spruce_slab"))
    fill(c, 11, 0, 30, 14, 0, 33, "minecraft:spruce_planks")
    for x, z in ((12, 31), (13, 32)):
        put(c, x, 1, z, S("refurbished_furniture:spruce_chair", facing=rng.choice(H4), tucked=False))
    put(c, 12, 1, 33, S("cluttered:briefcase_blank", facing="east", waterlogged=False))
    tree(c, 33, 1, 33, "oak", rng, h=6)
    # ---- pavilhão de acesso à galeria (sudeste): escada sobe a leste em z=26
    put(c, 31, 0, 26, AIR)
    put(c, 32, 0, 26, AIR)
    put(c, 33, 0, 26, stair("minecraft:stone_brick_stairs", "east"))
    protect(c, (33, 0, 26), (33, 1, 26), (33, 2, 26), (34, 1, 26), (34, 2, 26), (32, 1, 26), (32, 2, 26))
    for x in range(30, 35):
        for z in (25, 27):
            fill(c, x, 1, z, x, 3, z, "minecraft:polished_andesite" if x in (30, 34) else "minecraft:light_gray_stained_glass_pane")
    fill(c, 30, 1, 26, 30, 3, 26, "minecraft:polished_andesite")
    fill(c, 30, 4, 25, 35, 4, 27, slab("minecraft:smooth_stone_slab"))
    fill(c, 31, 1, 26, 34, 3, 26, AIR)
    placard(c, 34, 3, 25, "east", "yellow")
    # ---- mobiliário da praça
    for x, z in ((9, 21), (35, 21)):
        street_lamp(c, x, G, z)
    for x, z in ((21, 9), (21, 35)):
        street_lamp(c, x, G, z)
    af_bench(c, 17, 9, "south", 2, dx=1)
    af_bench(c, 26, 35, "north", 2, dx=1)
    for x, z in ((1, 1), (43, 1), (1, 43), (43, 43)):
        street_lamp(c, x, G, z, lit=False)
    hydrant(c, 2, 12)
    bin_(c, 27, 9, "south", rng)
    # canteiros
    for qx, qz in ((9, 9), (28, 9), (9, 28), (28, 28)):
        overgrow_ground(c, qx + 1, qz + 1, qx + 6, qz + 6, G, rng, 0.5)
    # encaixes: quatro avenidas e a câmara subterrânea
    jig(c, C, 0, "north", "city_av_out", "city_av", "city_av_dt")
    jig(c, C, N - 1, "south", "city_av_out", "city_av", "city_av_dt")
    jig(c, 0, C, "west", "city_av_out", "city_av", "city_av_dt")
    jig(c, N - 1, C, "east", "city_av_out", "city_av", "city_av_dt")
    jig_down(c, C, C, "city_sewer_plaza", "minecraft:polished_andesite")
    wear_road(c, rng, 0, 0, N - 1, N - 1, 0.05, saplings=2)
    debris(c, rng, 3, 3, 41, 41, 14)
    weather(c, rng, 0.4, roof_holes=False, cobwebs=False)
    return finish(c)


# =============================================================================
# Lots: shared tools
# =============================================================================

CIVIC = CIVIC_STONE
STEEL_GLASS = MODERN_OFFICE.with_(wall="minecraft:gray_concrete", accent="minecraft:black_concrete",
                                  pilaster="minecraft:light_gray_concrete", glass="minecraft:cyan_stained_glass_pane",
                                  cornice="minecraft:polished_deepslate_stairs", parapet="minecraft:polished_deepslate_wall",
                                  base="minecraft:polished_deepslate", base_slab="minecraft:polished_deepslate_slab",
                                  roof="minecraft:gray_concrete", trim_slab="minecraft:polished_deepslate_slab")
OLD_OFFICE = CIVIC.with_(wall="minecraft:stone_bricks", accent="minecraft:polished_andesite",
                               pilaster="minecraft:polished_andesite", cornice="minecraft:stone_brick_stairs",
                               trim_slab="minecraft:stone_brick_slab", parapet="minecraft:stone_brick_wall",
                               interior="minecraft:white_terracotta", window="mcwwindows:stone_window",
                               floor="minecraft:oak_planks", ceiling="minecraft:stone_bricks",
                               light=S("mcwlights:white_ceiling_light", lit=False, part="base"), furniture_wood="oak")
HOTEL_BRICK = BRICK_TOWNHOUSE.with_(accent="minecraft:smooth_sandstone", pilaster="minecraft:smooth_sandstone",
                                    cornice="minecraft:smooth_sandstone_stairs", trim_slab="minecraft:smooth_sandstone_slab",
                                    parapet="minecraft:sandstone_wall", floor="minecraft:dark_oak_planks",
                                    door="mcwdoors:dark_oak_classic_door", furniture_wood="dark_oak", rug="red",
                                    lobby_floor="minecraft:polished_diorite", ledges=True)
SHOP_MODERN = MODERN_OFFICE.with_(wall="minecraft:white_concrete", accent="minecraft:light_gray_concrete",
                                  pilaster="minecraft:smooth_quartz", glass="minecraft:glass_pane",
                                  cornice="minecraft:smooth_quartz_stairs", trim_slab="minecraft:smooth_quartz_slab",
                                  parapet="minecraft:diorite_wall", lobby_floor="minecraft:smooth_quartz")
CLINIC = HOSPITAL_WHITE
SCHOOL_BRICK = BRICK_TOWNHOUSE.with_(accent="minecraft:terracotta", pilaster="minecraft:stone_bricks",
                                     floor="minecraft:oak_planks", ceiling="minecraft:oak_planks", furniture_wood="oak",
                                     door="mcwdoors:oak_four_panel_door", rug="green")
POLICE = MODERN_OFFICE.with_(wall="minecraft:light_gray_concrete", accent="minecraft:blue_concrete",
                             pilaster="minecraft:gray_concrete", glass="minecraft:glass_pane",
                             door="mcwdoors:metal_reinforced_door", lobby_floor="minecraft:polished_andesite")
FIRE = BRICK_TOWNHOUSE.with_(wall="minecraft:red_terracotta", accent="minecraft:white_concrete",
                             pilaster="minecraft:white_concrete", base="minecraft:polished_andesite",
                             base_slab="minecraft:polished_andesite_slab", cornice="minecraft:smooth_quartz_stairs",
                             trim_slab="minecraft:smooth_quartz_slab", parapet="minecraft:diorite_wall",
                             window="pane", floor="minecraft:polished_andesite", door="mcwdoors:metal_door")
APT_PASTEL = BRICK_TOWNHOUSE.with_(wall="minecraft:yellow_terracotta", accent="minecraft:white_terracotta",
                                   pilaster="minecraft:white_concrete", base="minecraft:stone_bricks",
                                   cornice="minecraft:smooth_quartz_stairs", trim_slab="minecraft:smooth_quartz_slab",
                                   parapet="minecraft:diorite_wall", window="pane", floor="minecraft:birch_planks",
                                   furniture_wood="birch", door="mcwdoors:birch_classic_door", rug="light_blue",
                                   roof_pitch="mcwroofs:gray_concrete")


def _lot(w, d, h, seed, ground=GRASS, apron=2, apron_block=PAVE):
    """Lote com frente para o sul (z = d-1) e encaixe de entrada no meio da testada."""
    rng = random.Random(seed)
    c = StructureCanvas(w, h, d)
    fill(c, 0, 0, 0, w - 1, 0, d - 1, ground)
    if apron:
        fill(c, 0, 0, d - apron, w - 1, 0, d - 1, apron_block)
    jig(c, w // 2, d - 1, "south", "city_lot", "city_lot_socket")
    protect(c, (w // 2, 1, d - 1), (w // 2, 2, d - 1))
    return c, rng


def B(c, x1, z1, x2, z2, floors, style, rng, fh=4, g=G, relief=True, bay=4):
    return Building(c, x1, z1, x2, z2, g, floors, fh, style, rng, relief=relief, bay=bay)


def clean_interior(c, b):
    for i in range(b.floors):
        fill(c, b.wx1 + 1, b.fy(i) + 1, b.wz1 + 1, b.wx2 - 1, b.fy(i + 1) - 1, b.wz2 - 1, AIR)
        fl = b.style.lobby_floor if (i == 0 and b.style.lobby_floor) else b.style.floor
        fill(c, b.wx1 + 1, b.fy(i), b.wz1 + 1, b.wx2 - 1, b.fy(i), b.wz2 - 1, fl)


def join(c, main, wing, at=None):
    """Une dois corpos que dividem um plano de parede: limpa invasões do relevo, refaz a parede
    comum e abre uma porta por andar comum. Retorna as portas."""
    clean_interior(c, main)
    clean_interior(c, wing)
    top = min(main.top, wing.top)
    floors = min(main.floors, wing.floors)
    if wing.wz2 == main.wz1 or wing.wz1 == main.wz2:
        z = main.wz1 if wing.wz2 == main.wz1 else main.wz2
        a, b_ = max(main.wx1, wing.wx1) + 1, min(main.wx2, wing.wx2) - 1
        fill(c, a, main.g + 1, z, b_, top, z, main.style.wall)
        cells = [(x, z) for x in range(a, b_ + 1)]
        inward = (0, -1) if z == main.wz1 else (0, 1)
        facing = "north" if z == main.wz1 else "south"
    else:
        x = main.wx1 if wing.wx2 == main.wx1 else main.wx2
        a, b_ = max(main.wz1, wing.wz1) + 1, min(main.wz2, wing.wz2) - 1
        fill(c, x, main.g + 1, a, x, top, b_, main.style.wall)
        cells = [(x, z) for z in range(a, b_ + 1)]
        inward = (-1, 0) if x == main.wx1 else (1, 0)
        facing = "west" if x == main.wx1 else "east"
    px, pz = cells[len(cells) // 2] if at is None else cells[at]
    doors = []
    for i in range(floors):
        y = main.fy(i) + 1
        door(c, px, y, pz, main.style.door, facing)
        for k in (1, 2):
            protect(c, (px + inward[0] * k, y, pz + inward[1] * k), (px + inward[0] * k, y + 1, pz + inward[1] * k),
                    (px - inward[0] * k, y, pz - inward[1] * k), (px - inward[0] * k, y + 1, pz - inward[1] * k))
        doors.append((px, y, pz))
    return doors


def core(c, b, x=None, z=None, roof=True, floors=None):
    """Escada em U no canto noroeste do miolo (ou em x, z). Com roof=True sobe até a laje."""
    x = b.wx1 + 1 if x is None else x
    z = b.wz1 + 1 if z is None else z
    n = (floors or b.floors) + (1 if roof else 0)
    used = b.stair_core(x, z, "x", floors=n)
    b.core = (x, z, roof)
    return used


def penthouse(c, b, style=None):
    """Casa de máquinas sobre a escada, com porta para a laje."""
    x, z, roof = b.core
    if not roof:
        return
    s = style or b.style
    t, fh = b.top, b.fh
    for y in range(t + 1, t + 4):
        ring(c, x - 1, y, z - 1, x + fh + 2, z + 2, s.accent)
    fill(c, x - 1, t + 4, z - 1, x + fh + 2, t + 4, z + 2, s.roof)
    ring(c, x - 1, t + 5, z - 1, x + fh + 2, z + 2, slab(s.trim_slab))
    last_lane = (b.floors - 1) % 2
    dx = x + fh + 1 if last_lane == 0 else x
    put(c, dx, t + 1, z + 2, AIR)
    door(c, dx, t + 1, z + 2, "mcwdoors:metal_door", "south")
    protect(c, (dx, t + 1, z + 3), (dx, t + 2, z + 3), (dx, t + 1, z + 1), (dx, t + 2, z + 1))
    put(c, x + fh // 2 + 1, t + 3, z, lantern(True))


def roof_kit(c, b, rng, spots=(), tank_at=None, antenna_at=None, parapet=True):
    b.flat_roof(parapet=parapet, details=False)
    t = b.top
    for (x, z, w, d) in spots:
        hvac(c, x, t + 1, z, w, d, rng)
    if tank_at:
        water_tank(c, tank_at[0], t + 1, tank_at[1], rng)
    if antenna_at:
        ax, az = antenna_at
        fill(c, ax, t + 1, az, ax, t + 6, az, S("minecraft:iron_bars"))
        put(c, ax, t + 7, az, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        put(c, ax + 1, t + 4, az, S("minecraft:iron_bars"))
        put(c, ax - 1, t + 4, az, S("minecraft:iron_bars"))
    if hasattr(b, "core"):
        penthouse(c, b)


def fit(c, b, rng, kinds, floors, loot=None, axis="x", cw=2, room_len=5, used=frozenset(), wood=None, rects=None):
    """Plano de andar por corredor em cada andar dado; kinds é lista ou função do andar."""
    for i in floors:
        ks = kinds(i) if callable(kinds) else kinds
        lt = loot(i) if callable(loot) else loot
        X1, Z1, X2, Z2 = rects or (b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1)
        rooms, corr = plan_corridor(c, X1, Z1, X2, Z2, b.fy(i) + 1, b.fh - 1, axis, cw, room_len, b.style.interior,
                                    b.style.door, random.Random(rng.random()), ks, skip=used, light=b.style.light,
                                    wood=wood or b.style.furniture_wood, color=b.style.rug, loot_rooms=lt)
        corridor_dressing(c, corr, b.fy(i) + 1, b.fh - 1, random.Random(rng.random()), b.style.light, wall_items=cw > 1)


def lobby_floor(c, b, rng, used, depth, back_kinds, loot=None, lobby_kind="lobby", room_len=4, front=None):
    """Térreo: salão de entrada na frente (sul) e corredor de serviço para o fundo."""
    X1, Z1, X2, Z2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    y, h = b.fy(0) + 1, b.fh - 1
    zp = Z2 - depth
    for x in range(X1, X2 + 1):
        for yy in range(y, y + h):
            if (x, yy, zp) not in protected(c) and (x, zp) not in used:
                put(c, x, yy, zp, b.style.interior)
    mid = (X1 + X2) // 2
    for x in (mid - 1, mid):
        fill(c, x, y, zp, x, y + 2, zp, AIR)
        protect(c, (x, y, zp - 1), (x, y + 1, zp - 1), (x, y, zp + 1), (x, y + 1, zp + 1))
    rooms, corr = plan_corridor(c, X1, Z1, X2, zp - 1, y, h, "z", 2, room_len, b.style.interior, b.style.door,
                                random.Random(rng.random()), back_kinds, skip=used, light=b.style.light,
                                wood=b.style.furniture_wood, color=b.style.rug, loot_rooms=loot)
    ent = [(x, b.wz2) for (side, at, w) in b.entrances for x in range(at - w // 2, at - w // 2 + w)]
    r = Room(c, X1, zp + 1, X2, Z2, y, h, doors=ent + [(mid - 1, zp), (mid, zp)], kind=lobby_kind,
             rng=random.Random(rng.random()), wood=b.style.furniture_wood, color=b.style.rug)
    if front:
        front(r)
    else:
        furnish(r, b.style.light)
    return r


def planter_row(c, x1, z1, x2, z2, rng, border=MED_CURB):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            put(c, x, 0, z, border if edge else GRASS)
            if edge:
                put(c, x, 1, z, slab("minecraft:smooth_stone_slab"))
            elif rng.random() < 0.6:
                plant(c, x, 1, z, rng.choice(FLOWERS_TEMPERATE))


def drop_unreachable(c):
    """Rede de segurança: baú de loot que o teste de caminhada não alcança vira barril decorativo
    (acontece quando o sorteio do mobiliário fecha a última passagem de uma sala)."""
    try:
        from structures_p12 import portas
        from structures_p12.vistoria import normalize, walk_check
    except ImportError:
        return 0
    finish(c)
    _, bad = walk_check(normalize(c.blocks), (c.sx, c.sy, c.sz), livres=portas.FERRO)  # a cidade gravada não pode mudar
    for pos in bad:
        c.blocks[pos] = ("minecraft:barrel", (("facing", "up"), ("open", "true")), None)
    if bad:
        import sys
        print(f"     [city] {len(bad)} baú(s) inacessível(is) convertido(s) em barril: {bad}", file=sys.stderr)
    return len(bad)


def lot_finish(c, rng, intensity=0.5, ransack_p=0.45, overgrow=0.35, trees=0):
    ransack(c, rng, p=ransack_p)
    overgrow_ground(c, 0, 0, c.sx - 1, c.sz - 1, G, rng, overgrow, trees=trees)
    weather(c, rng, intensity)
    drop_unreachable(c)
    return finish(c)


def collapse(c, rng, x1, z1, x2, z2, y1, y2, pile=True):
    """Desabamento: cunha arrancada de alguns andares com entulho no pé."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            lim = y1 + int((x - x1) * 0.4 + (z - z1) * 0.3 + rng.random() * 2)
            for y in range(max(y1, lim), min(y2, c.sy - 1) + 1):
                if get(c, x, y, z) != "minecraft:jigsaw":
                    c.blocks[(x, y, z)] = (AIR, (), None)
                    protected(c).discard((x, y, z))
    if pile:
        for x in range(x1 - 1, x2 + 2):
            for z in range(z1 - 1, z2 + 2):
                for y in range(y1 - 1, 0, -1):
                    if not is_air(c, x, y, z):
                        if is_air(c, x, y + 1, z) and (x, y + 1, z) not in protected(c) and rng.random() < 0.55:
                            put(c, x, y + 1, z, rng.choice(["minecraft:cobblestone", "minecraft:andesite", "minecraft:gravel",
                                                            slab("minecraft:cobblestone_slab"), "minecraft:cobbled_deepslate"]))
                        break


# =============================================================================
# Downtown lots (25 x 29, frente sul)
# =============================================================================

def build_city_dt_tower_a() -> StructureCanvas:
    """25x56x29 — Torre Meridiano: embasamento de 2 andares com loja e saguão, torre recuada de 8 andares em
    pele de vidro, terraço-jardim sobre o embasamento, casa de máquinas, heliponto e antena (melhor loot na laje)."""
    c, rng = _lot(25, 29, 56, 6101, ground=PAVE, apron=4)
    P = B(c, 1, 2, 23, 24, 2, STEEL_GLASS, rng)
    P.shell()
    P.windows(pattern="ribbon", h=2)
    P.curtain_wall("south", 0, 99, floors=[0])
    P.entrance("south", 12, 2)
    T = B(c, 4, 4, 20, 19, 8, STEEL_GLASS, rng, g=P.top)
    T.shell()
    for side in H4:
        T.curtain_wall(side, 0, 99)
    used = core(c, P, 6, 6, roof=True)
    used |= core(c, T, 6, 6, roof=True)
    lobby_floor(c, P, rng, used, 8, ["storage", "bathroom", "server", "office"], loot=["p12_city_admin"])
    fit(c, P, rng, ["office", "office", "kitchen", "archive", "bathroom"], [1], loot=["p12_city_admin"], used=used)
    fit(c, T, rng, lambda i: ["office", "server", "office", "kitchen", "bathroom", "office"] if i % 2 else
        ["office", "office", "archive", "storage", "bathroom"], range(T.floors),
        loot=lambda i: ["p12_city_admin"] if i in (2, 5) else None, used=used)
    # terraço do embasamento
    P.flat_roof(parapet=True, details=False)
    for x in range(3, 22, 4):
        put(c, x, P.top + 1, 22, "minecraft:potted_azalea_bush" if rng.random() < 0.5 else "minecraft:potted_dead_bush")
    for x in (8, 9, 10, 14, 15, 16):
        put(c, x, P.top + 1, 21, S("another_furniture:birch_bench", back=True, facing="south", horizontal_1="middle",
                                   horizontal_2="middle"))
    hvac(c, 21, P.top + 1, 8, 2, 3, rng)
    # laje da torre: heliponto, antena e o baú do último técnico
    roof_kit(c, T, rng, spots=[(6, 14, 2, 2)], antenna_at=(18, 6))
    t = T.top
    for x in range(9, 18):
        for z in range(10, 18):
            put(c, x, t, z, "minecraft:gray_concrete" if (x, z) not in used else get(c, x, t, z))
    for z in range(12, 16):
        put(c, 11, t, z, "minecraft:yellow_concrete")
        put(c, 15, t, z, "minecraft:yellow_concrete")
    for x in (12, 13, 14):
        put(c, x, t, 14, "minecraft:yellow_concrete")
    for x, z in ((9, 10), (17, 10), (9, 17), (17, 17)):
        put(c, x, t + 1, z, S("minecraft:redstone_lamp", lit=False))
    loot(c, 18, t + 1, 8, "p12_city_rooftop", facing="west")
    put(c, 18, t + 1, 9, S("supplementaries:sack", open=True))
    # praça de entrada
    planter_row(c, 2, 25, 8, 27, rng)
    planter_row(c, 16, 25, 22, 27, rng)
    for x in (5, 19):
        tree(c, x, 1, 26, "birch", rng, h=6)
    return lot_finish(c, rng, 0.4)


def build_city_dt_tower_b() -> StructureCanvas:
    """25x34x29 — Edifício Itaipu: lâmina antiga de 7 andares em pedra, anexo de serviço nos fundos e
    canto nordeste desabado sobre a calçada interna."""
    c, rng = _lot(25, 29, 34, 6102, ground=PAVE, apron=3)
    M = B(c, 1, 9, 23, 25, 7, OLD_OFFICE, rng)
    W = B(c, 5, 1, 19, 11, 2, OLD_OFFICE.with_(wall="minecraft:bricks"), rng)
    M.shell()
    W.shell()
    M.windows(pattern="bay", h=2, lintel=True)
    W.windows(sides=("west", "east", "north"), pattern="pairs")
    join(c, M, W)
    M.entrance("south", 12, 2)
    W.entrance("north", 12, 2, canopy=False, door_block="mcwdoors:metal_warning_door")
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    lobby_floor(c, M, rng, used, 5, ["office", "bathroom", "storage", "office"])
    fit(c, M, rng, ["office", "office", "archive", "kitchen", "bathroom", "office"], range(1, M.floors),
        loot=lambda i: ["p12_city_admin"] if i in (2, 4) else None, used=used)
    fit(c, W, rng, lambda i: ["generator", "workshop", "storage"] if i == 0 else ["locker", "storage", "office"],
        range(W.floors), loot=lambda i: ["p12_city_substation"] if i == 0 else None, axis="z", room_len=4)
    roof_kit(c, M, rng, spots=[(15, 18, 3, 2), (4, 20, 2, 2)], tank_at=(18, 13))
    W.flat_roof(parapet=True, details=False)
    hvac(c, 13, W.top + 1, 3, 3, 2, rng)
    # canto nordeste desabado (andares 4-6) com entulho sobre o anexo e o pátio
    collapse(c, rng, 15, 10, 23, 16, M.fy(4), M.top + 8)
    for x in range(20, 25):
        for z in range(1, 9):
            if rng.random() < 0.5:
                put(c, x, 1, z, rng.choice(["minecraft:cobblestone", slab("minecraft:stone_brick_slab"), "minecraft:gravel"]))
    # pátio de carga
    return lot_finish(c, rng, 0.55)


ADMIN_STONE = CIVIC.with_(wall="minecraft:white_terracotta", accent="minecraft:smooth_sandstone",
                                pilaster="minecraft:quartz_pillar", cornice="minecraft:smooth_quartz_stairs",
                                trim_slab="minecraft:smooth_quartz_slab", parapet="minecraft:diorite_wall",
                                window="mcwwindows:quartz_window", ledges=True)


def portico(c, x1, x2, z1, z2, h, rng, col="minecraft:quartz_pillar", top="minecraft:smooth_sandstone",
            stair_b="minecraft:smooth_sandstone_stairs", step=3):
    """Pórtico de colunas com entablamento e frontão escalonado."""
    fill(c, x1, 0, z1, x2, 0, z2, "minecraft:polished_diorite")
    for x in range(x1, x2 + 1, step):
        fill(c, x, 1, z2, x, h - 1, z2, S(col, axis="y"))
    fill(c, x1, h, z1, x2, h, z2, top)
    for x in range(x1, x2 + 1):
        put(c, x, h - 1, z2, stair(stair_b, "north", "top")) if get(c, x, h - 1, z2) == AIR else None
    w = x2 - x1
    for k in range(w // 2 + 1):
        for x in (x1 + k, x2 - k):
            put(c, x, h + 1 + k // 2, z2, stair(stair_b, "east" if x == x1 + k else "west"))
        if k % 2 == 1:
            fill(c, x1 + k, h + 1 + k // 2, z2, x2 - k, h + 1 + k // 2, z2, top) if x1 + k < x2 - k else None


def build_city_dt_bank() -> StructureCanvas:
    """25x18x29 — Banco do Comércio: salão bancário de pé-direito alto, guichês gradeados, pórtico de colunas,
    gerência no andar superior e escada para o cofre no subsolo (peça vertical)."""
    c, rng = _lot(25, 29, 18, 6103, ground=PAVE, apron=3)
    st = CIVIC.with_(light=S("mcwlights:iron_chandelier"))
    K = B(c, 1, 2, 23, 21, 2, st, rng, fh=5)
    K.shell()
    K.windows(sides=("west", "east", "north"), pattern="bay", h=3, lintel=True)
    K.windows(sides=("south",), pattern="bay", h=3, floors=[1])
    portico(c, 3, 21, 22, 24, 9, rng)
    K.entrance("south", 12, 2, canopy=False, door_block="mcwdoors:dark_oak_glass_door")
    used = core(c, K, 15, 4, roof=True)
    y = 1
    # guichês: balcão com grades, porta de serviço no fim
    for x in range(3, 22):
        if (x, 12) in used:
            continue
        put(c, x, y, 12, S("mcwfurnitures:dark_oak_counter", facing="south"))
        put(c, x, y + 1, 12, S("minecraft:iron_bars") if x % 3 else S("refurbished_furniture:computer", facing="south", powered=False))
    for x in (3,):
        c.blocks[(x, y, 12)] = (AIR, (), None)
        c.blocks[(x, y + 1, 12)] = (AIR, (), None)
    door(c, 3, y, 12, "mcwdoors:dark_oak_classic_door", "south")
    for x in range(4, 22, 3):
        put(c, x, y, 13, S("minecraft:dark_oak_stairs", facing="north",
                           half="bottom", shape="straight", waterlogged=False))
    # salão público: bancos, mesa de informações e vasos
    for x in (6, 7, 16, 17):
        put(c, x, y, 17, S("another_furniture:dark_oak_bench", back=True, facing="south", horizontal_1="middle", horizontal_2="middle"))
    put(c, 12, y, 16, S("mcwfurnitures:dark_oak_desk", facing="east", connection="single"))
    for x in (3, 21):
        put(c, x, y, 19, "minecraft:potted_fern")
    for x in range(5, 20):
        for z in range(15, 19):
            if is_air(c, x, 1, z) and (x, 1, z) not in protected(c):
                put(c, x, 1, z, "minecraft:red_carpet")
    # retaguarda: mesas de caixa, cofre de parede e a descida ao cofre
    for x in (8, 11, 14):
        put(c, x, y, 9, S("mcwfurnitures:dark_oak_desk", facing="east", connection="single"))
        put(c, x, y + 1, 9, S("refurbished_furniture:computer", facing="south", powered=False))
        put(c, x, y, 10, S("refurbished_furniture:dark_oak_chair", facing="north", tucked=False))
    for x in (8, 9, 10, 11):
        put(c, x, y, 4, S("supplementaries:safe", facing="south", open=rng.random() < 0.5))
    put(c, 12, y, 4, S("cluttered:card_index", facing="south", part="1", waterlogged=False))
    loot(c, 13, y, 4, "p12_city_admin", facing="south")
    put(c, 4, 0, 6, stair("minecraft:polished_andesite_stairs", "north"))
    for z in (7, 8):
        put(c, 4, 0, z, AIR)
        fill(c, 4, 1, z, 4, 3, z, AIR)
    for z in range(6, 10):
        put(c, 5, 1, z, S("minecraft:iron_bars"))
    put(c, 4, 1, 9, S("minecraft:iron_bars"))
    protect(c, (4, 0, 6), (4, 1, 6), (4, 2, 6), (4, 1, 5), (4, 2, 5), (4, 3, 6))
    jig_down(c, 10, 12, "city_vault", "minecraft:polished_diorite")
    put(c, 3, 0, 11, trapdoor("minecraft:spruce_trapdoor", "east", "top", False))
    protect(c, (3, 0, 11), (3, 1, 11), (3, 2, 11))
    # andar da gerência
    fit(c, K, rng, ["office", "archive", "office", "bathroom", "kitchen"], [1], loot=["p12_city_admin"], used=used)
    roof_kit(c, K, rng, spots=[(4, 5, 3, 2), (4, 15, 2, 2)])
    for x in (1, 23):
        street_lamp(c, x, G, 25)
    return lot_finish(c, rng, 0.4, ransack_p=0.6)


def build_city_vault() -> StructureCanvas:
    """15x5x13 — Cofre-forte sob o banco: escada, sala da guarda, porta blindada e caixas de depósito."""
    rng = random.Random(6104)
    c = StructureCanvas(15, 5, 13)
    fill(c, 0, 0, 0, 14, 0, 12, "minecraft:polished_deepslate")
    fill(c, 0, 4, 0, 14, 4, 12, "minecraft:stone_bricks")
    walls(c, 0, 1, 0, 14, 3, 12, "minecraft:stone_bricks")
    fill(c, 1, 1, 1, 13, 3, 11, AIR)
    # escada: entra por z=0 (sob o banco) e desce para o sul
    for k, z in enumerate((1, 2, 3, 4)):
        yy = 4 - k
        put(c, 1, yy, z, stair("minecraft:polished_andesite_stairs", "north"))
        for y in range(1, yy):
            put(c, 1, y, z, "minecraft:stone_bricks")
        for y in range(yy + 1, 5):
            put(c, 1, y, z, AIR)
        protect(c, *[(1, y, z) for y in range(yy, 5)])
    fill(c, 2, 1, 1, 2, 3, 4, "minecraft:stone_bricks")
    # sala da guarda
    fill(c, 2, 1, 5, 2, 3, 5, AIR)
    put(c, 4, 1, 6, S("mcwfurnitures:spruce_desk", facing="east", connection="single"))
    put(c, 4, 2, 6, S("refurbished_furniture:computer", facing="west", powered=False))
    put(c, 3, 1, 6, S("refurbished_furniture:spruce_chair", facing="east", tucked=False))
    for z in (9, 10, 11):
        put(c, 1, 1, z, S("mcwfurnitures:spruce_wardrobe", facing="east", hinge="left", connection="bottom"))
        put(c, 1, 2, z, S("mcwfurnitures:spruce_wardrobe", facing="east", hinge="left", connection="top"))
    put(c, 5, 1, 11, S("supplementaries:sack", open=True))
    # escotilha de emergência: escada de mão até o piso do banco
    fill(c, 0, 1, 5, 0, 4, 5, S("minecraft:ladder", facing="south", waterlogged=False))
    protect(c, *[(0, y, 5) for y in range(1, 5)], (1, 1, 5), (1, 2, 5))
    # parede blindada e porta do cofre
    fill(c, 6, 1, 1, 6, 3, 11, "create:industrial_iron_block")
    door(c, 6, 1, 7, "mcwdoors:metal_reinforced_door", "east")
    protect(c, (5, 1, 7), (5, 2, 7), (7, 1, 7), (7, 2, 7), (8, 1, 7), (8, 2, 7))
    fill(c, 7, 0, 1, 13, 0, 11, "minecraft:polished_blackstone_bricks")
    for z in range(1, 12):
        for x in (13,):
            put(c, x, 1, z, S("supplementaries:safe", facing="west", open=rng.random() < 0.3))
            put(c, x, 2, z, S("supplementaries:safe", facing="west", open=rng.random() < 0.3))
            put(c, x, 3, z, "factory_blocks:metalbox")
    for x in range(7, 13):
        for z in (1, 11):
            put(c, x, 1, z, S("supplementaries:safe", facing="south" if z == 1 else "north", open=False))
            put(c, x, 2, z, "factory_blocks:metalbox")
    fill(c, 9, 1, 4, 10, 1, 4, S("mcwfurnitures:spruce_table", north=False, south=False, east=False, west=False))
    put(c, 9, 2, 4, "supplementaries:book_pile")
    loot(c, 11, 1, 6, "p12_city_vault", facing="west")
    loot(c, 11, 1, 8, "p12_city_vault", facing="west")
    put(c, 8, 1, 9, S("refurbished_furniture:oak_crate", open=True))
    for x, z in ((4, 8), (10, 6)):
        put(c, x, 3, z, lantern(True))
    jig_up(c, 7, 6)
    weather(c, rng, 0.35, vegetation=False, roof_holes=False)
    return finish(c)


def build_city_dt_admin() -> StructureCanvas:
    """25x30x29 — Paço Municipal: bloco frontal de 4 andares com torre do relógio, duas alas em volta de um
    pátio com mastro, atendimento ao público, arquivo-forte e plenário da câmara no último andar."""
    c, rng = _lot(25, 29, 30, 6105, ground=PAVE, apron=3)
    F = B(c, 1, 12, 23, 25, 4, ADMIN_STONE, rng)
    L = B(c, 1, 1, 9, 14, 3, ADMIN_STONE, rng)
    R = B(c, 15, 1, 23, 14, 3, ADMIN_STONE, rng)
    for b in (F, L, R):
        b.shell()
    F.windows(pattern="bay", h=2, lintel=True)
    L.windows(sides=("west", "north", "east"), pattern="pairs")
    R.windows(sides=("west", "north", "east"), pattern="pairs")
    join(c, F, L)
    join(c, F, R)
    F.entrance("south", 12, 2)
    F.entrance("north", 9, 1, canopy=False)
    used = core(c, F, 10, 14, roof=True)
    lobby_floor(c, F, rng, used, 5, ["office", "bathroom"], room_len=4,
                front=lambda r: (furnish(r, ADMIN_STONE.light), place_room_loot(r, "p12_city_admin")))
    fit(c, F, rng, ["office", "archive", "office", "kitchen", "bathroom"], [1, 2], loot=["p12_city_admin"], used=used,
        room_len=4)
    fit(c, F, rng, ["classroom", "office", "bathroom"], [3], used=used, room_len=9)
    fit(c, L, rng, ["archive", "storage", "archive"], range(L.floors), axis="z", room_len=4,
        loot=lambda i: ["p12_city_admin"] if i == 1 else None)
    fit(c, R, rng, ["office", "kitchen", "office", "bathroom"], range(R.floors), axis="z", room_len=4,
        loot=lambda i: ["p12_city_admin"] if i == 2 else None)
    roof_kit(c, F, rng, spots=[(4, 22, 2, 2)])
    for b in (L, R):
        b.flat_roof(parapet=True, details=False)
    hvac(c, 4, L.top + 1, 5, 2, 2, rng)
    # torre do relógio sobre o bloco frontal
    t = F.top
    for y in range(t + 1, t + 9):
        ring(c, 10, y, 19, 14, 23, "minecraft:smooth_sandstone" if y % 4 else "minecraft:cut_sandstone")
    fill(c, 11, t + 1, 20, 13, t + 8, 22, AIR)
    for y in (t + 6, t + 7):
        for x in (11, 13):
            put(c, x, y, 23, AIR)
    put(c, 12, t + 7, 23, S("supplementaries:clock_block", facing="south", two_faced=False))
    put(c, 12, t + 7, 19, S("supplementaries:clock_block", facing="north", two_faced=False))
    for k in range(3):
        ring(c, 10 + k, t + 9 + k, 19 + k, 14 - k, 23 - k, stair("minecraft:smooth_sandstone_stairs", "north"))
    for k in range(3):
        for x in range(10 + k, 15 - k):
            put(c, x, t + 9 + k, 19 + k, stair("minecraft:smooth_sandstone_stairs", "south"))
            put(c, x, t + 9 + k, 23 - k, stair("minecraft:smooth_sandstone_stairs", "north"))
        for z in range(20 + k, 23 - k):
            put(c, 10 + k, t + 9 + k, z, stair("minecraft:smooth_sandstone_stairs", "east"))
            put(c, 14 - k, t + 9 + k, z, stair("minecraft:smooth_sandstone_stairs", "west"))
    put(c, 12, t + 12, 21, "minecraft:smooth_sandstone")
    put(c, 12, t + 13, 21, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # pátio entre as alas: jardim e mastro
    fill(c, 10, 0, 1, 14, 0, 11, GRASS)
    fill(c, 11, 0, 2, 13, 0, 10, "mcwpaths:diorite_flagstone")
    fill(c, 12, 1, 4, 12, 9, 4, S("minecraft:iron_bars"))
    put(c, 12, 10, 4, S("supplementaries:flag_white"))
    af_bench(c, 11, 8, "east", 1)
    # escadaria de entrada e postes
    for x in (2, 22):
        street_lamp(c, x, G, 27)
    return lot_finish(c, rng, 0.45)


def build_city_dt_hotel_a() -> StructureCanvas:
    """25x40x29 — Hotel Imperial: torre de tijolo de 8 andares com marquise iluminada, restaurante no térreo,
    quartos com banheiro, suíte no topo, escada de incêndio lateral e caixa-d'água."""
    c, rng = _lot(25, 29, 40, 6106, ground=PAVE, apron=5)
    H = B(c, 2, 3, 21, 22, 8, HOTEL_BRICK, rng)
    H.shell()
    H.windows(pattern="pairs", h=2, lintel=True)
    H.entrance("south", 11, 2, canopy=False)
    used = core(c, H, H.wx1 + 1, H.wz1 + 1, roof=True)
    lobby_floor(c, H, rng, used, 6, ["cafe", "kitchen", "storage", "bathroom"], loot=["p12_city_commercial"])
    fit(c, H, rng, ["bedroom", "bathroom", "bedroom", "bedroom", "bathroom"], range(1, 7), cw=1, room_len=4,
        loot=lambda i: ["p12_city_residential"] if i in (2, 5) else None, used=used)
    fit(c, H, rng, ["living", "bedroom", "kitchen", "bathroom"], [7], loot=["p12_city_commercial"], used=used, room_len=6)
    roof_kit(c, H, rng, spots=[(15, 16, 2, 2)], tank_at=(15, 6))
    # marquise sobre a calçada interna com correntes e luzes
    for x in range(7, 16):
        for z in range(23, 28):
            put(c, x, 4, z, slab("minecraft:smooth_sandstone_slab", "top"))
    for x in (7, 15):
        put(c, x, 3, 27, lantern(True))
    for x in range(8, 15):
        placard(c, x, 5, 23, "south", "red" if x % 2 else "yellow")
    fill(c, 9, 0, 23, 13, 0, 27, "minecraft:red_terracotta")
    # escada de incêndio na fachada leste
    for i in range(1, H.floors):
        y = H.fy(i)
        for z in range(8, 13):
            put(c, 22, y, z, slab("minecraft:smooth_stone_slab", "top"))
            put(c, 23, y + 1, z, S("minecraft:iron_bars"))
        put(c, 22, y + 1, 8, S("minecraft:iron_bars"))
        put(c, 22, y + 1, 12, S("minecraft:iron_bars"))
    for x in (3, 20):
        tree(c, x, 1, 26, "oak", rng, h=5)
    return lot_finish(c, rng, 0.45)


def build_city_dt_hotel_b() -> StructureCanvas:
    """25x34x29 — Hotel Atlântico: embasamento de 2 andares com restaurante e salão de eventos, torre de 6
    andares com varandas e piscina abandonada no terraço do embasamento."""
    c, rng = _lot(25, 29, 34, 6107, ground=PAVE, apron=3)
    st = SHOP_MODERN.with_(furniture_wood="birch", rug="cyan")
    P = B(c, 1, 2, 23, 25, 2, st, rng)
    P.shell()
    P.windows(pattern="ribbon", h=2)
    P.curtain_wall("south", 0, 99, floors=[0])
    P.entrance("south", 8, 2)
    T = B(c, 2, 4, 14, 22, 6, st.with_(wall="minecraft:light_blue_terracotta", accent="minecraft:white_concrete"), rng, g=P.top)
    T.shell()
    T.windows(pattern="pairs", h=2)
    used = core(c, P, 4, 6, roof=True)
    used |= core(c, T, 4, 6, roof=True)
    lobby_floor(c, P, rng, used, 8, ["kitchen", "storage", "bathroom", "office"], lobby_kind="lobby")
    fit(c, P, rng, ["cafe", "kitchen", "bathroom", "office"], [1], loot=["p12_city_commercial"], used=used, room_len=8)
    fit(c, T, rng, ["bedroom", "bathroom", "bedroom", "bedroom"], range(T.floors), room_len=4,
        loot=lambda i: ["p12_city_residential"] if i in (1, 4) else None, used=used)
    # varandas da torre (fachadas leste e sul)
    for i in range(1, T.floors):
        y = T.fy(i)
        for z in range(6, 21, 4):
            for dz in (0, 1):
                put(c, 15, y, z + dz, slab("minecraft:smooth_quartz_slab", "top"))
                put(c, 15, y + 1, z + dz, "minecraft:glass_pane")
    P.flat_roof(parapet=True, details=False)
    # piscina no terraço
    t = P.top
    fill(c, 16, t, 6, 21, t, 20, "minecraft:smooth_quartz")
    fill(c, 17, t, 8, 20, t, 17, "minecraft:water")
    for z in (9, 12, 15):
        put(c, 16, t + 1, z, S("refurbished_furniture:white_stool"))
    for x, z in ((21, 7), (21, 19)):
        fill(c, x, t + 1, z, x, t + 2, z, S("minecraft:spruce_fence"))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                put(c, x + dx, t + 3, z + dz, "minecraft:white_wool" if (dx + dz) % 2 else "minecraft:orange_wool")
    roof_kit(c, T, rng, spots=[(10, 17, 2, 2)], antenna_at=(12, 7))
    for x in (2, 22):
        tree(c, x, 1, 26, "birch", rng, h=6)
    return lot_finish(c, rng, 0.45)


def build_city_dt_store_a() -> StructureCanvas:
    """25x22x29 — Magazine Aurora: loja de departamentos de 3 andares com átrio central, escadas abertas,
    vitrines com toldo, caixas na entrada, depósito e escritório."""
    c, rng = _lot(25, 29, 22, 6108, ground=PAVE, apron=3)
    st = SHOP_MODERN.with_(furniture_wood="oak", rug="red")
    D = B(c, 1, 2, 23, 25, 3, st, rng, fh=5)
    D.shell()
    D.windows(pattern="ribbon", h=2)
    D.curtain_wall("south", 0, 99, floors=[0])
    D.entrance("south", 12, 4)
    used = core(c, D, 3, 4, roof=True)
    X1, Z1, X2, Z2 = D.wx1 + 1, D.wz1 + 1, D.wx2 - 1, D.wz2 - 1
    for i in range(D.floors):
        y = D.fy(i) + 1
        # depósito/escritórios no fundo (norte) e salão de vendas
        back = 9
        for x in range(X1, X2 + 1):
            if (x, back) not in used:
                fill(c, x, y, back, x, y + 3, back, st.interior)
        fill(c, 10, y, Z1, 10, y + 3, back - 1, st.interior)
        fill(c, 12, y, back, 13, y + 2, back, AIR)
        fill(c, 6, y, back, 7, y + 2, back, AIR)
        kinds = ["storage", "office"] if i else ["storage", "workshop"]
        plan_corridor(c, 11, Z1, X2, back - 1, y, 4, "x", 1, 6, st.interior, st.door, random.Random(rng.random()),
                      kinds, light=st.light, wood="oak", loot_rooms=["p12_city_commercial"] if i == 1 else None)
        hall = Room(c, X1, back + 1, X2, Z2, y, 4, doors=[(12, back), (13, back), (6, back), (7, back)] + ([(x, D.wz2) for x in range(10, 14)] if i == 0 else []),
                    kind="shop", rng=random.Random(rng.random()), wood="oak")
        # átrio: vazio nos andares superiores com guarda-corpo de vidro
        if i > 0:
            fill(c, 9, D.fy(i), 13, 15, D.fy(i), 19, AIR)
            for x in range(8, 17):
                for z in (12, 20):
                    put(c, x, y, z, "minecraft:glass_pane")
            for z in range(12, 21):
                for x in (8, 16):
                    put(c, x, y, z, "minecraft:glass_pane")
            for x in range(8, 17):
                for z in range(12, 21):
                    hall.used.add((x, z))
        else:
            for x in range(9, 16):
                for z in range(13, 20):
                    hall.used.add((x, z))
        furnish(hall, st.light)
        if i != 1:
            place_room_loot(hall, "p12_city_commercial")
    # escadas abertas no átrio (sobem para o norte, de um andar ao outro)
    for i in range(D.floors - 1):
        base = D.fy(i)
        x0 = 10 if i % 2 == 0 else 13
        for k in range(5):
            z = 19 - k
            for x in (x0, x0 + 1):
                put(c, x, base + 1 + k, z, stair("minecraft:smooth_quartz_stairs", "north"))
                for yy in range(base + 1, base + 1 + k):
                    put(c, x, yy, z, "minecraft:smooth_quartz")
                for yy in range(base + 2 + k, base + 5 + k):
                    if yy != D.fy(i + 1) or k == 4:
                        put(c, x, yy, z, AIR)
                protect(c, (x, base + 1 + k, z), (x, base + 2 + k, z), (x, base + 3 + k, z))
        for x in (x0, x0 + 1):
            put(c, x, D.fy(i + 1), 14, st.floor)
            put(c, x, D.fy(i + 1), 13, st.floor)
            for z in (13, 14):
                for yy in range(D.fy(i + 1) + 1, D.fy(i + 1) + 3):
                    put(c, x, yy, z, AIR)
    # claraboia
    D.flat_roof(parapet=True, details=False, skylight=(9, 13, 15, 19))
    penthouse(c, D)
    hvac(c, 18, D.top + 1, 6, 3, 2, rng)
    # vitrines com toldo listrado e caixas registradoras
    for x in range(2, 23):
        put(c, x, 5, 26, S("mcwroofs:red_striped_awning", facing="south", shape="straight"))
    for x in (6, 7, 17, 18):
        put(c, x, 1, 21, S("mcwfurnitures:oak_counter", facing="south"))
        put(c, x, 2, 21, S("refurbished_furniture:computer", facing="south", powered=False)) if x in (6, 18) else None
    for x in range(3, 22, 6):
        placard(c, x, 6, 26, "south", "red")
    return lot_finish(c, rng, 0.45, ransack_p=0.6)


def build_city_dt_gallery() -> StructureCanvas:
    """25x14x29 — Galeria Central: passagem coberta atravessando o quarteirão, lojas dos dois lados, piso de
    vidro no mezanino de escritórios e entradas nas duas pontas."""
    c, rng = _lot(25, 29, 14, 6109, ground=PAVE, apron=2)
    st = BRICK_TOWNHOUSE.with_(window="pane", accent="minecraft:smooth_stone", lobby_floor=None)
    Gb = B(c, 1, 1, 23, 26, 2, st, rng, bay=5)
    Gb.shell()
    Gb.windows(sides=("west", "east"), pattern="pairs")
    Gb.windows(sides=("south", "north"), pattern="pairs", floors=[1])
    Gb.entrance("south", 12, 3)
    Gb.entrance("north", 12, 3, canopy=False)
    used = core(c, Gb, 16, Gb.wz1 + 1, roof=True)
    y0 = Gb.fy(0) + 1
    rooms, corr = plan_corridor(c, Gb.wx1 + 1, Gb.wz1 + 1, Gb.wx2 - 1, Gb.wz2 - 1, y0, 3, "z", 5, 5, st.interior,
                                "mcwdoors:metal_windowed_door", random.Random(rng.random()),
                                ["shop", "cafe", "shop", "pharmacy", "shop", "storage"], skip=used, light=st.light,
                                wood="spruce", loot_rooms=["p12_city_commercial", "p12_city_commercial"])
    for z in range(Gb.wz1 + 1, Gb.wz2):
        for x in range(10, 15):
            if get(c, x, 0, z) == st.floor:
                put(c, x, 0, z, "mcwpaths:andesite_flagstone" if (x + z) % 3 else PAVE_SQ)
    fit(c, Gb, rng, ["office", "workshop", "office", "bathroom", "archive"], [1], axis="z", cw=5,
        loot=["p12_city_admin"], used=used)
    for z in range(Gb.wz1 + 1, Gb.wz2):
        for x in range(10, 15):
            if get(c, x, Gb.fy(1), z) == st.floor and (x, z) not in used:
                put(c, x, Gb.fy(1), z, "minecraft:glass")
            if get(c, x, Gb.top, z) == st.roof and (x, z) not in used:
                put(c, x, Gb.top, z, "minecraft:glass")
    Gb.flat_roof(parapet=True, details=False)
    penthouse(c, Gb)
    for x in range(9, 16):
        put(c, x, 4, 27, slab("minecraft:smooth_stone_slab", "top"))
    return lot_finish(c, rng, 0.45, ransack_p=0.6)


# =============================================================================
# Mixed-ring lots (25 x 23, frente sul)
# =============================================================================

def awning_row(c, x1, x2, y, z, color="green", facing="south"):
    for x in range(x1, x2 + 1):
        put(c, x, y, z, S(f"mcwroofs:{color}_striped_awning", facing=facing, shape="straight"))


def apartments(c, b, rng, used, floors, loot_floors=(1,), room_len=4):
    fit(c, b, rng, lambda i: ["living", "kitchen", "bedroom", "bathroom", "bedroom"] if i % 2 else
        ["bedroom", "bathroom", "living", "kitchen"], floors, cw=1, room_len=room_len,
        loot=lambda i: ["p12_city_residential"] if i in loot_floors else None, used=used)


def build_city_mx_shops_a() -> StructureCanvas:
    """25x24x23 — Edifício Bela Vista: sobrado de tijolo de 4 andares com café e mercearia no térreo sob
    toldos, entrada própria dos apartamentos, escada de incêndio e caixa-d'água no telhado."""
    c, rng = _lot(25, 23, 24, 6201, apron=2)
    st = BRICK_TOWNHOUSE.with_(window="pane", ledges=True)
    M = B(c, 1, 2, 23, 19, 4, st, rng)
    M.shell()
    M.windows(pattern="pairs", h=2, lintel=True, floors=[1, 2, 3])
    M.curtain_wall("south", 2, 9, floors=[0])
    M.curtain_wall("south", 15, 22, floors=[0])
    M.entrance("south", 5, 2, canopy=False, door_block="mcwdoors:spruce_glass_door")
    M.entrance("south", 19, 2, canopy=False, door_block="mcwdoors:spruce_glass_door")
    M.entrance("south", 12, 1, canopy=True)
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    y = 1
    # térreo: café (oeste), mercearia (leste) e hall dos apartamentos ao centro
    X1, Z1, X2, Z2 = M.wx1 + 1, M.wz1 + 1, M.wx2 - 1, M.wz2 - 1
    for x in (10, 14):
        fill(c, x, y, 9, x, y + 2, Z2, st.interior)
    fill(c, X1, y, 8, X2, y + 2, 8, st.interior)
    for x in (11, 12, 13):
        fill(c, x, y, 8, x, y + 2, 8, AIR)
    for (x, z) in used:
        fill(c, x, y, z, x, y + 2, z, AIR) if 8 <= z <= 8 else None
    rc = Room(c, X1, 9, 9, Z2, y, 3, doors=[(4, M.wz2), (5, M.wz2)], kind="cafe", rng=random.Random(1), wood="spruce")
    furnish(rc, st.light)
    place_room_loot(rc, "p12_city_commercial")
    rs = Room(c, 15, 9, X2, Z2, y, 3, doors=[(18, M.wz2), (19, M.wz2)], kind="shop", rng=random.Random(2), wood="spruce")
    furnish(rs, st.light)
    place_room_loot(rs, "p12_city_commercial")
    rooms, corr = plan_corridor(c, X1, Z1, X2, 7, y, 3, "x", 1, 5, st.interior, st.door, random.Random(3),
                                ["storage", "kitchen", "storage", "bathroom"], skip=used, light=st.light, wood="spruce")
    apartments(c, M, rng, used, range(1, 4), loot_floors=(1, 3))
    awning_row(c, 2, 9, 4, 20, "green")
    awning_row(c, 15, 22, 4, 20, "red")
    for x in (3, 7, 17, 21):
        put(c, x, 1, 21, S("refurbished_furniture:spruce_table", north=False, south=False, east=False, west=False)) if x < 10 else \
            put(c, x, 1, 21, S("refurbished_furniture:oak_crate", open=True))
    for x in (2, 4, 6, 8):
        put(c, x, 1, 21, S("refurbished_furniture:spruce_chair", facing=rng.choice(H4), tucked=False)) if is_air(c, x, 1, 21) else None
    roof_kit(c, M, rng, spots=[(16, 14, 2, 2)], tank_at=(18, 5))
    # escada de incêndio na fachada oeste
    for i in range(1, M.floors):
        for z in range(6, 11):
            put(c, 0, M.fy(i), z, slab("minecraft:smooth_stone_slab", "top"))
        put(c, 0, M.fy(i) + 1, 6, S("minecraft:iron_bars"))
        put(c, 0, M.fy(i) + 1, 10, S("minecraft:iron_bars"))
    return lot_finish(c, rng, 0.55)


def build_city_mx_shops_b() -> StructureCanvas:
    """25x26x23 — Conjunto Aurora: bloco moderno de 5 andares com mercadinho no térreo, varandas corridas e
    cobertura recuada com terraço."""
    c, rng = _lot(25, 23, 26, 6202, apron=2)
    st = SHOP_MODERN.with_(accent="minecraft:light_blue_terracotta", furniture_wood="birch")
    M = B(c, 1, 2, 23, 18, 4, st, rng)
    M.shell()
    M.windows(pattern="pairs", h=2, floors=[1, 2, 3])
    M.curtain_wall("south", 0, 99, floors=[0])
    M.entrance("south", 8, 2)
    M.entrance("south", 18, 1)
    Tp = B(c, 1, 2, 16, 18, 1, st.with_(wall="minecraft:light_gray_concrete"), rng, g=M.top)
    Tp.shell()
    Tp.curtain_wall("east", 0, 99)
    Tp.windows(sides=("south", "north", "west"), pattern="ribbon")
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    used |= core(c, Tp, M.wx1 + 1, M.wz1 + 1, roof=True)
    lobby_floor(c, M, rng, used, 8, ["storage", "bathroom", "storage"], lobby_kind="shop",
                front=lambda r: (furnish(r, st.light), place_room_loot(r, "p12_city_commercial")))
    apartments(c, M, rng, used, range(1, 4), loot_floors=(2,))
    fit(c, Tp, rng, ["living", "bedroom", "kitchen", "bathroom"], [0], cw=1, loot=["p12_city_residential"], used=used, room_len=5)
    # varandas corridas na fachada sul
    for i in range(1, M.floors):
        for x in range(2, 23):
            put(c, x, M.fy(i), 19, slab("minecraft:smooth_quartz_slab", "top"))
            put(c, x, M.fy(i) + 1, 19, "minecraft:glass_pane")
        for x in (6, 12, 18):
            put(c, x, M.fy(i) + 1, 19, "minecraft:potted_azalea_bush")
    M.flat_roof(parapet=True, details=False)
    t = M.top
    for z in range(5, 16, 3):
        put(c, 20, t + 1, z, "minecraft:potted_fern")
    hvac(c, 18, t + 1, 12, 2, 2, rng)
    roof_kit(c, Tp, rng, antenna_at=(13, 5))
    return lot_finish(c, rng, 0.5)


def build_city_mx_clinic_a() -> StructureCanvas:
    """25x14x23 — Posto de Saúde: dois andares em L com marquise de ambulância, recepção, consultórios,
    farmácia, enfermaria e laboratório; ambulância abandonada de portas abertas."""
    c, rng = _lot(25, 23, 14, 6203, apron=3, apron_block=PAVE_SQ)
    st = CLINIC
    M = B(c, 1, 2, 16, 19, 2, st, rng)
    W = B(c, 14, 2, 23, 12, 2, st.with_(accent="minecraft:red_terracotta"), rng)
    M.shell()
    W.shell()
    M.windows(pattern="ribbon", h=2)
    W.windows(sides=("north", "east", "south"), pattern="ribbon")
    join(c, M, W)
    M.entrance("south", 8, 2)
    W.entrance("south", 19, 2, canopy=False, door_block="mcwdoors:metal_hospital_door")
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    lobby_floor(c, M, rng, used, 6, ["clinic", "pharmacy", "clinic"], loot=["p12_city_hospital"], room_len=4)
    fit(c, M, rng, ["ward", "lab", "bathroom", "ward"], [1], loot=["p12_city_hospital"], used=used, room_len=6)
    fit(c, W, rng, ["clinic", "storage"], [0], axis="z", room_len=3, loot=["p12_city_hospital"])
    fit(c, W, rng, ["office", "locker"], [1], axis="z", room_len=3)
    roof_kit(c, M, rng, spots=[(10, 14, 2, 2)])
    W.flat_roof(parapet=True, details=False)
    # cruz vermelha na fachada e marquise da ambulância
    for (x, y) in ((19, 6), (18, 7), (19, 7), (20, 7), (19, 8)):
        put(c, x, y, W.z2, "minecraft:red_concrete")
    for x in range(16, 24):
        for z in range(13, 19):
            put(c, x, 4, z, slab("minecraft:smooth_quartz_slab", "top"))
    for x, z in ((16, 18), (23, 18)):
        fill(c, x, 1, z, x, 3, z, "minecraft:quartz_pillar")
    car(c, 19, G, 16, "south", "white", rng)
    fill(c, 16, 0, 13, 23, 0, 20, "minecraft:light_gray_concrete")
    return lot_finish(c, rng, 0.5, ransack_p=0.7)


def build_city_mx_clinic_b() -> StructureCanvas:
    """25x18x23 — Clínica Santa Luzia: três andares compactos com placa em cruz no telhado e triagem
    improvisada em barracas no pátio lateral (a clínica lotou durante a evacuação)."""
    c, rng = _lot(25, 23, 18, 6204, apron=2)
    st = CLINIC.with_(wall="minecraft:light_blue_terracotta", accent="minecraft:white_concrete")
    M = B(c, 1, 2, 15, 20, 3, st, rng)
    M.shell()
    M.windows(pattern="bay", h=2)
    M.entrance("south", 8, 2)
    M.entrance("east", 14, 1, canopy=False)
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    lobby_floor(c, M, rng, used, 6, ["pharmacy", "clinic"], room_len=4, loot=["p12_city_hospital"])
    fit(c, M, rng, ["ward", "clinic", "bathroom"], [1], axis="z", loot=["p12_city_hospital"], used=used)
    fit(c, M, rng, ["ward", "lab", "storage"], [2], axis="z", used=used)
    roof_kit(c, M, rng)
    t = M.top
    for (x, y) in ((8, t + 2), (7, t + 3), (8, t + 3), (9, t + 3), (8, t + 4)):
        put(c, x, y, 12, "minecraft:red_concrete")
    fill(c, 8, t + 1, 12, 8, t + 1, 12, "minecraft:iron_bars")
    # pátio de triagem com barracas, macas e caixas
    fill(c, 17, 0, 2, 24, 0, 20, PAVE_SQ)
    _tent(c, 18, 3, rng)
    _tent(c, 18, 10, rng)
    for z in (5, 12):
        put(c, 19, 1, z, S("minecraft:white_bed", facing="north", part="foot", occupied=False))
        put(c, 19, 1, z - 1, S("minecraft:white_bed", facing="north", part="head", occupied=False))
        protect(c, (19, 1, z), (19, 1, z - 1))
    loot(c, 21, 1, 5, "p12_city_hospital", facing="west")
    for z in (17, 18):
        put(c, 22, 1, z, S("refurbished_furniture:oak_crate", open=True))
    jersey(c, 17, 21, 24, 21, rng, gaps=0.3)
    return lot_finish(c, rng, 0.5, ransack_p=0.7)


def court_lines(c, x1, z1, x2, z2, base="minecraft:green_terracotta", line="minecraft:white_concrete"):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2) or z == (z1 + z2) // 2
            put(c, x, 0, z, line if edge else base)


def hoop(c, x, z, facing):
    fill(c, x, 1, z, x, 3, z, S("minecraft:iron_bars"))
    put(c, x, 4, z, "minecraft:white_concrete")
    dx, dz = VEC[facing]
    \
        put(c, x + dx, 4, z + dz, S("minecraft:chain", axis="y", waterlogged=False))


def build_city_mx_school_a() -> StructureCanvas:
    """25x14x23 — Escola Estadual: prédio de tijolo de 2 andares em L, salas de aula, biblioteca, refeitório,
    diretoria e quadra cercada no pátio."""
    c, rng = _lot(25, 23, 14, 6205, apron=2)
    st = SCHOOL_BRICK.with_(window="pane")
    M = B(c, 1, 2, 23, 11, 2, st, rng)
    W = B(c, 1, 9, 9, 20, 2, st, rng)
    M.shell()
    W.shell()
    M.windows(pattern="pairs", h=2)
    W.windows(sides=("west", "east", "south"), pattern="pairs")
    join(c, M, W)
    W.entrance("south", 5, 2)
    M.entrance("south", 16, 2, canopy=False)
    used = core(c, M, 16, M.wz1 + 1, roof=False)
    fit(c, M, rng, ["classroom", "classroom", "archive", "office"], [0], room_len=6, cw=1, loot=["p12_city_school"], used=used)
    fit(c, M, rng, ["classroom", "classroom", "bathroom", "classroom"], [1], room_len=6, cw=1, loot=["p12_city_school"], used=used)
    fit(c, W, rng, ["cafe", "kitchen"], [0], axis="z", room_len=5)
    fit(c, W, rng, ["classroom", "storage"], [1], axis="z", room_len=5, loot=["p12_city_school"])
    M.pitched_roof("x", roof="mcwroofs:red_concrete")
    W.pitched_roof("z", roof="mcwroofs:red_concrete")
    # quadra e pátio
    court_lines(c, 11, 13, 23, 20)
    for z in range(12, 22):
        put(c, 24, 1, z, S("minecraft:iron_bars"))
        put(c, 24, 2, z, S("minecraft:iron_bars"))
    for x in (11, 23):
        fill(c, x, 1, 16, x, 2, 17, S("minecraft:iron_bars"))
    put(c, 14, 1, 21, S("supplementaries:sack", open=True))
    put(c, 19, 1, 15, "minecraft:white_carpet")
    return lot_finish(c, rng, 0.55)


def build_city_mx_school_b() -> StructureCanvas:
    """25x18x23 — Colégio Horizonte: lâmina moderna de 3 andares com ginásio anexo de pé-direito duplo,
    vestiários e laboratório de ciências."""
    c, rng = _lot(25, 23, 18, 6206, apron=2)
    st = SHOP_MODERN.with_(accent="minecraft:orange_terracotta", furniture_wood="birch", rug="orange")
    M = B(c, 1, 2, 23, 14, 3, st, rng)
    M.shell()
    M.windows(pattern="ribbon", h=2)
    Gy = B(c, 4, 13, 20, 21, 1, st.with_(wall="minecraft:orange_terracotta", accent="minecraft:white_concrete"), rng, fh=8)
    Gy.shell()
    Gy.windows(sides=("west", "east"), pattern="bay", h=2)
    for b in (M, Gy):
        clean_interior(c, b)
    fill(c, 5, 1, 14, 19, 7, 14, st.wall)
    for x in (11, 12):
        fill(c, x, 1, 14, x, 2, 14, AIR)
    Gy.entrance("south", 12, 2)
    M.entrance("west", 6, 1, canopy=False)
    used = core(c, M, 16, M.wz1 + 1, roof=True)
    fit(c, M, rng, ["locker", "office", "bathroom"], [0], cw=1, room_len=5, used=used)
    fit(c, M, rng, ["classroom", "lab", "classroom"], [1, 2], cw=1, room_len=6, loot=lambda i: ["p12_city_school"], used=used)
    court_lines(c, 6, 15, 18, 19, base="minecraft:spruce_planks", line="minecraft:yellow_concrete")
    for x in range(6, 19, 3):
        put(c, x, 7, 17, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    for x in range(6, 19):
        if x not in (11, 12):
            put(c, x, 1, 15, stair("minecraft:birch_stairs", "north"))
    put(c, 12, 1, 17, S("supplementaries:sack", open=True))
    loot(c, 18, 1, 16, "p12_city_school", facing="west")
    roof_kit(c, M, rng, spots=[(4, 5, 2, 2)])
    Gy.flat_roof(parapet=True, details=False)
    return lot_finish(c, rng, 0.5)


def build_city_mx_police() -> StructureCanvas:
    """25x16x23 — 3ª Delegacia: dois andares, plantão no térreo, celas com grades, garagem com viatura,
    antena de rádio e o arsenal trancado no fundo do bloco de celas."""
    c, rng = _lot(25, 23, 16, 6207, apron=2)
    st = POLICE
    M = B(c, 1, 2, 17, 19, 2, st, rng)
    M.shell()
    M.windows(pattern="ribbon", h=1)
    M.entrance("south", 9, 2)
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    X1, Z1, X2, Z2 = M.wx1 + 1, M.wz1 + 1, M.wx2 - 1, M.wz2 - 1
    lobby_floor(c, M, rng, used, 6, ["cell", "cell", "cell", "office"], room_len=3)
    # celas: portas de ferro trocadas por grades
    for (x, y, z), (n, pt, nb) in list(c.blocks.items()):
        if y in (1, 2) and n == st.door and Z1 <= z < Z2 - 6 and x > X1 + 7:
            c.blocks[(x, y, z)] = ("minecraft:iron_bars", (), None)
    fit(c, M, rng, ["office", "archive", "locker", "bathroom", "kitchen"], [1], loot=["p12_city_admin"], used=used)
    # arsenal: sala blindada no fundo do andar superior
    y1 = M.fy(1) + 1
    fill(c, X2 - 4, y1, Z1, X2, y1 + 2, Z1 + 3, AIR)
    walls(c, X2 - 5, y1, Z1 - 1, X2 + 1, y1 + 2, Z1 + 4, "create:industrial_iron_block")
    fill(c, X2 - 4, y1, Z1, X2, y1 + 2, Z1 + 3, AIR)
    door(c, X2 - 2, y1, Z1 + 4, "mcwdoors:metal_reinforced_door", "south")
    protect(c, (X2 - 2, y1, Z1 + 5), (X2 - 2, y1 + 1, Z1 + 5), (X2 - 2, y1, Z1 + 6), (X2 - 2, y1 + 1, Z1 + 6))
    fill(c, X2 - 2, y1, Z1 + 5, X2 - 2, y1 + 1, Z1 + 6, AIR)
    for z in range(Z1, Z1 + 3):
        put(c, X2, y1, z, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="bottom"))
        put(c, X2, y1 + 1, z, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="top"))
    loot(c, X2 - 4, y1, Z1, "p12_city_armory", facing="south")
    loot(c, X2 - 3, y1, Z1, "p12_city_armory", facing="south")
    put(c, X2 - 1, y1, Z1, S("supplementaries:safe", facing="south", open=True))
    roof_kit(c, M, rng, antenna_at=(14, 15), spots=[(12, 6, 2, 2)])
    # garagem com viatura
    Gg = B(c, 17, 6, 24, 19, 1, st.with_(accent="minecraft:blue_concrete"), rng, fh=5, relief=False)
    Gg.shell()
    fill(c, 19, 1, 19, 22, 3, 19, AIR)
    for x in range(19, 23):
        put(c, x, 4, 19, "minecraft:blue_concrete")
    car(c, 21, G, 13, "south", "white", rng, wrecked=False)
    fill(c, 18, 1, 7, 18, 1, 9, S("minecraft:barrel", facing="up", open=True))
    Gg.flat_roof(parapet=False, details=False)
    for x in range(2, 17, 3):
        put(c, x, 1, 21, S("tfmg:concrete_wall"))
    return lot_finish(c, rng, 0.5, ransack_p=0.7)


def build_city_mx_fire() -> StructureCanvas:
    """25x26x23 — Quartel dos Bombeiros: três boxes de viaturas com caminhão vermelho, torre de secagem de
    mangueiras, alojamento e cozinha no andar de cima."""
    c, rng = _lot(25, 23, 26, 6208, apron=4, apron_block="minecraft:light_gray_concrete")
    st = FIRE
    M = B(c, 1, 2, 19, 18, 2, st, rng, fh=5, bay=6)
    M.shell()
    M.windows(sides=("west", "north"), pattern="pairs", h=2)
    M.windows(sides=("south", "east"), pattern="pairs", h=2, floors=[1])
    # portões das viaturas
    for x0 in (3, 9, 15):
        fill(c, x0, 1, M.wz2, x0 + 3, 4, M.wz2, AIR)
        fill(c, x0, 1, M.z2, x0 + 3, 4, M.z2, AIR)
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    X1, Z1, X2, Z2 = M.wx1 + 1, M.wz1 + 1, M.wx2 - 1, M.wz2 - 1
    fill(c, X1, 1, 6, X2, 4, 6, st.interior)
    for x in (9, 10):
        fill(c, x, 1, 6, x, 3, 6, AIR)
    truck(c, 5, G, 11, "south", "red", rng, cargo="createdeco:red_shipping_container")
    car(c, 16, G, 12, "south", "red", rng)
    for z in range(8, 15, 2):
        put(c, 10, 4, z, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    for z in (8, 10, 12):
        put(c, X2, 1, z, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="bottom"))
        put(c, X2, 2, z, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="top"))
    loot(c, X2, 1, 14, "p12_city_hospital", facing="west")
    rooms, corr = plan_corridor(c, 10, Z1, X2, 5, 1, 4, "x", 1, 4, st.interior, st.door, random.Random(4),
                                ["workshop", "storage"], light=st.light, wood="spruce")
    fit(c, M, rng, ["dorm", "kitchen", "locker", "bathroom", "office"], [1], loot=["p12_city_commercial"], used=used)
    roof_kit(c, M, rng, spots=[(13, 12, 2, 2)])
    # torre de mangueiras
    Tw = B(c, 19, 3, 24, 9, 5, st, rng, relief=False)
    Tw.shell()
    for i in range(Tw.floors):
        put(c, 21, Tw.fy(i) + 2, Tw.wz2, "minecraft:glass_pane")
    fill(c, 20, 1, 4, 23, Tw.top - 1, 8, AIR)
    for y in range(1, Tw.top):
        put(c, 22, y, 6, S("minecraft:chain", axis="y", waterlogged=False)) if y > 8 else None
    for z in range(4, 9):
        put(c, 23, Tw.top - 1, z, S("minecraft:chain", axis="z", waterlogged=False))
    fill(c, 20, Tw.top, 4, 23, Tw.top, 8, st.roof)
    ring(c, 19, Tw.top + 1, 3, 24, 9, S("minecraft:diorite_wall"))
    for x0 in (3, 9, 15):
        for x in range(x0, x0 + 4):
            put(c, x, 0, 20, "minecraft:yellow_concrete") if x in (x0, x0 + 3) else None
    hydrant(c, 22, 20)
    return lot_finish(c, rng, 0.5)


def build_city_mx_parking() -> StructureCanvas:
    """25x14x23 — Edifício-garagem de 3 pavimentos com rampa, guarda-corpos de concreto e carros largados."""
    c, rng = _lot(25, 23, 14, 6209, ground="minecraft:gray_concrete", apron=2)
    levels = (0, 4, 8)
    for y in levels[1:]:
        fill(c, 1, y, 1, 23, y, 20, "minecraft:light_gray_concrete")
    for x in range(1, 24, 5):
        for z in (1, 10, 20):
            if not (20 <= x <= 22):
                fill(c, x, 1, z, x, 7, z, "minecraft:gray_concrete")
    for y in levels:
        for x in range(1, 24):
            for z in (1, 20):
                if y and (x % 5):
                    put(c, x, y + 1, z, S("tfmg:concrete_wall"))
        for z in range(1, 21):
            for x in (1, 23):
                if y and z % 5 and not (x == 1 and 14 <= z <= 19):
                    put(c, x, y + 1, z, S("tfmg:concrete_wall"))
        for x in range(3, 22, 3):
            put(c, x, y, 5, "minecraft:white_concrete") if y else put(c, x, 0, 5, "minecraft:white_concrete")
            put(c, x, y, 15, "minecraft:white_concrete") if y else put(c, x, 0, 15, "minecraft:white_concrete")
    # rampas retas (leste) ligando os pavimentos, alternando o sentido
    for i, y0 in enumerate(levels[:-1]):
        zs, dz, facing = (6, 1, "south") if i % 2 == 0 else (17, -1, "north")
        for k in range(4):
            z = zs + dz * k
            for x in (20, 21, 22):
                put(c, x, y0 + 1 + k, z, stair("minecraft:andesite_stairs", facing))
                for yy in range(y0 + 1, y0 + 1 + k):
                    put(c, x, yy, z, "minecraft:gray_concrete")
                for yy in range(y0 + 2 + k, y0 + 5 + k):
                    put(c, x, yy, z, AIR)
                protect(c, (x, y0 + 1 + k, z), (x, y0 + 2 + k, z), (x, y0 + 3 + k, z))
    for y in levels:
        for x, z, f in ((5, 8, "north"), (13, 12, "south"), (8, 17, "north"), (16, 3, "south")):
            if rng.random() < 0.6:
                car(c, x, y, z, f, rng.choice(CAR_COLORS), rng)
    loot(c, 2, 9, 2, "p12_city_evac", barrel=True)
    loot(c, 3, 1, 2, "p12_city_commercial", facing="south")
    for x in range(10, 15):
        put(c, x, 0, 21, "minecraft:yellow_concrete") if x % 2 else None
    return lot_finish(c, rng, 0.5, overgrow=0.2)


def build_city_mx_gas() -> StructureCanvas:
    """25x10x23 — Posto de combustível: cobertura com luzes, ilhas de bombas, loja de conveniência, lava-rápido
    e caminhão-tanque abandonado na pista."""
    c, rng = _lot(25, 23, 10, 6210, ground="minecraft:light_gray_concrete", apron=2)
    fill(c, 0, 0, 0, 24, 0, 6, ASPH)
    # cobertura
    for x, z in ((4, 9), (4, 16), (15, 9), (15, 16)):
        fill(c, x, 1, z, x, 4, z, "minecraft:white_concrete")
    fill(c, 2, 5, 7, 17, 5, 18, "minecraft:white_concrete")
    for x in range(2, 18):
        for z in (7, 18):
            put(c, x, 5, z, "minecraft:red_concrete")
    for z in range(7, 19):
        put(c, 2, 5, z, "minecraft:red_concrete")
        put(c, 17, 5, z, "minecraft:red_concrete")
    for x in range(5, 16, 4):
        for z in (10, 15):
            put(c, x, 4, z, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    # ilhas de bombas (cenográficas)
    for x in (7, 12):
        for z in range(10, 16):
            put(c, x, 0, z, "minecraft:polished_andesite")
        for z in (11, 14):
            put(c, x, 1, z, "minecraft:red_terracotta")
            put(c, x, 2, z, "factory_blocks:metalbox")
    car(c, 10, G, 12, "south", rng.choice(CAR_COLORS), rng)
    truck(c, 21, G, 12, "north", "white", rng, cargo="createdeco:blue_shipping_container")
    # loja de conveniência
    L = B(c, 1, 0, 14, 6, 1, SHOP_MODERN.with_(lobby_floor=None), rng, relief=False)
    L.shell()
    L.curtain_wall("south", 0, 99)
    L.entrance("south", 7, 2, canopy=False)
    r = Room(c, L.wx1 + 1, L.wz1 + 1, L.wx2 - 1, L.wz2 - 1, 1, 3, doors=[(6, L.wz2), (7, L.wz2)], kind="shop",
             rng=random.Random(5), wood="birch")
    furnish(r, CEILING := S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    place_room_loot(r, "p12_city_commercial")
    L.flat_roof(parapet=False, details=False)
    for x in range(1, 15):
        placard(c, x, 3, 7, "south", "red") if x % 3 == 1 else None
    # lava-rápido
    for z in (1, 5):
        fill(c, 17, 1, z, 23, 4, z, "minecraft:blue_terracotta")
    fill(c, 17, 5, 1, 23, 5, 5, "minecraft:blue_terracotta")
    for x in range(18, 23, 2):
        put(c, x, 4, 3, "factory_blocks:large_pipes")
    # totem do posto
    fill(c, 23, 1, 20, 23, 6, 20, "minecraft:white_concrete")
    fill(c, 22, 5, 20, 24, 7, 20, "minecraft:red_concrete")
    return lot_finish(c, rng, 0.5, overgrow=0.25)


def build_city_mx_substation() -> StructureCanvas:
    """25x12x23 — Subestação de bairro: pátio de transformadores cenográficos, barramentos, casa de comando
    e painel com o diário do último operador."""
    c, rng = _lot(25, 23, 12, 6211, ground="minecraft:gravel", apron=2)
    for x in range(1, 24):
        for z in (1, 20):
            fill(c, x, 1, z, x, 2, z, S("minecraft:iron_bars"))
    for z in range(1, 21):
        for x in (1, 23):
            fill(c, x, 1, z, x, 2, z, S("minecraft:iron_bars"))
    fill(c, 11, 1, 20, 13, 2, 20, AIR)
    for x0 in (3, 9, 15):
        fill(c, x0, 1, 4, x0 + 2, 3, 6, "minecraft:polished_deepslate")
        fill(c, x0, 4, 4, x0 + 2, 4, 6, "minecraft:cut_copper")
        for dx in (0, 2):
            put(c, x0 + dx, 5, 5, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        fill(c, x0 + 1, 1, 7, x0 + 1, 2, 7, "factory_blocks:large_pipes")
        put(c, x0 + 3, 1, 5, "factory_blocks:metalbox")
    for x in range(3, 18, 6):
        fill(c, x, 1, 10, x, 7, 10, S("minecraft:iron_bars"))
    fill(c, 3, 7, 10, 18, 7, 10, S("minecraft:iron_bars"))
    for x in range(3, 18, 3):
        put(c, x, 6, 10, S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))
    Hs = B(c, 14, 12, 22, 19, 1, BRICK_TOWNHOUSE.with_(door="mcwdoors:metal_warning_door"), rng, fh=5, relief=False)
    Hs.shell()
    Hs.windows(sides=("west", "north"), pattern="bay")
    Hs.entrance("west", 15, 1, canopy=False)
    r = Room(c, Hs.wx1 + 1, Hs.wz1 + 1, Hs.wx2 - 1, Hs.wz2 - 1, 1, 4, doors=[(Hs.wx1, 15)], kind="control",
             rng=random.Random(6), wood="spruce")
    furnish(r, INDUSTRIAL_STEEL.light)
    place_room_loot(r, "p12_city_substation")
    Hs.flat_roof(parapet=False, details=False)
    put(c, 12, 2, 1, S("immersiveengineering:warning_sign_electric", facing="south"))
    power_pole(c, 6, 18, "x", 8, transformer=True)
    return lot_finish(c, rng, 0.5, overgrow=0.25)


def build_city_mx_park() -> StructureCanvas:
    """25x12x23 — Praça de bolso: chafariz seco, caminhos de pedra, bancos, coreto pequeno, árvores
    crescidas e uma tenda de distribuição de água abandonada."""
    c, rng = _lot(25, 23, 12, 6212, apron=2)
    for x in range(25):
        for z in range(21):
            if x in (11, 12, 13) or z in (10, 11):
                put(c, x, 0, z, "mcwpaths:cobblestone_square_paving")
    for x in range(9, 16):
        for z in range(8, 14):
            if (x - 12) ** 2 + (z - 10.5) ** 2 <= 9:
                put(c, x, 0, z, "mcwpaths:cobblestone_square_paving")
    for x in range(10, 15):
        for z in range(9, 13):
            if (x - 12) ** 2 + (z - 10.5) ** 2 <= 4:
                put(c, x, 1, z, slab("minecraft:stone_brick_slab"))
    put(c, 12, 1, 10, "minecraft:mossy_stone_bricks")
    put(c, 12, 2, 10, S("minecraft:stone_brick_wall"))
    for x, z, f in ((8, 10, "east"), (16, 11, "west"), (12, 6, "south"), (12, 15, "north")):
        af_bench(c, x, z, f, 1)
    for x, z in ((4, 4), (20, 4), (4, 16), (20, 16), (8, 18)):
        tree(c, x, 1, z, rng.choice(["oak", "birch", "dark_oak"]), rng)
    for x, z in ((10, 2), (14, 19)):
        street_lamp(c, x, G, z)
    for x in range(25):
        put(c, x, 1, 0, S("mcwfences:oak_hedge"))
    _tent(c, 18, 9, rng, color="light_blue", cross=False)
    for x, z in ((17, 12), (23, 12)):
        put(c, x, 1, z, S("minecraft:barrel", facing="up", open=True))
    return lot_finish(c, rng, 0.6, overgrow=0.5, trees=1)


def build_city_mx_court() -> StructureCanvas:
    """25x10x23 — Quadra poliesportiva do bairro: alambrado, traves, arquibancada de concreto e refletores."""
    c, rng = _lot(25, 23, 10, 6213, apron=2)
    court_lines(c, 2, 3, 22, 17, base="minecraft:blue_terracotta")
    for x in range(1, 24):
        for z in (2, 18):
            if not (z == 18 and 11 <= x <= 13):
                fill(c, x, 1, z, x, 3, z, S("minecraft:iron_bars"))
    for z in range(2, 19):
        for x in (1, 23):
            fill(c, x, 1, z, x, 3, z, S("minecraft:iron_bars"))
    for x in (3, 21):
        fill(c, x, 1, 9, x, 2, 9, S("minecraft:diorite_wall"))
        fill(c, x, 1, 11, x, 2, 11, S("minecraft:diorite_wall"))
        put(c, x, 3, 9, "minecraft:white_concrete")
        put(c, x, 3, 10, "minecraft:white_concrete")
        put(c, x, 3, 11, "minecraft:white_concrete")
    for x in range(3, 22):
        put(c, x, 1, 1, stair("minecraft:stone_stairs", "south"))
        put(c, x, 1, 0, "minecraft:smooth_stone")
        put(c, x, 2, 0, stair("minecraft:stone_stairs", "south"))
    for x in (1, 23):
        fill(c, x, 4, 2, x, 7, 2, S("minecraft:iron_bars"))
        put(c, x, 8, 2, S("minecraft:redstone_lamp", lit=False))
    put(c, 12, 1, 10, S("supplementaries:sack", open=True))
    return lot_finish(c, rng, 0.6, overgrow=0.4)


# =============================================================================
# Lotes residenciais (17 x 19, frente sul)
# =============================================================================

RES = "p12_city_residential"
PICKET = "mcwfences:oak_picket_fence"
TOWN_BRICK = BRICK_TOWNHOUSE.with_(roof="minecraft:spruce_planks")
PASTEL_PINK = APT_PASTEL.with_(wall="minecraft:pink_terracotta", door="mcwdoors:birch_four_panel_door", rug="pink")
PASTEL_BLUE = APT_PASTEL.with_(wall="minecraft:light_blue_terracotta", door="mcwdoors:spruce_four_panel_door",
                               floor="minecraft:spruce_planks", furniture_wood="spruce", rug="blue")
HOUSE_WHITE = BRICK_TOWNHOUSE.with_(wall="minecraft:white_terracotta", accent="minecraft:light_gray_terracotta",
                                    pilaster="minecraft:stone_bricks", window="mcwwindows:oak_window",
                                    door="mcwdoors:oak_cottage_door", floor="minecraft:oak_planks",
                                    ceiling="minecraft:oak_planks", roof="minecraft:oak_planks", furniture_wood="oak",
                                    rug="green")
HOUSE_MODERN = SHOP_MODERN.with_(accent="minecraft:stripped_spruce_wood", door="mcwdoors:dark_oak_glass_door",
                                 lobby_floor="minecraft:polished_diorite", rug="white")
APT_BRICK = BRICK_TOWNHOUSE.with_(window="pane", ledges=True, door="mcwdoors:spruce_four_panel_door")


def fence_run(c, x1, z1, x2, z2, block=PICKET, gaps=()):
    """Cerca baixa; deixa livres as células protegidas (encaixes, portas) e os portões em gaps."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x, z) not in gaps and (x, 1, z) not in protected(c) and is_air(c, x, 1, z):
                put(c, x, 1, z, S(block))


def gate(c, x, z, facing="south"):
    put(c, x, 0, z, "mcwpaths:brick_flagstone")
    put(c, x, 1, z, S("minecraft:oak_fence_gate", facing=facing, in_wall=False, open=True))


def path_line(c, x1, z1, x2, z2, block="mcwpaths:brick_flagstone"):
    fill(c, min(x1, x2), 0, min(z1, z2), max(x1, x2), 0, max(z1, z2), block)


def mailbox(c, x, z, facing="south", wood="oak"):
    put(c, x, 1, z, S(f"refurbished_furniture:{wood}_mail_box", enabled=False, facing=facing))


def garage_door(c, b, at, w, block="mcwdoors:garage_white_door", open_=False):
    """Portão basculante na fachada sul (peças middle/top, sem dobradiça)."""
    b.entrance("south", at, w, canopy=False)
    for x in range(at - w // 2, at - w // 2 + w):
        put(c, x, b.g + 1, b.wz2, S(block, facing="north", open=open_, part="middle"))
        put(c, x, b.g + 2, b.wz2, S(block, facing="north", open=open_, part="top"))


def house_unit(c, b, X1, X2, rng, plans, loot_at=None, extra_doors=None):
    """Planta de sobrado: escada em U no fundo (X1..X1+fh+1, duas fileiras), corredor de um bloco, parede
    divisória e cômodos voltados para a frente. plans[i] = [tipo] ou [esquerda, direita];
    loot_at = {andar: (índice do cômodo, tabela)}; extra_doors = {andar: [(x, z)]} (portas em outras paredes).
    A escada sobe um lance além do último andar (laje ou sótão)."""
    s = b.style
    Z1, Z2 = b.wz1 + 1, b.wz2 - 1
    used = b.stair_core(X1, Z1, "x", floors=b.floors + 1)
    b.core = (X1, Z1, True)
    zp = Z1 + 3
    ent = [(x, b.wz2) for (side, at, w) in b.entrances if side == "south" for x in range(at - w // 2, at - w // 2 + w)]
    for i, ks in enumerate(plans):
        y, h = b.fy(i) + 1, b.fh - 1
        wall_fill(c, X1, y, zp, X2, y + h - 1, zp, s.interior)
        spans = [(X1, X2)]
        if len(ks) == 2:
            mid = (X1 + X2) // 2
            wall_fill(c, mid, y, zp + 1, mid, y + h - 1, Z2, s.interior)
            spans = [(X1, mid - 1), (mid + 1, X2)]
        extra = (ent if i == 0 else []) + list((extra_doors or {}).get(i, []))
        for k, (a, e) in enumerate(spans):
            dx = (a + e) // 2
            fill(c, dx, y, zp, dx, y + 1, zp, AIR)
            door(c, dx, y, zp, s.door, "south")
            ds = [(dx, zp)] + [d for d in extra if a - 1 <= d[0] <= e + 1 and zp <= d[1] <= Z2 + 1]
            r = Room(c, a, zp + 1, e, Z2, y, h, doors=ds, kind=ks[k], rng=random.Random(rng.random()),
                     wood=s.furniture_wood, color=s.rug)
            furnish(r, s.light)
            if loot_at and i in loot_at and loot_at[i][0] == k:
                place_room_loot(r, loot_at[i][1])
        corridor_dressing(c, (X1, Z1 + 2, X2, Z1 + 2), y, h, random.Random(rng.random()), s.light, wall_items=False)
        if X2 > X1 + b.fh + 1 and is_air(c, X2, y, Z1):
            put(c, X2, y, Z1, "minecraft:potted_fern" if i % 2 else S("minecraft:barrel", facing="up", open=False))
    return used


def back_door(c, b, x):
    """Porta dos fundos junto ao patamar da escada do térreo."""
    door(c, x, b.g + 1, b.wz1, b.style.door, "north")
    if b.relief:
        fill(c, x, b.g + 1, b.wz1 - 1, x, b.g + 2, b.wz1 - 1, AIR)
    protect(c, (x, b.g + 1, b.wz1 - 1), (x, b.g + 2, b.wz1 - 1), (x, b.g + 1, b.wz1 + 1), (x, b.g + 2, b.wz1 + 1))


def gable_roof(c, b, roof, party=(), knee=1, windows=True):
    """Telhado de duas águas (cumeeira em x) sobre um oitão baixo, para o sótão ter pé-direito junto à escada;
    party = planos x de parede-meia que sobem até o telhado."""
    t, s = b.top, b.style
    b.top = t + knee
    b.pitched_roof(axis="x", overhang=1, roof=roof)
    b.top = t
    for y in range(t + 1, t + 1 + knee):
        ring(c, b.wx1, y, b.wz1, b.wx2, b.wz2, s.wall)
    for px in party:
        for z in range(b.wz1 + 1, b.wz2):
            y = t + 1
            while y < c.sy and is_air(c, px, y, z):
                put(c, px, y, z, s.wall)
                y += 1
    if windows:
        zm = (b.wz1 + b.wz2) // 2
        for gx in (b.wx1, b.wx2):
            for z in (zm, zm + 1):
                fill(c, gx, t + 2, z, gx, t + 3, z, s.glass)


def attic(c, b, X1, X2, rng, table=None):
    """Sótão: tralha encostada na frente, onde o telhado ainda deixa ficar de pé."""
    y, Z2 = b.top + 1, b.wz2 - 1
    junk = [S("minecraft:barrel", facing="up", open=True), S("refurbished_furniture:oak_crate", open=False),
            "minecraft:cobweb", S("supplementaries:sack", open=False)]
    for x in range(X1, X2 + 1):
        if is_air(c, x, y, Z2) and rng.random() < 0.6:
            put(c, x, y, Z2, rng.choice(junk))
    if table:
        x = X1 + 2
        put(c, x, y, Z2, AIR)
        loot(c, x, y, Z2, table, facing="north")
    put(c, X2, y, Z2 - 2, lantern(False))


def sag_roof(c, b, rng, x1, z1, x2, z2):
    """Trecho do telhado cedido: telhas arrancadas e entulho no forro."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(b.top + 1, c.sy):
                if "mcwroofs:" in get(c, x, y, z) and rng.random() < 0.8:
                    put(c, x, y, z, AIR)
            if is_air(c, x, b.top + 1, z) and not is_air(c, x, b.top, z) and rng.random() < 0.5:
                put(c, x, b.top + 1, z, rng.choice(["minecraft:cobblestone", slab("minecraft:spruce_slab"), "minecraft:gravel"]))


def yard_crops(c, x1, z1, x2, z2, rng):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            put(c, x, 0, z, "minecraft:farmland")
            crop = rng.choice(["minecraft:wheat", "minecraft:carrots", "minecraft:potatoes", "minecraft:beetroots"])
            age = rng.randint(1, 3) if crop == "minecraft:beetroots" else rng.randint(2, 7)
            put(c, x, 1, z, S(crop, age=age) if rng.random() < 0.8 else "minecraft:short_grass")


def build_city_res_town_a() -> StructureCanvas:
    """17x18x19 — Sobrados da Rua das Acácias: par de sobrados geminados de tijolo com sótão sob telhado de duas
    águas, jardim cercado na frente e quintais nos fundos. Um lado foi fechado com tábuas antes da partida; o
    outro ficou de porta aberta, mala largada no jardim e telhado cedendo."""
    c, rng = _lot(17, 19, 18, 7101, apron=2)
    st = TOWN_BRICK
    M = B(c, 0, 3, 16, 14, 2, st, rng)
    M.shell()
    M.windows(pattern="pairs", h=2, lintel=True)
    fill(c, 8, 1, M.wz1, 8, M.top - 1, M.wz2, st.wall)
    for z in (3, 14):
        fill(c, 8, 1, z, 8, M.top, z, st.pilaster)
    M.entrance("south", 5, 1)
    M.entrance("south", 12, 1)
    house_unit(c, M, 2, 7, rng, [["living"], ["bedroom", "bathroom"]], loot_at={1: (0, RES)})
    house_unit(c, M, 9, 14, rng, [["kitchen"], ["bathroom", "bedroom"]])
    back_door(c, M, 7)
    back_door(c, M, 14)
    gable_roof(c, M, "mcwroofs:deepslate", party=(8,))
    attic(c, M, 2, 7, rng, RES)
    attic(c, M, 9, 14, rng)
    sag_roof(c, M, rng, 10, 6, 13, 8)
    # lado oeste fechado com tábuas
    for x in range(2, 8):
        for y in (2, 3):
            if "window" in get(c, x, y, M.wz2) or "pane" in get(c, x, y, M.wz2):
                put(c, x, y, M.wz2, "minecraft:spruce_planks")
    # jardins da frente
    fence_run(c, 0, 16, 16, 16, gaps={(5, 16), (12, 16)})
    for x in (5, 12):
        path_line(c, x, 15, x, 15)
        gate(c, x, 16)
    for x in list(range(0, 5)) + list(range(6, 12)) + list(range(13, 17)):
        if rng.random() < 0.5:
            plant(c, x, 1, 15, rng.choice(FLOWERS_TEMPERATE))
    mailbox(c, 7, 15)
    mailbox(c, 10, 15)
    suitcase(c, 13, 15, rng)
    # quintais dos fundos, separados por cerca
    fence_run(c, 0, 0, 16, 0, "mcwfences:oak_hedge")
    fence_run(c, 8, 1, 8, 2)
    fence_run(c, 0, 1, 0, 2)
    fence_run(c, 16, 1, 16, 2)
    yard_crops(c, 2, 1, 5, 2, rng)
    put(c, 1, 1, 1, S("minecraft:composter", level=4))
    put(c, 10, 1, 1, S("refurbished_furniture:white_cooler", facing="south", open=True))
    put(c, 12, 1, 1, S("refurbished_furniture:black_grill", facing="south"))
    return lot_finish(c, rng, 0.55, overgrow=0.4)


def build_city_res_town_b() -> StructureCanvas:
    """17x20x19 — Sobrados Coloridos: dois sobrados modernos de três andares, desalinhados, com garagem,
    varandas, terraço na laje e casa de máquinas; o carro da família ficou na entrada com o porta-malas aberto."""
    c, rng = _lot(17, 19, 20, 7102, apron=2)
    A = B(c, 0, 4, 8, 15, 3, PASTEL_PINK, rng, relief=False)
    Bu = B(c, 8, 1, 16, 12, 3, PASTEL_BLUE, rng, relief=False)
    A.shell()
    Bu.shell()
    for b in (A, Bu):
        b.windows(sides=("south", "north"), pattern="pairs", h=2, floors=[1, 2])
    A.windows(sides=("west",), pattern="pairs", h=2)
    Bu.windows(sides=("east",), pattern="pairs", h=2)
    A.curtain_wall("south", 1, 3, floors=[0])
    A.curtain_wall("south", 5, 7, floors=[0])
    A.entrance("south", 4, 1)
    Bu.entrance("south", 10, 1)
    garage_door(c, Bu, 13, 3)
    balcony = {1: [(14, Bu.wz2)], 2: [(14, Bu.wz2)]}
    house_unit(c, A, 1, 7, rng, [["living"], ["bedroom", "bathroom"], ["bedroom", "office"]], loot_at={1: (0, RES)})
    house_unit(c, Bu, 9, 15, rng, [["garage"], ["living", "kitchen"], ["bedroom", "bedroom"]],
               loot_at={2: (1, RES)}, extra_doors=balcony)
    # varandas do sobrado azul
    for i in (1, 2):
        y = Bu.fy(i)
        for x in range(9, 16):
            for z in (13, 14):
                put(c, x, y, z, slab("minecraft:smooth_quartz_slab", "top"))
            put(c, x, y + 1, 14, S("minecraft:iron_bars"))
        for x in (9, 15):
            put(c, x, y + 1, 13, S("minecraft:iron_bars"))
        door(c, 14, y + 1, Bu.wz2, "mcwdoors:spruce_glass_door", "south")
        protect(c, (14, y + 1, 13), (14, y + 2, 13))
        put(c, 10, y + 1, 13, "minecraft:potted_azalea_bush")
    # lajes com terraço
    for b in (A, Bu):
        roof_kit(c, b, rng)
    t = A.top
    put(c, 4, t + 1, 11, S("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False))
    put(c, 3, t + 1, 11, S("refurbished_furniture:birch_chair", facing="east", tucked=False))
    put(c, 5, t + 1, 12, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    for x in (1, 7):
        put(c, x, t + 1, 13, "minecraft:potted_dead_bush")
    for x in range(10, 15):
        for z in (7, 8):
            put(c, x, Bu.top + 1, z, S("minecraft:daylight_detector", inverted=False))
    # frente: carro carregado na entrada da garagem
    path_line(c, 11, 13, 15, 16, PAVE_SQ)
    path_line(c, 10, 13, 10, 16)
    path_line(c, 4, 16, 4, 16)
    car(c, 13, G, 16, "north", rng.choice(CAR_COLORS), rng)
    put(c, 13, 2, 18, AIR)
    suitcase(c, 11, 15, rng)
    suitcase(c, 15, 14, rng) if is_air(c, 15, 1, 14) else None
    mailbox(c, 2, 16, wood="birch")
    for x in (1, 6, 7):
        put(c, x, 1, 16, "minecraft:potted_azalea_bush")
    fence_run(c, 0, 0, 7, 0)
    fence_run(c, 0, 1, 0, 3)
    for x in range(2, 7):
        if rng.random() < 0.6:
            plant(c, x, 1, 2, rng.choice(FLOWERS_TEMPERATE))
    return lot_finish(c, rng, 0.5, overgrow=0.35)


def build_city_res_house_a() -> StructureCanvas:
    """17x16x19 — Casa da Família Souza: sobrado branco com telhado de duas águas, sótão, garagem anexa com
    terraço, jardim de cerca branca, horta nos fundos e o carro abandonado na rampa."""
    c, rng = _lot(17, 19, 16, 7201, apron=2)
    st = HOUSE_WHITE
    M = B(c, 1, 2, 11, 13, 2, st, rng)
    M.shell()
    M.windows(pattern="pairs", h=2)
    W = B(c, 10, 5, 15, 12, 1, st.with_(wall="minecraft:light_gray_terracotta"), rng, relief=False)
    W.shell()
    W.windows(sides=("east",), pattern="pairs", h=1)
    join(c, M, W)
    M.entrance("south", 4, 1)
    garage_door(c, W, 13, 2, "mcwdoors:garage_gray_door", open_=True)
    jd = (M.wx2, 9)
    house_unit(c, M, 3, 9, rng, [["living", "kitchen"], ["bathroom", "bedroom"]],
               loot_at={1: (1, RES)}, extra_doors={0: [jd], 1: [jd]})
    back_door(c, M, 9)
    # garagem
    r = Room(c, W.wx1 + 1, W.wz1 + 1, W.wx2 - 1, W.wz2 - 1, 1, 3, doors=[(W.wx1, 9), (12, W.wz2), (13, W.wz2)],
             kind="garage", rng=random.Random(5), wood="oak", color="gray")
    furnish(r, st.light)
    # terraço sobre a garagem, com porta do quarto de cima
    y = W.top + 1
    fill(c, 11, y, 5, 15, y, 5, S("minecraft:stone_brick_wall"))
    fill(c, 15, y, 6, 15, y, 12, S("minecraft:stone_brick_wall"))
    fill(c, 11, y, 12, 14, y, 12, S("minecraft:stone_brick_wall"))
    fill(c, 11, y, 9, 11, y + 1, 9, AIR)
    door(c, M.wx2, y, 9, st.door, "east")
    protect(c, (11, y, 9), (11, y + 1, 9), (12, y, 9), (12, y + 1, 9))
    put(c, 13, y, 7, S("refurbished_furniture:oak_table", north=False, south=False, east=False, west=False))
    put(c, 13, y, 8, S("refurbished_furniture:oak_chair", facing="north", tucked=False))
    put(c, 14, y, 11, "minecraft:potted_dead_bush")
    gable_roof(c, M, "mcwroofs:brown_concrete")
    attic(c, M, 3, 9, rng, RES)
    # frente
    path_line(c, 11, 13, 15, 18, PAVE_SQ)
    path_line(c, 4, 14, 4, 15)
    fence_run(c, 0, 16, 10, 16, "mcwfences:birch_picket_fence", gaps={(4, 16)})
    gate(c, 4, 16)
    fence_run(c, 0, 14, 0, 15, "mcwfences:birch_picket_fence")
    mailbox(c, 9, 15)
    for x in (1, 2, 6, 7, 8):
        if rng.random() < 0.7:
            plant(c, x, 1, 15, rng.choice(FLOWERS_TEMPERATE))
    shrub(c, 2, 1, 14, rng)
    car(c, 13, G, 16, "north", rng.choice(CAR_COLORS), rng)
    suitcase(c, 11, 14, rng)
    # quintal: horta, varal e cerca
    fence_run(c, 0, 0, 16, 0, "mcwfences:birch_picket_fence")
    fence_run(c, 16, 1, 16, 12, "mcwfences:birch_picket_fence")
    yard_crops(c, 12, 1, 15, 3, rng)
    put(c, 11, 1, 1, S("minecraft:composter", level=6))
    for x in (2, 7):
        fill(c, x, 1, 1, x, 2, 1, S("minecraft:oak_fence"))
    put(c, 4, 1, 1, S("supplementaries:sack", open=True))
    return lot_finish(c, rng, 0.5, overgrow=0.45, trees=1)


def build_city_res_house_b() -> StructureCanvas:
    """17x16x19 — Casa de Vidro: casa moderna de dois andares com fachada envidraçada, terraço com painéis
    solares e casa de máquinas, piscina elevada tomada por algas e a garagem aberta com o carro meio carregado."""
    c, rng = _lot(17, 19, 16, 7202, apron=2)
    st = HOUSE_MODERN
    M = B(c, 1, 1, 12, 12, 2, st, rng)
    M.shell()
    M.curtain_wall("south", 0, 99, floors=[0])
    M.windows(sides=("east", "west", "north"), pattern="ribbon", h=2)
    M.windows(sides=("south",), pattern="pairs", h=2, floors=[1])
    M.entrance("south", 9, 1)
    house_unit(c, M, 3, 10, rng, [["kitchen", "living"], ["bedroom", "bedroom"]], loot_at={1: (0, RES)})
    back_door(c, M, 10)
    roof_kit(c, M, rng, spots=[(9, 3, 2, 2)])
    t = M.top
    for x in range(3, 9):
        for z in (8, 9):
            put(c, x, t + 1, z, S("minecraft:daylight_detector", inverted=False))
    put(c, 10, t + 1, 10, "minecraft:potted_azalea_bush")
    # piscina elevada, verde de algas
    ring(c, 13, 1, 2, 16, 10, "minecraft:smooth_quartz")
    fill(c, 14, 0, 3, 15, 0, 9, "minecraft:cyan_terracotta")
    fill(c, 14, 1, 3, 15, 1, 9, "minecraft:water")
    for z in (4, 7, 8):
        put(c, 14 + z % 2, 2, z, "minecraft:lily_pad")
    for z in (11, 12):
        put(c, 14, 1, z, S("another_furniture:birch_bench", back=True, facing="west", horizontal_1="single",
                           horizontal_2="single")) if z == 11 else None
    # garagem coberta (pérgola) com o carro
    for x, z in ((1, 13), (6, 13), (1, 16), (6, 16)):
        fill(c, x, 1, z, x, 3, z, S("minecraft:spruce_fence"))
    fill(c, 1, 4, 13, 6, 4, 16, slab("minecraft:spruce_slab"))
    path_line(c, 1, 13, 6, 18, PAVE_SQ)
    car(c, 3, G, 15, "east", rng.choice(CAR_COLORS), rng)
    suitcase(c, 7, 14, rng)
    path_line(c, 9, 13, 9, 18)
    fence_run(c, 10, 16, 16, 16, "mcwfences:oak_hedge")
    fence_run(c, 7, 16, 8, 16, "mcwfences:oak_hedge")
    fence_run(c, 0, 0, 16, 0, "mcwfences:oak_hedge")
    for x, z in ((11, 14), (15, 14)):
        shrub(c, x, 1, z, rng)
    mailbox(c, 8, 15, wood="birch")
    return lot_finish(c, rng, 0.5, overgrow=0.45)


def sos_roof(c, x, y, z, block="minecraft:red_concrete"):
    """'SOS' pintado na laje (lido do norte), 11 x 5."""
    letters = (["###", "#..", "###", "..#", "###"], ["###", "#.#", "#.#", "#.#", "###"],
               ["###", "#..", "###", "..#", "###"])
    for k, glyph in enumerate(letters):
        for dz, row in enumerate(glyph):
            for dx, ch in enumerate(row):
                if ch == "#":
                    put(c, x + k * 4 + dx, y, z + dz, block)


def build_city_res_apt_a() -> StructureCanvas:
    """17x28x19 — Edifício Primavera: prédio de apartamentos de cinco andares em terracota amarela, saguão com
    caixas de correio, escada até a laje, caixa-d'água e um SOS pintado no terraço por quem esperou o resgate."""
    c, rng = _lot(17, 19, 28, 7301, apron=2)
    st = APT_PASTEL
    M = B(c, 1, 1, 15, 14, 5, st, rng)
    M.shell()
    M.windows(pattern="pairs", h=2, lintel=True)
    M.entrance("south", 8, 2)
    used = core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)

    def hall(r):
        furnish(r, st.light)
        for x in range(r.x1, r.x1 + 3):
            if r.free(x, r.z1 + 1) and is_air(c, x, r.y + 1, r.z1):
                put(c, x, r.y + 1, r.z1, S("refurbished_furniture:birch_mail_box", enabled=False, facing="south"))
    lobby_floor(c, M, rng, used, 4, ["storage", "bathroom", "storage"], front=hall)
    apartments(c, M, rng, used, range(1, M.floors), loot_floors=(2, 4))
    # a parede do fundo do saguão cruza a escada (plan_corridor limpa a coluna): refaz os lances
    core(c, M, M.wx1 + 1, M.wz1 + 1, roof=True)
    roof_kit(c, M, rng, tank_at=(12, 4))
    sos_roof(c, 3, M.top, 7)
    put(c, 13, M.top + 1, 12, S("supplementaries:sack", open=True))
    # frente: mureta, bicicletário e canteiros
    for x in range(17):
        if x not in (7, 8, 9):
            put(c, x, 1, 16, S("minecraft:stone_brick_wall"))
    path_line(c, 7, 15, 9, 16, PAVE_SQ)
    planter_row(c, 1, 15, 5, 15, rng)
    planter_row(c, 11, 15, 15, 15, rng)
    fence_run(c, 0, 0, 16, 0, "mcwfences:oak_hedge")
    return lot_finish(c, rng, 0.5, overgrow=0.35)


def build_city_res_apt_b() -> StructureCanvas:
    """17x22x19 — Conjunto Ipê: bloco de quatro andares de tijolo com torre de escada lateral que leva à laje,
    canto noroeste desabado e a entrada interditada pela Defesa Civil."""
    c, rng = _lot(17, 19, 22, 7302, apron=2)
    st = APT_BRICK
    M = B(c, 1, 1, 12, 13, 4, st, rng)
    M.shell()
    M.windows(pattern="pairs", h=2, lintel=True)
    T = B(c, 11, 4, 16, 12, 5, st.with_(wall="minecraft:mud_bricks", accent="minecraft:bricks"), rng, relief=False)
    T.shell()
    T.windows(sides=("east",), pattern="pairs", h=2)
    join(c, M, T, at=6)
    M.entrance("south", 6, 1)
    fit(c, M, rng, ["storage", "living", "workshop", "bathroom"], [0], cw=1, room_len=4)
    apartments(c, M, rng, set(), range(1, M.floors), loot_floors=(1, 3))
    M.flat_roof(parapet=True, details=False)
    fill(c, 11, M.top + 1, 4, 11, T.top - 1, 12, T.style.wall)
    T.stair_core(12, 5, "z", floors=T.floors)
    y = M.top + 1
    door(c, 11, y, 10, st.door, "west")
    protect(c, (10, y, 10), (10, y + 1, 10), (12, y, 10), (12, y + 1, 10))
    put(c, 15, y, 11, lantern(False))
    T.flat_roof(parapet=True, details=False)
    water_tank(c, 4, M.top + 1, 7, rng)
    hvac(c, 8, M.top + 1, 4, 2, 2, rng)
    collapse(c, rng, 1, 1, 6, 6, M.fy(3), M.top + 2)
    # Defesa Civil: entrada interditada
    for x in (3, 4, 8, 9):
        put(c, x, 1, 15, S("tfmg:concrete_wall"))
    for x in range(2, 11):
        if is_air(c, x, 2, 15) and x not in (5, 6, 7):
            put(c, x, 2, 15, S("tfmg:yellow_caution_block", facing="north")) if x in (3, 4, 8, 9) else None
    path_line(c, 5, 14, 7, 18, PAVE_SQ)
    fence_run(c, 0, 16, 16, 16, gaps={(5, 16), (6, 16), (7, 16), (8, 16)})
    fence_run(c, 0, 0, 16, 0)
    af_bench(c, 13, 14, "south", 3, dx=1)
    return lot_finish(c, rng, 0.6, overgrow=0.4)


def build_city_res_playground() -> StructureCanvas:
    """17x10x19 — Pracinha do bairro: balanços, escorregador, caixa de areia, gangorra e cama elástica,
    cercados por cerca baixa; uma barraca de triagem da evacuação ficou montada no canto."""
    c, rng = _lot(17, 19, 10, 7401, apron=2)
    fence_run(c, 0, 0, 16, 0)
    fence_run(c, 0, 1, 0, 16)
    fence_run(c, 16, 1, 16, 16)
    fence_run(c, 1, 16, 15, 16, gaps={(7, 16), (8, 16), (9, 16)})
    path_line(c, 7, 13, 9, 16, "mcwpaths:cobblestone_clover_paving")
    path_line(c, 2, 12, 15, 13, "mcwpaths:cobblestone_clover_paving")
    # balanços
    for x in (2, 8):
        fill(c, x, 1, 3, x, 3, 3, S("minecraft:dark_oak_fence"))
    fill(c, 2, 4, 3, 8, 4, 3, S("minecraft:stripped_dark_oak_log", axis="x"))
    for x in (4, 6):
        put(c, x, 3, 3, S("minecraft:chain", axis="y"))
        put(c, x, 2, 3, slab("minecraft:dark_oak_slab"))
    # escorregador
    fill(c, 12, 1, 2, 13, 2, 3, "minecraft:red_concrete")
    fill(c, 12, 3, 2, 13, 3, 3, "minecraft:yellow_concrete")
    fill(c, 12, 4, 2, 13, 4, 2, S("minecraft:iron_bars"))
    for y in range(1, 4):
        put(c, 11, y, 3, S("minecraft:ladder", facing="west"))
    for k, y in enumerate((3, 2, 1)):
        for x in (12, 13):
            put(c, x, y, 4 + k, stair("minecraft:quartz_stairs", "north"))
    # caixa de areia
    for x in range(2, 7):
        for z in range(6, 10):
            if x in (2, 6) or z in (6, 9):
                put(c, x, 1, z, slab("minecraft:spruce_slab"))
            else:
                put(c, x, 0, z, "minecraft:sand")
    put(c, 4, 1, 7, "minecraft:decorated_pot")
    # gangorra e cama elástica
    put(c, 10, 1, 8, S("minecraft:oak_fence"))
    fill(c, 8, 2, 8, 12, 2, 8, slab("minecraft:oak_slab"))
    put(c, 14, 1, 8, S("refurbished_furniture:red_trampoline", shape="default"))
    # barraca de triagem com o que sobrou da distribuição
    for x in range(11, 16):
        put(c, x, 3, 14, "minecraft:white_wool")
        put(c, x, 3, 15, "minecraft:white_wool")
    for x in (11, 15):
        fill(c, x, 1, 15, x, 2, 15, S("minecraft:oak_fence"))
    put(c, 13, 4, 14, "minecraft:red_wool")
    loot(c, 13, 1, 15, "p12_city_evac", facing="north", barrel=True)
    put(c, 12, 1, 15, S("supplementaries:sack", open=True))
    put(c, 14, 1, 15, S("refurbished_furniture:white_cooler", facing="north", open=True))
    af_bench(c, 1, 11, "east", 1)
    af_bench(c, 3, 14, "north", 3, dx=1)
    for x, z in ((14, 11), (1, 1)):
        tree(c, x, 1, z, rng.choice(["oak", "birch"]), rng, h=5)
    street_lamp(c, 6, G, 15)
    return lot_finish(c, rng, 0.55, overgrow=0.5)


def build_city_lot_strip() -> StructureCanvas:
    """17x6x5 — Faixa de canteiro entre lotes: cerca viva, banco, lixeira tombada e poste apagado."""
    c, rng = _lot(17, 5, 6, 5002, apron=2)
    fence_run(c, 0, 0, 16, 0, "mcwfences:oak_hedge")
    for x in range(1, 16):
        if rng.random() < 0.5:
            plant(c, x, 1, 1, rng.choice(FLOWERS_TEMPERATE))
    af_bench(c, 3, 2, "south", 2, dx=1)
    bin_(c, 12, 2, "south", rng)
    debris(c, rng, 0, 1, 16, 4, 2)
    return finish(c)


def build_city_lot_vacant() -> StructureCanvas:
    """17x8x9 — Terreno baldio cercado com mato alto e entulho (encaixe de reserva)."""
    c, rng = _lot(17, 9, 8, 5001)
    for x in range(17):
        put(c, x, 1, 0, S("mcwfences:oak_picket_fence"))
    overgrow_ground(c, 0, 0, 16, 6, G, rng, 0.6, trees=1)
    debris(c, rng, 0, 0, 16, 6, 4)
    return finish(c)


EXTRA_LOOT: dict[str, dict] = {
    # Bagagem e porta-malas largados no engarrafamento da evacuação.
    "p12_city_evac": {"type": "minecraft:chest", "pools": [
        _lpool(2, 4, [
            ("minecraft:bread", 20, 2, 5),
            ("minecraft:cooked_beef", 12, 1, 3),
            ("minecraft:apple", 14, 2, 4),
            ("minecraft:dried_kelp", 10, 3, 8),
            ("minecraft:map", 10, 1, 1),
            ("minecraft:compass", 6, 1, 1),
            ("minecraft:torch", 14, 4, 10),
            ("minecraft:leather", 10, 1, 3),
            ("minecraft:white_wool", 10, 1, 3),
            ("minecraft:book", 8, 1, 2),
        ]),
    ]},
    # Cofre do banco no subsolo: o ponto mais protegido da cidade.
    "p12_city_vault": {"type": "minecraft:chest", "pools": [
        _lpool(4, 6, [
            ("minecraft:gold_ingot", 22, 2, 6),
            ("minecraft:gold_nugget", 20, 6, 16),
            ("minecraft:emerald", 18, 2, 6),
            ("minecraft:iron_ingot", 14, 3, 8),
            ("create:brass_ingot", 12, 2, 5),
            ("minecraft:paper", 12, 6, 16),
            ("minecraft:diamond", 4, 1, 2),
        ]),
        _lbonus([("ascension:ancient_telemetry_chip", 40), ("minecraft:name_tag", 20), (None, 40)]),
    ]},
    # Laje da torre mais alta: kit do último técnico que ficou na antena.
    "p12_city_rooftop": {"type": "minecraft:chest", "pools": [
        _lpool(3, 5, [
            ("minecraft:spyglass", 8, 1, 1),
            ("create:electron_tube", 14, 1, 3),
            ("create:brass_sheet", 14, 2, 5),
            ("create:andesite_alloy", 18, 3, 8),
            ("immersiveengineering:wirecoil_copper", 12, 2, 6),
            ("immersiveengineering:component_electronic", 10, 1, 2),
            ("minecraft:redstone", 16, 4, 10),
            ("minecraft:map", 8, 1, 2),
            ("minecraft:golden_carrot", 10, 2, 5),
        ]),
        _lbonus([("ascension:ancient_telemetry_chip", 45), ("create:precision_mechanism", 15), (None, 40)]),
    ]},
    # Arsenal da delegacia.
    "p12_city_armory": {"type": "minecraft:chest", "pools": [
        _lpool(3, 5, [
            ("minecraft:arrow", 18, 6, 16),
            ("minecraft:crossbow", 8, 1, 1),
            ("minecraft:iron_sword", 8, 1, 1),
            ("minecraft:shield", 8, 1, 1),
            ("minecraft:iron_helmet", 6, 1, 1),
            ("minecraft:iron_chestplate", 4, 1, 1),
            ("minecraft:chainmail_chestplate", 6, 1, 1),
            ("minecraft:iron_ingot", 14, 2, 5),
            ("minecraft:lead", 10, 1, 2),
            ("minecraft:cooked_beef", 12, 2, 4),
        ]),
    ]},
}


def _el(name, w, fn):
    return (name, w, fn)


CITY_SPECS: list[dict] = [
    {
        "id": "abandoned_modern_city",
        "category": "urbano",
        "title": "Cidade Moderna Abandonada",
        "biomes": URBAN_FLAT_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -(G + 1),
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 9,
        "max_distance_from_center": 104,
        "ignore_waterlogging": False,
        "spacing": 84,
        "separation": 38,
        "salt": 120101,
        "loot_table": "ascension:chests/p12_city_plaza",
        "additional_loot_tables": [f"ascension:chests/p12_city_{k}" for k in (
            "residential", "commercial", "hospital", "school", "admin", "substation",
            "evac", "vault", "rooftop", "armory")],
        "elements": [
            ("city_plaza", 1, build_city_plaza),
        ],
        "extra_pools": {
            "city_av_dt": {"fallback": "ascension:city_term_av", "elements": [
                ("city_av_dt_a", 3, build_city_av_dt_a),
                ("city_av_dt_jam", 3, build_city_av_dt_jam),
                ("city_av_dt_access", 2, build_city_av_dt_access)]},
            "city_x_dt": {"fallback": "ascension:city_term_av", "elements": [
                ("city_x_av_st", 1, build_city_x_av_st)]},
            "city_av_mx": {"fallback": "ascension:city_term_av", "elements": [
                ("city_av_mx_a", 2, build_city_av_mx_a),
                ("city_av_mx_jam", 2, build_city_av_mx_jam),
                ("city_av_mx_sink", 1, build_city_av_mx_sink)]},
            "city_taper": {"fallback": "ascension:city_term_av", "elements": [
                ("city_taper", 1, build_city_taper)]},
            "city_st_mx": {"fallback": "ascension:city_term_st", "elements": [
                ("city_st_mx_a", 2, build_city_st_mx_a),
                ("city_st_mx_b", 1, build_city_st_mx_b)]},
            "city_x_st": {"fallback": "ascension:city_term_st", "elements": [
                ("city_x_st", 2, build_city_x_st),
                ("city_t_st", 2, build_city_t_st)]},
            "city_st_res": {"fallback": "ascension:city_term_st", "elements": [
                ("city_st_res_a", 2, build_city_st_res_a),
                ("city_st_res_b", 2, build_city_st_res_b)]},
            "city_res_next": {"fallback": "ascension:city_term_st", "elements": [
                ("city_st_res_end", 2, build_city_st_res_end),
                ("city_x_res", 1, build_city_x_res),
                ("city_term_culdesac", 3, build_city_term_culdesac),
                ("city_term_pocket", 1, build_city_term_pocket)]},
            "city_res_tail": {"fallback": "ascension:city_term_st", "elements": [
                ("city_st_res_end", 1, build_city_st_res_end)]},
            "city_term_av": {"fallback": "minecraft:empty", "elements": [
                ("city_term_av", 2, build_city_term_av),
                ("city_term_av_rubble", 1, build_city_term_av_rubble)]},
            "city_term_st": {"fallback": "minecraft:empty", "elements": [
                ("city_term_st", 2, build_city_term_st),
                ("city_term_culdesac", 1, build_city_term_culdesac),
                ("city_term_pocket", 1, build_city_term_pocket),
                ("city_term_stub", 1, build_city_term_stub)]},
            "city_lots_dt": {"fallback": "ascension:city_lots_filler", "elements": [
                ("city_dt_tower_a", 2, build_city_dt_tower_a),
                ("city_dt_tower_b", 2, build_city_dt_tower_b),
                ("city_dt_bank", 2, build_city_dt_bank),
                ("city_dt_admin", 2, build_city_dt_admin),
                ("city_dt_hotel_a", 2, build_city_dt_hotel_a),
                ("city_dt_hotel_b", 2, build_city_dt_hotel_b),
                ("city_dt_store_a", 2, build_city_dt_store_a),
                ("city_dt_gallery", 2, build_city_dt_gallery)]},
            "city_lots_mx": {"fallback": "ascension:city_lots_filler", "elements": [
                ("city_mx_shops_a", 3, build_city_mx_shops_a),
                ("city_mx_shops_b", 3, build_city_mx_shops_b),
                ("city_mx_clinic_a", 2, build_city_mx_clinic_a),
                ("city_mx_clinic_b", 1, build_city_mx_clinic_b),
                ("city_mx_school_a", 2, build_city_mx_school_a),
                ("city_mx_school_b", 1, build_city_mx_school_b),
                ("city_mx_police", 2, build_city_mx_police),
                ("city_mx_fire", 1, build_city_mx_fire),
                ("city_mx_parking", 1, build_city_mx_parking),
                ("city_mx_gas", 1, build_city_mx_gas),
                ("city_mx_substation", 1, build_city_mx_substation),
                ("city_mx_park", 2, build_city_mx_park),
                ("city_mx_court", 1, build_city_mx_court)]},
            "city_lots_res": {"fallback": "ascension:city_lots_filler", "elements": [
                ("city_res_town_a", 3, build_city_res_town_a),
                ("city_res_town_b", 2, build_city_res_town_b),
                ("city_res_house_a", 3, build_city_res_house_a),
                ("city_res_house_b", 2, build_city_res_house_b),
                ("city_res_apt_a", 2, build_city_res_apt_a),
                ("city_res_apt_b", 1, build_city_res_apt_b),
                ("city_res_playground", 1, build_city_res_playground),
                ("city_lot_vacant", 1, build_city_lot_vacant)]},
            "city_lots_filler": {"fallback": "minecraft:empty", "elements": [
                ("city_lot_vacant", 2, build_city_lot_vacant),
                ("city_lot_strip", 1, build_city_lot_strip)]},
            # peças subterrâneas (penduradas por jigsaw vertical)
            "city_sewer_25": {"fallback": "minecraft:empty", "elements": [("city_sewer_25", 1, build_city_sewer_25)]},
            "city_sewer_25m": {"fallback": "minecraft:empty", "elements": [("city_sewer_25m", 1, build_city_sewer_25m)]},
            "city_sewer_11": {"fallback": "minecraft:empty", "elements": [("city_sewer_11", 1, build_city_sewer_11)]},
            "city_sewer_x_av": {"fallback": "minecraft:empty", "elements": [("city_sewer_x_av", 1, build_city_sewer_x_av)]},
            "city_sewer_cap13": {"fallback": "minecraft:empty", "elements": [("city_sewer_cap13", 1, build_city_sewer_cap13)]},
            "city_sewer_sink": {"fallback": "minecraft:empty", "elements": [("city_sewer_sink", 1, build_city_sewer_sink)]},
            "city_vault": {"fallback": "minecraft:empty", "elements": [("city_vault", 1, build_city_vault)]},
            "city_sewer_plaza": {"fallback": "minecraft:empty", "elements": [("city_sewer_plaza", 1, build_city_sewer_plaza)]},
        },
    },
]
