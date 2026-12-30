"""Megaprojetos em planta: salão de fusão com reator do Mekanism e módulo repetível de aeródromo."""
from __future__ import annotations

from itertools import product

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, flight, st
from structures_p19.planos_nucleo import LIGHT, P, conc, power
from structures_p19.planos_nuclear import CABLE, GLA, TUBE, WATER, mek_turbine

WHT, GRY, LGR, CYA, ORA, YEL, RED, BLK = (conc(n) for n in ("white", "gray", "light_gray", "cyan", "orange", "yellow", "red", "black"))
LEAD, IRON, HULL, GIRDER = "immersiveengineering:concrete_leaded", "create:industrial_iron_block", "createdeco:industrial_iron_hull", "create:metal_girder"
TINT, FOOT = "minecraft:light_blue_stained_glass", "minecraft:polished_deepslate"
GRID = ("00100", "01210", "12221", "01210", "00100")              # ALLOWED_GRID do FusionReactorValidator 10.7.20: 1 = frame, 2 = face livre


def fusion(v, x, y, z):
    """Reator de fusão 5×5×5 na grade do validador. O controlador fica no centro do topo e entra à mão."""
    n = "mekanismgenerators:fusion_reactor_"
    for a, h, d in product(range(5), repeat=3):
        code = "3" if all(0 < q < 4 for q in (a, h, d)) else max(
            GRID[a][d] if h in (0, 4) else "0", GRID[h][d] if a in (0, 4) else "0", GRID[a][h] if d in (0, 4) else "0")
        p = (x + a - 2, y + h, z + d - 2)
        if code != "0":
            v.put(*p, {"1": n + "frame", "2": GLA, "3": AIR}[code])
    v.mark(x, y + 4, z, n + "controller", 1, "centro da face de cima", "forma o reator; sai do NBT pela política do pacote")
    v.eq(x, y + 2, z - 2, "mekanismgenerators:laser_focus_matrix")
    v.eq(x + 2, y + 3, z, n + "port"), v.eq(x + 2, y + 1, z, n + "port"), v.eq(x - 2, y + 2, z, n + "port")
    v.eq(x - 1, y + 2, z + 2, n + "port"), v.eq(x + 1, y + 2, z + 2, n + "port"), v.eq(x - 2, y + 1, z, n + "logic_adapter")


@power("p19_plan_fusion_hall", title="Salão de fusão", validation="visual", era=8, category="energia",
       function="Reator de fusão do Mekanism com blindagem, ignição a laser, circuito de vapor, turbina e comando")
