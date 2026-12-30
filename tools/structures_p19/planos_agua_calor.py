"""Hidrelétrica (Create) e usina geotérmica (Mekanism Generators e Powah) da fase 19."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.planos_nucleo import BASE, CATWALK, GLASS, LIGHT, P, conc, power
from structures_p19.veiculos_nucleo import Fam

CABLE = "mekanism:basic_universal_cable"
WHT, GRY, LGR, ORA, CYA, BLK, GRN = (conc(c) for c in ("white", "gray", "light_gray", "orange", "cyan", "black", "green"))
WATER, PIPE = "minecraft:water", "tfmg:steel_pipe"


def cradle(v, x, z, y2, mat):
    v.fill(x - 2, 1, z, x + 2, y2, z, mat)


def unit(v, u, zc):
    """Unidade: três rodas d'água na fossa, eixo vertical, controlador de rotação e alternador no piso."""
    for a in (-1, 0, 1):
        v.eq(u + a, 2, zc, "create:water_wheel", facing="east")
    v.put(u - 2, 2, zc, "create:andesite_casing"), v.put(u + 2, 2, zc, st("create:gearbox", axis="z"))
    v.fill(u + 2, 3, zc, u + 2, 6, zc, st("create:shaft", axis="y")), v.put(u + 2, 7, zc, st("create:gearbox", axis="x"))
    v.fill(u + 1, 6, zc - 1, u + 3, 6, zc - 1, LGR.full)
    v.eq(u + 2, 7, zc - 1, "create:rotation_speed_controller", axis="z"), v.put(u + 2, 8, zc - 1, st("create:large_cogwheel", axis="x"))
    v.put(u + 1, 8, zc - 1, st("create:shaft", axis="x")), v.eq(u, 8, zc - 1, "createaddition:alternator", facing="east")
    v.fill(u - 1, 6, zc - 2, u + 1, 7, zc, ORA.full), v.put(u, 7, zc - 1, "create:andesite_casing"), v.put(u + 1, 7, zc - 1, "create:metal_girder")
    v.put(u - 1, 8, zc - 1, CABLE), v.fill(u - 1, 7, zc - 1, u - 1, 7, zc - 1, CABLE), v.fill(u - 1, 6, zc - 1, u - 1, 6, zc - 1, CABLE), v.put(u - 1, 5, zc - 1, CABLE)
    v.eq(u + 2, 9, zc, "create:speedometer", facing="up", axis_along_first="false") if v.get(u + 2, 8, zc) != AIR else None


