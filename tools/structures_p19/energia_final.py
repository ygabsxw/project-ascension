"""Usina termelétrica da Helios: torre de resfriamento, caldeira aberta, casa de turbinas e pátio de carvão. Tudo desligado."""
from __future__ import annotations

import functools
import math
import random

from structures_p19 import veiculos_vagao
from structures_p19.terra_util import *
from structures_p19.veiculos_achados import flora, stamp

SLUG = "p19_helios_thermal_plant"
G = 4                                                             # camada do piso
CONC, STEEL, IRON, GIRDER = "immersiveengineering:concrete", "immersiveengineering:sheetmetal_steel", "create:industrial_iron_block", "create:metal_girder"
WHT, ORA, CYA, LGR, GRY = (f"minecraft:{n}_concrete" for n in ("white", "orange", "cyan", "light_gray", "gray"))
CLAD, CLAD_O = "immersiveengineering:sheetmetal_colored_white", "immersiveengineering:sheetmetal_colored_orange"
BARS, GLASS, STAIR = "minecraft:iron_bars", "minecraft:glass", "minecraft:polished_andesite_stairs"
BELT, COAL = "minecraft:polished_blackstone", ("minecraft:black_concrete_powder", "minecraft:black_concrete_powder", "minecraft:gravel")
SEAMS = (48, 88)
DECKS = (4, 12, 20, 28, 36)