def fusion_hall():
    v = P(36, 40, 74)
    Z = 34
    v.fill(-31, 0, 1, 31, 0, 68, LGR), v.fill(-3, 0, 0, 3, 0, 14, GRY), v.fill(-29, 0, 55, 29, 0, 66, GRY)
    # ------------------------------------------------ casca: planta de superelipse e abóbada baixa com nervuras
    def body(grow):
        def f(X, Y, Zz):
            q = (np.abs(X) / (24.5 + grow)) ** 4 + (np.abs(Zz - Z - .5) / (19.5 + grow)) ** 4
            up = np.clip((Y - 13) / (10.0 + grow), 0, 1)
            return (q <= (1 - up ** 2) ** 2) & (Y >= 1) & (Y <= 23 + grow)
        return f
    v.loft(body(0), (25, 1, 23, Z - 20, Z + 20), lambda x, y, z: CYA if y == 12 else GRY if y < 3 else WHT, stair_cost=26, tight=True)
    shell = {(x - v.cx, y, z) for (x, y, z), b in v.c.blocks.items() if y and b[0] != AIR}
    v.fill(-24, 0, 15, 24, 0, 53, GRY)
    for x, y, z in list(shell):                                   # a casca não tem fundo: o piso é a laje
        if y == 1 and (x, 2, z) not in shell:
            v.put(x, y, z, AIR), shell.discard((x, y, z))
    for x, y, z in shell:
        if 5 <= y <= 9 and z > 18 and (z > 50 and x % 4 or abs(x) > 22 and z % 4):
            v.put(x, y, z, TINT)
        elif y >= 22 and abs(x) < 12 and abs(z - Z) < 8 and x % 8:
            v.put(x, y, z, TINT)
    rib = body(1.5)
    for x in (-16, -8, 0, 8, 16):                                 # nervuras externas
        for y in range(1, 26):
            for z in range(Z - 21, Z + 23):
                if rib(np.float64(x), np.float64(y + .5), np.float64(z + .5)) and not body(0)(np.float64(x), np.float64(y + .5), np.float64(z + .5)):
                    v.put(x, y, z, CYA if y > 12 else GRY, keep=True)
    # ------------------------------------------------ blindagem anular
    def ring(r1, r2, y1, y2):
        return lambda X, Y, Zz: (np.hypot(X, Zz - Z - .5) <= r2) & (np.hypot(X, Zz - Z - .5) >= r1) & (Y >= y1) & (Y <= y2 + 1)
    box = lambda y1, y2, r: (r, y1, y2, Z - r, Z + r)
    v.loft(ring(13.2, 15.1, 1, 5), box(1, 5, 16), LEAD, hollow=False, smooth=False)
    v.loft(ring(13.2, 14.2, 6, 9), box(6, 9, 15), GLA, hollow=False, smooth=False)
    v.loft(ring(12.9, 15.1, 10, 10), box(10, 10, 16), CYA.full, hollow=False, smooth=False)
    for i in range(16):
        a = np.pi * 2 * i / 16 + .2
        v.fill(round(np.cos(a) * 14), 6, Z + round(np.sin(a) * 14), round(np.cos(a) * 14), 9, Z + round(np.sin(a) * 14), IRON)
    # ------------------------------------------------ anel primário cenográfico com oito colares
    def torus(r):
        return lambda X, Y, Zz: (np.hypot(np.hypot(X, Zz - Z - .5) - 10, Y - 8.5) <= r) & ~((np.abs(X) < 2) | (np.abs(Zz - Z - .5) < 2))
    v.loft(torus(1.75), (13, 6, 11, Z - 13, Z + 13), lambda x, y, z: ORA.full if y == 8 else WHT.full, hollow=False, smooth=False)
    for i in range(8):
        a = np.pi * (2 * i + 1) / 8
        ux, uz = np.cos(a), np.sin(a)
        for r in np.arange(7.5, 12.6, .5):
            for y in range(6, 12):
                if max(abs(r - 10) - .1, abs(y - 8)) >= 2:
                    v.put(round(ux * r), y, Z + round(uz * r), "minecraft:waxed_cut_copper" if y not in (6, 11) else IRON)
        v.fill(round(ux * 10), 1, Z + round(uz * 10), round(ux * 10), 6, Z + round(uz * 10), GRY)
    # ------------------------------------------------ reator, pedestal e acesso ao controlador
    v.loft(lambda X, Y, Zz: np.hypot(X, Zz - Z - .5) <= 3.6 - (Y - 1) * .15, (4, 1, 5, Z - 4, Z + 4), lambda x, y, z: CYA.full if y == 5 else GRY.full, hollow=False, smooth=False)
    v.loft(ring(3.7, 6.6, 5, 5), box(5, 5, 7), "createdeco:industrial_iron_catwalk", hollow=False, smooth=False, keep=True)
    for i in range(8):
        a = np.pi * (2 * i + 1) / 8
        v.fill(round(np.cos(a) * 6), 1, Z + round(np.sin(a) * 6), round(np.cos(a) * 6), 4, Z + round(np.sin(a) * 6), GIRDER, keep=True)
    fusion(v, 0, 6, Z)
    flight(v.c, v.cx - 1, 1, Z + 11, "north", 5, "minecraft:polished_andesite_stairs", 3, None, "minecraft:polished_andesite")
    v.fill(-1, 9, Z + 3, 1, 9, Z + 4, IRON), v.fill(2, 5, Z + 5, 2, 9, Z + 5, GIRDER), v.fill(2, 6, Z + 4, 2, 9, Z + 4, st("tfmg:steel_ladder", facing="north", waterlogged=False))
    v.fill(2, 5, Z + 4, 2, 5, Z + 5, IRON), v.fill(-1, 6, Z + 5, -1, 9, Z + 5, GIRDER)
    # ------------------------------------------------ ignição: três lasers, amplificador e matriz
    v.eq(0, 8, 28, "mekanism:laser_amplifier", facing="south")
    for x, z, f in ((-3, 28, "east"), (3, 28, "west"), (0, 25, "south")):
        v.eq(x, 8, z, "mekanism:laser", facing=f), v.fill(x, 0, z, x, 7, z, CABLE)
    v.fill(0, 5, 28, 0, 7, 28, IRON), v.fill(0, 1, 28, 0, 4, 28, GIRDER)
    # ------------------------------------------------ vapor, água, turbina
    tx = 19
    v.fill(tx - 4, 1, Z - 4, tx + 3, 1, Z + 4, GRY), mek_turbine(v, tx, 2, Z)
    v.run(TUBE, (3, 9, Z), (12, 9, Z), (12, 4, Z), (15, 4, Z))
    v.run(WATER, (3, 7, Z), (11, 7, Z), (11, 3, Z), (11, 3, Z - 4), (tx, 3, Z - 4), ends=(True, False))
    v.net[(tx, 3, Z - 4)][1].add("south")
    # ------------------------------------------------ energia: porto oeste, turbina e banco de cubos
    v.run(CABLE, (-3, 8, Z), (-12, 8, Z), (-12, 2, Z), (-18, 2, Z), ends=(True, False))
    v.fill(-20, 1, Z - 5, -19, 1, Z + 5, GRY)
    v.run(CABLE, (-18, 2, Z - 5), (-18, 2, Z + 4), ends=(False, False))
    for z in (Z - 4, Z - 1, Z + 1, Z + 4):
        v.eq(-19, 2, z, "mekanism:elite_energy_cube", facing="west"), v.fill(-20, 2, z, -20, 4, z, HULL), v.put(-19, 3, z, IRON)
    v.fill(-20, 5, Z - 5, -19, 5, Z + 5, CYA.sl())
    v.fill(23, 1, Z, 23, 3, Z, CABLE), v.fill(23, 0, Z, 23, 0, 47, CABLE), v.fill(-18, 0, 47, 23, 0, 47, CABLE), v.fill(-18, 0, Z + 4, -18, 0, 47, CABLE), v.fill(-18, 0, Z + 4, -18, 1, Z + 4, CABLE)
    v.fill(-18, 0, 28, 3, 0, 28, CABLE), v.fill(0, 0, 25, 0, 0, 28, CABLE), v.fill(-18, 0, 28, -18, 2, 28, CABLE), v.fill(-18, 2, 28, -18, 2, Z - 5, CABLE)
    # ------------------------------------------------ combustível: um tanque por gás, fora da blindagem
    for x in (-1, 1):
        v.eq(x, 1, 50, "mekanism:basic_chemical_tank"), v.run(TUBE, (x, 8, Z + 3), (x, 8, 50), (x, 2, 50))
        v.put(x * 2, 1, 50, YEL)
    v.fill(-3, 1, 51, 3, 1, 51, YEL.sl())
    # ------------------------------------------------ portas da blindagem e serviço
    v.fill(-1, 1, 18, 1, 4, 21, LEAD), v.fill(0, 1, 18, 0, 2, 22, AIR), v.fill(-1, 1, 18, 1, 3, 18, LEAD), v.door(0, 1, 18, "tfmg:heavy_plated_door", "north")
    v.fill(12, 1, 43, 13, 3, 44, AIR)
    for x, z in product(range(9, 13), range(42, 46)):
        if v.get(x, 1, z) == LEAD:
            v.fill(x, 1, z, x, 2, z, AIR)
    v.beam(-20, 20, 14, 20), v.beam(-20, 20, 14, 48), v.fill(-9, 15, 20, -8, 15, 48, ORA), v.fill(-10, 16, Z - 1, -7, 16, Z + 1, IRON), v.fill(-9, 13, Z, -9, 14, Z, st("minecraft:chain", axis="y")), v.put(-9, 12, Z, "create:andesite_casing")
    for x in (-20, -10, 10, 20):
        for z in (20, 48):
            v.fill(x, 1, z, x, 13, z, GIRDER, keep=True)
    for x in (-14, -5, 5, 14):
        for z in (21, 47):
            v.put(x, 13, z, LIGHT)
    for i in range(8):
        a = np.pi * 2 * i / 8 + .39
        v.put(round(np.cos(a) * 12), 4, Z + round(np.sin(a) * 12), LIGHT)
    # ------------------------------------------------ prédio de comando à frente
    v.hall(-14, 3, 14, 14, 1, 5, WHT, GRY, FOOT, GRY, step=4, kind="flat"), v.hall(-12, 4, 12, 14, 7, 5, WHT, CYA, WHT.full, CYA, step=4, kind="flat", floor="minecraft:birch_planks", sill=1)
    v.fill(-10, 8, 14, 10, 10, 15, GLA), v.fill(-11, 7, 15, 11, 7, 15, WHT, keep=True)
    v.fill(-10, 7, 15, 10, 7, 15, WHT), v.fill(-10, 11, 15, 10, 11, 15, WHT)
    for x in (-4, 4):                                             # corredor, vestiário e laboratório
        v.fill(x, 1, 4, x, 5, 13, WHT), v.door(x, 1, 7, "createdeco:zinc_door", "east" if x < 0 else "west")
    v.fill(-1, 1, 3, 0, 3, 3, WHT), v.door(-1, 1, 3, "tfmg:heavy_casing_door", "north", "left"), v.door(0, 1, 3, "tfmg:heavy_casing_door", "north", "right"), v.fill(-3, 4, 1, 2, 4, 2, CYA.sl())
    v.fill(-1, 1, 14, 1, 4, 17, WHT), v.fill(0, 1, 14, 0, 2, 17, AIR), v.door(0, 1, 14, "tfmg:heavy_plated_door", "north"), v.fill(-1, 1, 17, 1, 2, 17, AIR)
    v.fill(-13, 1, 4, -13, 2, 6, "minecraft:barrel"), v.fill(-13, 1, 10, -13, 3, 12, HULL), v.fill(-8, 1, 12, -6, 1, 12, "minecraft:spruce_slab")
    for x, m in ((6, "electrolytic_separator"), (8, "chemical_oxidizer"), (10, "chemical_infuser"), (12, "rotary_condensentrator")):
        v.eq(x, 1, 12, "mekanism:" + m, facing="north")
    v.fill(13, 1, 4, 13, 1, 8, "minecraft:smooth_quartz")
    for x in (-9, 0, 9):
        v.put(x, 6, 8, LIGHT), v.put(x, 12, 8, LIGHT)
    flight(v.c, v.cx - 12, 1, 9, "east", 6, "minecraft:polished_andesite_stairs", 1)
    v.fill(-11, 6, 9, -8, 6, 9, AIR), v.fill(-11, 7, 8, -7, 7, 8, "minecraft:iron_bars"), v.fill(-11, 7, 10, -7, 7, 10, "minecraft:iron_bars"), v.put(-12, 7, 9, WHT)
    for x in range(-9, 10):                                       # mesa curva de comando diante do vidro
        z = 12 if abs(x) < 6 else 11
        if x % 5:
            v.put(x, 7, z, st("minecraft:smooth_quartz_stairs", facing="south", half="top", shape="straight", waterlogged=False))
    for x in (-4, -1, 2, 4):
        v.eq(x, 8, 12, "computercraft:monitor_normal" if x != -1 else "computercraft:computer_normal", facing="north", **({"orientation": "north", "state": "none"} if x != -1 else {})), v.put(x, 7, 12, "minecraft:smooth_quartz"), v.seat(x, 7, 10, "cyan")
    v.eq(8, 8, 11, "energymeter:monitor"), v.put(8, 7, 11, "minecraft:smooth_quartz"), v.fill(11, 7, 5, 11, 9, 9, GRY), v.fill(3, 7, 5, 8, 7, 5, "minecraft:bookshelf"), v.eq(0, 7, 6, "minecraft:lectern", facing="south", has_book="false", powered="false")
    v.door(-5, 7, 4, "createdeco:zinc_door", "north"), v.put(-5, 9, 4, WHT)
    # ------------------------------------------------ resfriadores secos e cerca
    for x in (-20, -7, 6, 19):
        v.fill(x - 4, 1, 57, x + 4, 1, 63, GRY), v.fill(x - 4, 2, 57, x + 4, 4, 63, HULL), v.fill(x - 3, 2, 58, x + 3, 4, 62, "minecraft:waxed_copper_grate"), v.fill(x - 4, 5, 57, x + 4, 5, 63, WHT)
        for a in (-2, 2):
            for q, w in product((-1, 0, 1), repeat=2):
                v.put(x + a + q, 5, 60 + w, "create:andesite_bars" if q or w else IRON)
            v.fill(x + a, 2, 56, x + a, 3, 56, CYA if a > 0 else ORA), v.fill(x + a, 3, 54, x + a, 3, 56, CYA if a > 0 else ORA)
    v.fence(-31, 1, 31, 68, 1, gates=tuple((x, 1) for x in range(-3, 4)))
    for x, z in ((-28, 10), (28, 10), (-28, 50), (28, 50)):
        v.fill(x, 1, z, x, 7, z, GIRDER), v.put(x, 8, z, LIGHT)
    for x, z in ((-22, 6), (22, 6)):
        v.fill(x - 4, 0, z - 2, x + 4, 0, z + 3, "minecraft:grass_block"), v.fill(x - 4, 1, z, x + 4, 1, z, "minecraft:azalea")
    v.floors = [("Térreo e turbina", 1, 5, 4), ("Reator e comando", 7, 11, 10)]
    v.text = {
        "Implantação": "Terreno plano de 63×69. Entrada ao norte, pelo prédio de comando. O reator fica no centro do salão, sobre pedestal, cercado pela blindagem anular.",
        "Insumos": "Um controlador de fusão, um hohlraum carregado com combustível D-T, deutério e trítio para os dois tanques, água para o circuito, 8 pás de turbina e energia externa para os lasers.",
        "Conexões": "Leste do reator: porto de cima solta vapor para a turbina e porto de baixo recebe a água de volta. Oeste: porto de energia até quatro cubos. Sul: porto a oeste para deutério e a leste para trítio, cada um com seu tanque. "
                    "Norte: matriz de foco alinhada ao amplificador e a três lasers. O cabo no piso junta turbina, cubos e lasers.",
        "Partida": "1) Trocar o marcador amarelo do topo pelo controlador e conferir se a estrutura forma. 2) Pôr as pás e formar a turbina. 3) Com o Configurator, deixar em saída os portos de vapor e de energia e em entrada os outros três. "
                   "4) Encher o circuito de água. 5) Carregar os cubos por fonte externa e acumular energia no amplificador. 6) Pôr o hohlraum no controlador, com a injeção no mínimo par. 7) Liberar o disparo por redstone e acompanhar a temperatura do plasma. Sem ignição, repetir com mais energia acumulada.",
        "Controle": "O logic adapter a oeste dá sinal por estado do reator. O amplificador precisa ficar com o disparo bloqueado por redstone até a hora da ignição. O computador do comando sai sem programa.",
        "Segurança": "Ninguém entre o amplificador e a matriz com laser energizado: o feixe fere e quebra bloco. Porta da blindagem fechada. Testar primeiro numa cópia do mundo.",
        "Manutenção": "Passarela em volta do reator, com escada ao sul até o controlador. Desligar lasers e esperar esfriar antes de abrir a estrutura. A ponte rolante é cenário.",
        "Limitações": "A forma 5×5×5 segue a grade do validador do Mekanism Generators 10.7.20, mas nada foi formado nem operado no jogo. O controlador é peça manual pela política do pacote. O anel com colares, os resfriadores secos e a ponte são cenário. "
                      "Produzir trítio pede solar_neutron_activator ao ar livre, fora da planta. As faces dos cubos e o modo dos portos precisam de ajuste manual. Peças e receitas dependem da era."}
    v.part(0, 10, Z, "mekanismgenerators:hohlraum", 1, "no slot do controlador", "carregado antes com D-T; usado na ignição")
    v.part(tx, 4, Z, "mekanismgenerators:turbine_blade", 8, "clicar nos quatro rotores, de baixo para cima", "duas pás por rotor")
    v.part(2, 9, Z, "mekanism:configurator", 1, "ferramenta", "modo dos portos e faces dos cubos")
    return v


