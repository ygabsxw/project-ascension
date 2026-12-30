"""Achados pequenos com veículos: aeronave pousada, comboio parado e parada de trem. Tudo recolhido, sem vítimas."""
from __future__ import annotations

import math
import random

from structures_p19 import veiculos_ar, veiculos_caminhao, veiculos_rotor, veiculos_terra, veiculos_vagao
from structures_p19.terra_util import *
from structures_p19.veiculos_nucleo import V, painted

FENCE, BARS, FRAME = "minecraft:spruce_fence", "minecraft:iron_bars", "create:andesite_casing"
LOG, DIRT = "minecraft:spruce_log", "minecraft:coarse_dirt"
SIDES = ("north", "east", "south", "west")


def turned(state, q):
    """Gira o estado q quartos de volta no sentido horário."""
    name, props = k.as_state(state)
    p = dict(props)
    for _ in range(q % 4):
        n = dict(p)
        for a in ("facing", "heading"):
            if p.get(a) in CW:
                n[a] = CW[p[a]]
        if p.get("axis") in ("x", "z"):
            n["axis"] = "z" if p["axis"] == "x" else "x"
        if p.get("shape") in ("zo", "xo"):
            n["shape"] = "xo" if p["shape"] == "zo" else "zo"
        for d in SIDES:
            if d in p:
                n[CW[d]] = p[d]
        p = n
    return name, p


def stamp(c, v, x, y, z, q=0, keep=(), lose=None, swap=None, lean=None):
    """Põe um veículo na cena com o eixo em x e o z=0 dele em z. keep: equipamentos que ficam de verdade.
    lose(dx, y, dz) tira blocos; swap(nome, dx, y, dz) troca; lean(dx, dz) desloca em altura."""
    gear = v.c.equipment
    for (a, h, b), (name, props, _) in sorted(v.c.blocks.items()):
        dx = a - v.cx
        if name == AIR or lose and lose(dx, h, b):
            continue
        real = name in gear and any(w in name for w in keep)
        if name in gear and not real:
            name, props = (FRAME, {}) if name.endswith(("wheel_mount", "fluid_tank", "shaft", "_bearing")) else (AIR, {})
        if name == AIR:
            continue
        if swap:
            new = swap(name, dx, h, b)
            if new is None:
                continue
            if new != name:
                name, props = k.as_state(new)
        p, r = dx, b
        for _ in range(q % 4):
            p, r = -r, p
        pos = (x + p, y + h + (lean(dx, b) if lean else 0), z + r)
        name, props = turned((name, dict(props)), q)
        if real:
            eq(c, *pos, name, **{m: str(w).lower() for m, w in props.items()})
        else:
            k.put(c, *pos, (name, props))


def soil(c, g, seed, blobs, tops, under="minecraft:dirt"):
    """Chão só onde a cena precisa: união de elipses (x, z, rx, rz) de borda irregular."""
    cols = set()
    for x in range(c.sx):
        for z in range(c.sz):
            m = min(((x - a) / rx) ** 2 + ((z - b) / rz) ** 2 for a, b, rx, rz in blobs)
            if m > .72 + noise(seed, x, z, 3.5) * .55:
                continue
            cols.add((x, z))
            n = noise(seed + 7, x, z, 3.2)
            k.put(c, x, g, z, next(b for b, lim in tops if n <= lim))
            if .3 < m < .85:                                      # só a borda: por dentro fica o solo do mundo
                k.put(c, x, g - 1, z, under)
    return cols


def flora(c, cols, g, rng, plants, chance):
    for x, z in sorted(cols):
        if rng.random() < chance and k.get(c, x, g, z) in ("minecraft:grass_block", "minecraft:podzol", DIRT, "minecraft:moss_block") and k.is_air(c, x, g + 1, z):
            k.put(c, x, g + 1, z, rng.choice(plants), keep=True)


def moss(c, rng, chance, y1, box=None):
    """Musgo e folhas secas sobre superfícies cheias a céu aberto."""
    for x in range(c.sx):
        for z in range(c.sz):
            for y in range(c.sy - 2, y1, -1):
                b = k.get(c, x, y, z)
                if b != AIR:
                    if k.full_block(b) and noise(41, x, z, 3) > .5 and rng.random() < chance:
                        k.put(c, x, y + 1, z, "minecraft:moss_carpet", keep=True)
                    break


def tent(c, x, y, z, n, color, axis="z"):
    """Barraca de lona em A, aberta na frente, com saco de dormir em tapete."""
    for i in range(n):
        for a, h in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):
            p = (x + a, z + i) if axis == "z" else (x + i, z + a)
            k.put(c, p[0], y + h, p[1], f"minecraft:{color}_wool")
        for a in (-1, 0, 1):
            p = (x + a, z + i) if axis == "z" else (x + i, z + a)
            if i:
                k.put(c, p[0], y, p[1], f"minecraft:{'brown' if a else 'light_gray'}_carpet")
    p = (x, z + n - 1) if axis == "z" else (x + n - 1, z)
    k.put(c, p[0], y + 1, p[1], f"minecraft:{color}_wool"), k.put(c, p[0], y, p[1], "minecraft:barrel")