def tube(c, a, b, r, mat, ring=None, every=5, inside=None):
    """Tubo ou tambor horizontal entre a e b (mesmo y), com anéis."""
    ax = 0 if a[0] != b[0] else 2
    n = math.ceil(r)
    for i in range(abs(b[ax] - a[ax]) + 1):
        for u in range(-n, n + 1):
            for v in range(-n, n + 1):
                d = math.hypot(u, v)
                if d > r + .3:
                    continue
                p = (min(a[0], b[0]) + i, a[1] + v, a[2] + u) if ax == 0 else (a[0] + u, a[1] + v, min(a[2], b[2]) + i)
                core = inside is not None and d <= r - .8 and 0 < i < abs(b[ax] - a[ax])
                k.put(c, *p, inside if core else ring if ring and i % every == every // 2 else mat)


def tower(c, X, Z, r0, H):
    """Torre hiperbólica: anel de pilares em X, bacia seca, passarela, coluna central e calhas de distribuição."""
    neck, yt = r0 * .6, H * .76
    b = yt / math.sqrt((r0 / neck) ** 2 - 1)
    rad = lambda h: neck * math.sqrt(1 + ((h - yt) / b) ** 2)
    n = r0 + 2
    for dx in range(-n, n + 1):
        for dz in range(-n, n + 1):
            d, ang = math.hypot(dx, dz), math.atan2(dz, dx)
            if d <= r0 + 1.4:
                wet = noise(4, X + dx, Z + dz, 4)
                k.put(c, X + dx, G, Z + dz, CONC if d > r0 - 1 else "minecraft:cyan_terracotta" if wet < .5 else "minecraft:mud" if wet < .68 else "minecraft:moss_block")
            if r0 + .3 < d <= r0 + 1.4:
                k.put(c, X + dx, G + 1, Z + dz, CONC)
            for h in range(6, H + 1):
                r = rad(h)
                if r - 1.2 < d <= r + .1:
                    arc = ang * r
                    streak = noise(21, arc * 1.6 + 200, h * .22, 3)
                    m = ORA if h >= H - 2 else CYA if h == H - 4 else LGR if streak < .56 else CONC if streak < .8 else "minecraft:andesite"
                    for t in (math.pi / 2, -math.pi / 2, math.pi):     # sol da Helios na casca
                        q = (ang - t + math.pi) % math.tau - math.pi
                        s = math.hypot(q * r, h - 25)
                        if s < 3.6 or 4.8 < s < 7 and int((math.atan2(h - 25, q * r) / math.tau * 12 + .25) * 2) % 2 == 0:
                            m = ORA
                    k.put(c, X + dx, G + h, Z + dz, m)
    for i in range(20):                                           # pilares inclinados cruzados
        a = math.tau * i / 20
        for s in (-1, 1):
            for h in range(1, 7):
                t = a + s * .07 * (h - 1)
                k.put(c, X + round(math.cos(t) * (rad(h) - .6)), G + h, Z + round(math.sin(t) * (rad(h) - .6)), CONC)
    # passarela leste-oeste e coluna de subida
    for x in range(X - n, X + n + 1):
        for z in (Z - 1, Z, Z + 1):
            k.fill(c, x, G + 2, z, x, G + 5, z, AIR)
            k.put(c, x, G + 1, z, "minecraft:polished_andesite" if abs(x - X) <= r0 - 1 else k.slab("minecraft:polished_andesite_slab"))
    top = G + 11
    for i in range(12):                                           # calhas radiais e anel de serviço
        a = math.tau * i / 12
        for t in range(3, int(rad(11)) + 1):
            k.put(c, X + round(math.cos(a) * t), top, Z + round(math.sin(a) * t), CONC if i % 3 else "minecraft:polished_andesite")
    disc(c, X, top, Z, 10, "minecraft:polished_andesite", 8.2), disc(c, X, top, Z, 3.2, "minecraft:polished_andesite")
    for dx in range(-r0, r0 + 1):                                 # enchimento que sobrou, em três setores
        for dz in range(-r0, r0 + 1):
            d, ang = math.hypot(dx, dz), math.atan2(dz, dx) % math.tau
            if 3.6 < d < rad(9) - 1 and int(ang / math.tau * 6) in (1, 3, 4) and noise(6, dx + 40, dz + 40, 3) < .72:
                k.put(c, X + dx, G + 9, Z + dz, "minecraft:waxed_weathered_copper_grate")
                if (dx + dz) % 5 == 0 and noise(8, dx + 40, dz + 40, 3) < .5:
                    k.put(c, X + dx, G + 10, Z + dz, "minecraft:waxed_weathered_copper_grate", keep=True)
    k.fill(c, X - 1, G + 2, Z - 1, X + 1, top + 2, Z + 1, CLAD_O), k.fill(c, X - 2, G + 1, Z - 2, X + 2, G + 1, Z + 2, "minecraft:polished_andesite")
    k.fill(c, X - 1, top + 3, Z - 1, X + 1, top + 3, Z + 1, "minecraft:waxed_weathered_cut_copper")
    for y in range(G + 2, top + 1):
        k.put(c, X, y, Z + 2, S("minecraft:ladder", facing="south", waterlogged=False))
    for z in (Z + 2, Z - 2):
        for y in range(G + 2, G + 5):
            k.put(c, X, y, Z - 2, AIR)
    eq(c, X + 2, G + 2, Z, "create:mechanical_pump", facing="east"), eq(c, X + 2, G + 3, Z, "create:fluid_valve", facing="south", axis_along_first="false", enabled="false")


def stack(c, X, Z, top):
    """Chaminé listrada com dois anéis de inspeção."""
    for y in range(G - 1, top + 1):
        r = 3.9 - 1.5 * min(1, (y - G) / 40)
        band = ORA if (top - y) // 5 % 2 == 0 else WHT
        m = band if y > top - 30 else "minecraft:bricks" if y < G + 7 else LGR if noise(5, y * 2.1, X, 3) < .7 else CONC
        disc(c, X, y, Z, r - 1, AIR if y > G else CONC), disc(c, X, y, Z, r, m, r - 1)
    for y in (G + 24, G + 46):
        disc(c, X, y, Z, 4.4, IRON, 2.6), disc(c, X, y + 1, Z, 4.4, BARS, 3.7)
    k.fill(c, X, G + 1, Z + 3, X, G + 2, Z + 4, AIR)


def boiler(c):
    """Caldeira suspensa em pórtico aberto: cinco níveis, fornalha visitável, tambor e bunker."""
    x1, z1, x2, z2, top = 68, 10, 84, 28, 43
    k.fill(c, x1, G, z1, x2, G, z2, CONC)
    for y in DECKS[1:]:
        k.fill(c, x1, y, z1, x2, y, z2, IRON)
        for x in range(x1, x2 + 1):
            for z in (z1, z2):
                k.put(c, x, y + 1, z, BARS)
        for z in range(z1, z2 + 1):
            for x in (x1, x2):
                k.put(c, x, y + 1, z, BARS)
    for x in (x1, 76, x2):                                        # pórtico
        for z in (z1, 19, z2):
            if (x, z) != (76, 19):
                k.fill(c, x, G + 1, z, x, top, z, STEEL)
    for y in (top,):
        for z in (z1, 19, z2):
            k.fill(c, x1, y, z, x2, y, z, STEEL)
        for x in (x1, 76, x2):
            k.fill(c, x, y, z1, x, y, z2, STEEL)
    for i, (a, b) in enumerate(zip(DECKS, DECKS[1:] + (top,))):   # contraventos em X alternados
        for x in (x1, x2):
            line(c, (x, a + 1, z1 if i % 2 else 19), (x, b, 19 if i % 2 else z1), ORA, keep=True)
        line(c, (x1 if i % 2 else 76, a + 1, z1), (76 if i % 2 else x1, b, z1), ORA, keep=True), line(c, (76 if i % 2 else x2, a + 1, z1), (x2 if i % 2 else 76, b, z1), ORA, keep=True)
    for x in range(x1, x2 + 1):                                   # telha só na metade norte, com falhas
        for z in range(z1, 20):
            if noise(12, x, z, 3) < .62:
                k.put(c, x, top + 1, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))
    # corpo da caldeira
    a1, b1, a2, b2 = 71, 13, 81, 22
    for y in range(8, 36):
        t = max(0, 12 - y)
        for x in range(a1 + t, a2 - t + 1):
            for z in range(b1 + t, b2 - t + 1):
                skin = x in (a1 + t, a2 - t) or z in (b1 + t, b2 - t)
                if y < 12 or y in (12, 35):
                    k.put(c, x, y, z, STEEL)
                elif skin:
                    k.put(c, x, y, z, CLAD_O if y % 8 == 2 else IRON if y % 4 == 2 else CLAD if y > 12 else STEEL)
                elif x in (a1 + t + 1, a2 - t - 1) or z in (b1 + t + 1, b2 - t - 1):
                    k.put(c, x, y, z, S("minecraft:polished_basalt", axis="y") if (x + z) % 2 else "minecraft:waxed_oxidized_copper") if y > 12 else k.put(c, x, y, z, AIR)
                else:
                    k.put(c, x, y, z, AIR)
    k.fill(c, 75, 13, b2 - 1, 77, 15, b2, AIR), k.fill(c, 74, 13, b2, 74, 16, b2, ORA), k.fill(c, 78, 13, b2, 78, 16, b2, ORA), k.fill(c, 74, 16, b2, 78, 16, b2, ORA)     # boca da fornalha
    for x, z in ((73, 15), (79, 15), (73, 20), (79, 20)):
        eq(c, x, 13, z, "create:blaze_burner", blaze="none", facing="south")
    for x, z in ((75, 17), (76, 16), (77, 17), (76, 18)):         # cinza fria
        k.put(c, x, 13, z, k.slab("minecraft:tuff_slab"))
    for x in (74, 78):                                            # bocais dos queimadores e visores, nível 20
        k.put(c, x, 22, b2, "minecraft:waxed_copper_block"), k.put(c, x, 22, b2 + 1, "minecraft:waxed_cut_copper"), k.put(c, x, 23, b2, "minecraft:orange_stained_glass")
    # escadas empilhadas na face sul
    for y in DECKS[:-1]:
        k.fill(c, 71, y + 8, 27, 78, y + 8, 27, AIR), k.fill(c, 71, y + 9, 26, 77, y + 9, 26, BARS)
        flight(c, 71, y + 1, 27, "east", 8, STAIR)
    for y in DECKS[1:-1]:
        k.put(c, 71, y + 1, 26, BARS)
    # tambor de vapor, descidas e tubulação até as turbinas
    tube(c, (70, 40, 17), (82, 40, 17), 2, WHT, ORA, 4)
    for x in (71, 81):
        k.fill(c, x, 37, 16, x, 38, 18, STEEL)
    for x in (73, 76, 79):
        k.fill(c, x, 36, 17, x, 37, 17, "minecraft:waxed_cut_copper")
    k.fill(c, 82, 38, 19, 82, 40, 19, "minecraft:waxed_cut_copper"), k.fill(c, 82, 40, 20, 82, 40, 24, "minecraft:waxed_cut_copper"), k.fill(c, 82, 23, 24, 82, 40, 24, "minecraft:waxed_cut_copper"), k.fill(c, 82, 23, 24, 82, 23, 38, "minecraft:waxed_cut_copper")
    k.fill(c, 82, 13, 38, 82, 23, 38, "minecraft:waxed_cut_copper")
    for z in (26, 30, 34):
        k.put(c, 82, 23, z, ORA)
    k.fill(c, 82, G + 1, 32, 82, 22, 32, GIRDER)
    # bunker de carvão junto da galeria
    k.fill(c, 82, 22, 11, 83, 27, 14, STEEL), k.fill(c, 82, 21, 12, 83, 21, 13, IRON)
    # baú do operador e bancada, nível 12
    chest(c, 70, 13, 24, SLUG + "_boiler", "east"), k.put(c, 70, 13, 25, "minecraft:smithing_table"), k.put(c, 80, 13, 24, "minecraft:barrel")
    for x, y in ((73, 20), (79, 28), (72, 36)):
        eq(c, x, y + 1, 24, "create:fluid_tank", bottom="true", top="true", shape="plain")
    k.fill(c, 73, 21, 23, 79, 21, 23, BARS)
    # precipitador e dutos até a chaminé
    k.fill(c, 60, 12, 12, 66, 20, 22, CLAD), k.fill(c, 61, 13, 13, 65, 19, 21, AIR), k.fill(c, 60, 16, 12, 66, 16, 22, CLAD_O), k.fill(c, 61, 16, 13, 65, 16, 21, AIR)
    for z in (14, 17, 20):
        k.fill(c, 60, 12, z, 60, 20, z, IRON), k.fill(c, 66, 12, z, 66, 20, z, IRON)
        for i in range(3):
            k.fill(c, 61 + i, 11 - i, z - 1 + (i > 1), 65 - i, 11 - i, z + 1 - (i > 1), STEEL)
    for x in (60, 66):
        for z in (12, 17, 22):
            k.fill(c, x, G + 1, z, x, 11, z, STEEL)
    k.fill(c, 60, 21, 13, 66, 21, 21, IRON), k.fill(c, 62, 22, 15, 64, 22, 19, STEEL)
    for y in range(14, 19):
        for z in range(15, 20):
            if y in (14, 18) or z in (15, 19):
                k.fill(c, 66, y, z, 70, y, z, GRY), k.fill(c, 58, y, z, 60, y, z, GRY)
    k.fill(c, 67, 15, 16, 70, 17, 18, STEEL), k.fill(c, 59, 15, 16, 59, 17, 18, STEEL)
    # passadiços do nível 12 ao precipitador e do nível 28 ao anel da chaminé
    k.fill(c, 67, 12, 12, 67, 12, 14, IRON), k.fill(c, 66, 13, 13, 68, 14, 13, AIR), k.put(c, 67, 13, 12, BARS), k.put(c, 67, 13, 14, BARS)
    for x in (62, 64):
        k.fill(c, x, 16, 14, x, 19, 20, BARS)
    k.fill(c, 60, 28, 16, 67, 28, 18, IRON), k.fill(c, 59, 29, 17, 68, 29, 17, AIR), k.fill(c, 60, 29, 16, 67, 29, 16, BARS), k.fill(c, 60, 29, 18, 67, 29, 18, BARS)
    eq(c, 63, G + 1, 25, "create:encased_fan", facing="north"), k.fill(c, 62, G + 1, 26, 64, G + 3, 27, STEEL), k.put(c, 63, G + 2, 25, STEEL)


