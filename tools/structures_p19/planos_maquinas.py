"""Banco de baterias, salão a vapor e casa de motores diesel da fase 19."""
from __future__ import annotations

from itertools import product

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.planos_nucleo import BASE, CATWALK, GLASS, LIGHT, P, conc, power
from structures_p19.planos_nuclear import box
from structures_p19.veiculos_nucleo import Fam

CABLE, WPIPE = "mekanism:advanced_universal_cable", "mekanism:basic_mechanical_pipe"
WHT, GRY, LGR, ORA, CYA, BLK, RED, YEL, BLU = (conc(c) for c in ("white", "gray", "light_gray", "orange", "cyan", "black", "red", "yellow", "blue"))
GIRDER, RODS, CHAIN = "create:metal_girder", "minecraft:lightning_rod", st("minecraft:chain", axis="y")
DEEP = "minecraft:polished_deepslate"


def bushing(v, x, y, z, facing="up"):
    v.put(x, y, z, st("immersiveengineering:connector_hv", facing=facing))


def gantry(v, x1, x2, z, h, lines=(0,)):
    """Pórtico de linha com isoladores e para-raios."""
    for x in (x1, x2):
        v.fill(x, 1, z, x, h, z, GIRDER), v.put(x, h + 1, z, RODS), v.put(x, 0, z, BASE)
    v.beam(x1, x2, h, z), v.beam(x1, x2, h - 2, z)
    for x in lines:
        bushing(v, x, h - 3, z, "down")
        v.put(x, h - 1, z, GIRDER)


def matrix(v, x, y, z):
    """Matriz de indução 9×8×9 do Mekanism: células em volta, provedores no miolo."""
    r, h = 4, 8
    for a, c, d in product(range(-r, r + 1), range(h), range(-r, r + 1)):
        n = (abs(a) == r) + (c in (0, h - 1)) + (abs(d) == r)
        if n == 0:
            b_ = "mekanism:advanced_induction_provider" if abs(a) <= 1 and abs(d) <= 1 and c % 2 else "mekanism:advanced_induction_cell" if abs(a) == 3 or abs(d) == 3 or a == d == 0 else AIR
        else:
            b_ = "mekanism:induction_casing" if n > 1 or c == 0 else "mekanism:structural_glass"
        v.put(x + a, y + c, z + d, b_)
    v.eq(x, y + 1, z + r, "mekanism:induction_port", active="false"), v.eq(x, y + 1, z - r, "mekanism:induction_port", active="true")


