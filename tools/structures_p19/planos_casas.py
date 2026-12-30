"""Casas da fase 19: balanço na encosta, casa-pátio de barro e palafita de palha."""
from __future__ import annotations

import math
import random

from structures_p19.base import *
from structures_p19.cidade_kit import LAMP, STEEL, roof_hip, room, steps, strut, wall

HOME = dict(category="habitação", validation="visual", compatibility="Core · moradia sem energia obrigatória · montagem no servidor pendente",
            recovery="Construção com materiais próprios. Esvaziar baús, geladeira e armários antes de desmontar.")
IN, CARPET = "minecraft:iron_bars", "minecraft:{}_carpet"


def sofa(c, x, y, z, facing, n=3, color="gray"):
    """Sofá de n lugares; facing é para onde se olha, e o módulo cresce para a direita de quem olha a peça."""
    dx, dz = VEC[CCW[facing]] if facing in ("north", "west") else VEC[CW[facing]]
    dx, dz = abs(dx), abs(dz)
    names = ["left"] + ["middle"] * (n - 2) + ["right"]
    if facing in ("north", "east"):
        names.reverse()
    for i in range(n):
        k.put(c, x + dx * i, y, z + dz * i, S(f"another_furniture:{color}_sofa", facing=facing, type=names[i], waterlogged=False))


