"""Ilha nuclear da fase 19: fissão e turbina do Mekanism, reator auxiliar do Extreme Reactors, contenção e torres."""
from __future__ import annotations

from itertools import product

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.planos_nucleo import BASE, CATWALK, GLASS, LIGHT, P, QUARTZ, conc, power

CABLE, WATER, TUBE = "mekanism:elite_universal_cable", "mekanism:elite_mechanical_pipe", "mekanism:elite_pressurized_tube"
WHT, GRY, YEL, LGR, BLU = conc("white"), conc("gray"), conc("yellow"), conc("light_gray"), conc("light_blue")
FISS, GLA = "mekanismgenerators:fission_reactor_casing", "mekanismgenerators:reactor_glass"
TURB = "mekanismgenerators:turbine_casing"
MAINT = "immersiveengineering:warning_sign_electric"


def box(v, x, y, z, w, h, frame, face, floor=None):
    """Casco de multibloco: arestas de carcaça, faces de vidro, piso cheio e miolo vazio."""
    r = w // 2
    for a, c, d in product(range(-r, r + 1), range(h), range(-r, r + 1)):
        n = (abs(a) == r) + (c in (0, h - 1)) + (abs(d) == r)
        v.put(x + a, y + c, z + d, AIR if n == 0 else frame if n > 1 or (floor and c == 0) else face)


def fission(v, x, y, z):
    """Reator de fissão 7×7×7: 13 colunas em xadrez, quatro elementos e uma barra de controle cada."""
    box(v, x, y, z, 7, 7, FISS, GLA, True)
    for a, d in product(range(-2, 3), repeat=2):
        if (a + d) % 2 == 0:
            v.fill(x + a, y + 1, z + d, x + a, y + 4, z + d, "mekanismgenerators:fission_fuel_assembly"), v.put(x + a, y + 5, z + d, "mekanismgenerators:control_rod_assembly")
    # portos, adaptador e controladores nucleares são vetados no NBT pela política do pacote: marcador amarelo e peça manual
    port = "mekanismgenerators:fission_reactor_port"
    v.mark(x, y + 1, z + 3, port, 1, "modo input", "entrada de água"), v.mark(x + 3, y + 5, z, port, 1, "modo output_coolant", "saída de vapor")
    v.mark(x - 3, y + 1, z, port, 1, "modo output_waste", "saída de rejeito"), v.mark(x - 3, y + 5, z, port, 1, "modo input", "entrada de combustível")
    v.mark(x, y + 3, z - 3, "mekanismgenerators:fission_reactor_logic_adapter", 1, "face norte", "desligamento automático")


def mek_turbine(v, x, y, z):
    """Turbina industrial 7×9×7: quatro rotores, complexo rotacional, dispersores, bobinas, condensadores e respiros."""
    box(v, x, y, z, 7, 9, TURB, GLA, True)
    v.fill(x, y + 1, z, x, y + 4, z, "mekanismgenerators:turbine_rotor")
    v.fill(x - 2, y + 5, z - 2, x + 2, y + 5, z + 2, "mekanism:pressure_disperser"), v.put(x, y + 5, z, "mekanismgenerators:rotational_complex")
    v.fill(x - 2, y + 6, z - 2, x + 2, y + 6, z + 2, "mekanismgenerators:saturating_condenser")
    for a, d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        v.put(x + a, y + 6, z + d, "mekanismgenerators:electromagnetic_coil")
    for a in (-2, -1, 0, 1, 2):                                   # respiros acima do complexo
        for c in (5, 6, 7):
            v.put(x + a, y + c, z + 3, "mekanismgenerators:turbine_vent"), v.put(x + a, y + c, z - 3, "mekanismgenerators:turbine_vent")
    valve = "mekanismgenerators:turbine_valve"
    v.eq(x - 3, y + 2, z, valve), v.eq(x, y + 1, z - 3, valve), v.eq(x + 3, y + 1, z, valve)