@power("p19_plan_battery_bank", validation="visual", title="Banco de baterias", era=7, function="Armazenamento de rede com duas matrizes de indução, contêineres modulares e pátio de manobra")
def battery_bank():
    v = P(34, 26, 58)
    v.fill(-28, 0, 0, 28, 0, 48, "minecraft:gravel"), v.fill(-3, 0, 0, 3, 0, 14, GRY), v.fill(-27, 0, 9, 27, 0, 12, GRY)
    # salão central com as duas matrizes e parede corta-fogo entre elas
    v.hall(-14, 15, 14, 29, 1, 11, WHT, GRY, DEEP, CYA, step=4, kind="flat", sill=2)
    for x in (-7, 7):
        v.fill(x - 5, 1, 17, x + 5, 1, 27, BLK), matrix(v, x, 2, 22)
        v.put(x, 3, 27, CABLE), v.put(x, 2, 27, CABLE), v.put(x, 1, 27, CABLE), v.put(x, 3, 17, CABLE), v.fill(x, 1, 17, x, 2, 17, CABLE)
        v.fill(x - 2, 11, 16, x - 2, 11, 28, GIRDER), v.fill(x + 2, 11, 16, x + 2, 11, 28, GIRDER)
        for z in (18, 26):
            v.put(x - 2, 10, z, LIGHT), v.put(x + 2, 10, z, LIGHT)
        v.fill(x, 0, 14, x, 0, 17, CABLE), v.fill(x, 0, 27, x, 0, 31, CABLE)
    v.fill(-1, 1, 16, 1, 11, 28, LGR), v.fill(0, 1, 16, 0, 11, 28, "tfmg:rebar_concrete"), v.fill(-1, 1, 21, 1, 3, 23, AIR)
    for x in (-1, 1):
        v.fill(x, 1, 21, x, 3, 23, LGR), v.door(x, 1, 22, "tfmg:heavy_casing_door", "east")
    v.fill(-7, 0, 14, 7, 0, 14, CABLE), v.fill(-22, 0, 31, 22, 0, 31, CABLE)
    # entrada recuada, marquise e letreiro de luz
    v.door(-10, 1, 15, "tfmg:heavy_casing_door", "north"), v.door(10, 1, 15, "tfmg:heavy_casing_door", "north")
    for x in (-10, 10):
        v.put(x, 3, 15, WHT), v.fill(x - 2, 4, 12, x + 2, 4, 14, CYA.sl()), v.fill(x - 2, 1, 12, x - 2, 3, 12, GIRDER), v.fill(x + 2, 1, 12, x + 2, 3, 12, GIRDER)
    v.fill(-3, 4, 14, 3, 11, 14, BLK)
    for y, xs in ((10, (0, 1)), (9, (0,)), (8, (-1, 0)), (7, (-1, 0, 1)), (6, (0, 1)), (5, (0,))):  # raio luminoso embutido
        for x in xs:
            v.put(x, y, 14, "minecraft:ochre_froglight")
    # climatização no teto
    for x in (-10, -4, 4, 10):
        v.fill(x - 1, 13, 19, x + 1, 13, 21, LGR), v.eq(x, 14, 20, "factory_blocks:fan", facing="north"), v.fill(x, 12, 24, x, 13, 26, GRY), v.fill(x, 14, 24, x, 14, 26, GRY.sl()), v.fill(x - 1, 13, 23, x + 1, 13, 23, LGR.sl())
    # fileiras de contêineres de bateria, com acumulador real na porta
    n = 0
    for s in (-1, 1):
        for z in (17, 22, 27, 34, 39):
            x1, x2 = (18, 25) if s > 0 else (-25, -18)
            v.fill(x1, 1, z, x2, 1, z + 2, GRY), v.fill(x1, 2, z, x2, 4, z + 2, WHT), v.fill(x1, 4, z, x2, 4, z, CYA), v.fill(x1, 4, z + 2, x2, 4, z + 2, CYA)
            v.fill(x1, 5, z, x2, 5, z + 2, LGR.sl())
            for x in range(x1 + 1, x2, 2):
                v.put(x, 3, z, "create:andesite_bars"), v.put(x, 2, z, "create:andesite_bars"), v.put(x, 3, z + 2, "create:andesite_bars")
            xi = x1 if s > 0 else x2
            v.eq(xi, 2, z + 1, "createaddition:modular_accumulator", bottom="true", top="false"), v.eq(xi, 3, z + 1, "createaddition:modular_accumulator", bottom="false", top="true")
            v.put(xi, 2, z, "create:industrial_iron_block"), v.put(xi, 2, z + 2, "create:industrial_iron_block")
            v.put(xi - s, 0, z + 1, CABLE), v.put(xi - s, 1, z + 1, CABLE), v.put(xi - s, 2, z + 1, CABLE)
            v.put((x1 + x2) // 2, 6, z + 1, "create:andesite_casing")
            n += 1
        v.fill(s * 17, 0, 18, s * 17, 0, 40, CABLE)
    # subestação ao sul: dois transformadores com radiadores e linha de saída
    v.fill(-14, 0, 33, 14, 0, 47, "minecraft:gravel"), v.fill(-7, 0, 31, -7, 0, 38, CABLE), v.fill(7, 0, 31, 7, 0, 38, CABLE), v.fill(-7, 0, 38, 7, 0, 38, CABLE)
    for x in (-8, 8):
        v.fill(x - 3, 0, 35, x + 3, 0, 42, BASE), v.fill(x - 1, 1, 37, x + 1, 3, 40, GRY), v.fill(x - 1, 4, 37, x + 1, 4, 40, GRY.sl()), v.fill(x - 3, 1, 37, x - 3, 3, 40, "minecraft:iron_bars"), v.fill(x + 3, 1, 37, x + 3, 3, 40, "minecraft:iron_bars")
        v.fill(x - 2, 2, 37, x - 2, 2, 40, "create:andesite_bars"), v.fill(x + 2, 2, 37, x + 2, 2, 40, "create:andesite_bars")
        for z in (37, 40):
            v.put(x, 4, z, GRY), bushing(v, x, 5, z)
        v.eq(x + (1 if x < 0 else -1), 1, 38, "tfmg:transformer", facing="north")
        v.fill(x - 1, 1, 44, x + 1, 1, 44, BASE)
    gantry(v, -13, 13, 35, 9, (-9, -7, 7, 9)), gantry(v, -13, 13, 45, 9, (-9, -7, 7, 9))
    v.eq(0, 1, 38, "energymeter:meter", facing="up"), v.eq(0, 1, 40, "immersiveengineering:breaker_switch", facing="up", active="false"), v.put(0, 0, 39, CABLE), v.put(0, 0, 40, CABLE), v.fill(0, 0, 41, 0, 0, 47, CABLE), v.put(0, 1, 47, CABLE)
    # controle a oeste da entrada
    v.hall(-24, 1, -12, 7, 1, 4, WHT, GRY, DEEP, CYA, step=3, kind="flat"), v.door(-12, 1, 4, "createdeco:zinc_door", "east"), v.put(-12, 3, 4, WHT)
    v.fill(-23, 1, 2, -20, 1, 2, "minecraft:smooth_quartz"), v.eq(-23, 2, 2, "computercraft:monitor_normal", facing="south", orientation="north", state="none"), v.eq(-22, 2, 2, "computercraft:computer_normal", facing="south"), v.eq(-21, 2, 2, "energymeter:monitor")
    v.eq(-20, 2, 2, "computercraft:monitor_normal", facing="south", orientation="north", state="none"), v.seat(-22, 1, 3, "cyan"), v.seat(-21, 1, 3, "cyan")
    v.fill(-23, 1, 6, -22, 1, 6, "minecraft:barrel"), v.put(-20, 1, 6, "minecraft:crafting_table"), v.eq(-18, 1, 2, "minecraft:lectern", facing="south", has_book="false", powered="false"), v.fill(-15, 1, 2, -14, 1, 2, "minecraft:spruce_slab"), v.put(-18, 5, 4, LIGHT)
    v.put(-14, 1, 6, "minecraft:smoker")
    v.fill(12, 0, 1, 26, 0, 7, GRY)
    for x in range(12, 27, 4):
        v.fill(x, 0, 1, x, 0, 5, WHT)
    v.fence(-28, 0, 28, 48, 1, gates=tuple((x, 0) for x in range(-3, 4)))
    for x, z in ((-27, 14), (27, 14), (-16, 32), (16, 32), (-27, 46), (27, 46)):
        v.fill(x, 1, z, x, 6, z, GIRDER), v.put(x, 7, z, LIGHT)
    for x in (-4, 4):
        v.fill(x, 1, 0, x, 4, 0, CYA), v.put(x, 5, 0, LIGHT)
    v.floors = [("Salão, contêineres e controle", 0, 5, 3)]
    v.text = {
        "Implantação": "Terreno plano perto da usina. A carga entra pelo sul e a saída segue ao norte e às alas. Deixar dois blocos livres em volta de cada contêiner.",
        "Insumos": f"Energia da rede. Duas matrizes 9×8×9 e {n} contêineres com um par de acumuladores. Imprimir uma matriz primeiro e conferir antes da segunda.",
        "Conexões": "Barramento sul enterrado, porto sul de cada matriz em modo de entrada e porto norte em modo de saída. As alas ligam os contêineres ao mesmo barramento.",
        "Partida": "1) Conferir se cada matriz formou, clicando na carcaça. 2) Ajustar os portos com o Configurator. 3) Carregar devagar e observar a taxa. 4) Fechar o breaker_switch da saída.",
        "Controle": "Monitor de energia e computador sem programa na casa oeste. O limite de transferência depende dos provedores do miolo.",
        "Segurança": "Parede corta-fogo entre as matrizes. Descarregar antes de abrir qualquer carcaça, porque desmontar uma matriz carregada perde energia.",
        "Manutenção": "Corredores de dois blocos e portas nas duas pontas do salão. Células podem ser trocadas por níveis maiores sem mudar o prédio.",
        "Limitações": "As duas matrizes ficam lado a lado e não somam capacidade sozinhas. Os contêineres são casca de concreto, com acumulador real só na cabeceira. Os cabos pelo ar não são impressos."}
    v.part(-7, 3, 18, "mekanism:configurator", 1, "ferramenta", "portos: sul em entrada, norte em saída")
    v.part(0, 9, 45, "immersiveengineering:wirecoil_steel", 4, "entre os isoladores dos pórticos", "acabamento da linha")
    return v


@power("p19_plan_steam_turbine_hall", validation="visual", title="Salão de máquinas a vapor", era=5, organization="Ascension Industries",
       function="Caldeira do Create com doze máquinas a vapor, volantes, alternadores e carvoeira")
def steam_turbine_hall():
    v = P(32, 46, 54)
    brick, dark, stone, roof = "minecraft:bricks", "create:andesite_casing", "minecraft:polished_andesite", conc("green")
    WALL = Fam("minecraft:bricks", "minecraft:brick_stairs", "minecraft:brick_slab")
    v.fill(-26, 0, 0, 26, 0, 44, "minecraft:gravel"), v.fill(-4, 0, 0, 4, 0, 8, stone), v.fill(-25, 0, 5, 25, 0, 8, stone)
    # nave principal com clerestório e duas naves menores
    v.hall(-12, 9, 12, 37, 1, 13, WALL, stone, DEEP, roof, step=4, sill=3)
    v.hall(13, 13, 22, 33, 1, 7, WALL, stone, DEEP, roof, step=4, kind="flat", sill=2), v.hall(-22, 13, -13, 33, 1, 7, WALL, stone, DEEP, roof, step=4, kind="flat", sill=2)
    for z in range(15, 33, 4):                                    # arcos entre naves
        for x in (-13, -12, 12, 13):
            v.fill(x, 1, z, x, 5, z + 1, AIR)
        for x in (-12, 12):
            v.put(x, 5, z, WALL.st("north", "top")), v.put(x, 5, z + 1, WALL.st("south", "top"))
    # caldeira 3×3×8 sobre nove queimadores, em poço de grelha
    bz = 23
    v.fill(-2, 1, bz - 2, 2, 1, bz + 2, DEEP)
    for a, d in product((-1, 0, 1), repeat=2):
        v.eq(a, 1, bz + d, "create:blaze_burner")
        for y in range(2, 10):
            v.put(a, y, bz + d, st("create:fluid_tank", bottom=y == 2, top=y == 9, shape="plain"))
    v.fill(-2, 1, bz, -2, 1, bz, AIR), v.fill(2, 1, bz, 2, 1, bz, AIR)
    # doze máquinas: três por linha, duas alturas, dois lados; eixo a dois blocos do pistão
    for s, f in ((1, "east"), (-1, "west")):
        for y in (4, 7):
            for d in (-1, 0, 1):
                v.eq(s * 2, y, bz + d, "create:steam_engine", face="wall", facing=f)
            v.fill(s * 4, y, bz - 1, s * 4, y, bz + 5, st("create:shaft", axis="z")), v.put(s * 4, y, bz + 3, st("create:flywheel", axis="z"))
            v.put(s * 4, y, bz + 6, "create:andesite_casing")
        v.put(s * 4, 7, bz + 5, st("create:large_cogwheel", axis="z")), v.put(s * 4, 4, bz + 5, st("create:large_cogwheel", axis="z"))
        # união dos dois eixos e saída multiplicada para os alternadores
        v.put(s * 5, 5, bz + 5, AIR)
        v.put(s * 5, 6, bz + 5, st("create:cogwheel", axis="z")), v.put(s * 5, 6, bz + 6, st("create:shaft", axis="z")), v.put(s * 5, 6, bz + 7, st("create:large_cogwheel", axis="z"))
        v.put(s * 6, 5, bz + 7, st("create:cogwheel", axis="z")), v.eq(s * 6, 5, bz + 8, "createaddition:alternator", facing="north")
        v.put(s * 5, 3, bz + 5, st("create:cogwheel", axis="z")), v.put(s * 5, 3, bz + 6, st("create:shaft", axis="z")), v.put(s * 5, 3, bz + 7, st("create:large_cogwheel", axis="z"))
        v.put(s * 6, 2, bz + 7, st("create:cogwheel", axis="z")), v.eq(s * 6, 2, bz + 8, "createaddition:alternator", facing="north")
        v.fill(s * 6, 1, bz + 7, s * 6, 1, bz + 8, dark), v.fill(s * 6, 3, bz + 8, s * 6, 4, bz + 8, CABLE), v.fill(s * 6, 2, bz + 9, s * 6, 5, bz + 9, CABLE), v.put(s * 6, 1, bz + 9, CABLE)
        v.fill(s * 4, 1, bz + 6, s * 4, 3, bz + 6, dark), v.fill(s * 4, 5, bz + 6, s * 4, 6, bz + 6, GIRDER), v.fill(s * 7, 1, bz + 8, s * 7, 5, bz + 8, dark)
        v.fill(s * 4, 1, bz - 2, s * 4, 7, bz - 2, GIRDER)
        # passarela de serviço
        v.fill(s * 6, 5, bz - 4, s * 7, 5, bz + 2, CATWALK), v.fill(s * 2, 5, bz - 4, s * 5, 5, bz - 4, CATWALK)
        for z in range(bz - 3, bz + 3):
            v.put(s * 6, 6, z, st("createdeco:industrial_iron_catwalk_railing", east=str(s < 0).lower(), west=str(s > 0).lower(), north="false", south="false"))
        for y in range(1, 6):
            v.put(s * 8, y, bz - 2, st("tfmg:steel_ladder", facing="east" if s > 0 else "west"))
        for z in (bz - 4, bz + 2):
            v.fill(s * 7, 1, z, s * 7, 4, z, GIRDER)
    v.fill(-1, 5, bz - 4, 1, 5, bz - 4, CATWALK)
    v.eq(0, 5, bz - 2, "create:steam_whistle", facing="south", size="large", wall="true")
    v.fill(-6, 0, bz + 9, 6, 0, bz + 9, CABLE), v.fill(-6, 0, bz + 9, -6, 0, bz + 9, CABLE), v.put(6, 0, bz + 9, CABLE), v.fill(0, 0, bz + 9, 0, 0, 40, CABLE)
    # água: cisterna leste, bomba e linha até a caldeira
    v.fill(16, 1, 26, 20, 4, 31, "create:copper_casing"), v.fill(17, 1, 27, 19, 4, 30, AIR), v.fill(17, 1, 27, 19, 3, 30, "minecraft:water"), v.fill(16, 5, 26, 20, 5, 31, "minecraft:waxed_cut_copper_slab")
    copper = "create:fluid_pipe"
    v.run(copper, (15, 1, 28), (13, 1, 28)), v.eq(12, 1, 28, "create:mechanical_pump", facing="west"), v.put(16, 1, 28, st(copper, east="true", west="true", north="false", south="false", up="false", down="false"))
    v.run(copper, (11, 1, 28), (9, 1, 28), ends=(True, False)), v.run(copper, (9, 1, 28), (9, 1, bz + 4), ends=(False, False)), v.run(copper, (9, 1, bz + 4), (0, 1, bz + 4), ends=(False, False)), v.run(copper, (0, 1, bz + 4), (0, 2, bz + 4), ends=(False, False)), v.run(copper, (0, 2, bz + 4), (0, 2, bz + 2), ends=(False, True))
    v.put(12, 2, 28, st("create:cogwheel", axis="x"))
    # carvão: carvoeira oeste, esteira de braços e silo
    v.fill(-21, 1, 25, -16, 3, 31, WALL.full), v.fill(-20, 1, 26, -17, 3, 30, "minecraft:coal_block"), v.fill(-19, 4, 27, -18, 4, 29, "minecraft:coal_block"), v.fill(-16, 1, 27, -16, 2, 29, AIR)
    v.fill(-20, 4, 26, -20, 4, 30, "minecraft:blackstone_slab")
    v.eq(-3, 1, bz, "create:mechanical_arm", ceiling="false"), v.put(-5, 1, bz, "minecraft:barrel"), v.put(-5, 1, bz + 1, "minecraft:barrel"), v.eq(3, 1, bz, "create:mechanical_arm", ceiling="false"), v.put(5, 1, bz, "minecraft:barrel")
    for z in range(16, 22):                                       # trilho de vagonete da carvoeira
        v.put(-15, 1, z, st("minecraft:rail", shape="north_south"))
    # chaminés de tijolo com anel de pedra, ligadas por duto
    for s in (-1, 1):
        cx, cz = s * 7, 41
        for y in range(0, 34):
            r = 2.55 - .8 * min(1, y / 30)
            for a, d in product(range(-3, 4), repeat=2):
                q = np.hypot(a, d)
                if (q <= 3.3 and y < 2) or r - 1.05 < q <= r + .15:
                    v.put(cx + a, y, cz + d, DEEP if y < 2 else stone if y in (10, 20) or y > 31 else "minecraft:bricks")
        v.fill(cx, 5, 38, cx, 7, 39, stone)
        v.fill(s * 1, 10, bz, s * 1, 11, bz, "create:industrial_iron_block"), v.fill(s * 1, 11, bz, s * 7, 11, bz, "create:industrial_iron_block"), v.fill(s * 7, 11, bz, s * 7, 11, 38, "create:industrial_iron_block"), v.fill(s * 7, 11, 38, s * 7, 11, 39, "create:industrial_iron_block")
    # painel elétrico, bancadas e saída
    v.fill(16, 1, 14, 20, 1, 14, dark), v.eq(16, 2, 14, "create:stressometer", facing="south", axis_along_first="false"), v.eq(17, 2, 14, "create:speedometer", facing="south", axis_along_first="false"), v.eq(18, 2, 14, "energymeter:monitor"), v.eq(19, 2, 14, "computercraft:computer_normal", facing="south")
    v.seat(18, 1, 16, "green"), v.eq(20, 1, 20, "minecraft:lectern", facing="west", has_book="false", powered="false"), v.fill(21, 1, 22, 21, 2, 23, "minecraft:barrel")
    v.fill(-21, 1, 14, -18, 1, 14, "minecraft:crafting_table"), v.put(-20, 1, 14, "minecraft:smithing_table"), v.put(-19, 1, 14, "minecraft:anvil"), v.fill(-21, 1, 16, -21, 2, 18, "minecraft:barrel")
    for x in (-17, 17):
        for z in (17, 23, 29):
            v.put(x, 7, z, LIGHT)
    for z in range(13, 37, 4):                                    # tesouras e lustres
        v.beam(-11, 11, 13, z, "create:industrial_iron_block"), v.fill(0, 14, z, 0, 18, z, GIRDER)
        for x in (-6, 6):
            v.put(x, 12, z, LIGHT), v.fill(x, 14, z, x, 15, z, GIRDER)
    # portal norte com arco e relógio
    v.fill(-2, 1, 9, 2, 5, 9, stone), v.fill(-1, 1, 9, 1, 4, 9, AIR), v.put(-1, 4, 9, WALL.st("west", "top")), v.put(1, 4, 9, WALL.st("east", "top"))
    v.door(0, 1, 9, "minecraft:dark_oak_door", "north"), v.fill(-1, 1, 9, -1, 3, 9, "minecraft:dark_oak_planks"), v.fill(1, 1, 9, 1, 3, 9, "minecraft:dark_oak_planks"), v.put(0, 3, 9, GLASS)
    v.fill(-3, 6, 8, 3, 6, 8, "minecraft:polished_andesite_slab"), v.fill(-1, 10, 8, 1, 12, 8, stone)
    v.put(0, 11, 7, "minecraft:ochre_froglight"), v.fill(-3, 1, 8, -3, 5, 8, stone), v.fill(3, 1, 8, 3, 5, 8, stone)
    v.door(22, 1, 21, "createdeco:industrial_iron_door", "east"), v.put(22, 3, 21, "minecraft:bricks"), v.door(-22, 1, 23, "createdeco:industrial_iron_door", "west"), v.put(-22, 3, 23, "minecraft:bricks")
    v.fill(-3, 0, 39, 3, 0, 43, BASE), v.eq(0, 1, 40, "energymeter:meter", facing="up"), v.eq(0, 1, 42, "mekanism:advanced_energy_cube", facing="north"), v.fill(0, 0, 41, 0, 0, 42, CABLE), v.put(2, 1, 42, GRY), bushing(v, 2, 2, 42)
    for x, z in ((-25, 4), (25, 4), (-25, 42), (25, 42), (-5, 4), (5, 4)):
        v.fill(x, 1, z, x, 4, z, "minecraft:dark_oak_fence"), v.put(x, 5, z, k.lantern(False))
    v.floors = [("Térreo e caldeira", 0, 5, 2), ("Passarela", 5, 10, 7)]
    v.text = {
        "Implantação": "Terreno plano com acesso de vagonete a oeste para carvão e água a leste. As chaminés ficam ao sul, com 34 blocos.",
        "Insumos": "Água e combustível nos nove queimadores. A carvoeira impressa tem blocos de carvão, que entram no custo e podem ser omitidos.",
        "Conexões": "Cisterna, bomba e tubo de cobre até a base da caldeira. Doze máquinas empurram quatro eixos com volante. Cada eixo passa por duas engrenagens 2:1 até um alternador, "
                    "e os cabos se unem sob o piso até o medidor e o cubo ao sul.",
        "Partida": "1) Capturar um blaze por queimador, pois eles saem vazios. 2) Girar a bomba com motor ou manivela até encher a caldeira. 3) Ensinar os dois braços: barril para queimadores. "
                   "4) Acender aos poucos e ler o nível da caldeira no Goggles. 5) Conferir se eixos do mesmo lado giram no mesmo sentido antes de unir.",
        "Controle": "Medidores de stress e velocidade na nave leste, ainda sem eixo ligado. O apito marca a caldeira. Computador sem programa.",
        "Segurança": "Não ficar entre máquina e eixo. Manter madeira e tecido fora do poço de fogo.",
        "Manutenção": "Passarela em volta da caldeira nos dois lados, com escadas. Oficina na nave oeste.",
        "Limitações": "A caldeira 3×3×8 com nove queimadores comuns não chega ao nível máximo. A bomba precisa de rotação própria. As chaminés e dutos são arquitetura. "
                      "O bloco de eixo diante de cada máquina muda de tipo sozinho no jogo."}
    v.part(0, 1, bz, "create:blaze_burner", 9, "lugar dos queimadores vazios", "trocar pelos ocupados por blaze")
    return v


@power("p19_plan_diesel_powerhouse", validation="visual", title="Casa de motores diesel", era=6, organization="Ascension Industries",
       function="Quatro grupos geradores a diesel com tanques diários, radiadores e parque de combustível")
def diesel_powerhouse():
    v = P(32, 32, 54)
    v.fill(-26, 0, 0, 26, 0, 44, "minecraft:gravel"), v.fill(-4, 0, 0, 4, 0, 10, GRY), v.fill(-25, 0, 6, 25, 0, 10, GRY)
    v.hall(-14, 12, 14, 30, 1, 9, LGR, GRY, DEEP, ORA, step=4, sill=4)
    fuel = "create:fluid_pipe"
    engine = "createdieselgenerators:large_diesel_engine"
    for i, x in enumerate((-10, -4, 2, 8)):
        # base, motor de quatro módulos, volante, alternador e painel
        v.fill(x - 1, 1, 16, x + 1, 1, 26, GRY), v.fill(x - 1, 0, 15, x + 1, 0, 27, YEL)
        for z in range(18, 22):
            v.eq(x, 2, z, engine, facing="south", pipe=str(z in (19, 21)).lower(), powered="false")
        v.put(x, 2, 22, st("create:shaft", axis="z")), v.put(x, 2, 23, st("create:flywheel", axis="z")), v.put(x, 2, 24, st("create:shaft", axis="z")), v.eq(x, 2, 25, "createaddition:alternator", facing="north")
        v.put(x, 2, 26, CABLE), v.put(x, 1, 26, CABLE), v.put(x, 0, 26, CABLE)
        v.put(x, 2, 17, st("create:shaft", axis="z")), v.put(x, 2, 16, "create:andesite_casing")
        # coletor de combustível e escape
        v.run(fuel, (x, 3, 19), (x, 4, 19), ends=(True, False)), v.run(fuel, (x, 3, 21), (x, 4, 21), ends=(True, False)), v.run(fuel, (x, 4, 19), (x, 4, 21), ends=(False, False)), v.run(fuel, (x, 4, 21), (x + 2, 4, 21), ends=(False, False)), v.run(fuel, (x + 2, 4, 21), (x + 2, 6, 21), ends=(False, False)), v.run(fuel, (x + 2, 6, 21), (x + 2, 6, 14), ends=(False, False))
        v.put(x - 2, 1, 17, "createdeco:industrial_iron_hull"), v.eq(x - 2, 2, 17, "create:stressometer", facing="north", axis_along_first="false") if i % 2 else v.put(x - 2, 2, 17, "create:andesite_bars")
        # chaminé individual pela parede sul
        v.fill(x, 3, 20, x, 3, 20, "create:industrial_iron_block"), v.fill(x - 1, 3, 20, x - 1, 7, 20, "create:industrial_iron_block"), v.fill(x - 1, 7, 20, x - 1, 7, 33, "create:industrial_iron_block"), v.fill(x - 1, 1, 33, x - 1, 7, 33, BASE), v.fill(x - 1, 7, 33, x - 1, 19, 33, "minecraft:polished_basalt"), v.fill(x - 1, 14, 33, x - 1, 15, 33, ORA)
        v.fill(x - 2, 3, 32, x, 5, 34, GRY), v.fill(x - 2, 1, 32, x, 2, 34, BASE), v.fill(x - 2, 6, 32, x, 6, 34, GRY.sl()), v.put(x - 1, 6, 33, "minecraft:polished_basalt")
    v.run(fuel, (-8, 6, 14), (12, 6, 14), ends=(False, True)), v.fill(-10, 0, 28, 13, 0, 28, CABLE)
    for x in (-10, -4, 2, 8):
        v.fill(x, 0, 26, x, 0, 28, CABLE)
    # tanques diários sobre pórtico
    v.fill(12, 1, 13, 13, 4, 15, GIRDER), v.fill(12, 1, 14, 13, 4, 14, AIR)
    for a, c, d in product((0, 1), (0, 1), (0, 1)):
        v.eq(12 + a, 5 + c, 14 + d, "tfmg:steel_fluid_tank", bottom=str(c == 0).lower(), top=str(c == 1).lower(), shape="plain")
    v.fill(12, 4, 14, 13, 4, 15, "create:industrial_iron_block"), v.run(fuel, (12, 7, 14), (12, 7, 13), ends=(False, False)), v.put(12, 6, 13, AIR)
    # ponte rolante e luz
    for x in (-13, 13):
        v.fill(x, 8, 13, x, 8, 29, GIRDER)
    v.beam(-13, 13, 9, 23), v.beam(-13, 13, 9, 24), v.put(-1, 8, 23, "create:andesite_casing"), v.fill(-1, 6, 23, -1, 7, 23, CHAIN)
    for z in (15, 27):
        v.beam(-13, 13, 9, z)
        for x in (-10, -3, 4, 11):
            v.put(x, 8, z, LIGHT)
    v.door(-1, 1, 12, "tfmg:heavy_casing_door", "north", "left"), v.door(0, 1, 12, "tfmg:heavy_casing_door", "north", "right"), v.fill(-1, 3, 12, 0, 3, 12, LGR), v.fill(-3, 4, 10, 2, 4, 11, ORA.sl())
    v.door(14, 1, 22, "createdeco:industrial_iron_door", "east"), v.put(14, 3, 22, LGR)
    # sala de comando envidraçada a oeste
    v.fill(-24, 0, 14, -15, 0, 26, BASE), v.hall(-24, 14, -16, 24, 1, 4, WHT, GRY, DEEP, ORA, step=4, kind="flat"), v.fill(-15, 1, 18, -15, 1, 20, GRY)
    v.door(-20, 1, 14, "createdeco:zinc_door", "north"), v.put(-20, 3, 14, WHT)
    v.fill(-17, 1, 17, -17, 1, 21, "minecraft:smooth_quartz"), v.eq(-17, 2, 17, "computercraft:monitor_normal", facing="west", orientation="north", state="none"), v.eq(-17, 2, 18, "computercraft:computer_normal", facing="west"), v.eq(-17, 2, 20, "energymeter:monitor"), v.seat(-18, 1, 18, "orange"), v.seat(-18, 1, 20, "orange")
    v.fill(-23, 1, 22, -23, 2, 23, "minecraft:barrel"), v.put(-22, 1, 23, "minecraft:crafting_table"), v.eq(-23, 1, 16, "minecraft:lectern", facing="east", has_book="false", powered="false"), v.put(-20, 5, 19, LIGHT)
    # parque de combustível a leste, em bacia de contenção
    v.fill(17, 0, 13, 25, 0, 31, BASE)
    for x in range(17, 26):
        for z in range(13, 32):
            if x in (17, 25) or z in (13, 31):
                v.put(x, 1, z, YEL if (x + z) % 4 < 2 else BLK)
    for z in (18, 26):
        v.silo(21, z, 3.1, 1, 8, WHT, band=ORA, every=6)
        v.fill(24, 2, z, 24, 9, z, st("tfmg:steel_ladder", facing="east", waterlogged="false"))
        v.put(21, 9, z, "create:copper_casing")
    v.run(fuel, (21, 2, 21), (21, 2, 23)), v.run(fuel, (17, 2, 22), (20, 2, 22), ends=(False, True)), v.put(21, 2, 22, st(fuel, north="true", south="true", west="true", east="false", up="false", down="false"))
    v.run(fuel, (16, 2, 22), (17, 2, 22), ends=(False, True)), v.run(fuel, (16, 2, 22), (16, 2, 15), ends=(False, False)), v.run(fuel, (16, 2, 15), (16, 6, 15), ends=(False, False)), v.run(fuel, (16, 6, 15), (15, 6, 15), ends=(False, True)), v.put(14, 6, 15, st(fuel, east="true", west="true", north="false", south="false", up="false", down="false"))
    v.eq(16, 2, 18, "create:mechanical_pump", facing="north"), v.net.pop((16, 2, 18), None), v.put(16, 1, 18, GRY), v.put(15, 2, 18, st("create:cogwheel", axis="z"))
    # descarga de caminhão com cobertura
    v.fill(16, 0, 1, 26, 0, 10, GRY)
    for x in (17, 25):
        for z in (3, 9):
            v.fill(x, 1, z, x, 5, z, GIRDER)
    v.fill(16, 6, 2, 26, 6, 10, ORA.sl()), v.fill(18, 6, 3, 24, 6, 9, ORA), v.put(21, 5, 6, LIGHT)
    v.fill(21, 1, 11, 21, 2, 11, GRY), v.eq(21, 3, 11, "create:portable_fluid_interface", facing="north"), v.fill(21, 1, 12, 21, 3, 12, "create:andesite_casing"), v.run(fuel, (21, 2, 13), (21, 2, 14), ends=(True, True))
    # radiadores ao sul com ventiladores
    v.fill(-14, 0, 36, 13, 0, 42, BASE)
    for x in (-12, -6, 0, 6):
        v.fill(x, 1, 37, x + 4, 1, 41, GIRDER), v.fill(x + 1, 1, 38, x + 3, 1, 40, AIR), v.fill(x, 2, 37, x + 4, 3, 41, "create:andesite_bars"), v.fill(x + 1, 2, 38, x + 3, 3, 40, GRY), v.fill(x, 4, 37, x + 4, 4, 41, LGR.sl())
        v.eq(x + 2, 4, 39, "factory_blocks:fan", facing="north"), v.put(x + 2, 3, 39, GRY)
        v.fill(x + 2, 2, 35, x + 2, 2, 36, WPIPE), v.fill(x + 2, 1, 35, x + 2, 1, 35, WPIPE)
    v.fill(-10, 1, 35, 8, 1, 35, WPIPE)
    # saída elétrica
    v.fill(13, 0, 28, 15, 0, 28, CABLE), v.fill(15, 0, 28, 15, 0, 38, CABLE), v.fill(16, 0, 34, 25, 0, 43, "minecraft:gravel"), v.fill(15, 0, 38, 19, 0, 38, CABLE)
    v.eq(17, 1, 38, "energymeter:meter", facing="up"), v.fill(19, 1, 37, 21, 1, 39, BASE), v.put(19, 1, 38, CABLE), v.eq(20, 2, 38, "mekanism:advanced_energy_cube", facing="north"), v.put(19, 2, 38, CABLE), v.put(21, 2, 38, GRY), bushing(v, 21, 3, 38), v.fill(20, 2, 37, 20, 2, 37, AIR)
    gantry(v, 17, 24, 41, 8, (19, 22))
    v.fence(-26, 0, 26, 44, 1, gates=tuple((x, 0) for x in range(-4, 5)))
    for x, z in ((-25, 12), (-25, 42), (15, 11), (25, 33), (-15, 34), (15, 43)):
        v.fill(x, 1, z, x, 6, z, GIRDER), v.put(x, 7, z, LIGHT)
    for x in (-5, 5):
        v.fill(x, 1, 0, x, 4, 0, ORA), v.put(x, 5, 0, LIGHT)
    v.fill(-24, 0, 1, -8, 0, 5, GRY)
    for x in range(-24, -7, 4):
        v.fill(x, 0, 1, x, 0, 4, WHT)
    v.floors = [("Salão de motores", 0, 6, 3)]
    v.text = {
        "Implantação": "Terreno plano ao lado de estrada, com descarga de caminhão a leste. Parque de tanques fica dentro da bacia amarela e preta.",
        "Insumos": "Diesel do Create Diesel Generators ou combustível aceito pelo mod, cerca de um tanque diário de aço. Tudo sai vazio.",
        "Conexões": "Tanque principal, bomba, tanque diário elevado, coletor aéreo e duas entradas por motor. Cada grupo é uma linha de quatro módulos, volante e alternador. "
                    "Os cabos saem sob o piso até o medidor e o cubo ao sul.",
        "Partida": "1) Conferir no Goggles se os quatro módulos formaram um motor só. 2) Encher o tanque diário e abrir uma linha por vez. 3) Partir o primeiro grupo sem carga. "
                   "4) Ver rotação e tensão. 5) Fechar a saída e repetir nos outros grupos.",
        "Controle": "Redstone no motor muda o estado de marcha. Sala de comando a oeste com monitor de energia e computador sem programa.",
        "Segurança": "Sem fogo aberto perto da bacia. Fechar a bomba antes de trocar tubo. O tanque branco grande é casca de concreto, não guarda fluido.",
        "Manutenção": "Corredor de três blocos entre grupos e ponte rolante cenográfica. Um grupo pode parar sem desligar os demais.",
        "Limitações": "Chaminés, radiadores e parque de tanques são arquitetura. Para armazenar de verdade, trocar o miolo de cada tanque por tfmg:steel_fluid_tank 3×3. A bomba precisa de eixo próprio."}
    v.part(15, 2, 18, "create:hand_crank", 1, "na engrenagem da bomba", "ou motor elétrico createaddition:electric_motor")
    return v