@power("p19_plan_hydro_turbine", validation="visual", title="Hidrelétrica em arco", era=5, function="Barragem em arco com três condutos, casa de força do Create, vertedouro e galeria de inspeção")
def hydro_turbine():
    v = P(34, 40, 54)
    H, half = 22, 30
    up = lambda X: 38 - (X / 30.0) ** 2 * 9                       # face de montante, curva para o reservatório

    def dam(X, Y, Z):
        zu = np.round(up(np.round(X)))                             # degraus limpos: arco e talude em passos inteiros
        t = 3 + np.floor((H - 1 - np.floor(Y)) / 3.0)
        return (Z <= zu) & (Z >= zu - t) & (Y >= 0) & (Y <= H) & (np.abs(X) <= half + .5)
    v.loft(dam, (half, 0, H - 1, 16, 39), lambda x, y, z: LGR if y % 5 else BASE if y else GRY, hollow=False, stair_cost=60)
    # crista: pista, parapeito e postes
    for x in range(-half, half + 1):
        z2 = int(round(float(up(np.float64(x))))) - 1
        for z in range(z2 - 3, z2 + 1):
            v.put(x, H, z, GRY)
        v.put(x, H, z2 + 1, LGR), v.put(x, H, z2 - 4, LGR), v.put(x, H - 1, z2 - 4, LGR.sl("top")), v.put(x, H - 1, z2 + 1, LGR.sl("top"))
        for z in (z2 + 1, z2 - 4):
            v.put(x, H + 1, z, LGR if x % 6 == 0 else k.S("minecraft:polished_andesite"))
        if x % 12 == 0:
            v.fill(x, H + 2, z2 + 1, x, H + 5, z2 + 1, "create:metal_girder"), v.put(x, H + 6, z2 + 1, LIGHT), v.put(x, H + 6, z2, LGR.sl())
    # torres de tomada d'água, uma por conduto, com comporta
    zc, units = 13, (-2, 8, 18)
    for u in units:
        z = int(min(float(up(np.float64(u + d))) for d in (-2, 2)))
        v.fill(u - 2, 0, z, u + 2, H + 4, z + 3, LGR), v.clear(u - 1, 9, z + 1, u + 1, 14, z + 3), v.fill(u - 1, 9, z + 3, u + 1, 14, z + 3, "minecraft:iron_bars")
        v.fill(u - 1, 15, z + 2, u + 1, H + 3, z + 2, "create:industrial_iron_block"), v.fill(u - 3, H + 5, z - 1, u + 3, H + 5, z + 4, ORA.sl()), v.fill(u - 1, H + 1, z, u + 1, H + 3, z + 1, AIR)
        v.fill(u - 1, H, z, u + 1, H, z + 1, GRY), v.clear(u - 1, H + 1, z - 1, u + 1, H + 2, z - 1), v.put(u, H + 3, z + 1, LIGHT)
        # conduto forçado inclinado da barragem à casa de força
        def pen(X, Y, Z, z=z):
            t = np.clip((Z - 19) / (z - 21.0), 0, 1)
            cy = 6.5 + 5.0 * t
            return (np.hypot(X, Y - cy) <= 2.05) & (Z >= 18) & (Z <= z + 1)
        v.shape(u, pen, (3, 4, 14, 17, z), lambda a, y, c: ORA if c % 6 == 0 else CYA, hollow=False, stair_cost=12)
        for c in range(18, z + 1):
            t = min(1, max(0, (c + .5 - 19) / (z - 21.0)))
            y = int(6.5 + 5 * t)
            v.put(u, y, c, AIR)
    # casa de força: fossa embaixo, salão de máquinas em cima
    v.fill(-8, 0, 8, 24, 5, 18, LGR), v.hall(-8, 8, 24, 18, 6, 9, WHT, GRY, "minecraft:polished_deepslate", CYA, step=4, kind="flat", sill=3)
    for u in units:
        v.clear(u - 1, 1, 6, u + 1, 4, 16), v.fill(u - 1, 0, 8, u + 1, 0, 16, "minecraft:polished_deepslate"), v.fill(u, 5, 16, u, 5, 17, AIR), v.fill(u - 1, 5, 9, u + 1, 5, 15, LGR)
        v.fill(u - 1, 4, 14, u + 1, 4, 16, AIR), v.put(u, 6, 18, AIR), v.put(u, 6, 17, AIR), v.fill(u - 1, 6, 16, u + 1, 9, 17, CYA), v.fill(u, 5, 17, u, 6, 18, AIR), v.put(u, 5, 17, AIR), v.put(u, 5, 16, AIR)
        v.fill(u - 2, 1, 7, u - 2, 4, 7, GRY), v.fill(u + 2, 1, 7, u + 2, 4, 7, GRY), v.fill(u - 2, 5, 7, u + 2, 5, 7, ORA)
        unit(v, u, zc)
        v.fill(u - 1, 4, 15, u + 1, 4, 15, WATER)
    v.fill(-7, 5, zc - 1, 23, 5, zc - 1, CABLE), v.fill(23, 5, zc - 1, 23, 5, 10, CABLE)
    for x in range(-6, 24, 6):
        v.fill(x, 14, 9, x, 14, 17, "create:metal_girder"), v.put(x, 13, 13, LIGHT)
    v.door(-8, 6, 13, "tfmg:heavy_casing_door", "west"), v.put(-8, 8, 13, WHT), v.door(20, 6, 8, "tfmg:heavy_casing_door", "north"), v.put(20, 8, 8, WHT)
    # sala de comando na ponta leste do salão
    v.fill(21, 6, 9, 21, 9, 17, GLASS), v.fill(21, 6, 9, 21, 6, 17, WHT), v.fill(21, 10, 9, 23, 10, 17, WHT.sl()), v.door(21, 6, 12, "createdeco:zinc_door", "east")
    v.fill(23, 6, 14, 23, 6, 16, "minecraft:smooth_quartz"), v.eq(23, 7, 14, "computercraft:computer_normal", facing="west"), v.eq(23, 7, 15, "computercraft:monitor_normal", facing="west", orientation="north", state="none"), v.eq(23, 7, 16, "energymeter:monitor")
    v.seat(22, 6, 15, "cyan"), v.put(22, 6, 17, "minecraft:barrel"), v.eq(23, 6, 10, "mekanism:advanced_energy_cube", facing="west"), v.eq(23, 7, 10, "energymeter:meter", facing="west"), v.put(22, 9, 13, LIGHT)
    # canal de fuga e bacia
    v.fill(-12, 0, 0, 28, 0, 7, "minecraft:gravel"), v.fill(-4, 0, 0, 20, 0, 6, "minecraft:polished_deepslate"), v.fill(-4, 1, 0, 20, 1, 6, WATER)
    v.fill(-5, 0, 0, -5, 3, 7, LGR), v.fill(21, 0, 0, 21, 3, 7, LGR)
    for x in (-4, 3, 13, 20):
        v.fill(x, 1, 7, x, 5, 7, LGR)
    # vertedouro com três comportas e rampa a oeste
    for i, z in enumerate(range(8, 36)):
        y = max(1, min(17, int(round((z - 12) * .85))))
        v.fill(-25, 0, z, -13, y, z, LGR, keep=False) if z < 35 and v.get(-19, 18, z) == AIR or z < 30 else None
        v.fill(-24, y, z, -14, y, z, "minecraft:polished_diorite" if y > 1 else LGR.full)
        v.fill(-24, y + 1, z, -14, H + 7, z, AIR) if y < 17 else v.fill(-24, 18, z, -14, H - 1, z, AIR)
        for x in (-25, -13):
            v.fill(x, 0, z, x, y + 2, z, GRY)
        v.fill(-23, y + 1, z, -15, y + 1, z, WATER) if z > 11 and y < 17 and z % 1 == 0 else None
    for x in range(-24, -13):                                     # fecha o maciço atrás da rampa
        v.fill(x, 0, 31, x, 17, int(float(up(np.float64(x))) - .5), LGR, keep=True)
    zt = int(round(float(up(np.float64(-19)))))
    for x in (-25, -21, -17, -13):
        v.fill(x, 17, zt - 6, x, H + 3, zt + 1, LGR)
    for a in (-24, -20, -16):
        v.fill(a, 18, zt - 1, a + 2, H - 1, zt - 1, ORA), v.fill(a + 1, H, zt - 1, a + 1, H + 3, zt - 1, st("minecraft:chain", axis="y"))
    v.fill(-25, H + 4, zt - 2, -13, H + 4, zt, "create:metal_girder"), v.fill(-24, H, zt - 5, -14, H, zt - 2, GRY), v.fill(-25, H + 1, zt - 5, -13, H + 3, zt - 2, AIR)
    v.fill(-26, 0, 4, -12, 0, 8, LGR), v.fill(-24, 1, 3, -14, 1, 7, WATER), v.fill(-26, 0, 2, -12, 0, 3, LGR), v.fill(-26, 1, 2, -26, 2, 8, LGR), v.fill(-12, 1, 2, -12, 2, 8, LGR)
    for x in range(-23, -14, 3):                                  # dissipadores
        v.fill(x, 1, 5, x, 2, 5, GRY)
    # galeria de inspeção dentro da barragem, com porta pelo ombro leste
    for x in range(-10, 28):
        z = int(round(float(up(np.float64(x))))) - 4
        v.fill(x, 6, z, x, 8, z, AIR)
        if x % 6 == 0:
            v.put(x, 9, z, LIGHT)
        z3 = int(round(float(up(np.float64(x + 1))))) - 4
        if z3 != z:
            v.fill(x + 1, 6, min(z, z3), x + 1, 8, max(z, z3), AIR)
    # acesso: escada do ombro leste até a crista
    v.fill(25, 0, 8, 30, 0, 24, "minecraft:gravel")
    z = int(round(float(up(np.float64(27))))) - 4
    v.fill(27, 6, z - 6, 27, 8, z, AIR), v.fill(26, 5, z - 9, 28, 5, z - 6, CATWALK), v.door(27, 6, z - 5, "createdeco:industrial_iron_door", "north") if v.get(27, 5, z - 5) != AIR and v.get(26, 6, z - 5) != AIR else None
    for y in range(1, H + 1):
        v.put(29, y, z - 9, st("tfmg:steel_ladder", facing="north"))
        v.put(29, y, z - 8, LGR)
    v.fill(28, 5, z - 9, 28, 5, z - 9, CATWALK), v.fill(28, H, z - 9, 30, H, z - 5, CATWALK), v.put(29, H, z - 9, st("tfmg:steel_ladder", facing="north")), v.fill(28, H + 1, z - 5, 30, H + 2, z - 3, AIR)
    v.fill(28, H, z - 5, 30, H, z - 2, GRY)
    # passarela do pátio leste até a sala de comando e balcões das outras duas portas
    v.door(24, 6, 11, "createdeco:industrial_iron_door", "east"), v.put(24, 8, 11, WHT), v.put(23, 6, 11, AIR)
    v.fill(25, 5, 11, 26, 5, 11, CATWALK), v.fill(26, 5, 11, 26, 5, z - 9, CATWALK), v.fill(25, 6, 11, 26, 7, 11, AIR), v.fill(26, 6, 11, 26, 7, z - 9, AIR)
    v.fill(19, 5, 6, 22, 5, 7, CATWALK), v.fill(19, 6, 6, 22, 6, 6, "minecraft:iron_bars")
    v.fill(-10, 5, 12, -9, 5, 14, CATWALK), v.fill(-10, 6, 12, -10, 6, 14, "minecraft:iron_bars"), v.ladder(-9, 1, 5, 15, "west")
    for y in range(1, H, 5):
        v.fill(29, y, z - 7, 29, y, z - 3, LGR, keep=True)
    # pátio de saída
    v.fill(25, 0, 9, 30, 0, 16, BASE)
    v.fill(24, 5, 10, 26, 5, 10, CABLE), v.fill(26, 1, 10, 26, 5, 10, CABLE)
    for z in (11, 14):
        v.fill(26, 1, z, 28, 1, z + 1, LGR), v.eq(27, 2, z, "createaddition:modular_accumulator", bottom="true", top="false"), v.eq(27, 3, z, "createaddition:modular_accumulator", bottom="false", top="true"), v.put(27, 4, z, st("immersiveengineering:connector_hv", facing="up"))
        v.put(26, 2, z, "create:andesite_bars"), v.put(28, 2, z, "create:andesite_bars")
    v.fill(26, 1, 10, 26, 1, 15, CABLE), v.fill(26, 2, 11, 26, 2, 11, CABLE), v.fill(26, 2, 14, 26, 2, 14, CABLE)
    v.floors = [("Fossa das rodas", 0, 4, 2), ("Salão de máquinas", 5, 13, 7), ("Crista", 20, 26, 23)]
    v.text = {
        "Implantação": "Encaixar em vale de 60 blocos, com as ombreiras enterradas na rocha. O reservatório fica ao sul e o rio sai ao norte. A crista está 22 blocos acima da base.",
        "Insumos": "Água corrente. A impressora não coloca água: encher à mão a linha de fontes no alto de cada fossa. Lubrificação e combustível não são usados.",
        "Conexões": "Conduto, fossa, três rodas por eixo, caixa de engrenagem, eixo vertical, rotation_speed_controller, engrenagem grande, alternador e cabo sob o piso até o cubo e o pátio leste.",
        "Partida": "1) Secar as fossas e conferir se as rodas giram livres. 2) Pôr três baldes de água sob a boca de cada conduto. 3) Conferir o sentido e a tensão no Goggles. "
                   "4) Ajustar o rotation_speed_controller até a rotação mínima do alternador. 5) Ligar o cubo à rede.",
        "Controle": "Sala envidraçada a leste do salão, com medidor. Computador sem programa. Para parar uma unidade, tirar a água da fossa.",
        "Segurança": "A barragem impressa é estrutura estática e a água do Minecraft não empurra o muro. Fechar as três comportas laranja antes de esvaziar o vertedouro.",
        "Manutenção": "Galeria de inspeção iluminada dentro da barragem, na cota do salão. Vigas do teto servem de ponte rolante cenográfica.",
        "Limitações": "Três rodas por eixo geram pouco stress. Trocar por large_water_wheel dobra a escala, mas exige fossa maior. Condutos, comportas e vertedouro são arquitetura."}
    for u in units:
        v.part(u, 4, 15, "minecraft:water_bucket", 3, "linha de leste a oeste", "fontes de água da fossa")
    return v