def extreme(v, x, y, z):
    """Reator passivo 5×6×5 do Extreme Reactors: cinco varetas em cruz com barra de controle no teto."""
    n = "bigreactors:basic_reactor"
    box(v, x, y, z, 5, 6, n + "casing", n + "glass", True)
    for a, d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        v.fill(x + a, y + 1, z + d, x + a, y + 4, z + d, st(n + "fuelrod", axis="y")), v.eq(x + a, y + 5, z + d, n + "controlrod")
    for a, d in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        v.fill(x + a, y + 1, z + d, x + a, y + 4, z + d, "bigreactors:graphite_block")
        v.put(x + a, y + 5, z + d, n + "casing")
    v.mark(x, y + 2, z - 2, n + "controller", 1, "face norte", "forma o reator auxiliar"), v.eq(x, y + 1, z + 2, n + "powertapfe_passive"), v.eq(x + 1, y + 1, z - 2, n + "solidaccessport"), v.eq(x - 1, y + 1, z - 2, n + "solidaccessport")
    v.eq(x + 2, y + 2, z, n + "redstoneport")


def cooling(v, x, z, r0, h, mat, band):
    """Torre de resfriamento hiperboloide, com pilares inclinados na base e bacia."""
    neck, yt = r0 * .62, h * .74
    rad = lambda Y: neck * np.sqrt(1 + ((Y - yt) / (yt / np.sqrt((r0 / neck) ** 2 - 1))) ** 2)

    def shell(X, Y, Z):
        d, r = np.hypot(X, Z - z - .5), rad(Y)
        return (d <= r + .1) & (d >= r - 1.15) & (Y >= 4) & (Y <= h)
    n = int(np.ceil(r0)) + 1
    v.shape(x, shell, (n, 4, h - 1, z - n, z + n), lambda a, y, c: band if y in (h - 1, h - 2) else mat, hollow=False, stair_cost=60)
    v.shape(x, lambda X, Y, Z: (np.hypot(X, Z - z - .5) <= r0 + 1.3) & (Y <= 1), (n + 1, 0, 0, z - n - 1, z + n + 1), LGR, hollow=False, stair_cost=30)
    v.shape(x, lambda X, Y, Z: (np.hypot(X, Z - z - .5) <= r0 + 1.3) & (np.hypot(X, Z - z - .5) >= r0 + .3) & (Y >= 1) & (Y <= 1.5), (n + 1, 1, 1, z - n - 1, z + n + 1), LGR, hollow=False, stair_cost=30)
    for i in range(16):                                           # pilares em X na entrada de ar
        a = np.pi * 2 * i / 16
        for y in range(1, 5):
            t = a + (.1 if i % 2 else -.1) * (y - 2.5)
            q = float(rad(np.float64(y + .5))) - .5
            v.put(x + int(round(np.cos(t) * q)), y, z + int(round(np.sin(t) * q)), mat)
    v.shape(x, lambda X, Y, Z: (np.hypot(X, Z - z - .5) <= r0 - 2) & (Y >= 4.5) & (Y <= 5), (n, 4, 4, z - n, z + n), Fill_media, hollow=False, smooth=False, keep=True)


Fill_media = "minecraft:waxed_copper_grate"