# ------------------------------------------------------------------ módulo de aeródromo

L = 112                                                           # comprimento; repete a cada 96, com 16 colunas comuns nas duas pontas
ASPH, GRASS, GRAVEL = "tfmg:asphalt", "minecraft:grass_block", "minecraft:gravel"
WLINE, YLINE = "minecraft:white_concrete", "minecraft:yellow_concrete"
DIGITS = {"0": ("111", "101", "101", "101", "111"), "9": ("111", "101", "111", "001", "111"), "1": ("010", "110", "010", "010", "111"), "2": ("111", "001", "111", "100", "111")}


def strip(v, x):
    """Uma coluna do perfil repetível: pista, acostamento, taxiway, grama e cerca. Só depende de x % 8."""
    m = x % 8
    v.fill(x, 0, 0, x, 0, 79, GRASS)
    v.fill(x, 0, 2, x, 0, 20, GRAVEL), v.fill(x, 0, 3, x, 0, 19, ASPH)
    v.put(x, 0, 3, WLINE), v.put(x, 0, 19, WLINE)
    if m in (3, 4, 5):
        v.put(x, 0, 11, WLINE)
    v.fill(x, 0, 25, x, 0, 35, GRAVEL), v.fill(x, 0, 26, x, 0, 34, ASPH), v.put(x, 0, 30, YLINE)
    if m == 0:
        v.put(x, 0, 2, LIGHT), v.put(x, 0, 20, LIGHT)
        for z in (24, 36):
            v.put(x, 1, z, st("createdeco:blue_zinc_lamp", facing="up", inverted="true", lit="true", waterlogged="false"))
    v.put(x, 1, 79, "minecraft:polished_andesite" if m == 0 else "mcwfences:mesh_metal_fence"), v.put(x, 2, 79, "minecraft:polished_andesite" if m == 0 else "mcwfences:mesh_metal_fence")