def hall(c):
    """Casa de turbinas: nave em arco, ponte rolante, conjunto aberto para revisão e sala de controle envidraçada."""
    x1, z1, x2, z2, F = 50, 36, 85, 54, G + 1
    arch = lambda z: 19 + round(5.4 * math.sqrt(max(0, 1 - ((z - 45) / 9.6) ** 2)))
    k.fill(c, x1, G, z1, x2, G, z2, CONC)
    k.fill(c, x1 + 1, F, z1 + 1, x2 - 1, 19, z2 - 1, AIR)
    for x in range(x1 + 1, x2):                                   # piso em placas
        for z in range(z1 + 1, z2):
            k.put(c, x, G, z, "minecraft:polished_andesite" if (x // 3 + z // 3) % 2 else LGR)
    for x in range(x1, x2 + 1):
        pil = (x - x1) % 5 == 0
        for z in (z1, z2):
            for y in range(F, 20):
                k.put(c, x, y, z, WHT if pil else "minecraft:bricks" if y < 8 else CLAD_O if y == 17 else CLAD if y > 17 or y == 8 else GLASS if noise(31, x, y + z, 2) < .8 else AIR)
            if pil:
                k.fill(c, x, F, z + (-1 if z == z1 else 1), x, 14, z + (-1 if z == z1 else 1), CONC), k.put(c, x, 15, z + (-1 if z == z1 else 1), k.slab("minecraft:smooth_stone_slab"))
    for z in range(z1, z2 + 1):
        h = arch(z)
        for x in range(x1, x2 + 1):
            rib = (x - x1) % 5 == 0
            sky = abs(z - 45) < 2 and not rib
            k.put(c, x, h, z, IRON if rib else (GLASS if noise(33, x, z, 2) < .74 else AIR) if sky else CLAD if noise(35, x, z, 3) < .8 else STEEL)
            nb = arch(z + (-1 if z < 45 else 1)) if z != 45 else h
            for y in range(max(20, nb + 1), h):
                k.put(c, x, y, z, IRON if rib else CLAD)
        for x in (x1, x2):                                        # empenas
            for y in range(F, h):
                k.put(c, x, y, z, WHT if (z - z1) % 6 == 0 else "minecraft:bricks" if y < 8 else CLAD_O if y == 17 else GLASS if 9 < y < 16 and noise(37, z, y, 2) < .8 else CLAD)
    k.fill(c, x1, F, 47, x1, F + 5, 51, AIR), k.fill(c, x1, F + 6, 46, x1, F + 6, 52, ORA), k.fill(c, x1, F, 46, x1, F + 5, 46, ORA), k.fill(c, x1, F, 52, x1, F + 5, 52, ORA)      # portão
    k.fill(c, x1 - 1, F + 5, 46, x1 - 1, F + 6, 52, IRON)
    for x in (73, 74):
        k.fill(c, x, F, z1, x, F + 2, z1, AIR)
    k.fill(c, 72, F + 3, z1 - 1, 75, F + 3, z1 - 1, k.slab("minecraft:smooth_stone_slab"))
    # ponte rolante sobre consolos
    for z in (37, 53):
        k.fill(c, x1 + 1, 16, z, x2 - 1, 16, z, IRON)
    for x in (69, 70, 71):
        k.fill(c, x, 17, 37, x, 17, 53, ORA if x != 70 else GRY), k.put(c, x, 17, 37, IRON), k.put(c, x, 17, 53, IRON)
    for z in range(37, 54):
        k.put(c, 69, 18, z, BARS), k.put(c, 71, 18, z, BARS)
    k.fill(c, 69, 18, 45, 71, 18, 48, STEEL), k.fill(c, 70, 17, 46, 70, 17, 47, AIR), eq(c, 70, 17, 46, "create:rope_pulley", axis="x"), eq(c, 70, 19, 46, "create:gearbox", axis="y")
    k.fill(c, 70, 14, 46, 70, 16, 46, S("minecraft:chain", axis="y", waterlogged=False)), k.fill(c, 70, 13, 45, 70, 13, 47, GIRDER)
    # conjunto turbina e gerador sobre bloco de fundação
    k.fill(c, 57, F, 44, 83, F, 50, CONC), k.fill(c, 57, F, 44, 83, F, 44, "minecraft:smooth_stone"), k.fill(c, 57, F, 50, 83, F, 50, "minecraft:smooth_stone")
    AX = 9
    for a, b, r in ((59, 63, 1.6), (65, 72, 2.9)):
        tube(c, (a, AX, 47), (b, AX, 47), r, WHT, ORA, 4, AIR)
        k.fill(c, a + 1, F + 1, 46, a + 1, AX - 2, 48, IRON), k.fill(c, b - 1, F + 1, 46, b - 1, AX - 2, 48, IRON)
    for x in range(66, 72):                                       # tampa da turbina de baixa retirada: rotor à mostra
        for z in range(44, 51):
            k.fill(c, x, AX + 1, z, x, AX + 3, z, AIR)
        for z in range(45, 50):
            for y in range(AX - 2, AX + 2):
                d = math.hypot(z - 47, y - AX)
                if x % 2 == 0 and d <= 1.7:
                    k.put(c, x, y, z, "minecraft:waxed_exposed_cut_copper" if d > .5 else IRON)
    for x in range(58, 77):
        k.put(c, x, AX, 47, st("create:shaft", axis="x")) if k.is_air(c, x, AX, 47) else None
    eq(c, 74, AX, 47, "create:flywheel", axis="x"), k.fill(c, 74, F + 1, 47, 74, F + 1, 47, IRON)
    k.fill(c, 77, F + 1, 45, 82, AX + 2, 49, CLAD_O), k.fill(c, 78, AX + 3, 46, 81, AX + 3, 48, IRON), k.fill(c, 77, AX - 1, 45, 82, AX - 1, 49, CYA)       # gerador
    for x in (78, 80, 81):
        k.fill(c, x, AX, 49, x, AX + 1, 49, "minecraft:waxed_copper_block")
    for x in (78, 80):
        eq(c, x, AX, 50, "createaddition:alternator", facing="south"), k.fill(c, x, F + 1, 50, x, AX - 1, 50, IRON)
    k.fill(c, 61, AX + 2, 47, 61, AX + 4, 47, WHT), k.fill(c, 61, AX + 5, 47, 65, AX + 5, 47, WHT), k.fill(c, 65, AX + 3, 47, 65, AX + 5, 47, WHT)
    for i, z in enumerate((50, 49, 48)):                          # degraus de inspeção entre as carcaças
        k.fill(c, 64, F + 1, z, 64, F + 1 + i, z, STEEL)
    for i in range(6):                                            # tampa apoiada no piso, ao lado
        for z, y in ((51, F + 1), (52, F + 2), (53, F + 1)):
            k.put(c, 63 + i, y, z, WHT if i not in (1, 4) else ORA)
        k.put(c, 63 + i, F, 51, "minecraft:spruce_slab" if i % 3 else "minecraft:spruce_planks"), k.put(c, 63 + i, F, 53, "minecraft:spruce_slab" if i % 3 else "minecraft:spruce_planks")
    for y, z in ((AX + 1, 45), (AX + 1, 49)):
        k.fill(c, 57, F + 1, z, 57, F + 2, z, IRON)
    eq(c, 57, F + 3, 45, "create:stressometer", facing="west", axis_along_first="false"), eq(c, 57, F + 3, 49, "create:speedometer", facing="west", axis_along_first="false")
    # bloco de controle: manobra embaixo, comando em cima
    a1, a2, b2 = 52, 66, 42
    for x in range(a1, a2 + 1):
        for z in range(37, b2 + 1):
            k.put(c, x, 9, z, "minecraft:birch_planks" if 37 < z < b2 and a1 < x < a2 else WHT), k.put(c, x, 14, z, WHT)
            if x in (a1, a2) or z in (37, b2):
                k.fill(c, x, F, z, x, 8, z, WHT if x % 7 != 3 else LGR), k.fill(c, x, 10, z, x, 13, z, WHT)
                if z == b2 and a1 < x < a2:
                    k.fill(c, x, 11, z, x, 13, z, GLASS)
            else:
                k.fill(c, x, F, z, x, 8, z, AIR), k.fill(c, x, 10, z, x, 13, z, AIR)
    k.fill(c, a1, 9, b2, a2, 9, b2, ORA)
    k.fill(c, 59, F, b2, 59, F + 1, b2, AIR), k.door(c, 59, F, b2, "minecraft:birch_door", "north")
    k.fill(c, a2 + 1, 9, 39, a2 + 1, 9, 43, IRON), flight(c, 72, F, 43, "west", 5, STAIR), k.fill(c, a2 + 1, 5, 43, a2 + 1, 8, 43, IRON)
    for z in (39, 40, 41, 42):
        k.put(c, a2 + 2, 10, z, BARS), k.put(c, a2 + 2, 9, z, IRON)
    k.put(c, a2 + 1, 10, 38, BARS), k.put(c, a2 + 1, 9, 38, IRON), k.fill(c, a2, 10, 40, a2, 11, 40, AIR), k.door(c, a2, 10, 40, "minecraft:birch_door", "west")
    for x in range(54, 65):                                       # painel de fundo e mesas
        k.fill(c, x, 10, 38, x, 12, 38, GRY if x % 4 else IRON)
        k.put(c, x, 13, 38, CYA if x % 2 else ORA)
        if x % 4 == 1:
            k.put(c, x, 12, 38, S("minecraft:redstone_lamp", lit=False))
        if x not in (57, 61):
            k.put(c, x, 10, 41, S("minecraft:smooth_quartz_stairs", facing="south", half="top", shape="straight", waterlogged=False))
    for x in (55, 59, 63):
        eq(c, x, 11, 39, "create:stressometer" if x == 59 else "create:speedometer", facing="south", axis_along_first="false"), k.put(c, x, 10, 40, S("minecraft:dark_oak_stairs", facing="north", half="bottom", shape="straight", waterlogged=False))
        k.put(c, x, 10, 39, IRON), eq(c, x + 1, 11, 41, "create:analog_lever", face="floor", facing="north")
    chest(c, 53, 10, 39, SLUG, "east"), k.put(c, 53, 10, 41, "minecraft:lectern"), k.put(c, 65, 10, 38, "minecraft:bookshelf"), k.put(c, 65, 11, 38, "minecraft:bookshelf")
    for x in (53, 55, 57, 61, 63):
        k.fill(c, x, F, 38, x, F + 2, 38, GRY), k.put(c, x, F + 1, 38, "minecraft:observer") if x == 57 else None
    for x in (54, 56, 62):
        eq(c, x, F, 38, "immersiveengineering:capacitor_mv" if x == 62 else "immersiveengineering:capacitor_lv")
    for x, z in ((54, 52), (55, 52), (55, 53)):
        k.put(c, x, F, z, "minecraft:barrel" if x == 54 else FRAME_C)
    for x in range(78, 84):                                       # bancada
        k.put(c, x, F, 38, "minecraft:smooth_stone" if x % 3 else "minecraft:crafting_table")
    eq(c, 79, F + 1, 38, "create:hand_crank", facing="up")
    # pátio de transformadores ao sul
    k.fill(c, 60, G, 57, 82, G, 62, "minecraft:gravel")
    for x in range(60, 83):
        for z in (57, 62):
            k.put(c, x, G + 1, z, BARS) if x not in (70, 71) else None
    for z in range(57, 63):
        k.put(c, 60, G + 1, z, BARS), k.put(c, 82, G + 1, z, BARS)
    for x in (63, 68, 74, 79):
        k.fill(c, x - 1, G + 1, 59, x + 1, G + 3, 60, STEEL), k.fill(c, x - 1, G + 2, 59, x + 1, G + 2, 60, CLAD_O)
        for d in (-1, 0, 1):
            k.put(c, x + d, G + 4, 59, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    eq(c, 71, G + 1, 60, "immersiveengineering:capacitor_mv"), eq(c, 76, G + 1, 60, "immersiveengineering:capacitor_mv")
    for x in (61, 81):
        k.fill(c, x, G + 1, 61, x, G + 11, 61, GIRDER)
    k.fill(c, 61, G + 12, 61, 81, G + 12, 61, STEEL)
    for x in (63, 68, 74, 79):
        k.fill(c, x, G + 9, 61, x, G + 11, 61, S("minecraft:chain", axis="y", waterlogged=False))


FRAME_C = "create:andesite_casing"


def coal_yard(c, rng):
    """Galeria inclinada, casa de transferência, baias quase vazias e desvio com vagão tremonha."""
    k.fill(c, 116, G, 12, 125, G, 28, CONC)                       # casa de transferência
    for x in range(116, 126):
        for z in range(12, 29):
            if x in (116, 125) or z in (12, 28):
                for y in range(G + 1, G + 10):
                    k.put(c, x, y, z, WHT if (x in (116, 125)) and z in (12, 28) else "minecraft:bricks" if y < G + 4 else GLASS if y in (G + 6, G + 7) and (x + z) % 4 else CLAD)
            else:
                k.fill(c, x, G + 1, z, x, G + 9, z, AIR)
            k.put(c, x, G + 10, z, CLAD_O if x in (116, 125) or z in (12, 28) else STEEL if noise(41, x, z, 2) < .8 else AIR)
    k.fill(c, 125, G + 1, 20, 125, G + 2, 21, AIR)
    lvl = lambda x: 28 - (x - 85) * 2 // 3
    for x in range(85, 122):
        h = lvl(x)
        step = lvl(x - 1) > h and x > 85
        if x > 85:
            k.fill(c, x, h + 1, 16, x, h + 4, 20, AIR)
        k.fill(c, x, h, 16, x, h, 20, IRON)
        for z in (16, 20):
            for y in range(h + 1, h + 5):
                k.put(c, x, y, z, CLAD_O if y == h + 1 else (GLASS if noise(43, x, z, 2) < .7 else AIR) if y == h + 3 and x % 4 else CLAD)
        if not 97 < x < 101:                                      # trecho de telha arrancado
            k.fill(c, x, h + 5, 16, x, h + 5, 20, CLAD)
        for z in (17, 18):
            k.put(c, x, h + 1, z, k.stair("minecraft:polished_blackstone_stairs", "west") if step else BELT)
        k.put(c, x, h + 1, 19, k.stair(STAIR, "west")) if step else None
        if not step:
            for z in (17, 18):
                k.put(c, x, h + 1, z, k.slab("minecraft:polished_blackstone_slab"))
        if x % 9 == 4 and h > G + 4:                              # cavaletes
            for z in (16, 20):
                k.fill(c, x, G, z, x, G, z, CONC), k.fill(c, x, G + 1, z, x, h - 1, z, STEEL)
            for y in range(G + 6, h - 1, 6):
                k.fill(c, x, y, 17, x, y, 19, STEEL)
    for y in range(29, 33):                                       # chegada no nível 28 da caldeira
        for z in (17, 18, 19):
            k.put(c, 84, y, z, AIR), k.put(c, 85, y, z, AIR) if y > 29 else None
    k.put(c, 84, 29, 16, BARS), k.put(c, 84, 29, 20, BARS), k.fill(c, 84, 33, 16, 84, 33, 20, STEEL)
    k.fill(c, 84, 29, 17, 84, 29, 18, k.slab("minecraft:polished_blackstone_slab")), k.fill(c, 85, 29, 17, 85, 29, 18, k.slab("minecraft:polished_blackstone_slab"))
    k.fill(c, 122, G + 1, 17, 122, G + 1, 18, "minecraft:hopper"), eq(c, 122, G + 1, 16, "create:gearbox", axis="y"), eq(c, 123, G + 1, 16, "create:hand_crank", facing="east")
    # esteira de coleta coberta, diante das baias
    for x in range(93, 122):
        k.put(c, x, G + 1, 25, IRON if x % 4 == 0 else GRY)
        k.put(c, x, G + 2, 25, k.slab("minecraft:polished_blackstone_slab"))
        if 94 < x < 116:
            if x % 5 == 0:
                k.fill(c, x, G + 1, 24, x, G + 4, 24, GIRDER), k.fill(c, x, G + 1, 26, x, G + 4, 26, GIRDER)
            k.fill(c, x, G + 5, 24, x, G + 5, 26, k.slab("immersiveengineering:slab_sheetmetal_steel")) if noise(44, x, 1, 2) < .75 else None
    k.fill(c, 116, G + 2, 25, 116, G + 3, 25, AIR)
    for z in range(19, 25):
        k.put(c, 121, G + 1, z, k.slab("minecraft:polished_blackstone_slab"))
    for x in (93, 100, 107, 114):                                 # baias
        k.fill(c, x, G + 1, 29, x, G + 4, 40, CONC), k.fill(c, x, G + 5, 29, x, G + 5, 40, k.slab("minecraft:smooth_stone_slab"))
    k.fill(c, 93, G + 1, 40, 114, G + 4, 40, CONC), k.fill(c, 93, G + 4, 40, 114, G + 4, 40, ORA)
    k.fill(c, 94, G, 29, 113, G, 39, GRY)
    for x, z, rx, rz, h in ((97, 36, 3, 4, 3.4), (103, 37, 3, 3, 2.2), (111, 37, 3, 3, 3)):
        for a in range(-rx, rx + 1):
            for b in range(-rz, rz + 1):
                t = (1 - math.hypot(a / (rx + .5), b / (rz + .5))) * h + noise(46, x + a, z + b, 2) * .8
                for y in range(int(t)):
                    k.put(c, x + a, G + 1 + y, z + b, rng.choice(COAL), keep=True)
    k.put(c, 97, G + 1, 31, "minecraft:coal_block")
    for x in range(88, 127):                                      # desvio
        for d in (-1, 0, 1):
            k.put(c, x, G, 47 + d, "minecraft:gravel" if noise(47, x, d + 9, 2) < .8 else "minecraft:cobblestone")
        k.put(c, x, G + 1, 47, st("create:track", shape="xo", turn=False))

    def grime(n, dx, y, z):
        if n.endswith(("yellow_concrete", "gray_concrete")):
            return "minecraft:black_concrete"
        if n in COAL:
            return n if y < 5 else None
        return n
    stamp(c, veiculos_vagao.hopper_wagon(), 94, G + 1, 47, 3, ("storage_interface", "hand_crank"), None, grime)
    for z in (46, 48):
        k.fill(c, 125, G + 1, z, 125, G + 2, z, "minecraft:spruce_log")
    k.fill(c, 125, G + 3, 45, 125, G + 3, 49, ORA)
    for i, x in enumerate((98, 101, 104, 107)):                   # calha de descarga entre a via e as baias
        k.fill(c, x, G + 1, 43, x + 1, G + 1, 44, STEEL), k.put(c, x, G + 2, 43, k.stair(STAIR, "south"))
    # casa do pátio
    k.fill(c, 116, G + 1, 34, 123, G + 4, 40, WHT), k.fill(c, 117, G + 1, 35, 122, G + 4, 39, AIR), k.fill(c, 116, G, 34, 123, G, 40, CONC), k.fill(c, 115, G + 5, 33, 124, G + 5, 41, k.slab("immersiveengineering:slab_sheetmetal_steel")), k.fill(c, 116, G + 4, 34, 123, G + 4, 34, ORA)
    for x in (118, 121):
        k.fill(c, x, G + 2, 34, x, G + 3, 34, GLASS)
    k.fill(c, 116, G + 1, 37, 116, G + 2, 37, AIR), k.door(c, 116, G + 1, 37, "minecraft:birch_door", "east"), k.fill(c, 122, G + 1, 36, 122, G + 1, 38, "minecraft:smooth_stone"), k.put(c, 120, G + 1, 39, "minecraft:barrel"), k.put(c, 119, G + 1, 39, "minecraft:crafting_table")


@functools.lru_cache(1)
def plant():
    """Usina inteira em coordenadas únicas; as peças são cortes em x."""
    rng = random.Random(1905)
    c = canvas(128, 66, 66)
    cols = ground(c, G, "minecraft:grass_block", "minecraft:dirt", 19, 5, False, ("minecraft:coarse_dirt", .62))
    for x, z in cols:                                             # limpa a mata só até a altura das casas
        edge = min(x, z, 127 - x, 65 - z)
        k.fill(c, x, G + 1, z, x, G + (12 if edge > 5 else 6), z, AIR)
        c.blocks.pop((x, 0, z), None)
    for x in range(128):                                          # via de serviço
        for z in range(30, 35):
            if (x, z) in cols and x > 44:
                k.put(c, x, G, z, GRY if noise(51, x, z, 3) < .78 else "minecraft:gravel")
    for x, z in ((x, z) for x in range(87, 93) for z in range(22, 50)):
        k.put(c, x, G, z, GRY if noise(52, x, z, 3) < .75 else "minecraft:gravel")
    for x in range(44, 51):
        for z in range(46, 53):
            k.put(c, x, G, z, GRY if noise(53, x, z, 3) < .8 else "minecraft:gravel")
    tower(c, 23, 32, 19, 45)
    for z, m in ((39, ORA), (43, CYA)):                           # adução e retorno de água
        tube(c, (37, G + 3, z), (50, G + 3, z), 1.2, WHT, m, 4)
        for x in (44, 48):
            k.fill(c, x, G + 1, z - 1, x, G + 1, z + 1, CONC)
    stack(c, 55, 17, 62), boiler(c), hall(c), coal_yard(c, rng)
    for x, z in ((46, 28), (66, 29), (91, 28), (91, 44), (112, 43)):     # postes apagados
        k.fill(c, x, G + 1, z, x, G + 6, z, GIRDER), k.put(c, x, G + 7, z, S("minecraft:redstone_lamp", lit=False)), k.put(c, x, G + 8, z, k.slab("minecraft:smooth_stone_slab"))
    for x, z, t, h in ((12, 24, "birch", 6), (50, 8, "birch", 7), (92, 8, "spruce", 9), (104, 9, "birch", 6), (110, 57, "spruce", 10), (96, 58, "birch", 7), (42, 58, "spruce", 9), (8, 58, "birch", 7), (6, 8, "spruce", 9), (40, 8, "birch", 6)):
        if (x, z) in cols and k.is_air(c, x, G + 1, z):
            k.put(c, x, G, z, "minecraft:grass_block"), k.tree(c, x, G + 1, z, t, rng, h)
    flora(c, cols, G, rng, ["minecraft:short_grass", "minecraft:short_grass", "minecraft:fern", "minecraft:dandelion"], .16)
    return k.finish(c)


def cut(a, b):
    """Peça x em [a, b) com os encaixes na via de serviço."""
    w = plant()
    c = canvas(b - a, w.sy, w.sz)
    c.blocks = {(x - a, y, z): v for (x, y, z), v in w.blocks.items() if a <= x < b}
    names = {v[0] for v in c.blocks.values()}
    c.equipment = {e for e in w.equipment if (e in names if isinstance(e, str) else a <= e[0] < b)}
    return c


KW = dict(category="energia", organization="Helios Energy", era=5, validation="visual")
NOTE = ["Usina desligada e esvaziada pela Helios: sem energia, sem água e só com restos de carvão no pátio.",
        "Conjunto de turbina, caldeira e galeria são cenário. Os equipamentos reais estão vazios e sem ligação: servem para retirar, não para gerar energia no lugar."]
REC = "Alternadores, volante, bomba, ventilador, capacitores, medidores e queimadores saem com picareta, Wrench ou martelo. Casca, turbina e esteiras são de concreto e chapa."


@natural(SLUG, title="Termelétrica Helios", function="Geração a vapor com carvão, desativada", biomes=["minecraft:forest", "minecraft:birch_forest", "minecraft:taiga", "minecraft:meadow", "minecraft:flower_forest"],
         placement=place("land", G, 120, 1, 96), pools={SLUG + "_tower": [(SLUG + "_tower", 1)], SLUG + "_coal": [(SLUG + "_coal", 1)]},
         loot={SLUG: table((3, [("create:andesite_alloy", 6), ("create:electron_tube", 2), ("minecraft:copper_ingot", 6), ("minecraft:redstone", 5), ("minecraft:paper", 3)]), (1, [("create:goggles", 2), ("create:wrench", 2), ("minecraft:clock", 2)])),
               SLUG + "_boiler": table((3, [("minecraft:coal", 6), ("create:iron_sheet", 5), ("create:copper_sheet", 4), ("minecraft:bread", 3), ("minecraft:brick", 4)]), (1, [("create:fluid_pipe", 5), ("create:fluid_tank", 1), ("minecraft:bucket", 2)]))},
         manual=["Três peças no mesmo nível: caldeira e turbinas no centro, torre de resfriamento a oeste e pátio de carvão a leste."] + NOTE,
         floors=[("Térreo", 5, 9, 7), ("Sala de controle e fornalha", 10, 16, 13), ("Caldeira", 20, 27, 23), ("Chegada da galeria", 28, 35, 30)], recovery=REC, **KW)
def thermal_core():
    c = cut(*SEAMS)
    socket(c, 0, G, 32, "west", "ascension:p19_thermal_tower", "minecraft:empty", "ascension:" + SLUG + "_tower")
    socket(c, c.sx - 1, G, 32, "east", "ascension:p19_thermal_coal", "minecraft:empty", "ascension:" + SLUG + "_coal")
    return c


@piece(SLUG + "_tower", title="Torre de resfriamento", function="Torre hiperbólica seca com passarela e calhas", biomes=(), manual=NOTE[:1] + ["A passarela cruza a bacia. A escada da coluna leva às calhas de distribuição."],
       floors=[("Bacia", 5, 9, 7), ("Calhas", 13, 20, 17)], recovery=REC, **KW)
def thermal_tower():
    c = cut(0, SEAMS[0])
    socket(c, c.sx - 1, G, 32, "east", "minecraft:empty", "ascension:p19_thermal_tower")
    return c


@piece(SLUG + "_coal", title="Pátio de carvão", function="Baias, galeria inclinada e desvio com vagão tremonha", biomes=(), manual=NOTE[:1] + ["A galeria sobe a pé da casa de transferência até o nível alto da caldeira.", "O vagão é um bloco parado: não vira trem sem truque e montagem."],
       floors=[("Pátio", 5, 9, 7)], recovery=REC, **KW)
def thermal_coal():
    c = cut(SEAMS[1], 128)
    socket(c, 0, G, 32, "west", "minecraft:empty", "ascension:p19_thermal_coal")
    return c