@power("p19_plan_nuclear_island", validation="visual", title="Ilha nuclear", era=8, function="Fissão com contenção, turbina a vapor, reator auxiliar, barris de rejeito, comando e resfriamento")
def nuclear_island():
    v = P(42, 40, 76)
    v.fill(-38, 0, 0, 38, 0, 70, LGR), v.fill(-4, 0, 0, 4, 0, 12, GRY), v.fill(-36, 0, 12, 36, 0, 15, GRY), v.fill(1, 0, 15, 4, 0, 68, GRY)
    for x in range(-34, 36, 4):
        v.fill(x, 0, 13, x + 1, 0, 13, YEL)
    # ------------------------------------------------ contenção
    cx, cz, R, H = -17, 30, 12.4, 13
    def contain(X, Y, Z):
        d = np.hypot(X, Z - cz - .5)
        up = np.clip((Y - H) / 10.0, 0, 1)
        return (d <= R * np.sqrt(1 - up ** 2)) & (Y >= 1) & (Y <= H + 10)
    v.shape(cx, contain, (13, 1, H + 9, cz - 13, cz + 13), lambda a, y, c: YEL if y == H - 1 else GRY if y == 1 else WHT, stair_cost=26, tight=True)
    v.shape(cx, lambda X, Y, Z: (np.hypot(X, Z - cz - .5) <= 11.2) & (Y >= 1) & (Y <= 2), (12, 1, 1, cz - 12, cz + 12), "immersiveengineering:concrete_leaded", hollow=False, smooth=False)
    for i in range(12):                                           # contrafortes da casca
        a = np.pi * 2 * i / 12 + .26
        v.fill(cx + int(round(np.cos(a) * 13)), 1, cz + int(round(np.sin(a) * 13)), cx + int(round(np.cos(a) * 13)), H - 2, cz + int(round(np.sin(a) * 13)), GRY)
    fission(v, cx, 3, cz)
    v.shape(cx, lambda X, Y, Z: (np.abs(X) <= 4.5) & (np.abs(Z - cz - .5) <= 4.5) & (Y >= 2) & (Y <= 3), (4, 2, 2, cz - 4, cz + 4), GRY, hollow=False, smooth=False)
    # galeria anular de inspeção
    def ring(X, Y, Z):
        d = np.hypot(X, Z - cz - .5)
        return (d <= 11.4) & (d >= 8.6) & (Y >= 7) & (Y <= 8)
    v.shape(cx, ring, (11, 7, 7, cz - 11, cz + 11), "createdeco:industrial_iron_catwalk", hollow=False, smooth=False, keep=True)
    for y in range(2, 8):
        v.put(cx + 9, y, cz + 5, st("tfmg:steel_ladder", facing="north")), v.put(cx + 9, y, cz + 6, GRY)
    for i in range(8):
        a = np.pi * 2 * i / 8
        v.put(cx + int(round(np.cos(a) * 11)), 11, cz + int(round(np.sin(a) * 11)), LIGHT)
    v.beam(cx - 11, cx + 11, 14, cz, "create:metal_girder"), v.put(cx, 13, cz, "create:andesite_casing"), v.fill(cx, 11, cz, cx, 12, cz, st("minecraft:chain", axis="y"))
    # eclusa de pessoal voltada à rua norte
    v.fill(cx - 2, 1, cz - 16, cx + 2, 6, cz - 11, WHT), v.clear(cx - 1, 2, cz - 15, cx + 1, 4, cz - 11), v.fill(cx - 1, 2, cz - 12, cx + 1, 4, cz - 11, AIR), v.fill(cx - 3, 6, cz - 17, cx + 3, 6, cz - 12, YEL.sl())
    v.fill(cx - 1, 1, cz - 15, cx + 1, 1, cz - 11, "immersiveengineering:concrete_leaded")
    for z in (cz - 16, cz - 12):
        v.fill(cx - 1, 2, z, cx + 1, 4, z, WHT), v.door(cx, 2, z, "tfmg:heavy_plated_door", "north")
    v.fill(cx - 1, 1, cz - 17, cx + 1, 1, cz - 17, LGR.sl()), v.put(cx - 1, 4, cz - 14, LIGHT)
    v.fill(cx, 2, cz - 11, cx, 3, cz - 10, AIR)
    # rejeito: tubo do porto oeste até a fila de barris
    v.run(TUBE, (cx - 4, 4, cz), (cx - 7, 4, cz)), v.fill(cx - 7, 4, cz - 3, cx - 7, 4, cz + 3, TUBE)
    for z in range(cz - 3, cz + 4):
        v.eq(cx - 8, 4, z, "mekanism:radioactive_waste_barrel", facing="east"), v.fill(cx - 8, 2, z, cx - 8, 3, z, "immersiveengineering:concrete_leaded")
    v.fill(cx - 7, 2, cz - 3, cx - 7, 3, cz - 3, GRY), v.fill(cx - 7, 2, cz + 3, cx - 7, 3, cz + 3, GRY)
    # combustível: tanque químico ao lado da entrada superior
    v.eq(cx - 6, 2, cz - 5, "mekanism:basic_chemical_tank"), v.fill(cx - 6, 3, cz - 5, cx - 6, 8, cz - 5, TUBE), v.fill(cx - 6, 8, cz - 4, cx - 6, 8, cz, TUBE), v.fill(cx - 5, 8, cz, cx - 4, 8, cz, TUBE)
    # ------------------------------------------------ casa da turbina
    v.hall(7, 19, 27, 45, 1, 12, LGR, GRY, "minecraft:polished_deepslate", conc("blue"), step=4, sill=6)
    tx, tz = 17, 30
    v.fill(tx - 4, 1, tz - 4, tx + 4, 1, tz + 4, GRY), mek_turbine(v, tx, 2, tz)
    # vapor: do teto da contenção, por cavalete, até a válvula oeste da turbina
    v.fill(cx + 4, 8, cz, tx - 4, 8, cz, TUBE), v.fill(tx - 4, 4, cz, tx - 4, 8, cz, TUBE)
    v.fill(cx + 4, 9, cz + 1, cx + 4, 9, cz + 1, AIR)
    for x in range(-3, 7):
        v.put(x, 7, cz - 1, "create:metal_girder"), v.put(x, 7, cz + 1, "create:metal_girder"), v.put(x, 9, cz, GRY.sl())
    for x in (-2, 5):
        v.fill(x, 1, cz - 1, x, 6, cz - 1, "create:metal_girder"), v.fill(x, 1, cz + 1, x, 6, cz + 1, "create:metal_girder"), v.put(x, 7, cz, "create:metal_girder")
    # água condensada de volta: válvula norte da turbina para a entrada sul do reator
    v.fill(tx, 3, tz - 5, tx, 3, tz - 4, WATER), v.fill(tx - 6, 3, tz - 5, tx, 3, tz - 5, WATER), v.fill(tx - 6, 1, tz - 5, tx - 6, 3, tz - 5, WATER)
    v.fill(tx - 6, 1, tz - 5, tx - 6, 1, cz + 6, WATER), v.fill(cx, 1, cz + 6, tx - 6, 1, cz + 6, WATER), v.fill(cx, 1, cz + 4, cx, 4, cz + 6, WATER, keep=True), v.fill(cx, 1, cz + 5, cx, 4, cz + 6, AIR)
    v.fill(cx, 1, cz + 6, cx, 4, cz + 6, WATER), v.fill(cx, 4, cz + 4, cx, 4, cz + 6, WATER)
    v.fill(1, 0, cz + 6, 4, 0, cz + 6, WATER), v.fill(1, 1, cz + 6, 4, 1, cz + 6, AIR), v.put(0, 0, cz + 6, WATER), v.put(5, 0, cz + 6, WATER)
    # ponte rolante, passarela e bancada
    for x in (8, 26):
        v.fill(x, 11, 20, x, 11, 44, "create:metal_girder")
    v.beam(8, 26, 12, 40), v.beam(8, 26, 12, 41), v.put(17, 11, 40, "create:andesite_casing")
    v.fill(17, 8, 40, 17, 10, 40, st("minecraft:chain", axis="y"))
    v.fill(8, 7, 20, 9, 7, 44, CATWALK)
    for z in range(20, 45):
        v.put(9, 8, z, st("createdeco:industrial_iron_catwalk_railing", east="true", west="false", north="false", south="false"))
    v.put(9, 7, 44, AIR), v.put(9, 8, 44, AIR), v.ladder(9, 1, 7, 44, "north")
    for z in (22, 30, 38):
        v.beam(8, 26, 12, z), v.put(12, 11, z, LIGHT)
        v.put(22, 11, z, LIGHT)
    for x in range(20, 26):
        v.put(x, 1, 43, "minecraft:smooth_quartz" if x % 2 else "minecraft:barrel")
    v.eq(21, 1, 21, "tfmg:steel_fluid_tank", bottom="true", top="true")
    v.door(16, 1, 19, "tfmg:heavy_casing_door", "north", "left"), v.door(17, 1, 19, "tfmg:heavy_casing_door", "north", "right"), v.fill(16, 3, 19, 17, 3, 19, LGR)
    v.fill(14, 5, 17, 19, 5, 18, YEL.sl())
    # ------------------------------------------------ anexo do reator auxiliar
    v.hall(9, 50, 21, 62, 1, 8, WHT, GRY, "minecraft:polished_deepslate", YEL, step=4, kind="flat", sill=4)
    extreme(v, 15, 1, 57), v.door(15, 1, 50, "tfmg:heavy_casing_door", "north"), v.put(15, 3, 50, WHT)
    v.fill(15, 2, 60, 15, 2, 61, CABLE), v.put(12, 1, 52, "minecraft:barrel"), v.put(18, 1, 52, "minecraft:crafting_table"), v.put(12, 9, 56, LIGHT), v.put(18, 9, 56, LIGHT), v.put(15, 8, 53, LIGHT)
    # ------------------------------------------------ cabos até o pátio
    v.fill(tx + 4, 3, tz, 29, 3, tz, CABLE)
    v.fill(29, 1, tz, 29, 3, tz, CABLE), v.fill(29, 1, tz, 32, 1, tz, CABLE), v.fill(32, 1, 24, 32, 1, 34, CABLE)
    v.fill(30, 0, 18, 37, 0, 46, "minecraft:gravel")
    for z in (22, 28, 34, 40):
        v.fill(33, 1, z, 35, 1, z + 2, BASE), v.fill(33, 2, z, 35, 3, z + 2, "createdeco:industrial_iron_hull"), v.eq(33, 2, z + 1, "mekanism:elite_energy_cube", facing="west")
        for zz in (z, z + 2):
            v.fill(36, 2, zz, 36, 3, zz, "create:andesite_bars"), v.put(34, 4, zz, st("immersiveengineering:connector_hv", facing="up"))
        v.put(32, 2, z + 1, CABLE), v.put(32, 1, z + 1, CABLE)
    for z in (20, 32, 44):                                        # pórticos
        v.fill(31, 1, z, 31, 12, z, "create:metal_girder"), v.fill(37, 1, z, 37, 12, z, "create:metal_girder"), v.beam(31, 37, 12, z), v.fill(33, 11, z, 33, 11, z, st("immersiveengineering:connector_hv", facing="down")), v.put(35, 11, z, st("immersiveengineering:connector_hv", facing="down"))
        v.put(31, 13, z, "minecraft:lightning_rod"), v.put(37, 13, z, "minecraft:lightning_rod")
    # ------------------------------------------------ comando
    v.hall(-13, 2, -5, 10, 1, 4, WHT, GRY, "minecraft:polished_deepslate", BLU, step=4, kind="flat")
    v.fill(-14, 5, 1, -4, 5, 1, BLU.sl()), v.hall(-13, 2, -7, 8, 6, 4, WHT, GRY, WHT.full, BLU, step=3, kind="flat", floor=BLU.full)
    v.door(-9, 1, 2, "createdeco:zinc_door", "north"), v.put(-9, 3, 2, WHT)
    for y in range(1, 6):
        v.put(-12, y, 7, st("tfmg:steel_ladder", facing="north")), v.put(-12, y, 8, WHT)
    v.put(-12, 6, 8, WHT)
    for x in range(-12, -7):
        v.put(x, 6, 3, "minecraft:smooth_quartz")
    v.eq(-11, 7, 3, "computercraft:monitor_normal", facing="south", orientation="north", state="none"), v.eq(-10, 7, 3, "computercraft:computer_normal", facing="south"), v.eq(-9, 7, 3, "computercraft:monitor_normal", facing="south", orientation="north", state="none")
    v.seat(-10, 6, 4, "light_blue"), v.seat(-9, 6, 4, "light_blue"), v.eq(-8, 6, 6, "minecraft:lectern", facing="west", has_book="false", powered="false")
    v.fill(-12, 1, 4, -12, 1, 5, "minecraft:barrel"), v.fill(-7, 1, 8, -6, 1, 9, "minecraft:smooth_quartz"), v.eq(-7, 2, 9, "energymeter:monitor"), v.put(-9, 5, 6, LIGHT), v.put(-10, 10, 5, LIGHT)
    v.fill(-6, 1, 4, -6, 2, 5, "minecraft:bookshelf")
    v.fill(-6, 6, 9, -6, 6, 10, AIR)
    # ------------------------------------------------ torres, tanques de reposição e perímetro
    cooling(v, -22, 58, 10.5, 30, WHT, conc("red")), cooling(v, 29, 58, 7.0, 21, WHT, conc("red"))
    v.fill(15, 2, 62, 15, 2, 64, CABLE), v.fill(15, 0, 64, 15, 1, 64, CABLE), v.fill(15, 0, 64, 32, 0, 64, CABLE), v.fill(32, 0, 45, 32, 0, 64, CABLE), v.fill(32, 1, 34, 32, 1, 45, CABLE)
    v.fill(-4, 1, cz + 7, -4, 1, 58, WATER), v.fill(-10, 1, 58, -4, 1, 58, WATER)
    v.silo(-31, 20, 3.4, 1, 9, LGR, band=BLU, every=4), v.silo(-31, 40, 3.4, 1, 9, LGR, band=BLU, every=4)
    v.fence(-38, 0, 38, 70, 1, gates=tuple((x, 0) for x in range(-4, 5)))
    v.hall(7, 3, 12, 8, 1, 3, WHT, GRY, "minecraft:polished_deepslate", YEL, step=5, kind="flat", sill=1), v.door(7, 1, 6, "createdeco:zinc_door", "west"), v.put(7, 3, 6, WHT)
    v.put(9, 1, 4, "minecraft:barrel"), v.put(9, 4, 6, LIGHT)
    for x in (-5, 5):
        v.fill(x, 1, 0, x, 5, 0, YEL), v.put(x, 6, 0, LIGHT)
    for x, z in ((-36, 14), (-36, 46), (36, 16), (5, 47), (0, 47), (0, 17)):
        v.fill(x, 1, z, x, 7, z, "create:metal_girder"), v.put(x, 8, z, LIGHT)
    v.floors = [("Contenção e turbina", 1, 9, 4), ("Galeria e segundo piso", 6, 12, 8)]
    v.text = {
        "Implantação": "Plataforma plana de concreto, longe de moradia. Reservar o entorno para zona de exclusão. A contenção branca abriga o reator de fissão e a casa azul abriga a turbina.",
        "Insumos": "Combustível físsil do Mekanism, água para o circuito e yellorium no reator auxiliar. As 8 pás de turbina, duas por rotor, são itens colocados à mão.",
        "Conexões": "Vapor: porto leste do reator, tubo pressurizado no cavalete e válvula oeste da turbina. Água: válvula norte da turbina, duto no piso e porto sul do reator. "
                    "Rejeito: porto oeste até sete barris blindados. Energia: válvula leste da turbina e powertap do auxiliar até quatro cubos no pátio.",
        "Partida": "1) Formar a turbina e pôr as pás. 2) Formar o reator e trocar os marcadores amarelos pelos quatro portos e pelo logic adapter, conferindo os modos com o Configurator. 3) Encher o circuito de água até estabilizar. "
                   "4) Conferir a energia escoando pelo pátio. 5) Abastecer pouco combustível e usar taxa de queima mínima, 0,1. 6) Subir devagar, olhando temperatura e nível de vapor.",
        "Controle": "O logic adapter do reator deve desligar por temperatura alta, falta de água, rejeito cheio ou vapor sem saída. O computador do comando sai sem programa. "
                    "O reator auxiliar usa as cinco barras de controle em 100 por cento antes da primeira carga.",
        "Segurança": "Fissão mal resfriada derrete e espalha radiação. Vestir traje, levar dosímetro e nunca quebrar barril com rejeito. As duas portas da eclusa ficam fechadas. "
                     "Testar primeiro numa cópia do mundo.",
        "Manutenção": "Galeria anular dentro da contenção, passarela na turbina e ponte rolante cenográfica. Desligar, esfriar e drenar antes de abrir qualquer carcaça.",
        "Limitações": "Portos de fissão, logic adapter e controlador do auxiliar são peças manuais, pela política de segurança do pacote. Nenhum multibloco foi formado nem operado. As torres de resfriamento e os tanques de reposição são arquitetura, pois a turbina condensa sozinha com os "
                      "saturating_condenser. O reator auxiliar precisa de permissão de receita na era."}
    v.part(17, 4, 30, "mekanismgenerators:turbine_blade", 8, "clicar nos quatro rotores, de baixo para cima", "duas pás por rotor")
    v.part(-17, 6, 26, "mekanism:configurator", 1, "ferramenta", "ajuste dos portos do reator e das faces dos cubos")
    return v