def hangar_bay(v, x1, x2, z1, z2, tag, color):
    """Baia de vão livre: arco sobre pilares, frente toda aberta, folhas de porta recolhidas."""
    c0, h0 = (x1 + x2) / 2, 10
    arch = lambda x: h0 + round(5.2 * float(np.sqrt(max(0, 1 - ((x - c0) / ((x2 - x1) / 2 + .8)) ** 2))))
    v.fill(x1, 0, z1, x2, 0, z2, "tfmg:concrete")
    for z in range(z1, z2 + 1):
        frame = (z - z1) % 5 == 0
        for x in (x1, x2):
            v.fill(x, 1, z, x, h0, z, GRY if frame else WHT), v.fill(x, 1, z, x, 1, z, FOOT)
            if not frame:
                v.fill(x, 6, z, x, 8, z, "minecraft:glass")
        for x in range(x1, x2 + 1):
            y, n = arch(x), arch(x + (1 if x < c0 else -1))
            v.put(x, y, z, color if frame else "minecraft:glass" if abs(x - c0) < 2.5 else WHT)
            v.fill(x, y + 1, z, x, max(y, n - 1), z, color if frame else WHT) if n - 1 > y else None
            if z in (z1, z2):
                v.fill(x, h0 + 1 if z == z1 else 1, z, x, y - 1, z, WHT) if y - 1 >= (h0 + 1 if z == z1 else 1) else None
    for x in range(x1 + 1, x2):                                   # fundo com janelas altas
        v.put(x, 1, z2, FOOT)
        if (x - x1) % 4:
            v.fill(x, 5, z2, x, 8, z2, "minecraft:glass")
    v.fill(x1, h0, z1, x2, h0, z1, IRON), v.fill(x1, h0, z1 - 1, x2, h0, z1 - 1, color), v.fill(x1, 0, z1 - 1, x2, 0, z1 - 1, IRON)
    for x, s in ((x1, 1), (x2, -1)):                              # folhas empilhadas na frente dos pilares
        v.fill(x, 1, z1 - 1, x, h0 - 1, z1 - 1, color), v.fill(x, 5, z1 - 1, x, 6, z1 - 1, WHT)
    cx = int(c0)
    for r, row in enumerate(DIGITS[tag]):                         # número da baia na empena
        for q, b in enumerate(row):
            if b == "1" and h0 + 5 - r > h0 and r < 5:
                v.put(cx + 1 - q, h0 + 5 - r, z1, color) if h0 + 5 - r <= arch(cx) else None
    for z in range(z1 + 5, z2, 5):                                # terças com luz
        v.put(cx - 7, arch(cx - 7) - 1, z, LIGHT), v.put(cx + 7, arch(cx + 7) - 1, z, LIGHT)
    v.fill(cx, 0, z1 + 1, cx, 0, z2 - 3, YLINE), v.fill(cx - 2, 0, z2 - 4, cx + 2, 0, z2 - 4, YLINE)