def fire(c, x, y, z, seats=("north", "east")):
    k.put(c, x, y, z, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
    for s in seats:
        dx, dz = VEC[s]
        ax = "x" if dz else "z"
        for t in (-1, 0, 1):
            k.put(c, x + dx * 2 + (t if dz else 0), y, z + dz * 2 + (t if dx else 0), S("minecraft:stripped_spruce_log", axis=ax))


def wreck_log(c, x, y, z, n, axis, log=LOG):
    for i in range(n):
        k.put(c, x + (i if axis == "x" else 0), y, z + (i if axis == "z" else 0), S(log, axis=axis))


# ------------------------------------------------------------------ 1. aeronaves

AIR_ID = "p19_small_downed_aircraft"
AIR_LOOT = {AIR_ID: table((2, [("simulated:altitude_sensor", 2), ("create:andesite_alloy", 5), ("minecraft:leather", 4), ("create:propeller", 3), ("minecraft:spyglass", 1)]),
                          (2, [("minecraft:bread", 4), ("minecraft:map", 2), ("minecraft:string", 4), ("minecraft:coal", 4)]))}
AIR_KW = dict(category="aviação", organization="Aether Institute", era=3, recovery="Motor e instrumentos saem com picareta ou Wrench, vazios. O resto é madeira, vela e lona comum.", validation="visual")
AIR_NOTE = ["A tripulação saiu a pé e levou o que podia: não há ninguém no local.", "Motor e painel são reais e estão desligados. A aeronave não voa: faltam peças e cola."]
WOODS = ["minecraft:taiga", "minecraft:old_growth_pine_taiga", "minecraft:old_growth_spruce_taiga", "minecraft:forest", "minecraft:birch_forest", "minecraft:dark_forest", "minecraft:swamp", "minecraft:windswept_forest"]
FOREST = [("minecraft:podzol", .28), ("minecraft:grass_block", .74), (DIRT, 2)]
PLANTS = ["minecraft:fern", "minecraft:short_grass", "minecraft:short_grass", "minecraft:brown_mushroom"]


@natural(AIR_ID, title="Aeronave pousada de emergência", function="Avião de mato de barriga no chão, com abrigo e recado de pedras", biomes=WOODS,
         placement=place("land", 1, 40, 1, 40), loot=AIR_LOOT, pool=[(AIR_ID, 1), (AIR_ID + "_b", 1), (AIR_ID + "_c", 1)], manual=AIR_NOTE,
         floors=[("Avião e abrigo", 1, 6, 4)], **AIR_KW)
def bush_landing():
    rng = random.Random(1911)
    c = canvas(29, 13, 25)
    cols = soil(c, 1, 5, [(15, 12, 14, 6), (9, 12, 7, 12)], FOREST)
    for x in range(12, 29):                                       # sulco do pouso
        for z in range(11, 14):
            if (x, z) in cols:
                k.put(c, x, 1, z, DIRT if (x + z) % 4 else "minecraft:rooted_dirt")
    v = veiculos_ar.bush_plane()
    torn = lambda dx, y, z: y == 0 or y == 1 or z == 19 and y < 4 or dx < -8 and y > 5 or (y == 7 and dx in (5, 6, -4) and z in (10, 11)) or dx == 7 and y == 7 and z == 7
    # nariz a oeste, trem recolhido na queda, asa sul quebrada
    stamp(c, v, 5, 0, 12, 3, ("portable_engine", "steering_wheel", "altitude_sensor", "throttle"), torn, lean=lambda dx, z: 0 if z < 14 else 1 if z < 20 else 1)
    for x, z, h in ((5, 11, 1), (5, 12, 2), (5, 13, 1), (4, 12, 1), (6, 14, 1), (6, 10, 1)):   # terra empurrada pelo nariz
        for y in range(2, 2 + h):
            k.put(c, x, y, z, DIRT, keep=True)
    for i in range(4):                                            # ponta de asa caída, apoiada num toco
        for d in range(3):
            k.put(c, 17 + i, 2 + (i > 2), 4 + d - (1 if i > 1 else 0), st("simulated:white_symmetric_sail" if i > 2 else "simulated:yellow_symmetric_sail", axis="y"))
    k.put(c, 20, 2, 4, LOG)
    for x, z in ((22, 8), (25, 15), (20, 16)):
        k.put(c, x, 2, z, LOG)
    wreck_log(c, 21, 2, 18, 5, "x"), k.put(c, 26, 2, 18, "minecraft:spruce_leaves", keep=True)
    # abrigo de galhos com lona, ao norte
    for x in range(6, 11):
        for j, h in enumerate((4, 3, 2)):
            k.put(c, x, h, 2 + j - 0, "minecraft:light_gray_wool" if x % 4 else "minecraft:spruce_leaves")
    for x in (6, 10):
        k.fill(c, x, 2, 1, x, 4, 1, FENCE), k.fill(c, x, 2, 2, x, 3, 2, FENCE)
    chest(c, 8, 2, 1, AIR_ID, "north"), k.put(c, 7, 2, 2, "minecraft:brown_carpet"), k.put(c, 8, 2, 2, "minecraft:brown_carpet"), k.put(c, 9, 2, 2, "minecraft:barrel")
    fire(c, 13, 2, 3, ("east",))
    for x, z in ((2, 18), (3, 18), (4, 18), (5, 18), (6, 18), (4, 17), (3, 17), (3, 19), (4, 19)):   # seta de pedras: por onde foram
        if (x, z) in cols:
            k.put(c, x, 2, z, "minecraft:cobblestone_slab")
    k.tree(c, 23, 2, 21, "spruce", rng, 9) if (23, 21) in cols else k.tree(c, 11, 2, 21, "spruce", rng, 9)
    flora(c, cols, 1, rng, PLANTS, .22), moss(c, rng, .3, 5)
    return k.finish(c)


@piece(AIR_ID + "_b", title="Helicóptero na clareira", function="Helicóptero amarrado em pátio de toras, com lona e tambores", biomes=(), manual=AIR_NOTE[:1] + ["O helicóptero foi deixado amarrado, sem duas pás. Rotor e cauda são cenário."],
       floors=[("Clareira e cabine", 1, 6, 4)], **AIR_KW)
def heli_clearing():
    rng = random.Random(1912)
    c = canvas(25, 14, 29)
    cols = soil(c, 1, 6, [(12, 13, 12, 12), (12, 20, 8, 9)], FOREST)
    for x in range(8, 17):                                        # pátio de toras com H claro
        for z in range(5, 18):
            k.put(c, x, 1, z, S("minecraft:stripped_spruce_log", axis="x") if (x, z) not in {(a, b) for a in (10, 14) for b in range(8, 15)} | {(a, 11) for a in range(10, 15)} else "minecraft:white_concrete")
    v = veiculos_rotor.utility_helicopter()
    stamp(c, v, 12, 2, 1, 0, ("portable_engine", "steering_wheel", "altitude_sensor", "rope_winch"),
          lambda dx, y, z: y == 10 and (dx > 2 or z > 14 and abs(dx) < 2),
          lambda n, dx, y, z: "minecraft:brown_wool" if "painted" in n and y in (7, 8) and z > 11 else n)
    for x, z in ((4, 3), (20, 3), (4, 12), (20, 12)):              # estacas e cordas de amarração
        k.put(c, x, 2, z, FENCE) if (x, z) in cols else None
    for i in range(7):                                            # as duas pás desmontadas, sobre calços
        for x in (20, 22):
            k.put(c, x, 2, 9 + i, "minecraft:yellow_wool" if i == 6 else "minecraft:white_wool") if (x, 9 + i) in cols else None
    for z in (6, 15):
        for s in (-1, 1):
            k.fill(c, 12 + s * 3, 2, z, 12 + s * 3, 3, z, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
    pad = [(19, 8), (19, 9), (20, 8), (18, 8)]                     # tambores de combustível e bancada
    for i, (x, z) in enumerate(pad):
        k.put(c, x, 2, z, "minecraft:red_concrete" if i % 2 else "immersiveengineering:sheetmetal_colored_orange"), k.put(c, x, 3, z, "minecraft:smooth_stone_slab") if i < 3 else None
    chest(c, 19, 2, 11, AIR_ID, "west"), k.put(c, 19, 2, 12, "minecraft:crafting_table"), k.put(c, 19, 2, 13, "minecraft:barrel")
    k.fill(c, 5, 2, 6, 5, 7, 6, FENCE)                            # biruta
    for i, col in enumerate(("orange", "white", "orange")):
        k.put(c, 4 - i, 7, 6, f"minecraft:{col}_wool")
    tent(c, 5, 2, 17, 4, "green"), fire(c, 5, 2, 13, ("west",))
    for x, z in ((21, 17), (18, 21), (3, 9), (21, 6), (7, 23), (17, 3)):   # tocos do desmate
        if (x, z) in cols:
            k.put(c, x, 2, z, LOG)
    wreck_log(c, 18, 2, 19, 4, "x")
    flora(c, cols, 1, rng, PLANTS, .2)
    return k.finish(c)


@piece(AIR_ID + "_c", title="Planador preso nas árvores", function="Planador pousado sobre copas de abeto, com escada até o chão", biomes=(), manual=AIR_NOTE[:1] + ["A escada do tronco leva à cabine. O piloto desceu por ela e deixou a mochila junto ao pé da árvore."],
       floors=[("Chão da mata", 1, 5, 4), ("Planador", 7, 11, 10)], **AIR_KW)
def tree_glider():
    rng = random.Random(1913)
    c = canvas(27, 17, 23)
    cols = soil(c, 1, 8, [(13, 11, 12, 9)], FOREST)
    for x, z, h in ((6, 9, 9), (20, 10, 10), (14, 17, 8), (24, 13, 7), (3, 13, 6)):
        k.tree(c, x, 2, z, "spruce", rng, h)
    # planador: casco em gota, asa longa e cauda em T
    v = V(13, 8, 20)
    for z in range(1, 18):
        v.put(0, 2, z, painted("white").st("south", "bottom") if z == 1 else painted("white"))
    v.fill(1, 2, 2, 1, 2, 6, painted("white")), v.fill(0, 1, 2, 0, 1, 7, painted("red")), v.fill(1, 3, 3, 1, 3, 6, painted("white").sl())
    v.fill(0, 3, 7, 0, 3, 9, painted("white")), v.put(0, 3, 2, "minecraft:glass"), v.put(0, 3, 3, AIR), v.put(0, 3, 5, "minecraft:glass_pane"), v.put(0, 4, 6, "minecraft:glass_pane")
    v.seat(0, 3, 4, "red"), v.put(0, 3, 6, "minecraft:barrel")
    v.eq(0, 3, 3, "simulated:steering_wheel", facing="south", on_floor="true")
    veiculos_ar.wing(v, 4, 7, 3, 11, "white", tip="red")
    veiculos_ar.fin(v, 0, 3, 15, 4, 3, "white", .3, tip="red"), veiculos_ar.wing(v, 6, 16, 2, 3, "white", tip="red")
    stamp(c, v, 13, 6, 2, 0, ("steering_wheel",), lambda dx, y, z: y == 4 and (dx in (-10, 5) and z == 9 or dx < -10),
          lean=lambda dx, z: 1 if dx > 4 and z < 14 else -1 if dx < -7 else 0)
    eq(c, 14, 9, 5, "simulated:altitude_sensor", face="floor", facing="south")
    for y in range(2, 10):                                       # pinheiro sob a cabine, com escada
        k.put(c, 13, y, 9, S(LOG, axis="y")) if y < 7 else None
        k.put(c, 15, y, 7, S("minecraft:stripped_spruce_log", axis="y")) if y < 9 else None
        k.put(c, 15, y, 6, S("minecraft:ladder", facing="north", waterlogged=False)) if y < 9 else None
    for x, y, z in ((11, 6, 9), (12, 6, 10), (14, 6, 10), (12, 5, 8), (11, 6, 8), (13, 5, 10), (16, 7, 8), (16, 6, 7), (14, 6, 9)):
        k.put(c, x, y, z, k.leaves("minecraft:spruce_leaves"), keep=True)
    # pé da árvore: mochila, asa quebrada, bobina de reboque
    chest(c, 14, 2, 10, AIR_ID, "south"), k.put(c, 12, 2, 10, "minecraft:white_wool"), k.put(c, 12, 2, 11, "minecraft:white_carpet"), k.put(c, 11, 2, 11, "minecraft:red_carpet")
    for i in range(3):
        for d in range(3):
            k.put(c, 1 + i + 4, 2, 13 + d, st("simulated:red_symmetric_sail" if i < 1 else "simulated:white_symmetric_sail", axis="y"), keep=True)
    eq(c, 18, 2, 5, "simulated:rope_winch", facing="west", axis_along_first="false"), k.put(c, 19, 2, 5, "minecraft:stripped_spruce_log"), eq(c, 19, 3, 5, "create:hand_crank", facing="up")
    fire(c, 10, 2, 6, ("west",)), wreck_log(c, 15, 2, 13, 5, "x")
    flora(c, cols, 1, rng, PLANTS, .28)
    return k.finish(c)


# ------------------------------------------------------------------ 2. comboio

CON_ID = "p19_small_stranded_convoy"
CON_LOOT = {CON_ID: table((2, [("create:andesite_alloy", 5), ("create:iron_sheet", 4), ("create:cogwheel", 4), ("offroad:tire", 1), ("minecraft:iron_ingot", 3)]),
                          (2, [("minecraft:glass_bottle", 3), ("minecraft:dried_kelp", 4), ("minecraft:coal", 4), ("minecraft:lead", 1), ("minecraft:map", 2)]))}
CON_KW = dict(category="transporte", organization="Ascension Industries", era=4, recovery="Motor, volante e peças de oficina saem com picareta ou Wrench, vazios. Carroceria é de tábua pintada.", validation="visual")
CON_NOTE = ["O comboio parou por falta de combustível e a equipe seguiu em outro carro. Não há ninguém no local.", "Os motores são reais e estão frios e vazios. Os pneus pretos são moldes de madeira."]
DRY = ["minecraft:desert", "minecraft:badlands", "minecraft:eroded_badlands", "minecraft:wooded_badlands"]
DUST = [(DIRT, .42), ("minecraft:packed_mud", .72), ("minecraft:smooth_sandstone", 2)]


def dune(c, x, z, rx, rz, h, g, block="minecraft:sandstone"):
    """Areia encostada: monte baixo com borda de laje."""
    for a in range(-rx, rx + 1):
        for b in range(-rz, rz + 1):
            t = (1 - (a / (rx + .4)) ** 2 - (b / (rz + .4)) ** 2) * h
            if t <= .25 or k.get(c, x + a, g, z + b) == AIR:
                continue
            for y in range(int(t)):
                k.put(c, x + a, g + 1 + y, z + b, block, keep=True)
            if t % 1 > .4 and not k.is_air(c, x + a, g + int(t), z + b):
                k.put(c, x + a, g + 1 + int(t), z + b, k.slab("minecraft:sandstone_slab"), keep=True)


def dusty(n, dx, y, z):
    """Pintura gasta por areia."""
    if "painted_planks" in n and "black" not in n and noise(17, dx * 1.7 + y, z + y * .6, 3) > .76:
        return "minecraft:stripped_birch_wood"
    return n


@natural(CON_ID, title="Comboio parado", function="Caminhão-oficina aberto de lado, com toldo e roda fora", biomes=DRY, placement=place("land", 1, 44, 1, 40), loot=CON_LOOT,
         pool=[(CON_ID, 1), (CON_ID + "_b", 1), (CON_ID + "_c", 1)], manual=CON_NOTE, floors=[("Oficina e toldo", 1, 8, 5)], **CON_KW)
def workshop_truck():
    rng = random.Random(1921)
    c = canvas(28, 13, 20)
    cols = soil(c, 1, 11, [(14, 8, 14, 7), (12, 13, 10, 6)], DUST, "minecraft:sandstone")
    v = veiculos_caminhao.box_truck()
    v.clear(1, 3, 10, 2, 8, 21, False), v.fill(1, 8, 10, 2, 8, 21, painted("white"), False), v.fill(2, 3, 15, 2, 7, 15, "create:metal_girder", False)
    # frente a leste, lado da oficina ao sul, roda traseira sul retirada
    stamp(c, v, 25, 2, 8, 1, ("portable_engine", "steering_wheel", "throttle"), lambda dx, y, z: dx > 2 and 15 < z < 21 and y < 3, dusty)
    k.fill(c, 7, 2, 11, 7, 3, 11, "minecraft:polished_blackstone_wall")                                          # macaco
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):                                # roda deitada
        k.put(c, 4 + a, 2, 15 + b, "minecraft:light_gray_concrete" if (a, b) == (0, 0) else painted("black").full)
    for x in range(4, 16):                                        # toldo listrado, um rasgo no pano
        for z, y in ((11, 10), (12, 10), (13, 9), (14, 9)):
            if (x, z) not in {(12, 14), (13, 14), (13, 13)}:
                k.put(c, x, y, z, "minecraft:orange_wool" if x // 2 % 2 else "minecraft:white_wool")
    for x in (4, 10, 15):
        k.fill(c, x, 2, 14, x, 8, 14, FENCE)
    for x in (8, 9):                                              # degraus até o baú
        for i, z in enumerate((13, 12, 11)):
            k.fill(c, x, 2, z, x, 1 + i, z, "minecraft:spruce_planks") if i else None
            k.put(c, x, 2 + i, z, S("minecraft:spruce_stairs", facing="north", half="bottom", shape="straight", waterlogged=False))
    chest(c, 5, 5, 8, CON_ID, "south"), k.put(c, 11, 5, 8, "minecraft:smithing_table"), k.put(c, 12, 5, 8, "minecraft:crafting_table")
    k.fill(c, 13, 2, 11, 13, 5, 11, FRAME), k.put(c, 13, 5, 12, FRAME)                     # prensa de campo
    eq(c, 13, 2, 12, "create:depot"), eq(c, 13, 4, 12, "create:mechanical_press", facing="south"), eq(c, 13, 4, 13, "create:hand_crank", facing="south")
    for x, z, b in ((18, 13, "minecraft:red_concrete"), (19, 13, "minecraft:red_concrete"), (18, 14, "minecraft:barrel"), (20, 13, "create:cardboard_block"), (16, 16, "create:cardboard_block"), (6, 16, "minecraft:barrel")):
        k.put(c, x, 2, z, b)
    k.put(c, 18, 3, 13, "minecraft:smooth_stone_slab"), fire(c, 11, 2, 17, ("east",))
    dune(c, 11, 3, 7, 2, 2.6, 1), dune(c, 25, 11, 2, 3, 1.8, 1)
    flora(c, cols, 1, rng, ["minecraft:dead_bush"], .1)
    return k.finish(c)


@piece(CON_ID + "_b", title="Jipes e acampamento", function="Jipe rebocando um carro atolado, com toldo, barraca e fogueira", biomes=(), manual=CON_NOTE,
       floors=[("Acampamento", 1, 6, 4)], **CON_KW)
def jeep_camp():
    rng = random.Random(1922)
    c = canvas(27, 12, 24)
    cols = soil(c, 1, 12, [(13, 11, 13, 11), (18, 7, 9, 7)], DUST, "minecraft:sandstone")
    stamp(c, veiculos_terra.safari_jeep(), 6, 2, 2, 0, ("portable_engine", "steering_wheel", "navigation"), lambda dx, y, z: y == 7 and dx > 0 and z in (15, 16, 17), dusty)
    stamp(c, veiculos_terra.scout_car(), 12, 1, 6, 3, ("portable_engine", "steering_wheel", "rope_winch"), None, dusty)     # afundado um bloco na areia
    for x in (10, 11):
        k.put(c, x, 2, 6, S("minecraft:chain", axis="x", waterlogged=False), keep=True)
    dune(c, 20, 10, 6, 2, 2.2, 1), dune(c, 25, 5, 1, 4, 2.4, 1), dune(c, 19, 2, 5, 1, 1.6, 1)
    for z in (3, 9):                                              # tábuas sob as rodas
        for x in (12, 13):
            k.put(c, x, 2, z, "minecraft:spruce_slab", keep=True)
    for z in range(10, 16):                                       # toldo preso ao jipe
        for x, y in ((10, 6), (11, 6), (12, 6), (13, 5), (14, 5)):
            k.put(c, x, y, z, "minecraft:brown_wool" if z % 3 else "minecraft:white_wool")
    for z in (10, 15):
        k.fill(c, 14, 2, z, 14, 4, z, FENCE), k.fill(c, 10, 2, z, 10, 5, z, FENCE)
    chest(c, 10, 2, 12, CON_ID, "east"), k.put(c, 10, 2, 13, "minecraft:barrel"), k.put(c, 10, 2, 11, "minecraft:cartography_table"), k.put(c, 13, 2, 12, "minecraft:spruce_slab"), k.put(c, 13, 2, 13, "minecraft:spruce_slab")
    tent(c, 20, 2, 14, 5, "orange"), fire(c, 14, 2, 19, ("north", "west"))
    k.fill(c, 24, 2, 16, 24, 6, 16, FENCE)                         # flâmula do acampamento
    for i in range(2):
        k.put(c, 25 + i, 6, 16, "minecraft:red_wool"), k.put(c, 25, 5, 16, "minecraft:white_wool")
    for x, z in ((17, 13), (17, 14)):
        k.put(c, x, 2, z, "minecraft:red_concrete")
    k.put(c, 17, 3, 13, "minecraft:smooth_stone_slab")
    flora(c, cols, 1, rng, ["minecraft:dead_bush"], .1)
    return k.finish(c)


@piece(CON_ID + "_c", title="Carreta-tanque tombada", function="Tanque de água deitado, usado como abrigo, e cavalo mecânico em L", biomes=(),
       manual=CON_NOTE + ["O tanque levava água e está seco. A boca traseira aberta dá acesso ao abrigo com o baú."], floors=[("Tanque e pátio", 1, 6, 4)], **CON_KW)
def tipped_tanker():
    rng = random.Random(1923)
    c = canvas(28, 12, 21)
    cols = soil(c, 1, 13, [(11, 9, 12, 8), (20, 11, 8, 9)], DUST, "minecraft:sandstone")
    wht, blu, dark, blk = (painted(a).full for a in ("white", "light_blue", "gray", "black"))
    for x in range(3, 19):                                        # casco deitado de lado
        for y in range(2, 7):
            for d in range(-2, 3):
                r = math.hypot(d, y - 4)
                if r > (2.55 if 3 < x < 18 else 1.5):
                    continue
                cap = x in (3, 18)
                if not cap and r < 1.5:
                    continue
                k.put(c, x, y, 8 + d, dark if x in (7, 13) else blu if d == 0 or cap else dusty(wht, x, y, d))
    k.fill(c, 3, 3, 8, 3, 4, 8, AIR), k.fill(c, 4, 2, 8, 17, 2, 8, "minecraft:spruce_planks"), k.put(c, 2, 2, 8, "minecraft:sandstone_slab")
    k.put(c, 2, 3, 7, k.trapdoor("minecraft:spruce_trapdoor", "west", "bottom", True))
    for x in range(5, 17):                                        # passadiço e bocas, agora na lateral
        k.put(c, x, 4, 11, "create:copper_casing" if x in (8, 14) else k.trapdoor("minecraft:spruce_trapdoor", "south", "bottom", True))
    for x in (8, 14):
        k.put(c, x, 4, 12, S("minecraft:waxed_copper_trapdoor", facing="south", half="bottom", open=True, powered=False, waterlogged=False))
    for y in (3, 5):
        k.fill(c, 4, y, 5, 17, y, 5, "create:industrial_iron_block")
    for x in (6, 10):                                             # eixos e rodas de lado
        k.fill(c, x, 3, 4, x, 5, 4, "create:industrial_iron_block")
        for y in (2, 6):
            for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.put(c, x + a, y, 4 + b, "minecraft:light_gray_concrete" if (a, b) == (0, 0) else blk)
    for y in (3, 5):                                              # pés de apoio
        k.fill(c, 15, y, 3, 15, y, 4, dark)
    v = V(7, 14, 16)                                              # cavalo mecânico
    veiculos_caminhao.chassis(v, 2, 10, (4,), (9,)), veiculos_caminhao.cab(v, "yellow", "white", engine="yellow"), veiculos_terra.fenders(v, 3, 3, (4,), painted("yellow"))
    veiculos_caminhao.boarding(v), veiculos_caminhao.stacks(v, 7, 8), v.fill(0, 2, 8, 1, 2, 10, blk), v.put(0, 3, 9, painted("black").sl())
    stamp(c, v, 23, 2, 18, 2, ("portable_engine", "steering_wheel", "throttle"), None, dusty)
    chest(c, 16, 3, 8, CON_ID, "west"), k.put(c, 16, 3, 7, "minecraft:barrel"), k.fill(c, 13, 3, 9, 15, 3, 9, "minecraft:light_blue_carpet"), k.put(c, 10, 5, 8, S("minecraft:lantern", hanging=True, waterlogged=False))
    for x in range(c.sx):                                         # onde a água vazou nasceu grama
        for z in range(11, c.sz):
            if (x, z) in cols and (x - 11) ** 2 / 30 + (z - 14) ** 2 / 9 < 1 + noise(3, x, z, 2) * .4 and k.is_air(c, x, 2, z):
                k.put(c, x, 1, z, "minecraft:moss_block" if noise(9, x, z, 2) > .6 else "minecraft:grass_block")
                if rng.random() < .45:
                    k.put(c, x, 2, z, rng.choice(["minecraft:short_grass", "minecraft:short_grass", "minecraft:azalea", "minecraft:dandelion", "minecraft:fern"]))
    for x in (4, 5, 6, 7):
        k.put(c, x, 2, 14, AIR)
    eq(c, 7, 2, 14, "create:fluid_tank", bottom="true", top="true", shape="plain"), eq(c, 6, 2, 14, "create:mechanical_pump", facing="east"), k.put(c, 5, 2, 14, "minecraft:cauldron"), k.put(c, 4, 2, 14, "minecraft:cauldron")
    dune(c, 21, 3, 3, 2, 2, 1), dune(c, 12, 2, 3, 1, 1.6, 1)
    fire(c, 16, 2, 15, ("south",)), k.put(c, 18, 2, 13, "minecraft:barrel")
    flora(c, cols, 1, rng, ["minecraft:dead_bush"], .1)
    return k.finish(c)


# ------------------------------------------------------------------ 3. ferrovia

RAIL_ID = "p19_small_rail_halt"
RAIL_LOOT = {RAIL_ID: table((2, [("create:track", 6), ("create:railway_casing", 2), ("create:andesite_alloy", 5), ("minecraft:iron_nugget", 8), ("create:iron_sheet", 4)]),
                            (2, [("minecraft:coal", 6), ("minecraft:bread", 3), ("minecraft:paper", 4), ("minecraft:lantern", 1)]))}
RAIL_KW = dict(category="ferrovia", organization="Atlas Corporation", era=3, recovery="Trilhos e equipamentos saem com picareta ou Wrench. O resto é madeira e brita comuns.", validation="visual")
RAIL_NOTE = ["Ramal desativado e esvaziado pela companhia. Não há ninguém no local.", "O trilho é real e reto, mas curto e sem ligação. Vagoneta e vagão são blocos parados: não viram trem sem truque e montagem."]
HILLS = ["minecraft:windswept_hills", "minecraft:windswept_forest", "minecraft:forest", "minecraft:birch_forest", "minecraft:taiga", "minecraft:old_growth_birch_forest", "biomesoplenty:coniferous_forest", "biomesoplenty:redwood_forest"]
TIE = "minecraft:stripped_spruce_log"


def bed(c, x1, x2, z, g, seed=3):
    """Lastro de brita gasto com trilho reto por cima."""
    for x in range(x1, x2 + 1):
        for d in (-1, 0, 1):
            k.put(c, x, g, z + d, "minecraft:gravel" if noise(seed, x, z + d, 2) < .62 else "minecraft:cobblestone" if d else "minecraft:andesite")
            k.put(c, x, g - 1, z + d, "minecraft:dirt")
        k.put(c, x, g + 1, z, st("create:track", shape="xo", turn=False))


@natural(RAIL_ID, title="Parada de ramal", function="Plataforma de madeira com abrigo, sinal e vagoneta de linha", biomes=HILLS, placement=place("land", 1, 44, 1, 40), loot=RAIL_LOOT,
         pool=[(RAIL_ID, 1), (RAIL_ID + "_b", 1), (RAIL_ID + "_c", 1)], manual=RAIL_NOTE, floors=[("Plataforma", 1, 6, 4)], **RAIL_KW)
def branch_halt():
    rng = random.Random(1931)
    c = canvas(27, 12, 18)
    cols = soil(c, 1, 14, [(13, 9, 13, 8), (13, 5, 14, 5)], FOREST)
    bed(c, 1, 25, 4, 1)
    plank = lambda x, z: "minecraft:spruce_planks" if noise(8, x, z, 2) < .7 else "minecraft:stripped_spruce_wood"
    for x in range(6, 21):                                        # plataforma com borda de pedra
        for z in range(6, 13):
            k.put(c, x, 2, z, "minecraft:stone_bricks" if z == 6 else plank(x, z) if (x, z) not in {(7, 9), (19, 10)} else AIR)
    for z in range(7, 11):
        for x, f in ((5, "east"), (21, "west")):
            k.put(c, x, 2, z, S("minecraft:spruce_stairs", facing=f, half="bottom", shape="straight", waterlogged=False))
    for x in range(9, 18):                                        # abrigo: fundo, lados e telhado de duas águas
        k.fill(c, x, 3, 12, x, 5, 12, "minecraft:spruce_planks" if x not in (9, 13, 17) else LOG)
    for x in (9, 17):
        k.fill(c, x, 3, 10, x, 5, 11, "minecraft:spruce_planks"), k.put(c, x, 4, 10, "minecraft:glass_pane"), k.fill(c, x, 3, 8, x, 5, 8, FENCE), k.fill(c, x, 3, 9, x, 5, 9, LOG)
    for x in (11, 15):
        k.put(c, x, 4, 12, "minecraft:glass_pane")
    for x in range(8, 19):
        for i, z in enumerate((7, 8, 9)):
            hole = (x, z) in {(15, 8), (16, 8), (16, 7)}
            k.put(c, x, 6 + i, z, S("minecraft:dark_oak_stairs", facing="south", half="bottom", shape="straight", waterlogged=False)) if not hole else None
            k.put(c, x, 6 + i, 13 - i, S("minecraft:dark_oak_stairs", facing="north", half="bottom", shape="straight", waterlogged=False))
        k.put(c, x, 8, 10, "minecraft:dark_oak_planks")
        if x in (9, 17):
            k.fill(c, x, 6, 8, x, 6, 12, "minecraft:spruce_planks"), k.fill(c, x, 7, 9, x, 7, 11, "minecraft:spruce_planks")
    for x in (11, 12, 14):
        k.put(c, x, 3, 11, S("minecraft:spruce_stairs", facing="south", half="bottom", shape="straight", waterlogged=False))
    chest(c, 16, 3, 11, RAIL_ID, "north"), k.put(c, 10, 3, 11, "minecraft:barrel"), k.put(c, 13, 6, 8, S("minecraft:lantern", hanging=True, waterlogged=False)), k.fill(c, 13, 7, 9, 13, 7, 9, "minecraft:spruce_planks")
    k.put(c, 13, 7, 8, "minecraft:spruce_planks", keep=True), eq(c, 13, 4, 11, "create:cuckoo_clock", facing="north"), eq(c, 7, 3, 7, "create:track_station")
    # placa da parada na plataforma
    for x in (19, 20):
        k.fill(c, x, 3, 12, x, 5, 12, FENCE)
    k.fill(c, 19, 5, 12, 20, 5, 12, "minecraft:white_concrete")
    # sinal de braço
    k.fill(c, 3, 2, 7, 3, 9, 7, "create:metal_girder"), k.put(c, 3, 2, 7, "minecraft:stone_bricks"), k.fill(c, 3, 9, 6, 3, 9, 6, "minecraft:red_concrete"), k.put(c, 3, 9, 5, "minecraft:white_concrete"), k.put(c, 3, 9, 4, "minecraft:red_concrete")
    eq(c, 4, 2, 7, "create:hand_crank", facing="east")
    # vagoneta: rodas, estrado e gangorra
    for x in (11, 14):
        for z in (3, 5):
            k.put(c, x, 2, z, "minecraft:black_concrete")
    for x in range(10, 16):
        for z in (3, 4, 5):
            k.put(c, x, 3, z, "minecraft:spruce_slab" if z == 4 or x not in (10, 15) else painted("red").sl())
    k.put(c, 13, 4, 4, FRAME), k.put(c, 13, 5, 4, "create:metal_girder"), eq(c, 13, 4, 3, "create:hand_crank", facing="north")
    for x in range(11, 16):
        k.put(c, x, 6, 4, S("minecraft:lightning_rod", facing="east", powered=False, waterlogged=False))
    k.put(c, 11, 5, 4, FENCE), k.put(c, 15, 5, 4, FENCE), k.put(c, 10, 4, 5, "minecraft:barrel")
    for i in range(3):                                            # dormentes de reserva
        k.fill(c, 22, 2 + i // 2, 13 + i % 2, 24, 2 + i // 2, 13 + i % 2, S(TIE, axis="x")) if (24, 14) in cols else None
    k.tree(c, 4, 2, 13, "spruce", rng, 9), k.tree(c, 22, 2, 10, "birch", rng, 6)
    flora(c, cols, 1, rng, PLANTS, .25)
    return k.finish(c)


@piece(RAIL_ID + "_b", title="Desvio com vagão abandonado", function="Vagão tremonha enferrujado com bétula na caçamba e barraco de linha", biomes=(), manual=RAIL_NOTE + ["Entra-se na caçamba pela chapa caída da testeira oeste."],
       floors=[("Pátio", 1, 6, 4)], **RAIL_KW)
def dead_siding():
    rng = random.Random(1932)
    c = canvas(29, 17, 18)
    cols = soil(c, 1, 15, [(14, 7, 14, 7), (11, 12, 9, 6)], FOREST)
    bed(c, 1, 27, 3, 1), bed(c, 3, 25, 9, 1, 5)

    def rust(n, dx, y, z):
        if n.endswith("yellow_concrete") or n.endswith("gray_concrete"):
            return "minecraft:black_concrete"
        if n in ("minecraft:black_concrete_powder", "minecraft:gravel"):
            return "minecraft:moss_block" if noise(6, dx, z, 2) > .6 else "minecraft:grass_block" if y > 5 else DIRT
        if "painted_planks" in n and noise(19, dx + y, z + y * .5, 2.6) > .56:
            return "minecraft:orange_terracotta" if (dx + z) % 3 else "minecraft:stripped_acacia_wood"
        return n
    stamp(c, veiculos_vagao.hopper_wagon(), 1, 2, 9, 3, ("storage_interface", "hand_crank"), lambda dx, y, z: y == 8 and z in (9, 10, 17) and dx > 0 or dx == 2 and y in (6, 7) and z in (14, 15), rust)
    for p in [p for p, b in c.blocks.items() if p[1] > 5 and b[0] == "minecraft:grass_block" and not k.is_air(c, p[0], p[1] + 1, p[2])]:
        k.put(c, *p, DIRT)
    top = max(y for y in range(5, 12) if not k.is_air(c, 9, y, 9))
    k.put(c, 9, top, 9, "minecraft:grass_block"), k.tree(c, 9, top + 1, 9, "birch", rng, 5)
    for x in range(4, 22):                                        # mato na caçamba
        for z in (8, 9, 10):
            for y in range(12, 5, -1):
                if k.get(c, x, y, z) in ("minecraft:grass_block", "minecraft:moss_block") and k.is_air(c, x, y + 1, z) and rng.random() < .5:
                    k.put(c, x, y + 1, z, rng.choice(["minecraft:fern", "minecraft:short_grass"]))
    k.fill(c, 4, 6, 9, 4, 7, 9, "minecraft:orange_terracotta"), k.fill(c, 4, 8, 9, 4, 9, 9, AIR), k.put(c, 5, 8, 9, AIR)    # chapa caída na testeira: entrada da caçamba
    for x, z, h in ((1, 12, 2), (1, 11, 3), (2, 11, 4)):          # dormentes empilhados como degrau até o passadiço
        k.put(c, x, 1, z, DIRT), k.fill(c, x, 2, z, x, h, z, S(TIE, axis="z"))
    k.fill(c, 1, 1, 13, 4, 1, 13, "minecraft:grass_block"), k.fill(c, 2, 1, 12, 5, 1, 12, DIRT)
    for y in (6, 7):
        k.put(c, 3, y, 9, S("minecraft:ladder", facing="west", waterlogged=False))
    for z in (8, 10):                                             # para-choque de fim de linha
        k.fill(c, 26, 2, z, 26, 3, z, LOG), k.put(c, 27, 2, z, S(LOG, axis="x"))
    k.fill(c, 26, 4, 7, 26, 4, 11, painted("red").full), k.put(c, 26, 4, 9, painted("white").full)
    # barraco de linha
    k.fill(c, 6, 1, 13, 11, 1, 16, "minecraft:cobblestone")
    for x in range(6, 12):
        for z in range(13, 17):
            if x in (6, 11) or z in (13, 16):
                k.fill(c, x, 2, z, x, 4 if z > 13 else 5, z, LOG if x in (6, 11) and z in (13, 16) else "minecraft:spruce_planks")
            k.put(c, x, 6 if z < 14 else 5, z, k.slab("minecraft:dark_oak_slab", "bottom")) if (x, z) != (10, 15) else None
        k.put(c, x, 6, 12, k.slab("minecraft:dark_oak_slab", "bottom"))
    k.fill(c, 8, 2, 13, 8, 3, 13, AIR), k.put(c, 10, 3, 13, "minecraft:glass_pane"), k.put(c, 11, 3, 14, "minecraft:glass_pane"), k.fill(c, 6, 5, 14, 6, 5, 15, "minecraft:dark_oak_slab")
    chest(c, 10, 2, 15, RAIL_ID, "west"), k.put(c, 7, 2, 15, "minecraft:furnace"), k.put(c, 7, 2, 14, "minecraft:crafting_table")
    for x in range(14, 19):                                       # pilha de dormentes e trilho retirado do desvio
        for z in (13, 14, 15):
            k.put(c, x, 2, z, S(TIE, axis="x")) if (x, z) in cols else None
        k.put(c, x, 3, 13, S(TIE, axis="x")) if x < 18 and (x, 13) in cols else None
    k.fill(c, 2, 2, 6, 2, 2, 6, "minecraft:stone_bricks"), eq(c, 2, 3, 6, "create:hand_crank", facing="up"), eq(c, 24, 2, 6, "create:track_signal")
    wreck_log(c, 15, 2, 6, 4, "x", "minecraft:birch_log"), k.tree(c, 23, 2, 13, "spruce", rng, 8) if (23, 13) in cols else None
    flora(c, cols, 1, rng, PLANTS, .32)
    for x in range(2, 27):
        if rng.random() < .3 and k.is_air(c, x, 2, 4):
            k.put(c, x, 1, 4, "minecraft:grass_block"), k.put(c, x, 2, 4, "minecraft:short_grass")
    return k.finish(c)


@piece(RAIL_ID + "_c", title="Caixa-d'água de linha", function="Torre d'água de tanoaria ao lado de pontilhão de madeira", biomes=(), manual=RAIL_NOTE + ["A caixa está seca: entra-se pela boca do pé do tanque e uma escada interna leva ao teto. O bico de abastecimento é cenário."],
       floors=[("Base da torre", 1, 6, 4), ("Topo", 7, 15, 10)], **RAIL_KW)
def water_tower():
    rng = random.Random(1933)
    c = canvas(25, 18, 20)
    cols = soil(c, 1, 16, [(12, 5, 13, 5.5), (15, 12, 8, 7)], FOREST)
    pond = {(x, z) for x in range(8, 14) for z in range(1, 10) if ((x - 10.5) / 3) ** 2 + ((z - 5) / 4.2) ** 2 < 1}
    for x in range(6, 16):
        for z in range(0, 12):
            if any((x + a, z + b) in pond for a in (-1, 0, 1) for b in (-1, 0, 1)):
                k.put(c, x, 0, z, "minecraft:clay"), k.put(c, x, 1, z, "minecraft:water" if (x, z) in pond else "minecraft:mossy_cobblestone" if (x + z) % 3 else DIRT)
    for x in list(range(1, 7)) + list(range(15, 24)):             # aterros nas duas pontas
        low = x in (1, 23)
        for d in range(-2, 3):
            k.put(c, x, 1, 5 + d, DIRT)
            k.put(c, x, 2, 5 + d, "minecraft:gravel" if abs(d) < 2 else "minecraft:cobblestone" if (x + d) % 3 else DIRT) if abs(d) < 2 or not low else None
            k.put(c, x, 3, 5 + d, "minecraft:gravel" if noise(4, x, d, 2) < .7 else "minecraft:andesite") if abs(d) < 2 else k.put(c, x, 3, 5 + d, "minecraft:cobblestone_slab") if x % 3 and not low else None
    for x in (7, 10, 14):                                         # cavaletes
        for z in (4, 6):
            k.fill(c, x, 1, z, x, 2, z, S(LOG, axis="y"))
        for z in (3, 7):
            k.fill(c, x, 1, z, x, 1, z, S(LOG, axis="y")), k.put(c, x, 2, z, FENCE)
        k.fill(c, x, 3, 3, x, 3, 7, S(LOG, axis="z"))
    for x in range(7, 15):
        for z in (4, 5, 6):
            k.put(c, x, 3, z, S(TIE, axis="x"), keep=True) if (x, z) not in {(12, 4), (9, 6)} else None
    for x in range(1, 24):
        k.put(c, x, 4, 5, st("create:track", shape="xo", turn=False))
    # torre: quatro pernas, travas, estrado e tanque de aduelas
    X, Z = 16, 13
    for a in (-2, 2):
        for b in (-2, 2):
            k.fill(c, X + a, 1, Z + b, X + a, 1, Z + b, "minecraft:stone_bricks"), k.fill(c, X + a, 2, Z + b, X + a, 6, Z + b, S("minecraft:stripped_dark_oak_log", axis="y"))
    for t in (-1, 0, 1):
        for s in (-2, 2):
            k.put(c, X + t, 5, Z + s, FENCE), k.put(c, X + s, 5, Z + t, FENCE)
    disc(c, X, 7, Z, 3.4, "minecraft:dark_oak_planks")
    tank_round(c, X, 8, Z, 3, 5, "minecraft:spruce_planks", "minecraft:waxed_oxidized_cut_copper", "minecraft:dark_oak_planks", FENCE)
    k.fill(c, X, 2, Z + 3, X, 6, Z + 3, S("minecraft:stripped_dark_oak_log", axis="y")), k.put(c, X, 7, Z + 3, "minecraft:dark_oak_planks")
    for y in range(2, 8):
        k.put(c, X, y, Z + 4, S("minecraft:ladder", facing="south", waterlogged=False))
    k.fill(c, X, 9, Z + 3, X, 10, Z + 3, AIR), k.fill(c, X, 9, Z + 4, X, 13, Z + 4, AIR), k.put(c, X, 14, Z + 3, FENCE)     # boca no pé do tanque, escada por dentro e alçapão no teto
    for y in range(9, 14):
        k.put(c, X, y, Z - 2, S("minecraft:ladder", facing="south", waterlogged=False))
    k.put(c, X, 13, Z - 3, "minecraft:dark_oak_planks"), k.put(c, X, 14, Z - 2, AIR)
    k.fill(c, X + 2, 9, Z - 2, X + 2, 11, Z - 2, "minecraft:stripped_spruce_wood"), k.put(c, X - 3, 10, Z, AIR), k.put(c, X - 3, 9, Z, AIR)       # aduela podre
    for z in range(6, 10):                                        # bico sobre a linha
        k.put(c, X, 9, z, "minecraft:waxed_weathered_cut_copper")
    k.fill(c, X, 8, 6, X, 8, 6, "minecraft:waxed_weathered_cut_copper"), k.put(c, X, 8, 5, st("create:chute", facing="down", shape="normal")), k.put(c, X, 9, 5, "minecraft:waxed_weathered_cut_copper")
    k.fill(c, X, 10, 8, X, 11, 8, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, X, 12, 8, FENCE), k.put(c, X, 12, 9, FENCE)
    # bomba de poço sob a torre
    k.fill(c, X, 2, Z, X, 6, Z, "minecraft:waxed_weathered_cut_copper"), k.put(c, X, 2, Z, FRAME)
    eq(c, X - 1, 2, Z, "create:mechanical_pump", facing="east"), eq(c, X, 3, Z, "create:fluid_valve", facing="south", axis_along_first="false", enabled="false"), eq(c, X - 2, 2, Z, "create:fluid_tank", bottom="true", top="true", shape="plain")
    chest(c, X + 1, 2, Z + 1, RAIL_ID, "north"), k.put(c, X + 1, 2, Z, "minecraft:barrel")
    for i, z in enumerate((9, 10)):
        k.fill(c, 20, 2, z, 22, 2, z, S(TIE, axis="x")) if (21, z) in cols else None
    k.tree(c, 9, 2, 13, "spruce", rng, 8) if (9, 13) in cols else None
    for x, z in ((21, 14), (11, 11)):
        k.put(c, x, 2, z, LOG) if (x, z) in cols and k.is_air(c, x, 2, z) else None
    flora(c, cols, 1, rng, PLANTS, .28)
    return k.finish(c)