@power("p19_plan_geothermal", validation="visual", title="Usina geotérmica", era=6, function="Poços, separadores e casa de geradores de calor com condensador a ar")
def geothermal():
    v = P(36, 40, 60)
    rock = "minecraft:polished_basalt"
    v.fill(-32, 0, 0, 32, 0, 54, "minecraft:gravel"), v.fill(-3, 0, 0, 3, 0, 24, GRY), v.fill(-30, 0, 22, 30, 0, 25, GRY)
    # três poços com árvore de natal, bacia e linha até os separadores
    wells = (-25, -14, -3)
    for x in wells:
        z = 46
        v.fill(x - 3, 0, z - 3, x + 3, 0, z + 3, BASE), v.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, GRY.sl())
        v.put(x, 1, z, "create:industrial_iron_block"), v.fill(x, 2, z, x, 5, z, st(PIPE, up="true", down="true", north="false", south="false", east="false", west="false"))
        v.eq(x, 3, z, "tfmg:steel_fluid_valve", facing="up", axis_along_first="false", enabled="false"), v.put(x, 6, z, "create:copper_casing"), v.put(x, 7, z, "minecraft:lightning_rod")
        v.run(PIPE, (x, 5, z), (x, 5, z - 4)), v.run(PIPE, (x, 5, z - 4), (x, 2, z - 4)), v.run(PIPE, (x, 2, z - 4), (x, 2, 38))
        for d in (-3, 3):
            v.fill(x + d, 1, z - 3, x + d, 2, z - 3, "create:metal_girder"), v.fill(x + d, 1, z + 3, x + d, 2, z + 3, "create:metal_girder")
    # torre de perfuração sobre o poço do meio
    x, z = -14, 46
    for y in range(1, 27):
        r = 3 - y // 9
        for a in (-r, r):
            for c in (-r, r):
                v.put(x + a, y, z + c, "create:metal_girder")
        if y % 9 == 0 or y == 26:
            for a in range(-r - 1, r + 2):
                for s in (-r - 1, r + 1) if y < 26 else (-r, r):
                    if abs(a) <= abs(s):
                        v.put(x + a, y, z + s, ORA), v.put(x + s, y, z + a, ORA)
        elif y % 3 == 0:
            for a in range(-r + 1, r):
                for s in (-r, r):
                    v.put(x + a, y, z + s, "minecraft:iron_bars"), v.put(x + s, y, z + a, "minecraft:iron_bars")
    v.fill(x, 8, z, x, 25, z, st("minecraft:chain", axis="y")), v.fill(x - 1, 26, z - 1, x + 1, 26, z + 1, "create:andesite_casing"), v.put(x, 27, z, LIGHT)
    # coletor com liras de dilatação
    v.run(PIPE, (-28, 2, 38), (10, 2, 38), ends=(False, True))
    for a in (-20, -8, 4):
        v.fill(a - 1, 2, 38, a + 1, 2, 38, AIR)
        for p in list(v.net):
            if p[1:] == (2, 38) and a - 1 <= p[0] <= a + 1:
                del v.net[p]
        v.run(PIPE, (a - 2, 2, 38), (a - 2, 5, 38), ends=(False, False)), v.run(PIPE, (a - 2, 5, 38), (a + 2, 5, 38), ends=(False, False)), v.run(PIPE, (a + 2, 5, 38), (a + 2, 2, 38), ends=(False, False))
    for a in range(-27, 11, 4):
        v.put(a, 1, 38, "create:metal_girder")
    # separadores ciclônicos e silenciador
    for a in (14, 21):
        v.silo(a, 38, 2.6, 2, 13, WHT, band=ORA, every=5)
        for dx in (-2, 2):
            for dz in (-2, 2):
                v.put(a + dx, 1, 38 + dz, GRY)
        v.fill(a - 1, 1, 37, a + 1, 1, 39, GRY)
        v.run(PIPE, (a, 14, 38), (a, 16, 38), ends=(True, False)), v.run(PIPE, (a, 16, 38), (a, 16, 33), ends=(False, False)), v.run(PIPE, (a, 16, 33), (a, 12, 33), ends=(False, False))
        v.fill(a + 3, 2, 38, a + 3, 14, 38, st("tfmg:steel_ladder", facing="east", waterlogged="false"))
    v.run(PIPE, (10, 2, 38), (11, 2, 38)), v.run(PIPE, (17, 4, 38), (18, 4, 38))
    v.silo(28, 40, 2.2, 1, 6, GRY, cap=False), v.fill(28, 6, 40, 28, 6, 40, "minecraft:iron_bars"), v.run(PIPE, (24, 4, 38), (25, 4, 38), ends=(True, False)), v.run(PIPE, (25, 4, 38), (25, 4, 40), ends=(False, False)), v.put(26, 4, 40, st(PIPE, east="true", west="true", north="false", south="false", up="false", down="false")), v.put(25, 4, 40, st(PIPE, east="true", west="false", north="true", south="false", up="false", down="false"))
    # casa de geradores: canal de lava sob grade, com geradores de calor nos dois lados
    v.hall(8, 27, 28, 35, 1, 8, GRN, GRY, rock, WHT, step=4, sill=4)
    v.fill(9, 0, 28, 27, 0, 34, BASE), v.fill(10, 0, 31, 26, 0, 31, "minecraft:magma_block")
    for i, a in enumerate(range(11, 27, 2)):
        v.eq(a, 1, 31, "powah:thermo_generator_hardened")
        v.put(a - 1, 1, 31, "mekanism:basic_mechanical_pipe")
    v.put(26, 1, 31, "mekanism:basic_mechanical_pipe"), v.fill(10, 1, 31, 10, 3, 31, "mekanism:basic_mechanical_pipe"), v.fill(9, 3, 31, 9, 3, 31, "mekanism:basic_mechanical_pipe"), v.fill(7, 3, 31, 8, 3, 31, "mekanism:basic_mechanical_pipe")
    v.fill(11, 2, 31, 25, 2, 31, CABLE)
    for a in range(12, 26, 4):                                    # reforço: geradores de calor com berço de lava manual
        for z, f in ((29, "south"), (33, "north")):
            v.eq(a, 1, z, "mekanismgenerators:heat_generator", facing=f), v.put(a, 2, z, CABLE), v.fill(a, 2, min(z, 31), a, 2, max(z, 31), CABLE)
            v.put(a + 1, 1, z, "minecraft:polished_basalt"), v.put(a - 1, 1, z, "minecraft:polished_basalt")
            v.mark(a, 0, z, "minecraft:lava_bucket", 1, "fonte sob o gerador", "calor passivo", state="minecraft:orange_concrete")
    v.put(25, 2, 31, CABLE), v.fill(26, 2, 31, 30, 2, 31, CABLE), v.fill(30, 1, 28, 30, 2, 31, CABLE)
    v.door(18, 1, 27, "tfmg:heavy_casing_door", "north"), v.put(18, 3, 27, GRN), v.fill(16, 4, 25, 20, 4, 26, WHT.sl())
    for a in (12, 18, 24):
        v.put(a, 8, 31, LIGHT), v.beam(9, 27, 9, 29) if a == 12 else None
        v.put(a, 9, 31, "create:metal_girder")
    v.beam(9, 27, 9, 31)
    v.eq(9, 1, 33, "createaddition:modular_accumulator", bottom="true", top="true"), v.put(9, 1, 29, "minecraft:barrel"), v.put(9, 1, 28, "minecraft:crafting_table")
    # condensador a ar: estrado elevado, mantas em A e ventiladores
    v.fill(-28, 0, 27, 3, 0, 35, BASE)
    for a in range(-27, 4, 6):
        for z in (28, 34):
            v.fill(a, 1, z, a, 5, z, "create:metal_girder")
    v.fill(-28, 6, 27, 3, 6, 35, "createdeco:industrial_iron_catwalk")
    for i, a in enumerate(range(-26, 2, 6)):
        for z in range(28, 35):
            for y in range(0, 3):
                v.put(a + y, 7 + y, z, WHT.st("east")), v.put(a + 5 - y, 7 + y, z, WHT.st("west"))
        v.fill(a + 1, 7, 28, a + 4, 8, 28, GRY, keep=True), v.fill(a + 1, 7, 34, a + 4, 8, 34, GRY, keep=True)
        v.eq(a + 2, 5, 31, "factory_blocks:fan", facing="north")
        v.put(a + 3, 5, 31, "create:andesite_casing"), v.put(a + 1, 5, 31, "create:andesite_casing")
    v.fill(-27, 10, 31, 3, 10, 31, ORA), v.run(PIPE, (4, 10, 31), (7, 10, 31), ends=(True, True)), v.put(4, 9, 31, ORA)
    v.fill(3, 7, 31, 3, 9, 31, ORA)
    for y in range(1, 7):
        v.put(4, y, 28, st("tfmg:steel_ladder", facing="east")), v.put(3, y, 28, GRY)
    v.fill(4, 5, 31, 4, 9, 31, ORA), v.fill(4, 1, 31, 4, 4, 31, ORA), v.run("mekanism:basic_mechanical_pipe", (5, 1, 31), (7, 1, 31)), v.fill(7, 1, 31, 7, 3, 31, "mekanism:basic_mechanical_pipe")
    # comando com cobertura verde e pátio
    v.hall(6, 6, 20, 16, 1, 4, WHT, "minecraft:stripped_spruce_log", rock, GRN, step=4)
    v.door(6, 1, 12, "createdeco:zinc_door", "west"), v.put(6, 3, 12, WHT), v.door(12, 1, 16, "createdeco:zinc_door", "south"), v.put(12, 3, 16, WHT)
    v.fill(14, 1, 7, 14, 4, 15, WHT), v.fill(14, 1, 11, 14, 2, 11, AIR), v.door(14, 1, 11, "createdeco:zinc_door", "east")
    v.fill(16, 1, 7, 19, 1, 7, "minecraft:smooth_quartz"), v.eq(16, 2, 7, "computercraft:monitor_normal", facing="south", orientation="north", state="none"), v.eq(17, 2, 7, "computercraft:computer_normal", facing="south"), v.eq(18, 2, 7, "energymeter:monitor")
    v.seat(17, 1, 8, "green"), v.put(19, 1, 14, "minecraft:barrel"), v.put(19, 1, 15, "minecraft:bookshelf"), v.fill(8, 1, 7, 11, 1, 7, "minecraft:spruce_slab"), v.seat(9, 1, 8, "white"), v.seat(10, 1, 8, "white"), v.put(7, 1, 15, "minecraft:smoker"), v.put(8, 1, 15, "minecraft:barrel")
    for a, z in ((10, 11), (17, 11)):
        v.put(a, 5, z, "create:metal_girder"), v.put(a, 4, z, LIGHT), v.fill(a, 5, z, a, 7, z, st("minecraft:chain", axis="y"))
    v.fill(23, 0, 4, 31, 0, 20, BASE)
    for z in (7, 13):
        v.fill(26, 1, z, 28, 1, z + 2, LGR), v.eq(27, 2, z + 1, "mekanism:advanced_energy_cube", facing="west"), v.fill(26, 2, z, 28, 2, z, "create:andesite_bars"), v.fill(26, 2, z + 2, 28, 2, z + 2, "create:andesite_bars"), v.put(28, 2, z + 1, "createdeco:industrial_iron_hull"), v.put(28, 3, z + 1, st("immersiveengineering:connector_hv", facing="up")), v.put(26, 2, z + 1, CABLE)
        v.put(26, 1, z + 1, CABLE), v.fill(25, 1, z + 1, 25, 1, z + 1, CABLE)
    v.fill(25, 1, 8, 25, 1, 21, CABLE), v.fill(25, 0, 21, 25, 0, 26, CABLE), v.put(25, 1, 21, CABLE), v.fill(25, 0, 26, 30, 0, 26, CABLE), v.fill(30, 0, 26, 30, 0, 28, CABLE), v.put(30, 1, 28, CABLE)
    v.fence(23, 4, 31, 20, 1, gates=((23, 15), (23, 16)))
    v.fence(-32, 0, 32, 54, 1, gates=tuple((a, 0) for a in range(-3, 4)))
    for a in (-4, 4):
        v.fill(a, 1, 0, a, 4, 0, GRN), v.put(a, 5, 0, LIGHT)
    # estacionamento, cascalho negro e pedras
    v.fill(-28, 0, 6, -12, 0, 16, GRY)
    for a in range(-28, -11, 4):
        v.fill(a, 0, 6, a, 0, 11, WHT)
    for a, z in ((-30, 24), (30, 24), (-6, 40), (4, 20), (-30, 50), (30, 50)):
        v.fill(a, 1, z, a, 6, z, "create:metal_girder"), v.put(a, 7, z, LIGHT)
    v.floors = [("Usina", 0, 5, 2), ("Condensador", 6, 11, 8)]
    v.text = {
        "Implantação": "Terreno plano, de preferência em região vulcânica, só pela história. Nenhum mod do pacote exige poço para gerar calor, por isso os poços e a torre são arquitetura.",
        "Insumos": "Oito thermo_generator sobre blocos de magma, com água como refrigerante. Oito heat_generator recebem um balde de lava cada, sob o marcador laranja.",
        "Conexões": "Água entra pelo cano oeste e passa entre os termogeradores. O cabo superior reúne os dois tipos de gerador e sai a leste, enterrado, até dois cubos no pátio.",
        "Partida": "1) Trocar os marcadores laranja por lava. 2) Encher o cano de água e conferir o nível em cada termogerador. 3) Ajustar as faces dos cubos. 4) Medir a energia por alguns minutos.",
        "Controle": "Comando na casa de telhado verde, com computador sem programa e monitor de energia. Válvulas dos poços são cenográficas e saem fechadas.",
        "Segurança": "Lava exposta durante a troca dos marcadores. Usar resistência ao fogo e fechar o piso em seguida. Manter madeira longe do canal.",
        "Manutenção": "Corredor dos dois lados do canal, escada para o condensador e barril de peças junto à porta.",
        "Limitações": "Produção pequena para o tamanho da obra. A eficiência do magma sob o Powah e o calor passivo do Mekanism dependem da configuração do servidor. Tubos de aço são cenário."}
    return v