@power("p19_plan_airfield_module", title="Módulo de aeródromo", validation="visual", era=5, category="aviação", organization="Aether Institute",
       function="Pista com cabeceira e luzes, taxiway, hangar de duas baias, torre de controle e abastecimento, com pontas que casam para repetir")
def airfield_module():
    v = P(60, 40, 84)
    v.cx = 0                                                      # aqui x é absoluto, de 0 a 111
    BLU = conc("blue")
    for x in range(L):
        strip(v, x)
    # ------------------------------------------------ cabeceira oeste: ocupa só a faixa que a cópia seguinte cobre
    v.fill(1, 0, 4, 15, 0, 18, ASPH), v.fill(0, 0, 3, 0, 0, 19, "minecraft:verdant_froglight"), v.fill(1, 0, 3, 1, 0, 19, WLINE)
    for z in (4, 6, 8, 14, 16, 18):
        v.fill(3, 0, z, 8, 0, z, WLINE)
    for z0, d in ((7, "0"), (13, "9")):                           # lido por quem pousa rumo ao leste
        for r, row in enumerate(DIGITS[d]):
            for q, b in enumerate(row):
                if b == "1":
                    v.put(14 - r, 0, z0 + q, WLINE)
    # ------------------------------------------------ ligações entre pista e taxiway, com barra de espera
    for a in (20, 84):
        v.fill(a, 0, 20, a + 8, 0, 25, ASPH), v.fill(a + 4, 0, 19, a + 4, 0, 29, YLINE), v.fill(a, 0, 23, a + 8, 0, 23, YLINE)
        for q in range(0, 9, 2):
            v.put(a + q, 0, 22, YLINE)
        v.fill(a - 1, 0, 20, a - 1, 0, 25, GRAVEL), v.fill(a + 9, 0, 20, a + 9, 0, 25, GRAVEL)
        for x in range(a, a + 9):
            v.put(x, 1, 24, AIR)
        for x in (a - 2, a + 10):
            v.fill(x, 1, 22, x, 1, 22, FOOT), v.put(x, 2, 22, RED)
    for q in range(4):                                            # rampa de aproximação: duas brancas e duas vermelhas
        v.put(32, 0, 21 + q, GRAVEL), v.put(32, 1, 21 + q, FOOT), v.put(32, 2, 21 + q, "minecraft:sea_lantern" if q < 2 else st("createdeco:red_zinc_lamp", facing="up", inverted="true", lit="true", waterlogged="false"))
    v.fill(48, 1, 22, 48, 7, 22, "minecraft:iron_bars"), v.put(48, 1, 22, GRY)          # biruta
    for i, col in enumerate(("orange", "white", "orange", "white")):
        v.put(49 + i, 7 if i < 3 else 6, 22, f"minecraft:{col}_wool")
    # ------------------------------------------------ pátio
    v.fill(17, 0, 35, 94, 0, 45, "tfmg:concrete"), v.fill(17, 0, 36, 94, 0, 36, YLINE)
    for x in range(17, 95):
        v.put(x, 1, 36, AIR)
        if x % 8 == 0:
            v.fill(x, 0, 37, x, 0, 44, GRY)
    for x in (32, 60):
        v.fill(x, 0, 31, x, 0, 46, YLINE)
    # ------------------------------------------------ hangar de duas baias
    hangar_bay(v, 18, 46, 46, 71, "1", ORA), hangar_bay(v, 46, 74, 46, 71, "2", BLU)
    v.fill(46, 1, 58, 46, 3, 60, AIR), v.fill(46, 4, 57, 46, 4, 61, GRY)
    for x0, s in ((19, 1), (73, -1)):                             # oficina e almoxarifado junto às paredes de fora
        for z in range(50, 66):
            v.put(x0, 1, z, "minecraft:smooth_stone" if z % 5 else "minecraft:crafting_table" if z % 2 else "minecraft:smithing_table")
        for z in (52, 57, 62):
            v.fill(x0, 4, z - 1, x0, 4, z + 1, "minecraft:spruce_slab"), v.put(x0, 5, z, "minecraft:barrel")
        v.eq(x0, 2, 54, "create:depot"), v.eq(x0, 2, 60, "create:hand_crank", facing="up")
        v.fill(x0, 1, 67, x0 + s * 3, 1, 70, "minecraft:barrel"), v.fill(x0, 2, 69, x0 + s * 2, 2, 70, "create:cardboard_block")
    for x in (28, 64):                                            # carrinhos e escada de inspeção
        v.fill(x, 1, 67, x + 2, 1, 68, "create:railway_casing"), v.fill(x, 2, 67, x + 2, 2, 68, "create:andesite_casing"), v.put(x + 1, 3, 67, "minecraft:lantern")
    v.door(24, 1, 71, "createdeco:zinc_door", "south"), v.door(68, 1, 71, "createdeco:zinc_door", "south"), v.fill(23, 0, 72, 69, 0, 73, "tfmg:concrete")
    # ------------------------------------------------ torre de controle sobre base de dois volumes
    tx, tz = 85, 62
    v.hall(78, 56, 93, 69, 1, 5, WHT, GRY, FOOT, BLU, step=5, kind="flat", sill=1), v.fill(77, 0, 54, 94, 0, 55, "tfmg:concrete"), v.fill(74, 0, 72, 94, 0, 73, "tfmg:concrete")
    v.fill(83, 1, 56, 86, 3, 56, WHT), v.door(84, 1, 56, "tfmg:heavy_casing_door", "north", "left"), v.door(85, 1, 56, "tfmg:heavy_casing_door", "north", "right"), v.fill(81, 4, 54, 88, 4, 55, ORA.sl())
    octa = lambda r: (lambda X, Y, Zz: (np.abs(X) <= r) & (np.abs(Zz - tz - .5) <= r) & (np.abs(X) + np.abs(Zz - tz - .5) <= r * 1.42))
    v.shape(tx, octa(3.4), (4, 1, 20, tz - 4, tz + 4), lambda x, y, z: ORA.full if y in (17, 18) else WHT.full, hollow=False, smooth=False)
    v.clear(tx - 1, 1, tz - 1, tx + 1, 20, tz + 1)
    for y in (6, 11, 16):
        v.fill(tx - 1, y, tz - 1, tx + 1, y, tz + 1, "tfmg:concrete")
    for y in range(8, 16):
        if y % 5 in (3, 4):
            v.fill(tx - 3, y, tz, tx - 2, y, tz, "minecraft:glass"), v.fill(tx + 2, y, tz, tx + 3, y, tz, "minecraft:glass"), v.fill(tx, y, tz - 3, tx, y, tz - 2, "minecraft:glass")
    v.shape(tx, octa(5.4), (6, 20, 20, tz - 6, tz + 6), WHT.full, hollow=False, smooth=False), v.shape(tx, octa(6.4), (7, 21, 21, tz - 7, tz + 7), GRY.full, hollow=False, smooth=False)
    v.shape(tx, octa(5.6), (6, 22, 25, tz - 6, tz + 6), lambda x, y, z: WHT.full if y == 22 else "minecraft:light_blue_stained_glass", hollow=False, smooth=False)
    v.shape(tx, octa(4.6), (5, 22, 25, tz - 5, tz + 5), AIR, hollow=False, smooth=False)
    v.shape(tx, octa(6.4), (7, 26, 26, tz - 7, tz + 7), ORA.full, hollow=False, smooth=False), v.shape(tx, octa(4.4), (5, 27, 27, tz - 5, tz + 5), WHT.full, hollow=False, smooth=False)
    for a, b in ((-5, -2), (-5, 2), (5, -2), (5, 2), (-2, -5), (2, -5), (-2, 5), (2, 5)):
        v.fill(tx + a, 22, tz + b, tx + a, 25, tz + b, GRY)
    v.fill(tx, 1, tz + 2, tx, 21, tz + 2, WHT), v.ladder(tx, 1, 21, tz + 1, "north"), v.fill(tx, 1, tz - 3, tx, 2, tz - 2, AIR)
    for z in range(tz - 4, tz - 3):                               # mesas viradas para a pista
        v.fill(tx - 2, 22, z, tx + 2, 22, z, "minecraft:smooth_quartz")
    for x in (-2, 0, 2):
        v.eq(tx + x, 23, tz - 4, "computercraft:computer_normal" if x == 0 else "computercraft:monitor_normal", facing="south", **({} if x == 0 else {"orientation": "north", "state": "none"})), v.seat(tx + x, 22, tz - 2, "light_blue")
    v.eq(tx - 3, 22, tz + 2, "simulated:navigation_table", facing="up"), v.eq(tx + 3, 22, tz + 2, "minecraft:lectern", facing="west", has_book="false", powered="false"), v.put(tx, 25, tz - 1, LIGHT)
    v.fill(tx, 28, tz, tx, 33, tz, "minecraft:iron_bars"), v.put(tx, 28, tz, GRY), v.put(tx, 34, tz, st("createdeco:red_zinc_lamp", facing="up", inverted="true", lit="true", waterlogged="false"))
    v.fill(tx - 2, 28, tz, tx - 2, 30, tz, "minecraft:lightning_rod"), v.fill(tx + 2, 28, tz + 1, tx + 2, 29, tz + 1, "minecraft:lightning_rod")
    # sala de pilotos no térreo
    v.fill(79, 1, 67, 82, 1, 68, "minecraft:bookshelf"), v.fill(88, 1, 68, 92, 1, 68, "minecraft:smooth_quartz"), v.put(92, 1, 67, "minecraft:furnace"), v.fill(90, 1, 59, 91, 1, 60, "minecraft:spruce_slab"), v.put(79, 1, 58, "minecraft:barrel"), v.eq(80, 1, 58, "minecraft:cartography_table")
    for x, z in ((80, 60), (90, 63), (80, 66)):
        v.put(x, 5, z, LIGHT)
    for z in (59, 60):
        v.seat(89, 1, z, "orange"), v.seat(92, 1, z, "orange")
    # ------------------------------------------------ abastecimento
    v.fill(77, 0, 37, 94, 0, 50, "tfmg:concrete"), v.fill(78, 0, 38, 86, 0, 43, YLINE), v.fill(79, 0, 39, 85, 0, 42, "tfmg:concrete")
    v.fill(86, 1, 45, 94, 1, 50, YEL), v.clear(87, 1, 46, 93, 1, 49), v.put(86, 1, 47, AIR), v.fill(87, 0, 46, 93, 0, 49, GRY)
    for x in range(91, 94):
        for z in range(46, 49):
            for y in (1, 2, 3):
                v.eq(x, y, z, "create:fluid_tank", bottom=str(y == 1).lower(), top=str(y == 3).lower(), shape="plain")
    v.fill(90, 4, 45, 94, 4, 49, ORA.sl("top")), v.fill(94, 1, 49, 94, 3, 49, GIRDER), v.fill(90, 1, 49, 90, 3, 49, GIRDER), v.fill(94, 2, 45, 94, 3, 45, GIRDER), v.fill(90, 2, 45, 90, 3, 45, GIRDER)
    v.eq(90, 1, 47, "create:mechanical_pump", facing="west"), v.eq(90, 1, 48, "create:cogwheel", axis="x"), v.eq(89, 1, 48, "create:hand_crank", facing="west")
    v.run("create:fluid_pipe", (89, 1, 47), (82, 1, 47), (82, 1, 45), ends=(True, True)), v.eq(82, 1, 44, "create:fluid_valve", facing="up", axis_along_first="true", enabled="false")
    v.eq(82, 1, 43, "create:portable_fluid_interface", facing="north")
    for x in (79, 85):
        v.fill(x, 1, 44, x, 3, 44, YEL), v.put(x, 4, 44, LIGHT)
    v.put(80, 1, 46, "minecraft:red_concrete"), v.put(81, 1, 49, "minecraft:barrel"), v.fill(84, 1, 48, 85, 1, 49, "minecraft:sand")
    # postes de pátio
    for x, z in ((76, 45), (94, 37), (18, 44)):
        v.fill(x, 0, z, x, 0, z, GRY), v.fill(x, 1, z, x, 9, z, GIRDER), v.fill(x - 1, 10, z, x + 1, 10, z, GRY), v.put(x - 1, 9, z, LIGHT), v.put(x + 1, 9, z, LIGHT)
    v.floors = [("Pátio e hangar", 1, 6, 4), ("Cabine da torre", 22, 26, 25)]
    v.text = {
        "Implantação": "Terreno plano de 112×80, com a camada de baixo no nível do chão. A pista corre de oeste a leste, ao norte; a cabeceira 09 fica na ponta oeste. "
                       "Para alongar a oeste, colocar outra cópia deslocada exatos 96 blocos para oeste, na mesma altura e com substituição de blocos ligada: as 16 colunas de leste da cópia nova cobrem a cabeceira antiga e a pista segue inteira. "
                       "Para fechar a ponta leste, espelhar a planta no eixo x e colocar 105 blocos a leste da última: as 7 colunas comuns casam, e a cabeceira nova fica na outra ponta.",
        "Insumos": "Combustível líquido compatível com o motor usado nas aeronaves. Asfalto e concreto do TFMG, lanternas e lâmpadas para a sinalização. Aeronaves não fazem parte da planta.",
        "Conexões": "As luzes não precisam de cabo: as lâmpadas saem invertidas e acesas. O tanque 3×3×3 liga na bomba, no tubo, na válvula e na interface portátil do pátio. O tubo passa pela abertura da mureta.",
        "Partida": "1) Conferir se o tanque virou um só bloco e encher por cima. 2) Encostar a aeronave com a interface dela diante da interface do pátio. 3) Abrir a válvula girando o eixo e tocar a manivela da bomba. Se o fluxo for ao contrário, inverter a bomba com a Wrench. 4) Fechar a válvula antes de afastar a aeronave.",
        "Controle": "A torre enxerga a pista inteira pela face norte. O computador sai sem programa. Aeronave espera na barra amarela antes de entrar na pista. Luz branca e vermelha ao lado da pista indicam só o ponto de toque: não medem ângulo.",
        "Segurança": "Pista de 17 de largura; asa maior passa sobre a grama, sem obstáculo alto até a biruta. Cada baia tem 27 de vão, 9 de altura na porta e 24 de fundo. Nada de fogo perto do tanque, que fica dentro da mureta amarela.",
        "Manutenção": "Manter as 16 colunas de cada ponta sem construção, senão a repetição apaga o que estiver ali. Repor lâmpada queimada pelo mesmo bloco, com a opção invertida.",
        "Limitações": "Um módulo sozinho tem 112 blocos de pista e pode ser curto para avião rápido: medir antes. Na cópia espelhada o número sai invertido e deve ser repintado como 27. Cada módulo repete torre, hangar e tanque; nas cópias do meio é possível tirar esses prédios. "
                      "Nada foi montado nem operado no jogo. As folhas do hangar são fixas, recolhidas aos lados."}
    return v