def dining(c, x, y, z, n, wood, axis="x"):
    """Mesa contínua de n blocos com cadeiras dos dois lados."""
    for i in range(n):
        a, b = (x + i, z) if axis == "x" else (x, z + i)
        lo, hi = i > 0, i < n - 1
        k.put(c, a, y, b, S(f"refurbished_furniture:{wood}_table", east=hi and axis == "x", west=lo and axis == "x", north=lo and axis == "z", south=hi and axis == "z"))
        for s, f in ((-1, "south" if axis == "x" else "east"), (1, "north" if axis == "x" else "west")):
            k.put(c, a + (0 if axis == "x" else s), y, b + (s if axis == "x" else 0), S(f"refurbished_furniture:{wood}_chair", facing=f, tucked=False))
    k.put(c, *((x + n // 2, y + 1, z) if axis == "x" else (x, y + 1, z + n // 2)), "minecraft:potted_azalea_bush")


def tall(c, x, y, z, facing, wood, kind="bookshelf"):
    p = dict(hinge="left") if kind == "wardrobe" else {}
    for v, q in ((0, "bottom"), (1, "top")):
        k.put(c, x, y + v, z, S(f"mcwfurnitures:{wood}_{kind}", facing=facing, connection=q, **p))


def pair(c, x, y, z, block, facing, along):
    """Porta dupla com a passagem livre dos dois lados."""
    dx, dz = VEC[facing]
    ax, az = VEC[along]
    for i in (0, 1):
        a, b = x + ax * i, z + az * i
        for s in (-1, 1):
            k.fill(c, a + dx * s, y, b + dz * s, a + dx * s, y + 1, b + dz * s, AIR)
            k.protect(c, (a + dx * s, y, b + dz * s), (a + dx * s, y + 1, b + dz * s))
        k.door(c, a, y, b, block, facing, ("left", "right")[i if along == CW[facing] else 1 - i])


# ------------------------------------------------------------------ 1. encosta

@plan("p19_home_cliff", title="Casa em balanço na encosta", function="Moradia para duas pessoas com sala e piscina suspensas sobre o vale", organization="Nexus Technologies", era=5,
      floors=[("Quartos na rocha", 7, 11, 10), ("Sala, cozinha e terraço", 12, 18, 14)],
      manual=["Insumos principais: concreto branco, chapa de aço do Immersive Engineering, carvalho-escuro, abeto, vidro. Lista exata na mesa do Schematicannon.",
              "Implantação: a entrada fica ao norte, no topo da encosta. O vale fica ao sul e precisa de 12 blocos de queda. A planta já traz a cunha de rocha: imprimir sem substituir ar para casar com o relevo.",
              "Circulação: porta dupla, hall, sala aberta e terraço. A escada ao lado da sala desce para os dois quartos, o banheiro e a adega.",
              "Estrutura: as mãos-francesas de aço saem da rocha e apoiam os dois volumes. É desenho estático: no jogo os blocos não caem.",
              "Água: a piscina leva doze blocos-fonte, já na planta. Se o Schematicannon não puser água, encher com balde depois das bordas.",
              "Segurança: o guarda-corpo tem um bloco. Não retirar as barras em volta do vão da escada.",
              "Limitações: a lareira vem apagada, e geladeira, fogão e computador são mobília sem energia."], **HOME)
def home_cliff():
    rng = random.Random(1901)
    c = canvas(34, 23, 34)
    DK, OAK, SLAT, GL, WHT = "minecraft:polished_deepslate", "minecraft:stripped_dark_oak_wood", "minecraft:dark_oak_planks", "minecraft:glass", "minecraft:white_concrete"
    # encosta: topo em y=12 e queda ao sul
    for x in range(1, 33):
        for z in range(0, 27):
            d = min(x - 1, 32 - x, z)
            if d < 3 and noise(9, x, z, 4) * 3 > d + 1.1:
                continue
            face = 16.5 + noise(5, x, 1, 5) * 3
            top = 12 if z < face else 12 - (z - face) * (2.6 + noise(8, x, z, 4) * 1.8)
            if top < 1:
                if z > 22 + noise(3, x, 7, 4) * 4:
                    continue
                top = noise(2, x, z, 3) * 1.8
            top = round(top)
            for y in range(top + 1):
                n = noise(13, x + y * .6, z - y * .8, 4)
                rock = "minecraft:tuff" if n > .68 else "minecraft:andesite" if n < .3 else "minecraft:stone"
                k.put(c, x, y, z, "minecraft:grass_block" if y == top and (z < face or top < 3) else "minecraft:dirt" if y > top - 2 and z < face else rock)
    # volume de baixo, encravado na rocha
    k.fill(c, 9, 7, 9, 28, 12, 23, WHT), k.fill(c, 10, 8, 10, 27, 11, 22, AIR), k.fill(c, 10, 7, 10, 27, 7, 22, "minecraft:dark_oak_planks")
    # volume de cima, em balanço
    k.fill(c, 5, 12, 6, 28, 17, 27, WHT), k.fill(c, 6, 13, 7, 27, 16, 26, AIR), k.fill(c, 6, 12, 7, 27, 12, 26, "minecraft:spruce_planks")
    for z in range(6, 28):                                        # laterais ripadas
        for x in (5, 28):
            k.fill(c, x, 13, z, x, 16, z, OAK if z % 2 else SLAT)
    for x in range(5, 29):
        k.fill(c, x, 13, 6, x, 16, 6, OAK if x % 2 else SLAT)
    k.fill(c, 4, 17, 5, 29, 17, 13, DK), k.fill(c, 6, 17, 7, 27, 17, 13, "minecraft:birch_planks")
    k.fill(c, 5, 18, 6, 28, 18, 13, DK), k.fill(c, 6, 18, 7, 27, 18, 12, "minecraft:grass_block")
    k.fill(c, 5, 17, 14, 28, 18, 27, WHT), k.fill(c, 6, 17, 15, 27, 18, 26, AIR), k.fill(c, 6, 17, 14, 27, 18, 14, GL), k.fill(c, 6, 17, 27, 27, 17, 27, GL)
    k.fill(c, 3, 19, 13, 30, 19, 30, WHT), k.fill(c, 6, 19, 15, 27, 19, 26, "minecraft:birch_planks"), k.fill(c, 5, 20, 15, 28, 20, 28, "minecraft:smooth_stone_slab")
    for x in range(7, 27):                                        # teto verde
        for z in range(7, 13):
            if rng.random() < .3:
                k.put(c, x, 19, z, rng.choice(["minecraft:short_grass", "minecraft:fern", "minecraft:azure_bluet", "minecraft:short_grass"]))
    k.fill(c, 13, 19, 17, 17, 19, 19, GL), k.fill(c, 13, 20, 17, 17, 20, 19, AIR), k.fill(c, 20, 17, 14, 27, 17, 18, "minecraft:birch_planks")
    # terraço e piscina no vazio
    k.fill(c, 5, 12, 28, 28, 12, 31, WHT), k.fill(c, 6, 12, 28, 19, 12, 30, SLAT)
    k.fill(c, 21, 11, 28, 28, 11, 31, WHT), k.fill(c, 22, 12, 29, 27, 12, 30, "minecraft:water")
    for x in range(5, 29):
        k.put(c, x, 13, 31, "minecraft:glass_pane")
    for z in range(28, 31):
        k.put(c, 5, 13, z, "minecraft:glass_pane"), k.put(c, 28, 13, z, "minecraft:glass_pane")
    # vidros
    k.fill(c, 6, 13, 27, 27, 16, 27, GL), k.fill(c, 10, 9, 23, 27, 11, 23, GL)
    for x in (11, 17, 22):
        k.fill(c, x, 13, 27, x, 17, 27, DK)
    for x in (13, 21):
        k.fill(c, x, 8, 23, x, 11, 23, DK)
    k.fill(c, 5, 14, 17, 5, 15, 25, GL), k.fill(c, 28, 14, 15, 28, 15, 20, GL), k.fill(c, 5, 14, 8, 5, 15, 11, GL), k.fill(c, 28, 15, 9, 28, 15, 11, GL)
    k.fill(c, 28, 9, 19, 28, 10, 21, GL), k.fill(c, 9, 9, 19, 9, 10, 21, GL)
    # mãos-francesas
    for x in (11, 18, 26):
        k.fill(c, x, 6, 17, x, 6, 23, STEEL), strut(c, (x, 2, 19), (x, 5, 22), STEEL)
        k.fill(c, x, 11, 24, x, 11, 31, STEEL), strut(c, (x, 8, 24), (x, 10, 27), STEEL)
    # hall e entrada
    for x in (13, 20):
        wall(c, x, 7, x, 12, 13, 16, "minecraft:white_concrete", [(x, 10)], "minecraft:spruce_door", "east")
    wall(c, 6, 13, 13, 13, 13, 16, "minecraft:white_concrete"), wall(c, 20, 13, 27, 13, 13, 16, "minecraft:white_concrete")
    pair(c, 16, 13, 6, "minecraft:dark_oak_door", "north", "east")
    k.fill(c, 15, 15, 6, 18, 16, 6, GL)
    k.fill(c, 14, 16, 2, 19, 16, 5, DK)
    for x in (14, 19):
        k.fill(c, x, 13, 2, x, 15, 2, STEEL)
    k.fill(c, 15, 12, 0, 18, 12, 5, "minecraft:polished_andesite")
    for x in (14, 19):
        k.put(c, x, 13, 7, "minecraft:potted_bamboo"), tall(c, x, 13, 12, "west" if x == 19 else "east", "spruce", "wardrobe")
    k.fill(c, 16, 13, 8, 17, 13, 12, CARPET.format("gray"))
    room(c, 6, 7, 12, 12, 13, 4, "office", [(13, 10)], "spruce", "gray", 5, LAMP)
    room(c, 21, 7, 27, 12, 13, 4, "bathroom", [(20, 10)], "spruce", "white", 6, LAMP)
    # escada e guarda-corpo
    steps(c, 10, 8, 19, "north", 5, "minecraft:birch_stairs", 2)
    for z in range(16, 20):
        k.put(c, 9, 13, z, IN), k.put(c, 12, 13, z, IN)
    k.fill(c, 10, 13, 19, 11, 13, 19, IN)
    # lareira de pedra que atravessa o teto
    k.fill(c, 18, 12, 22, 19, 21, 24, "minecraft:cobbled_deepslate"), k.fill(c, 18, 13, 23, 18, 14, 23, AIR)
    k.put(c, 18, 13, 23, S("minecraft:campfire", facing="west", lit=False, signal_fire=False, waterlogged=False)), k.put(c, 18, 22, 23, IN), k.put(c, 19, 22, 23, IN)
    # sala, cozinha e jantar
    k.fill(c, 13, 13, 21, 16, 13, 25, CARPET.format("light_gray"))
    sofa(c, 13, 13, 22, "east", 3), k.put(c, 15, 13, 23, S("mcwfurnitures:spruce_coffee_table", connection="with_leg"))
    sofa(c, 7, 13, 25, "north", 3, "brown")
    for z in (14, 15, 16):
        tall(c, 6, 13, z, "east", "spruce")
    k.put(c, 6, 13, 26, "minecraft:potted_fern"), k.put(c, 6, 13, 21, "minecraft:potted_azalea_bush"), k.put(c, 27, 13, 26, "minecraft:potted_bamboo")
    room(c, 21, 14, 27, 18, 13, 4, "kitchen", [(20, 16)], "spruce", "white", 3, LAMP)
    dining(c, 22, 13, 23, 4, "spruce")
    for x, z, y in ((8, 16, 18), (8, 23, 18), (15, 22, 18), (24, 23, 18), (16, 10, 16), (15, 15, 18), (24, 20, 18)):
        k.put(c, x, y, z, LAMP, keep=True)
    pair(c, 14, 13, 27, "createdeco:zinc_door", "south", "east")
    sofa(c, 7, 13, 30, "north", 3, "light_gray"), k.put(c, 8, 13, 29, AIR)
    k.put(c, 11, 13, 30, "minecraft:potted_fern"), k.put(c, 20, 13, 30, "minecraft:potted_bamboo")
    # quartos na rocha
    W = "minecraft:white_concrete"
    wall(c, 13, 14, 27, 14, 8, 11, W, [(16, 14), (23, 14)], "minecraft:dark_oak_door", "south")
    wall(c, 13, 10, 13, 13, 8, 11, W), wall(c, 19, 10, 19, 13, 8, 11, W)
    wall(c, 13, 17, 27, 17, 8, 11, W, [(17, 17), (24, 17)], "minecraft:dark_oak_door", "south")
    wall(c, 13, 18, 13, 22, 8, 11, W), wall(c, 21, 18, 21, 22, 8, 11, W)
    room(c, 14, 10, 18, 13, 8, 4, "bathroom", [(16, 14)], "dark_oak", "light_blue", 8, LAMP)
    room(c, 20, 10, 27, 13, 8, 4, "storage", [(23, 14)], "dark_oak", "gray", 9, LAMP)
    room(c, 14, 18, 20, 22, 8, 4, "bedroom", [(17, 17)], "dark_oak", "gray", 10, LAMP)
    room(c, 22, 18, 27, 22, 8, 4, "bedroom", [(24, 17)], "dark_oak", "light_blue", 11, LAMP)
    for x in (15, 21, 26):
        k.put(c, x, 11, 15, LAMP)
    k.put(c, 27, 8, 15, "minecraft:potted_fern"), k.put(c, 12, 8, 10, "minecraft:barrel"), tall(c, 10, 8, 10, "south", "dark_oak", "wardrobe"), k.put(c, 11, 11, 12, LAMP), k.put(c, 12, 11, 21, LAMP)
    k.tree(c, 4, 13, 3, "spruce", rng, 8), k.tree(c, 28, 13, 2, "birch", rng, 5)
    return k.finish(c)


# ------------------------------------------------------------------ 2. pátio

@plan("p19_home_courtyard", title="Casa-pátio de barro", function="Moradia para família em clima quente, com galeria em volta de um jardim fechado", organization="Aether Institute", era=2,
      floors=[("Quartos, sala e pátio", 1, 5, 4), ("Terraço e mirante", 6, 10, 9)],
      manual=["Insumos principais: tijolo de barro, arenito liso, terracota, laje de tijolo, abeto. Tudo vanilla, fora a mobília. Lista exata na mesa do Schematicannon.",
              "Implantação: terreno plano de 35 × 33. A porta fica ao norte. As janelas de fora são pequenas e altas; a luz entra pelo pátio.",
              "Circulação: vestíbulo, galeria em volta do pátio e uma porta para cada cômodo. A escada da oficina, no canto sudeste, sobe ao mirante e ao terraço.",
              "Água: a fonte usa oito blocos-fonte. Encher depois de fechar a bacia azul.",
              "Jardim: duas laranjeiras de folha de azaleia e canteiros de flor. Dá para trocar as flores por plantio próprio.",
              "Defesa: fechadas a porta norte e a do terraço, só o pátio fica aberto para o céu. Pôr vidro ou rede se houver monstros que escalam.",
              "Limitações: tijolo de barro resiste menos a explosão que pedra. A mobília da cozinha é decorativa."], **HOME)
def home_courtyard():
    rng = random.Random(1902)
    c = canvas(35, 19, 33)
    MUD, SAND, WOOD, TER = "minecraft:mud_bricks", "minecraft:smooth_sandstone", "minecraft:stripped_spruce_wood", "minecraft:terracotta"
    for x in range(35):                                           # terreno
        for z in range(33):
            d = min(x, z, 34 - x, 32 - z)
            if d < 1 and noise(4, x, z, 3) > .55:
                continue
            k.put(c, x, 0, z, "minecraft:dirt"), k.put(c, x, 1, z, "minecraft:coarse_dirt" if noise(6, x, z, 4) > .62 else "minecraft:grass_block")
    k.fill(c, 15, 1, 0, 19, 1, 1, "minecraft:cut_sandstone")
    # massa das quatro alas, com base de barro e parede caiada
    k.fill(c, 2, 1, 2, 32, 6, 30, SAND), k.fill(c, 2, 1, 2, 32, 2, 30, MUD), k.fill(c, 2, 7, 2, 32, 7, 30, MUD), k.fill(c, 3, 7, 3, 31, 7, 29, AIR)
    k.fill(c, 3, 6, 3, 31, 6, 29, "minecraft:mud_bricks"), k.fill(c, 3, 1, 3, 31, 1, 29, TER)
    for x1, z1, x2, z2 in ((3, 3, 31, 8), (3, 24, 31, 29), (3, 10, 8, 22), (26, 10, 31, 22), (10, 10, 24, 22)):
        k.fill(c, x1, 2, z1, x2, 5, z2, AIR)
    k.fill(c, 9, 7, 9, 25, 7, 23, MUD), k.fill(c, 10, 6, 10, 24, 7, 22, AIR)
    for x in range(4, 32, 3):                                     # pontas de viga no alto da parede
        for z in (1, 31):
            k.put(c, x, 5, z, k.slab("minecraft:spruce_slab", "top"))
    for z in range(4, 30, 3):
        for x in (1, 33):
            k.put(c, x, 5, z, k.slab("minecraft:spruce_slab", "top"))
    for x in range(3, 32):                                        # laje de barro batido e terraço claro
        for z in range(3, 30):
            if k.get(c, x, 6, z) == MUD and k.get(c, x, 7, z) == AIR:
                k.put(c, x, 6, z, "minecraft:cut_sandstone" if z > 23 and 10 < x < 22 else "minecraft:packed_mud" if noise(12, x, z, 4) > .3 else MUD)
    for i in range(2, 33, 5):                                     # ameias baixas arredondadas
        for x, z in ((i, 2), (i, 30), (2, i if i <= 30 else 30), (32, i if i <= 30 else 30)):
            k.put(c, x, 8, z, "minecraft:mud_brick_slab")
    # galeria: colunas, telha e piso
    for x in range(10, 25):
        for z in range(10, 23):
            d = min(x - 10, 24 - x, z - 10, 22 - z)
            k.put(c, x, 1, z, "minecraft:cut_sandstone" if d < 2 else "minecraft:grass_block")
            if d < 3:
                k.put(c, x, 6 if d == 0 else 5, z, k.slab("minecraft:brick_slab", "top" if d == 1 else "bottom"))
    for x in range(11, 24):
        for z in range(11, 22):
            if min(x - 11, 23 - x, z - 11, 21 - z) == 0 and ((x - 11) % 4 == 0 if z in (11, 21) else (z - 11) % 5 == 0):
                k.fill(c, x, 2, z, x, 4, z, WOOD), k.put(c, x, 2, z, MUD)
    # jardim em cruz com fonte
    k.fill(c, 16, 1, 12, 18, 1, 20, "minecraft:cut_sandstone"), k.fill(c, 12, 1, 15, 22, 1, 17, "minecraft:cut_sandstone")
    for a in range(-2, 3):
        for b_ in range(-2, 3):
            if abs(a) + abs(b_) <= 3:
                ring = max(abs(a), abs(b_)) == 2
                k.put(c, 17 + a, 1, 16 + b_, "minecraft:cyan_terracotta"), k.put(c, 17 + a, 2, 16 + b_, "minecraft:prismarine_bricks" if ring else "minecraft:water")
    k.fill(c, 17, 2, 16, 17, 3, 16, "minecraft:chiseled_sandstone"), k.put(c, 17, 4, 16, "minecraft:cut_sandstone_slab")
    for x, z in ((14, 13), (20, 19)):
        k.fill(c, x, 2, z, x, 5, z, S("minecraft:oak_log", axis="y"))
        for a in range(-2, 3):
            for b_ in range(-2, 3):
                for v in range(3):
                    if abs(a) + abs(b_) + v <= 3 and (a or b_ or v):
                        k.put(c, x + a, 5 + v, z + b_, k.leaves(rng.choice(["minecraft:azalea_leaves", "minecraft:azalea_leaves", "minecraft:flowering_azalea_leaves"])), keep=True)
    for x in range(12, 23):
        for z in range(12, 21):
            if k.get(c, x, 1, z) == "minecraft:grass_block" and rng.random() < .5:
                k.put(c, x, 2, z, rng.choice(["minecraft:poppy", "minecraft:allium", "minecraft:short_grass", "minecraft:orange_tulip", "minecraft:fern"]), keep=True)
    # divisórias e portas para a galeria
    D = "minecraft:spruce_door"
    for x in (14, 20):
        wall(c, x, 3, x, 8, 2, 5, SAND)
    wall(c, 3, 16, 8, 16, 2, 5, SAND), wall(c, 26, 16, 31, 16, 2, 5, SAND), wall(c, 13, 24, 13, 29, 2, 5, SAND), wall(c, 21, 24, 21, 29, 2, 5, SAND)
    for x, z, f in ((12, 9, "south"), (22, 9, "south"), (9, 13, "east"), (9, 19, "east"), (25, 13, "west"), (25, 19, "west"), (11, 23, "north"), (17, 23, "north"), (23, 23, "north")):
        wall(c, x, z, x, z, 2, 5, SAND, [(x, z)], D, f)
    k.fill(c, 16, 2, 9, 18, 4, 9, AIR), k.put(c, 16, 4, 9, k.stair("minecraft:smooth_sandstone_stairs", "west", "top")), k.put(c, 18, 4, 9, k.stair("minecraft:smooth_sandstone_stairs", "east", "top"))
    pair(c, 17, 2, 2, "minecraft:dark_oak_door", "north", "east")
    for x in (16, 19):                                            # portal de entrada
        k.fill(c, x, 2, 1, x, 5, 1, "minecraft:cut_sandstone")
    k.fill(c, 16, 6, 1, 19, 6, 1, "minecraft:cut_sandstone"), k.fill(c, 16, 7, 1, 19, 7, 1, "minecraft:brick_slab"), k.fill(c, 17, 4, 2, 18, 4, 2, "minecraft:cyan_terracotta")
    # janelas: treliça de madeira por fora, vidro para o pátio
    for x, z in ((5, 2), (9, 2), (25, 2), (29, 2), (5, 30), (9, 30), (16, 30), (18, 30), (25, 30), (2, 12), (2, 14), (2, 19), (2, 21), (32, 12), (32, 19), (32, 21), (2, 5), (32, 5), (2, 27)):
        k.fill(c, x, 4, z, x, 5, z, "minecraft:spruce_fence")
    for x, z in ((10, 9), (24, 9), (9, 11), (9, 21), (25, 11), (25, 21), (15, 23), (19, 23)):
        k.fill(c, x, 3, z, x, 4, z, "minecraft:glass_pane")
    # cômodos
    room(c, 3, 3, 13, 8, 2, 4, "living", [(12, 9)], "spruce", "orange", 21, LAMP)
    room(c, 21, 3, 31, 8, 2, 4, "kitchen", [(22, 9)], "spruce", "white", 22, LAMP)
    dining(c, 25, 2, 6, 4, "spruce")
    room(c, 3, 10, 8, 15, 2, 4, "bedroom", [(9, 13)], "spruce", "cyan", 23, LAMP)
    room(c, 3, 17, 8, 22, 2, 4, "bedroom", [(9, 19)], "spruce", "yellow", 24, LAMP)
    room(c, 26, 10, 31, 15, 2, 4, "bathroom", [(25, 13)], "spruce", "light_blue", 25, LAMP)
    room(c, 26, 17, 31, 22, 2, 4, "office", [(25, 19)], "spruce", "brown", 26, LAMP)
    room(c, 3, 24, 12, 29, 2, 4, "bedroom", [(11, 23)], "spruce", "red", 27, LAMP)
    room(c, 14, 24, 20, 29, 2, 4, "archive", [(17, 23)], "spruce", "orange", 28, LAMP)
    # mirante no canto sudeste
    k.fill(c, 24, 7, 23, 32, 10, 30, SAND), k.fill(c, 25, 7, 24, 31, 10, 29, AIR), k.fill(c, 24, 7, 23, 32, 7, 30, MUD), k.fill(c, 25, 7, 24, 31, 7, 29, AIR)
    for x in range(26, 31, 2):
        for z in (23, 30):
            k.fill(c, x, 8, z, x, 9, z, AIR)
    for z in range(25, 29, 2):
        for x in (24, 32):
            k.fill(c, x, 8, z, x, 9, z, AIR)
    roof_hip(c, {(x, z) for x in range(23, 34) for z in range(22, 32)}, 11, "minecraft:brick_stairs", "minecraft:brick_slab")
    steps(c, 23, 2, 28, "east", 5, "minecraft:spruce_stairs", 1, SAND)
    k.fill(c, 24, 7, 27, 28, 7, 27, IN), k.fill(c, 25, 7, 29, 27, 7, 29, AIR)
    wall(c, 24, 25, 24, 25, 7, 8, SAND, [(24, 25)], D, "west")
    room(c, 22, 24, 31, 26, 2, 4, "workshop", [(23, 23)], "spruce", "brown", 29, LAMP)
    k.fill(c, 24, 7, 28, 24, 10, 28, SAND)
    sofa(c, 29, 7, 29, "north", 3, "orange"), k.put(c, 30, 7, 27, S("mcwfurnitures:spruce_coffee_table", connection="with_leg")), k.put(c, 28, 10, 25, LAMP)
    k.fill(c, 25, 11, 25, 31, 11, 25, S("minecraft:stripped_spruce_log", axis="x"))
    # cúpula de cobre sobre a sala
    disc(c, 7, 6, 6, 3, AIR), dome(c, 7, 7, 6, 4, 4, "minecraft:waxed_oxidized_cut_copper"), k.put(c, 7, 12, 6, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False)), k.put(c, 7, 10, 6, LAMP)
    # terraço com pérgula sobre a biblioteca
    for x in (12, 16, 20):
        for z in (25, 29):
            k.fill(c, x, 7, z, x, 9, z, "minecraft:spruce_fence")
    for x in range(11, 22):
        for z in (25, 29):
            k.put(c, x, 10, z, S("minecraft:stripped_spruce_log", axis="x"))
    for x in range(11, 22, 2):
        k.fill(c, x, 11, 24, x, 11, 29, S("minecraft:spruce_slab", type="bottom", waterlogged=False))
    sofa(c, 14, 7, 28, "north", 3, "red"), k.put(c, 15, 7, 26, S("mcwfurnitures:spruce_coffee_table", connection="with_leg"))
    for x, z in ((4, 28), (6, 28), (8, 28), (4, 25)):
        k.put(c, x, 7, z, S("minecraft:decorated_pot", facing="north", cracked=False, waterlogged=False))
    for x, z in ((15, 4), (19, 4)):
        k.put(c, x, 2, z, S("minecraft:decorated_pot", facing="south", cracked=False, waterlogged=False))
    k.put(c, 17, 5, 5, LAMP)
    for x, z in ((10, 10), (24, 10), (10, 22), (24, 22)):
        k.put(c, x, 5, z, LAMP)
    k.tree(c, 1, 2, 31, "acacia", rng, 4)
    return k.finish(c)


# ------------------------------------------------------------------ 3. palafita

def hut(c, cx, cz, r, y, h, wall_, post, roof, floor, over=1):
    """Cabana redonda sobre piso em y: parede de h blocos e telhado cônico de palha."""
    disc(c, cx, y, cz, r, floor)
    cylinder(c, cx, y + 1, y + h, cz, r, wall_)
    for i in range(12):
        a = math.tau * i / 12
        x, z = cx + round(math.cos(a) * r), cz + round(math.sin(a) * r)
        k.fill(c, x, y + 1, z, x, y + h, z, post)
    top = r + over
    for v in range(top + 1):
        R = top - v
        band = v % 4 == 0 and R > 1                               # amarração escura a cada quatro fiadas
        disc(c, cx, y + h + v, cz, R, "minecraft:spruce_planks" if band else roof, R - 1.7 if R > 1 else -1)
    k.fill(c, cx, y + h + top + 1, cz, cx, y + h + top + 2, cz, "minecraft:jungle_fence")


@plan("p19_home_lake", title="Palafita do lago", function="Moradia e base de pesca para três pessoas, sobre estacas, com cais para barco", organization="Abyssal Research", era=2,
      floors=[("Cais", 4, 7, 5), ("Cabanas e varanda", 7, 11, 9), ("Mezanino", 12, 16, 14)],
      manual=["Insumos principais: bambu, selva, mangue e palha do Beach Party. Lista exata na mesa do Schematicannon.",
              "Implantação: a passarela norte encosta na margem com o piso em y=7. A lâmina d'água fica entre y=2 e y=3, logo abaixo do cais em y=4. As estacas vão até y=0: prolongar com tronco se o lago for fundo.",
              "Impressão: usar o modo que não substitui água por ar. A planta não traz água.",
              "Circulação: passarela, varanda central, cabana grande com sala e cozinha, cabana de dormir a leste e banho a oeste. Escada de três degraus desce ao cais.",
              "Mezanino: a escada de mão junto à parede leva à cama de hóspede, sob o cone.",
              "Segurança: a palha queima. O fogo central vem apagado e fica sobre pedra. Acender só com a base de pedra completa.",
              "Limitações: barco, rede e vara de pesca não vêm na planta. Pôr o barco ao lado do cais, em água de um bloco ou mais."], **HOME)
def home_lake():
    rng = random.Random(1903)
    c = canvas(35, 27, 35)
    DECK, LOG, THATCH, BAM = "minecraft:jungle_planks", S("minecraft:stripped_jungle_log", axis="y"), "beachparty:thatch", "minecraft:bamboo_planks"
    RAILF = "minecraft:jungle_fence"
    # varanda, passarelas e estacas
    deck = {(x, z) for x in range(11, 24) for z in range(9, 17)} | {(x, z) for x in range(16, 19) for z in range(0, 10)} | {(x, z) for x in range(19, 24) for z in range(16, 25)}
    for x, z in deck:
        k.put(c, x, 7, z, DECK if (x + z) % 5 else "minecraft:mangrove_planks")
    huts = ((12, 23, 8), (27, 11, 5), (7, 9, 3))
    hut(c, *huts[0], 7, 5, "minecraft:mangrove_planks", "minecraft:stripped_jungle_wood", THATCH, "minecraft:bamboo_mosaic")
    hut(c, *huts[1], 7, 4, DECK, "minecraft:stripped_mangrove_wood", THATCH, "minecraft:bamboo_mosaic")
    hut(c, *huts[2], 7, 4, BAM, "minecraft:stripped_jungle_wood", THATCH, "minecraft:bamboo_mosaic")
    for cx, cz, r in huts:
        for i in range(8 if r > 3 else 4):
            a = math.tau * (i + .5) / (8 if r > 3 else 4)
            x, z = cx + round(math.cos(a) * r), cz + round(math.sin(a) * r)
            k.fill(c, x, 0, z, x, 6, z, LOG)
        k.fill(c, cx, 0, cz, cx, 6, cz, LOG)
        for x in range(cx - r, cx + r + 1):
            k.put(c, x, 6, cz, S("minecraft:stripped_jungle_log", axis="x"))
        for z in range(cz - r, cz + r + 1):
            k.put(c, cx, 6, z, S("minecraft:stripped_jungle_log", axis="z"))
    for x, z in ((16, 1), (18, 1), (16, 5), (18, 5), (11, 13), (16, 10), (23, 9), (18, 15), (23, 16), (23, 24), (23, 20)):
        k.fill(c, x, 0, z, x, 6, z, LOG)
    for z in (1, 5):                                              # travessas em X entre as estacas da passarela
        k.put(c, 17, 6, z, S("minecraft:stripped_jungle_log", axis="x"))
    # cais baixo com escada
    dock = {(x, z) for x in range(24, 32) for z in range(22, 32)} - {(x, z) for x in range(27, 32) for z in range(25, 29)}
    for x, z in dock:
        k.put(c, x, 4, z, "minecraft:mangrove_planks")
    for x, z in ((24, 22), (31, 22), (24, 31), (31, 31), (26, 26), (31, 24), (31, 29), (24, 27)):
        k.fill(c, x, 0, z, x, 5, z, LOG)
    for x, z in ((31, 22), (31, 31), (26, 26)):
        k.put(c, x, 6, z, "minecraft:lantern")
    steps(c, 26, 5, 20, "west", 3, "minecraft:jungle_stairs", 2)
    k.fill(c, 24, 4, 20, 28, 4, 22, "minecraft:mangrove_planks"), k.fill(c, 28, 0, 20, 28, 3, 20, LOG)
    # guarda-corpo da varanda
    inside = lambda x, z: any(math.hypot(x - a, z - b_) <= r + 1.4 for a, b_, r in huts)
    for x, z in deck:
        if not inside(x, z) and any((x + a, z + b_) not in deck and not inside(x + a, z + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            if z > 0 and not (x == 23 and z in (20, 21)):
                k.put(c, x, 8, z, RAILF)
    for x, z in ((16, 9), (18, 9), (23, 24), (16, 3), (18, 3)):
        k.put(c, x, 9, z, "minecraft:lantern")
    # portas e janelas redondas
    for x, z, f in ((17, 17, "north"), (22, 11, "west"), (10, 9, "east")):
        dx, dz = VEC[f]
        for s in (-1, 0, 1):
            k.fill(c, x + dx * s, 8, z + dz * s, x + dx * s, 9, z + dz * s, AIR), k.protect(c, *[(x + dx * s, v, z + dz * s) for v in (8, 9)])
        k.door(c, x, 8, z, "minecraft:jungle_door", f)
        for a in (-1, 1):
            p = (x + a, z) if f == "north" else (x, z + a)
            k.fill(c, p[0], 8, p[1], p[0], 9, p[1], "minecraft:stripped_jungle_wood", keep=True)
    G = "minecraft:glass_pane"
    for cx, cz, r in huts:
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                n = k.get(c, x, 9, z)
                a = math.degrees(math.atan2(z - cz, x - cx)) % 45
                if n in (DECK, "minecraft:mangrove_planks") and 12 < a < 33 and r > 3:
                    k.fill(c, x, 9, z, x, 10, z, G)
    k.put(c, 4, 9, 9, G), k.put(c, 7, 9, 12, G)
    # cabana grande: fogo central, sala, cozinha e jantar
    disc(c, 12, 7, 23, 1.3, "minecraft:cobblestone"), k.put(c, 12, 8, 23, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
    sofa(c, 8, 8, 22, "east", 3, "green"), k.put(c, 9, 8, 23, CARPET.format("lime")), k.put(c, 9, 8, 22, CARPET.format("lime")), k.put(c, 9, 8, 24, CARPET.format("lime"))
    k.put(c, 7, 8, 20, "minecraft:potted_bamboo"), tall(c, 6, 8, 19, "east", "jungle")
    for i, b_ in enumerate((S("refurbished_furniture:light_fridge", facing="north", open=False), S("refurbished_furniture:jungle_kitchen_drawer", facing="north", open=False),
                            S("refurbished_furniture:jungle_kitchen_sink", facing="north"), S("refurbished_furniture:light_stove", facing="north", open=False),
                            S("refurbished_furniture:jungle_kitchen_drawer", facing="north", open=False))):
        k.put(c, 10 + i, 8, 30, b_)
    k.put(c, 10, 9, 30, S("refurbished_furniture:light_freezer", facing="north", open=False)), k.put(c, 15, 8, 29, "minecraft:barrel")
    dining(c, 16, 8, 22, 3, "jungle", "z")
    # mezanino sob o cone
    for x in range(4, 21):
        for z in range(25, 32):
            if math.hypot(x - 12, z - 23) <= 7.3:
                k.put(c, x, 12, z, "minecraft:bamboo_mosaic", keep=True)
    for x in range(5, 20):
        if k.get(c, x, 12, 25) == "minecraft:bamboo_mosaic":
            k.put(c, x, 13, 25, RAILF, keep=True)
    k.fill(c, 9, 8, 26, 9, 12, 26, S("minecraft:ladder", facing="east", waterlogged=False)), k.fill(c, 8, 8, 26, 8, 12, 26, "minecraft:stripped_jungle_wood")
    # mais uso no salão: tapete em volta do fogo, bancada de pesca, estante e despensa
    for x in range(9, 16):
        for z in range(20, 27):
            if 1.6 < math.hypot(x - 12, z - 23) < 3.2:
                k.put(c, x, 8, z, CARPET.format("brown" if (x + z) % 2 else "orange"), keep=True)
    tall(c, 7, 8, 18, "south", "jungle"), tall(c, 8, 8, 17, "south", "jungle"), tall(c, 9, 8, 17, "south", "jungle")
    k.put(c, 12, 8, 16, S("mcwfurnitures:jungle_modern_desk", facing="north", connection="single")), k.put(c, 13, 8, 16, "minecraft:crafting_table"), k.put(c, 12, 9, 16, "supplementaries:jar")
    k.put(c, 18, 8, 26, "minecraft:barrel"), k.put(c, 18, 8, 27, "minecraft:barrel"), k.put(c, 18, 9, 27, "minecraft:barrel"), k.put(c, 17, 8, 28, "minecraft:loom")
    sofa(c, 11, 8, 19, "south", 3, "green")
    k.put(c, 5, 8, 23, "minecraft:potted_fern"), k.put(c, 5, 8, 26, S("minecraft:decorated_pot", facing="east", cracked=False, waterlogged=False))
    for z, q in ((27, "foot"), (28, "head")):
        k.put(c, 12, 13, z, S("minecraft:green_bed", facing="south", part=q, occupied=False))
    k.put(c, 13, 13, 28, S("handcrafted:jungle_nightstand", facing="north", color="none", waterlogged=False)), k.put(c, 11, 13, 28, "minecraft:barrel"), k.fill(c, 10, 13, 26, 14, 13, 26, CARPET.format("lime"))
    k.put(c, 12, 11, 26, LAMP), k.put(c, 9, 11, 25, LAMP), k.put(c, 16, 11, 26, LAMP)
    k.fill(c, 12, 16, 22, 12, 19, 22, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, 12, 15, 22, LAMP)
    # cabana de dormir
    for a, col in ((-1, "cyan"), (1, "cyan")):
        for x, q in ((29, "foot"), (30, "head")):
            k.put(c, x, 8, 11 + a, S(f"minecraft:{col}_bed", facing="east", part=q, occupied=False))
    k.put(c, 30, 8, 11, S("handcrafted:jungle_nightstand", facing="west", color="none", waterlogged=False)), k.put(c, 30, 9, 11, "minecraft:lantern")
    tall(c, 26, 8, 15, "north", "jungle", "wardrobe"), tall(c, 27, 8, 15, "north", "jungle", "wardrobe")
    k.put(c, 26, 8, 7, S("mcwfurnitures:jungle_modern_desk", facing="north", connection="single")), k.put(c, 26, 9, 7, "supplementaries:book_pile"), k.put(c, 26, 8, 8, S("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    k.fill(c, 25, 8, 10, 28, 8, 12, CARPET.format("cyan"), keep=True), k.put(c, 28, 8, 7, "minecraft:potted_fern"), k.put(c, 27, 13, 11, LAMP), k.fill(c, 27, 14, 11, 27, 16, 11, S("minecraft:chain", axis="y", waterlogged=False))
    # banho
    k.put(c, 6, 8, 11, S("refurbished_furniture:white_toilet", facing="north")), k.put(c, 8, 8, 11, S("refurbished_furniture:white_basin", facing="north"))
    k.put(c, 6, 8, 7, S("refurbished_furniture:white_bath", facing="east", type="bottom")), k.put(c, 7, 8, 7, S("refurbished_furniture:white_bath", facing="east", type="head")), k.put(c, 8, 8, 7, "minecraft:potted_bamboo"), k.put(c, 7, 13, 9, LAMP), k.put(c, 7, 14, 9, S("minecraft:chain", axis="y", waterlogged=False))
    # vida ao ar livre: bancos, varal de peixe e barris no cais
    sofa(c, 19, 8, 10, "south", 3, "white"), k.put(c, 20, 8, 12, S("mcwfurnitures:jungle_coffee_table", connection="with_leg"))
    for x in (12, 14):
        k.fill(c, x, 8, 10, x, 9, 10, RAILF)
    k.fill(c, 12, 10, 10, 14, 10, 10, S("minecraft:stripped_jungle_log", axis="x")), k.put(c, 13, 9, 10, "minecraft:dried_kelp_block")
    for x, z in ((25, 30), (26, 30), (25, 29), (30, 30)):
        k.put(c, x, 5, z, "minecraft:barrel")
    k.put(c, 29, 5, 31, "minecraft:composter"), k.put(c, 30, 5, 23, "minecraft:barrel")
    return k.finish(c)
