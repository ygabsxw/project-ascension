"""Navios grandes da fase 19: porta-contêineres e navio de pesquisa (High Seas e Deep Seas)."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_mar import BARS, GLASS, LAMP, hatch, paint_out, rail, sea_text, ship
from structures_p19.veiculos_nucleo import V, curve, painted, vehicle

LADDER = "create:andesite_ladder"
IRON = "create:industrial_iron_block"
BED = ("light_blue", "white", "cyan")


def deckhouse(v, hw, z1, z2, y, mat, deck, windows=None, over=0):
    """Andar de casa: paredes, laje de teto com aba e vigias espaçadas. Interior com 3 blocos livres."""
    v.fill(0, y, z1, hw, y + 2, z2, mat), v.clear(0, y, z1 + 1, hw - 1, y + 2, z2 - 1)
    v.fill(0, y + 3, z1 - over, hw + over, y + 3, z2 + over, mat.sl()), v.fill(0, y + 3, z1, hw, y + 3, z2, deck)
    for z in windows or range(z1 + 2, z2 - 1, 3):
        v.put(hw, y + 1, z, GLASS)


def floor(v, half, y, z1, z2, x2, mat):
    """Piso de porão recortado pela curva do casco."""
    for z in range(z1, z2 + 1):
        for x in range(0, x2 + 1):
            if x + .5 <= half(np.float64(y + .2), np.float64(z + .5))[0] and all(v.get(x + a, y, z + c) != AIR or x + a + .5 <= half(np.float64(y + .2), np.float64(z + c + .5))[0] for a, c in ((1, 0), (0, 1), (0, -1))):
                v.put(x, y, z, mat, keep=True)


def container(v, x, y, z, color, long=6):
    """Contêiner 2×2×6 de cor única."""
    c = painted(color)
    v.fill(x, y, z, x + 1, y + 1, z + long - 1, c, False)


def bed(v, x, y, z, color, facing="south"):
    dz = 1 if facing == "south" else -1
    v.put(x, y, z, k.S(f"minecraft:{color}_bed", facing=facing, part="foot", occupied=False), False)
    v.put(x, y, z + dz, k.S(f"minecraft:{color}_bed", facing=facing, part="head", occupied=False), False)


@vehicle("p19_vehicle_container_ship", validation="visual", title="Porta-contêineres", category="embarcação", era=6, organization="Ascension Industries",
         function="Frete marítimo entre portos com porão, contêineres e passadiço alto")
def container_ship():
    v = V(11, 36, 76)
    red, blu, wht, dark = painted("red"), painted("blue"), painted("white"), painted("gray")
    L, D = 68, 8
    keel, sheer = curve((2, 2.5), (9, 0), (58, 0), (L, 4)), curve((2, 12), (12, 9.6), (18, 9), (L, 9))
    half = ship(v, 2, L, 7.5, keel, D, sheer, lambda x, y, z: red if y < 4 else wht if y == 4 else blu, bow=.24, stern=.82, tail=.8, rake=.5, fine=.85, full=.16,
                plank=IRON)
    # bulbo de proa
    def bulb(X, Y, Z):
        return (X / 1.5) ** 2 + ((Y - 1.8) / 1.7) ** 2 + ((Z - 7) / 5.6) ** 2 <= 1
    v.loft(bulb, (2, 0, 3, 1, 9), red, hollow=False, keep=True, stair_cost=8)
    # bocas de porão com braçola e três baias de contêineres
    top = D
    bays = (17, 26, 35)
    colors = ("orange", "light_blue", "green", "red", "yellow", "white", "cyan", "purple", "lime")
    n = 0
    for b_, z in enumerate(bays):
        v.fill(0, top, z - 1, 5, top, z + 7, dark)
        high = (2, 3, 3)[b_]
        for xi, x in enumerate((-6, -4, -2, 1, 3, 5)):
            for h in range(high - (1 if (xi + b_) % 3 == 0 else 0)):
                container(v, x, top + 1 + h * 2, z, colors[(n * 4 + h * 2 + xi) % 9])
            n += 1
        for x in (-6, 6):
            v.fill(x, top + 1, z - 1, x, top + 5, z - 1, "create:metal_girder", False)
        v.fill(-5, top + 5, z - 1, 5, top + 5, z - 1, "create:metal_girder", False)
    v.fill(0, top + 1, 17, 0, top + 1, 41, dark.sl("bottom"), False, keep=True)
    # vão central abaixo dos contêineres: porão real
    floor(v, half, 1, 14, 50, 6, IRON)
    for z in (15, 25, 34, 43):
        for x in range(0, 8):
            for y in range(1, D - 1):
                if v.get(x, y, z) == AIR and x + .5 <= half(np.float64(y + .5), np.float64(z + .5))[0]:
                    v.put(x, y, z, IRON)
        v.door(0, 2, z, "createdeco:industrial_iron_door", "north")
    for z in (17, 19, 22, 27, 29, 31, 36, 38, 40):
        v.fill(3, 2, z, 4, 3 + z % 2, z + 1 if z % 3 else z, "minecraft:barrel" if z % 4 else "create:cardboard_block", keep=True)
    v.eq(2, 2, 33, "create:portable_storage_interface", facing="north")
    for z in (20, 30, 39, 47):
        v.put(0, D - 2, z, k.lantern(True))
    # superestrutura de quatro andares na popa
    z1, z2 = 47, 57
    v.fill(0, D, z1 - 1, 5, D, z2, dark, keep=True)
    deckhouse(v, 5, z1, z2, D, wht, dark, over=1), deckhouse(v, 5, z1, z2 - 1, D + 4, wht, dark, over=0), deckhouse(v, 4, z1, z2 - 3, D + 8, wht, dark)
    b1 = D + 12                                                   # passadiço de borda a borda
    v.fill(0, b1 - 1, z1 - 1, 7, b1 - 1, z1 + 5, dark), v.fill(0, b1, z1, 4, b1 + 2, z1 + 5, wht), v.clear(0, b1, z1 + 1, 3, b1 + 2, z1 + 4)
    v.fill(0, b1 + 1, z1, 3, b1 + 1, z1, GLASS), v.fill(4, b1 + 1, z1 + 1, 4, b1 + 1, z1 + 4, GLASS), v.fill(0, b1 + 3, z1 - 1, 5, b1 + 3, z1 + 6, blu.sl()), v.fill(0, b1 + 3, z1, 4, b1 + 3, z1 + 5, dark)
    v.fill(5, b1, z1 - 1, 7, b1, z1 - 1, wht), v.fill(7, b1, z1, 7, b1, z1 + 5, wht), v.fill(5, b1, z1 + 5, 6, b1, z1 + 5, wht)
    v.door(4, b1, z1 + 3, "createdeco:zinc_door", "east", sym=True), v.put(4, b1 + 2, z1 + 3, wht)
    v.fill(6, b1 - 2, z1 + 1, 7, b1 - 2, z1 + 1, dark.st("west", "top"))
    # escadas internas em poço no eixo
    for y0 in (D, D + 4, D + 8):
        z = z1 + 6
        for y in range(y0, y0 + 4):
            v.put(-3, y, z, st(LADDER, facing="north"), False), v.put(-3, y, z + 1, wht, False)
        v.put(-3, y0 + 3, z, st(LADDER, facing="north"), False)
    v.fill(-3, b1 - 1, z1 + 5, -3, b1 - 1, z1 + 5, dark, False)
    v.fill(-3, D + 11, z1 + 4, -3, D + 11, z1 + 4, dark, False)
    v.put(-3, b1, z1 + 6, wht, False), v.put(-3, b1 - 1, z1 + 6, k.trapdoor("minecraft:dark_oak_trapdoor", "north", "top"), False)
    v.door(-3, b1, z1 + 5, "createdeco:zinc_door", "south"), v.put(-3, b1, z1 + 6, AIR, False), v.fill(-3, b1, z1 + 7, -3, b1, z1 + 7, BARS, False)
    # portas externas, chaminé, radar
    v.door(0, D, z2, "createdeco:industrial_iron_door", "south"), v.door(5, D, z1 + 5, "createdeco:industrial_iron_door", "east", sym=True)
    v.body([(56, D), (56, D + 11), (57, D + 12), (60, D + 12), (61, D + 11), (61, D)], lambda Y, Z: np.where(np.abs(Z - 58.5) > 2, 1.0, 1.5), lambda x, y, z: blu if y in (D + 9, D + 10) else dark if y > D + 10 else wht, max_hw=1.5, hollow=False, smooth=False)
    v.clear(0, D, 58, 0, D + 2, 58), v.fill(0, D + 12, 57, 0, D + 13, 59, "minecraft:polished_basalt")
    v.fill(0, b1 + 4, z1 + 3, 0, b1 + 9, z1 + 3, IRON), v.fill(1, b1 + 7, z1 + 3, 2, b1 + 7, z1 + 3, BARS), v.fill(0, b1 + 6, z1 + 2, 2, b1 + 6, z1 + 2, wht.sl()), v.put(0, b1 + 10, z1 + 3, LAMP)
    v.put(3, b1 + 4, z1, "minecraft:sea_lantern"), v.eq(2, b1 + 4, z1 + 5, "create:steam_whistle", facing="north", size="large", wall="false")
    # interiores: comando, cabines, refeitório
    v.eq(0, b1, z1 + 1, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(1, b1, z1 + 1, "simulated:throttle_lever", face="floor", facing="north"), v.seat(0, b1, z1 + 2, "blue")
    v.eq(-1, b1, z1 + 1, "simulated:navigation_table", facing="up"), v.eq(2, b1, z1 + 1, "simulated:velocity_sensor", facing="up"), v.eq(3, b1, z1 + 4, "simulated:physics_assembler", face="floor", facing="north")
    v.eq(2, b1, z1 + 4, "minecraft:cartography_table")
    for y, zs in ((D + 4, (z1 + 1, z1 + 4)), (D + 8, (z1 + 1,))):
        x = 4 if y == D + 4 else 3
        for z in zs:
            bed(v, x, y, z, "light_blue"), bed(v, -x, y, z, "light_blue")
            v.put(x, y, z + 2, "minecraft:barrel", False), v.put(-x, y, z + 2, "minecraft:barrel", False)
        for z in range(z1 + 1, z1 + 5):
            v.fill(2, y, z, 2, y + 2, z, "minecraft:birch_planks", False) if z != z1 + 2 else v.door(2, y, z, "minecraft:birch_door", "east")
        v.put(2, y + 2, z1 + 2, "minecraft:birch_planks", False)
    v.fill(2, D, z1 + 1, 4, D, z1 + 1, "minecraft:smooth_quartz", False), v.eq(3, D, z1 + 1, "minecraft:smoker", facing="south", lit="false"), v.put(4, D, z1 + 2, "minecraft:barrel", False)
    v.fill(1, D, z1 + 3, 3, D, z1 + 3, "minecraft:spruce_slab", False)
    for x in (1, 2, 3):
        v.seat(x, D, z1 + 4, "blue")
    for y in (D + 2, D + 6, D + 10, b1 + 2):
        v.put(0, y, z1 + 3, k.lantern(True))
    # praça de máquinas e popa
    hatch(v, 2, D, 60, 3)
    for z in (52, 55):
        v.eq(2, 1, z, "simulated:blue_portable_engine", True, facing="south"), v.fill(1, 1, z, 1, 1, z, IRON)
    floor(v, half, 0, 50, 59, 4, IRON)
    for x in (2, 5):
        v.eq(x, 5, L + 1, "create_high_seas:boat_engine", True), v.put(x, 5, L, blu), v.put(x, 4, L, wht)
    for y in (1, 2, 3):
        v.eq(0, y, L + 1, "create_high_seas:rudder", axis="x")
    v.put(0, 4, L + 1, blu), v.put(0, 4, L, blu), v.put(0, 5, L + 1, blu), v.put(0, 5, L, blu)
    # proa: guinchos, âncoras e mastro
    v.eq(2, D, 9, "simulated:rope_winch", True, facing="north", axis_along_first="false"), v.eq(2, D, 7, "create_high_seas:anchor", True, facing="north", has_cable="false")
    v.fill(0, D, 11, 0, D + 6, 11, IRON), v.put(0, D + 7, 11, "minecraft:sea_lantern"), v.fill(1, D + 5, 11, 1, D + 5, 11, BARS)
    rail(v, half, D, 43, L - 1), rail(v, half, D, 12, 16)
    paint_out(v, D - 1, ("industrial_iron", "barrel", "cardboard", "spruce_planks"), lambda x, y, z: red if y < 4 else wht if y == 4 else blu)
    v.floors = [("Porão e máquinas", 1, 6, 4), ("Refeitório", D - 1, D + 2, D + 1), ("Cabines", D + 3, D + 6, D + 5), ("Oficiais", D + 7, D + 10, D + 9), ("Passadiço", b1 - 1, b1 + 2, b1 + 1)]
    sea_text(v, "Casco comprido, com bulbo e fundo chato.",
             "Quatro boat_engine na popa para navio vazio. Com carga, acrescentar hélices do Deep Seas movidas pelos quatro portable_engine da praça de máquinas.",
             "steering_wheel e throttle_lever no passadiço, com asas laterais para atracar. Leme triplo no eixo.",
             mass="Empilhar dos bordos para o centro, sempre em pares, e deixar os mais pesados embaixo. O porão leva a carga densa.",
             extra="Os contêineres são caixas de tábua pintada, só casca visual. Trocar por item_vault quando precisar de inventário.",
             safety="Navio alto: conferir estabilidade vazio antes da carga. Não entrar em canal com menos de 12 blocos de largura livre por bordo.",
             pend="Casco grande pode custar desempenho no Sable. Medir TPS antes de usar em rota.")
    v.part(0, 4, L + 1, "simulated:swivel_bearing", 1, "face para baixo, sobre o leme", "no lugar do bloco azul acima do rudder")
    v.part(2, 1, 58, "create_submarine:submarine_propeller", 8, "face sul, dois grupos 2×2", "opcional, na popa submersa, para navio carregado")
    return v


@vehicle("p19_vehicle_research_ship", validation="visual", title="Navio de pesquisa oceânica", category="embarcação", era=6, organization="Abyssal Research",
         function="Expedição com laboratório, pórtico para submersível e heliponto na proa")
def research_ship():
    v = V(10, 32, 60)
    org, wht, dark, blu = painted("orange"), painted("white"), painted("gray"), painted("light_blue")
    L, D = 50, 7
    keel, sheer = curve((2, 2), (8, 0), (40, 0), (L, 3)), curve((2, 11), (12, 9), (22, 8), (L, 7.5))
    half = ship(v, 2, L, 6.5, keel, D, sheer, lambda x, y, z: painted("red") if y < 3 else wht if y == 3 else org, bow=.32, stern=.8, tail=.85, rake=.55, fine=.85, full=.22,
                plank="minecraft:spruce_planks")
    # casa principal em três níveis, recuada, com faixa azul
    deckhouse(v, 5, 17, 32, D, wht, dark, over=0), v.swap(5, D, 17, 5, D, 32, blu), v.swap(0, D, 17, 5, D, 17, blu)
    deckhouse(v, 4, 17, 28, D + 4, wht, dark)
    b1 = D + 8
    v.fill(0, b1 - 1, 16, 6, b1 - 1, 22, dark, keep=True), v.fill(0, b1, 17, 4, b1 + 2, 22, wht), v.clear(0, b1, 18, 3, b1 + 2, 21)
    v.fill(0, b1 + 1, 17, 3, b1 + 1, 17, GLASS), v.fill(4, b1 + 1, 18, 4, b1 + 1, 21, GLASS), v.fill(0, b1 + 3, 16, 5, b1 + 3, 23, dark.sl()), v.fill(0, b1 + 3, 17, 4, b1 + 3, 22, wht)
    v.fill(0, b1 + 1, 22, 2, b1 + 1, 22, GLASS), v.door(4, b1, 20, "createdeco:zinc_door", "east", sym=True), v.put(4, b1 + 2, 20, wht)
    v.fill(6, b1, 16, 6, b1, 22, BARS), v.fill(5, b1, 16, 5, b1, 16, BARS), v.fill(5, b1, 22, 5, b1, 22, BARS)
    # escadas internas
    for y0 in (D, D + 4):
        for y in range(y0, y0 + 4):
            v.put(-3, y, 21, st(LADDER, facing="north"), False), v.put(-3, y, 22, wht, False)
    # heliponto sobre a proa
    def pad(X, Y, Z):
        return (np.hypot(X, Z - 10.5) <= 5.6) & (Y >= D + 4) & (Y <= D + 4.5)
    v.loft(pad, (6, D + 4, D + 4, 4, 17), lambda x, y, z: painted("yellow") if 4 <= np.hypot(x, z - 10) < 5 else wht if abs(x) == 2 and abs(z - 10) <= 2 or z == 10 and abs(x) < 2 else dark, hollow=False, stair_cost=30)
    for x, z in ((2, 8), (4, 13), (0, 6), (0, 14)):
        v.fill(x, D, z, x, D + 3, z, "create:metal_girder", keep=True)
    v.fill(0, D + 4, 15, 2, D + 4, 17, dark.sl(), keep=True), v.put(0, D + 5, 17, AIR), v.door(0, D + 4, 17, "createdeco:zinc_door", "north")
    v.fill(0, D + 4, 16, 1, D + 4, 16, dark.sl()), v.put(5, D + 5, 10, AIR)
    # chaminé, mastro com radar e domo de sonar
    v.fill(0, D + 8, 25, 1, D + 11, 27, org), v.fill(0, D + 12, 25, 1, D + 12, 27, dark.sl()), v.put(1, D + 13, 26, AIR), v.put(0, D + 12, 26, "minecraft:polished_basalt")
    v.fill(0, D + 10, 25, 1, D + 10, 27, blu)
    v.fill(0, b1 + 4, 20, 0, b1 + 9, 20, IRON), v.fill(1, b1 + 7, 20, 2, b1 + 7, 20, BARS), v.put(0, b1 + 10, 20, LAMP), v.fill(0, b1 + 6, 19, 2, b1 + 6, 19, wht.sl())
    v.put(3, b1 + 4, 18, wht), v.put(3, b1 + 5, 18, wht.sl()), v.put(3, b1 + 4, 21, wht), v.put(3, b1 + 5, 21, wht.sl())
    # pórtico em A na popa com o submersível no berço
    for i in range(8):
        v.put(5, D + i, 45 + i // 3, org), v.put(5, D + i, 46 + i // 3, org) if i % 3 == 2 else None
    v.fill(0, D + 8, 47, 5, D + 8, 47, org), v.fill(0, D + 7, 47, 5, D + 7, 47, dark.sl("top")), v.fill(5, D + 7, 47, 5, D + 7, 47, org)
    v.eq(0, D + 9, 47, "simulated:rope_winch", facing="up", axis_along_first="false")
    v.fill(0, D + 4, 47, 0, D + 6, 47, st("minecraft:chain", axis="y"))
    def sub(X, Y, Z):
        return (X / 1.6) ** 2 + ((Y - D - 2.4) / 1.6) ** 2 + ((Z - 44.5) / 3.9) ** 2 <= 1
    v.loft(sub, (2, D + 1, D + 3, 40, 48), painted("yellow"), hollow=False, stair_cost=6)
    v.put(0, D + 2, 40, GLASS), v.put(0, D + 2, 41, GLASS), v.put(1, D + 2, 41, GLASS), v.put(0, D + 4, 44, dark.sl()), v.put(0, D + 4, 47, st("minecraft:chain", axis="y"))
    for z in (42, 46):
        v.fill(0, D, z, 2, D, z, dark)
    # guindaste hidrográfico a bombordo e lancha salva-vidas a estibordo
    v.fill(-5, D, 35, -5, D + 5, 35, org, False), v.fill(-5, D + 6, 35, -5, D + 6, 41, "create:metal_girder", False), v.fill(-5, D + 3, 41, -5, D + 5, 41, st("minecraft:chain", axis="y"), False)
    def boat(X, Y, Z):
        q = np.clip(1 - np.abs(Z - 28) / 3.6, 0, 1) ** .5
        return (np.abs(X - 6) <= 1.4 * q) & (Y >= D + 4.4) & (Y <= D + 5.6)
    v.loft(boat, (8, D + 4, D + 5, 24, 31), painted("red"), hollow=False, stair_cost=5, keep=True)
    v.fill(5, D + 4, 27, 5, D + 4, 28, dark, False), v.fill(6, D + 6, 27, 6, D + 6, 28, wht.sl(), False)
    # laboratório molhado e seco
    v.fill(-4, D, 23, -4, D, 30, "minecraft:smooth_quartz", False), v.eq(-4, D + 1, 24, "computercraft:computer_normal", facing="east"), v.eq(-4, D + 1, 25, "computercraft:monitor_normal", facing="east", orientation="north", state="none")
    v.put(-4, D + 1, 27, st("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False), False), v.eq(-4, D, 29, "minecraft:cauldron"), v.put(-4, D + 1, 30, "minecraft:flower_pot", False)
    v.fill(4, D, 24, 4, D + 2, 30, "minecraft:light_blue_stained_glass", False), v.fill(4, D, 25, 4, D + 1, 29, "minecraft:tube_coral_block", False), v.fill(3, D, 24, 3, D, 30, "minecraft:smooth_quartz_slab", False)
    v.seat(-3, D, 25, "cyan"), v.seat(-3, D, 27, "cyan"), v.eq(1, D, 23, "minecraft:lectern", facing="north", has_book="false", powered="false")
    v.fill(-4, D, 22, 4, D + 2, 22, wht, False), v.door(0, D, 22, "createdeco:zinc_door", "north"), v.door(0, D, 32, "createdeco:industrial_iron_door", "south")
    v.fill(-3, D, 22, -3, D + 3, 22, wht, False)
    # refeitório à frente, cabines em cima
    v.fill(2, D, 18, 4, D, 18, "minecraft:smooth_quartz", False), v.eq(3, D, 18, "minecraft:smoker", facing="south", lit="false"), v.put(4, D, 21, "minecraft:barrel", False), v.fill(1, D, 20, 3, D, 20, "minecraft:spruce_slab", False)
    for x in (1, 2, 3):
        v.seat(x, D, 21, "orange")
    for i, z in enumerate((18, 24)):
        for x in (3, -3):
            if x < 0 and z == 18:
                continue
            bed(v, x, D + 4, z, BED[i]), v.put(x, D + 4, z + 2, "minecraft:barrel", False)
        v.fill(1, D + 4, z + 3, 3, D + 6, z + 3, wht, False) if z == 18 else None
    for z in range(18, 28):
        v.fill(1, D + 4, z, 1, D + 6, z, "minecraft:birch_planks", False) if z not in (19, 25) else (v.door(1, D + 4, z, "minecraft:birch_door", "east"), v.put(1, D + 6, z, "minecraft:birch_planks", False))
    v.door(0, D + 4, 28, "createdeco:zinc_door", "south"), v.fill(0, D + 3, 29, 4, D + 3, 32, dark), v.fill(5, D + 4, 29, 5, D + 4, 32, BARS), v.fill(0, D + 4, 32, 4, D + 4, 32, BARS)
    # comando
    v.eq(0, b1, 18, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(1, b1, 18, "simulated:throttle_lever", face="floor", facing="north"), v.seat(0, b1, 19, "orange")
    v.eq(-1, b1, 18, "simulated:navigation_table", facing="up"), v.eq(2, b1, 18, "create_submarine:sonar", face="floor", facing="south"), v.eq(2, b1, 21, "minecraft:cartography_table"), v.eq(1, b1, 21, "simulated:physics_assembler", face="floor", facing="north")
    for y in (D + 2, D + 6, b1 + 2):
        v.put(0, y, 20, k.lantern(True)), v.put(0, y, 26, k.lantern(True)) if y < b1 else None
    # máquinas e porão
    hatch(v, 3, D, 37, 1)
    floor(v, half, 0, 12, 40, 4, IRON)
    for z in (35, 38):
        v.eq(1, 1, z, "simulated:orange_portable_engine", True, facing="south")
    v.fill(3, 1, 20, 3, 2, 26, "minecraft:barrel", keep=True), v.fill(2, 1, 30, 3, 2, 31, "create:cardboard_block", keep=True)
    for z in (18, 26, 34):
        v.put(0, D - 2, z, k.lantern(True))
    for x in (2, 4):
        v.eq(x, 4, L + 1, "create_high_seas:boat_engine", True), v.put(x, 4, L, org)
    for y in (1, 2, 3):
        v.eq(0, y, L + 1, "create_high_seas:rudder", axis="x")
    v.fill(0, 4, L, 0, 4, L + 1, org)
    v.eq(2, D, 5, "create_high_seas:anchor", True, facing="north", has_cable="false") if v.get(2, D - 1, 5) != AIR else v.eq(1, D, 6, "create_high_seas:anchor", True, facing="north", has_cable="false")
    rail(v, half, D, 33, 44), rail(v, half, D, 9, 16)
    paint_out(v, D - 1, ("industrial_iron", "barrel", "cardboard", "spruce_planks"), lambda x, y, z: painted("red") if y < 3 else wht if y == 3 else org)
    v.floors = [("Porão e máquinas", 0, 5, 3), ("Laboratório e refeitório", D - 1, D + 2, D + 1), ("Cabines", D + 3, D + 6, D + 5), ("Passadiço", b1 - 1, b1 + 2, b1 + 1)]
    sea_text(v, "Casco médio com superestrutura à frente do centro.",
             "Quatro boat_engine na popa. Os quatro portable_engine do porão movem guinchos e hélices adicionais.",
             "steering_wheel e throttle_lever no passadiço. O pórtico laranja da popa lança o submersível pelo guincho superior.",
             mass="O submersível fica sobre a popa. Lastrear a proa com carga no porão dianteiro.",
             extra="O submersível amarelo do berço é maquete. A versão navegável é a planta p19_vehicle_micro_submersible.",
             fuel="Motores vazios. O computador do laboratório sai sem programa e sem disco.",
             safety="Heliponto só com o navio parado. Lançar submersível com mar calmo e âncora no fundo.",
             pend="Conferir alcance do sonar instalado no passadiço, pois ele pode exigir contato com a água.")
    v.part(0, 4, L + 1, "simulated:swivel_bearing", 1, "face para baixo, sobre o leme", "no lugar do bloco laranja acima do rudder")
    v.part(0, D + 6, 47, "create_submarine:steel_cable", 1, "do guincho ao submersível", "conferir o comprimento máximo")
    return v
