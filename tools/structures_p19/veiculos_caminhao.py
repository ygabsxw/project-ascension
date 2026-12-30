"""Caminhões e ônibus da fase 19 sobre um chassi comum de 5 blocos de corpo e 7 com pneus."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import TIRE, V, painted, plastic, vehicle, wood
from structures_p19.veiculos_terra import BARS, RED_LAMP, axle, fenders, land_text, spare

FRAME, GLASS, DOOR = "create:industrial_iron_block", "minecraft:glass", "createdeco:zinc_door"


def chassis(v, z1, z2, front, rear, size="large_tire", drive=None):
    """Longarinas, eixos e rodas. front e rear são centros em z; drive recebe eixo motriz."""
    v.fill(1, 1, z1, 1, 1, z2, FRAME)
    for z in range(z1, z2 + 1, 4):
        v.put(0, 1, z, FRAME)
    for z in list(front) + list(rear):
        v.wheel(2, 1, z, size)
        v.fill(0, 1, z, 1, 1, z, FRAME)
    for z in drive or rear[:1]:
        axle(v, z)


def cab(v, color, stripe=None, sleeper=0, z=1, roof=None, engine="white"):
    """Cabine avançada: interior 3×3 com dois assentos, porta dos dois lados e motor sob o piso."""
    c, dark = painted(color), painted("black")
    back = z + 5 + sleeper
    v.body([(z, 2), (z, 5), (z + .4, 7.5), (z + 1, 8), (back + 1, 8), (back + 1, 2)], 2.5, c)
    v.clear(0, 3, z + 1, 1, 6, back - 1)
    v.fill(0, 2, z + 1, 2, 2, back, "minecraft:dark_oak_planks"), v.fill(2, 2, z, 2, 2, back, c)
    if stripe:
        v.swap(0, 4, z, 2, 4, back, painted(stripe)), v.clear(0, 4, z + 1, 1, 4, back - 1)
    v.fill(0, 5, z, 1, 6, z, GLASS), v.put(2, 5, z, c), v.put(2, 6, z, c), v.fill(0, 7, z, 2, 7, z, c.sl())
    v.fill(2, 5, z + 1, 2, 6, z + 2, GLASS), v.fill(2, 7, z + 1, 2, 7, back, c.sl()), v.fill(0, 7, z + 1, 1, 7, back, c.sl())
    v.fill(2, 6, z + 1, 2, 6, back, c), v.fill(2, 5, z + 1, 2, 5, z + 1, GLASS)
    v.door(2, 3, z + 3, DOOR, "east", sym=True), v.put(2, 5, z + 3, c), v.put(2, 5, z + 2, GLASS), v.put(2, 6, z + 2, c)
    v.fill(0, 5, back, 1, 5, back, GLASS)
    v.fill(3, 1, z + 5, 3, 1, z + 5, dark.sl("top")), v.fill(3, 2, z + 5, 3, 2, z + 5, dark.sl("bottom")) if sleeper else None
    # frente
    v.fill(0, 3, z, 1, 3, z, "create:andesite_bars"), v.fill(0, 2, z, 2, 2, z, dark)
    v.fill(0, 1, z - 1, 2, 1, z - 1, "minecraft:smooth_stone_slab"), v.fill(0, 1, z, 2, 1, z, dark)
    v.headlight(2, 3, z - 1)
    v.put(3, 5, z, k.trapdoor("minecraft:iron_trapdoor", "south", "bottom", True))
    # quebra-sol e luzes de teto
    v.fill(0, 7, z - 1, 2, 7, z - 1, dark.sl())
    v.eq(-1, 3, z + 1, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(0, 3, z + 1, "simulated:throttle_lever", face="floor", facing="north")
    v.eq(1, 3, z + 1, "simulated:velocity_sensor", facing="up")
    v.seat(1, 3, z + 2, "black", True)
    v.eq(0, 2, z + 4, f"simulated:{engine}_portable_engine", facing="south")
    v.eq(0, 3, back - 1, "simulated:physics_assembler", face="floor", facing="north")
    return back


def boarding(v, z=1):
    """Embarque: degrau baixo, escada atrás do pneu e chapa fina sobre a roda, sem barrar a porta."""
    plate = k.trapdoor("minecraft:dark_oak_trapdoor", "north", "bottom")
    v.put(3, 3, z + 3, plate), v.put(3, 3, z + 4, plate)
    v.put(2, 1, z + 5, FRAME), v.put(3, 0, z + 5, painted("black").sl("top"))
    for y in (1, 2, 3):
        v.put(3, y, z + 5, st("create:andesite_ladder", facing="east"))


def stacks(v, z, y2=9):
    v.fill(2, 3, z, 2, y2, z, "minecraft:polished_basalt")


@vehicle("p19_vehicle_tanker_truck", validation="visual", title="Caminhão-tanque", function="Entrega de combustível da refinaria aos postos", era=5, organization="Helios Energy")
def tanker_truck():
    v, wht, ora, dark = V(7, 14, 34), painted("white"), painted("orange"), painted("gray")
    chassis(v, 2, 25, (4,), (18, 22), drive=(18,))
    back = cab(v, "white", "orange", engine="orange")
    stacks(v, back + 1)

    def shell(X, Y, Z):
        end = np.minimum(Z - 8, 26 - Z)
        return (np.hypot(X, Y - 5) <= np.where(end < 1, 1.8, 2.55)) & (end >= 0)
    v.loft(shell, (3, 2, 8, 8, 25), lambda x, y, z: ora if y == 4 else wht)
    v.fill(0, 3, 9, 1, 6, 24, "minecraft:white_wool")
    for z0 in (10, 18):
        for x in (-1, 0, 1):
            for y in (4, 5):
                for z in range(z0, z0 + 3):
                    v.eq(x, y, z, "create:fluid_tank", bottom=str(y == 4).lower(), top=str(y == 5).lower(), shape="plain")
    for z in (10, 14, 20, 24):                                    # berços
        v.fill(0, 2, z, 2, 2, z, dark), v.put(2, 1, z, dark.sl("top"))
    v.fill(3, 1, 11, 3, 2, 14, dark), v.fill(2, 1, 11, 2, 2, 14, dark), v.put(3, 2, 11, dark.sl()), v.put(3, 2, 14, dark.sl())   # caixas de mangueira
    fenders(v, 3, 3, (4,), wht), boarding(v), v.fill(3, 3, 17, 3, 3, 23, dark.sl())
    # passadiço, bocas e escada traseira
    v.fill(0, 7, 10, 0, 7, 23, "minecraft:spruce_slab")
    for z in (12, 21):
        v.put(0, 7, z, "create:copper_casing"), v.put(0, 8, z, "minecraft:waxed_cut_copper_slab")
    for y in range(2, 7):
        v.put(1, y, 26, st("create:andesite_ladder", facing="south"), False)
    v.put(1, 2, 25, dark), v.put(1, 6, 25, wht), v.put(1, 3, 25, wht)
    v.fill(0, 1, 26, 2, 1, 26, dark.sl("top")), v.put(2, 2, 25, RED_LAMP), v.put(2, 1, 25, dark), v.fill(0, 1, 25, 1, 1, 25, FRAME)
    v.eq(-1, 2, 25, "create:fluid_valve", facing="south", axis_along_first="false", enabled="false")
    v.put(0, 2, 25, "create:copper_casing")
    v.floors = [("Cabine e tanques", 1, 6, 4)]
    land_text(v, "seis pneus grandes", mass="Tanque cheio pesa mais atrás. Encher os dois compartimentos por igual.",
              extra="O motor fica sob os bancos e o cardã corre entre as longarinas.",
              fuel="Os dois tanques 3×3×2 da carga estão vazios e isolados com lã. Ligar o coletor traseiro a eles com fluid_pipe.")
    return v


@vehicle("p19_vehicle_box_truck", validation="visual", title="Caminhão baú", function="Entrega de peças e mercadorias entre cidades", era=4)
def box_truck():
    v, blu, wht, dark = V(7, 14, 32), painted("light_blue"), painted("white"), painted("gray")
    chassis(v, 2, 22, (4,), (18,), drive=(18,))
    cab(v, "light_blue", "white", engine="light_blue")
    # baú com quinas arredondadas, faixa e defletor
    v.body([(8, 2), (8, 9.5), (8.5, 10), (23, 10), (23, 2)], lambda Y, Z: np.where(Y > 9.5, 2.0, 2.5), lambda x, y, z: blu if y == 5 else wht, max_hw=2.5)
    v.clear(0, 3, 9, 1, 8, 22), v.fill(0, 2, 8, 2, 2, 22, "minecraft:spruce_planks")
    v.fill(2, 2, 8, 2, 2, 22, dark)
    v.body([(4, 8), (7, 9.6), (7, 8)], 2.5, blu, hollow=False), v.put(0, 8, 7, blu), v.fill(1, 7, 7, 1, 7, 7, blu)
    for z in (11, 15, 19):
        v.put(2, 6, z, painted("orange")), v.put(2, 7, z, wht)
        v.put(0, 9, z, "minecraft:sea_lantern")
    # traseira com porta dupla, plataforma e para-choque
    v.fill(0, 3, 22, 1, 8, 22, AIR), v.fill(0, 6, 22, 1, 8, 22, wht)
    v.fill(-1, 6, 22, 1, 6, 22, blu, False), v.fill(0, 3, 22, 0, 5, 22, wht)
    v.door(1, 3, 22, "minecraft:birch_door", "south", "right", sym=True), v.put(1, 5, 22, wht)
    v.fill(0, 2, 23, 2, 2, 23, dark.sl("top")), v.fill(0, 1, 24, 1, 1, 24, dark.sl("top")), v.put(0, 1, 23, dark)
    v.put(1, 1, 23, dark), v.put(2, 2, 22, RED_LAMP), v.put(2, 8, 23, AIR)
    # prateleiras e carga amarrada
    for z in range(10, 20):
        v.put(1, 5, z, k.slab("minecraft:spruce_slab", "bottom"), False) if z % 5 else v.fill(1, 3, z, 1, 6, z, "minecraft:spruce_fence", False)
    for z, y, b in ((10, 3, "minecraft:barrel"), (11, 3, "create:cardboard_block"), (12, 3, "minecraft:barrel"), (14, 3, "create:andesite_casing"), (16, 3, "create:cardboard_block"), (17, 3, "minecraft:barrel"), (18, 3, "minecraft:barrel"),
                    (11, 6, "create:cardboard_block"), (13, 6, "create:cardboard_block"), (17, 6, "minecraft:barrel")):
        v.put(1, y, z, b, False, keep=True)
    for z, h in ((10, 3), (11, 2), (12, 3), (13, 1), (16, 2), (17, 1)):
        for i in range(h):
            v.put(-1, 3 + i, z, "create:cardboard_block" if (z + i) % 2 else "minecraft:barrel", False)
    v.fill(3, 1, 9, 3, 2, 12, dark), v.fill(2, 1, 9, 2, 1, 12, dark)
    fenders(v, 3, 3, (4,), blu), boarding(v), fenders(v, 3, 3, (18,), dark)
    v.floors = [("Cabine e baú", 2, 8, 5)]
    land_text(v, "quatro pneus grandes", mass="Carga pesada no piso e à frente do eixo traseiro.",
              extra="O motor fica sob os bancos e o cardã corre entre as longarinas.")
    return v


@vehicle("p19_vehicle_mobile_lab", validation="visual", title="Laboratório móvel", function="Análise de campo com bancada, energia própria e abrigo para dois", era=5,
         organization="Aether Institute")
def mobile_lab():
    v, wht, cya, dark = V(8, 16, 34), painted("white"), painted("cyan"), painted("gray")
    chassis(v, 2, 25, (4,), (17, 21), drive=(17, 21))
    cab(v, "cyan", "white", engine="cyan")
    # módulo com cantos chanfrados e janelas em fita
    v.body([(8, 2), (8, 7.4), (9, 8), (25, 8), (26, 7.4), (26, 2)], 2.5, lambda x, y, z: cya if y == 3 else wht)
    v.clear(0, 3, 9, 1, 6, 24), v.fill(0, 2, 8, 2, 2, 25, "minecraft:smooth_quartz"), v.fill(2, 2, 8, 2, 2, 25, dark)
    v.fill(0, 7, 9, 2, 7, 24, wht)
    for z in (10, 11, 13, 14, 20, 21, 22):
        v.put(2, 5, z, GLASS)
    v.put(0, 5, 25, GLASS)
    # porta lateral leste, degraus e toldo
    v.door(2, 3, 17, "createdeco:zinc_door", "east"), v.put(2, 5, 17, wht, False)
    v.fill(3, 6, 14, 3, 6, 20, cya.sl("top"), False), v.fill(4, 6, 14, 4, 6, 20, wht.sl("top"), False), v.fill(5, 6, 14, 5, 6, 20, cya.sl("bottom"), False)
    v.fill(5, 0, 14, 5, 5, 14, "minecraft:spruce_fence", False), v.fill(5, 0, 20, 5, 5, 20, "minecraft:spruce_fence", False)
    # bancada, computadores e beliche
    for z in (10, 11, 12, 13, 14):
        v.put(-1, 3, z, "minecraft:smooth_quartz" if z != 12 else "minecraft:crafting_table", False)
    v.eq(-1, 4, 10, "computercraft:computer_normal", facing="east"), v.eq(-1, 4, 11, "computercraft:monitor_normal", facing="east", orientation="north", state="none")
    v.put(-1, 4, 13, st("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False), False), v.put(-1, 4, 14, "minecraft:flower_pot", False)
    v.seat(0, 3, 11, "cyan")
    v.eq(1, 3, 10, "minecraft:cartography_table"), v.put(1, 3, 11, "minecraft:bookshelf", False), v.put(1, 4, 11, "minecraft:bookshelf", False)
    v.put(1, 3, 13, "minecraft:cauldron", False), v.put(1, 3, 14, "minecraft:barrel", False)
    v.put(-1, 3, 23, k.S("minecraft:white_bed", facing="south", part="foot", occupied=False), False), v.put(-1, 3, 24, k.S("minecraft:white_bed", facing="south", part="head", occupied=False), False)
    v.put(-1, 5, 23, "minecraft:spruce_slab", False), v.put(-1, 5, 24, "minecraft:spruce_slab", False)
    v.put(1, 3, 24, "minecraft:barrel", False), v.put(1, 4, 24, "minecraft:barrel", False), v.put(1, 3, 22, "minecraft:smoker", False)
    v.eq(-1, 3, 18, "minecraft:lectern", facing="east", has_book="false", powered="false"), v.put(-1, 3, 20, "minecraft:barrel", False)
    for z in (12, 18, 23):
        v.put(0, 7, z, "minecraft:sea_lantern")
    # teto: painéis, antena parabólica e mastro meteorológico
    for z in (10, 12, 14):
        v.put(0, 8, z, "minecraft:daylight_detector")
        v.put(1, 8, z, "minecraft:daylight_detector")
    v.fill(0, 8, 21, 0, 9, 21, "minecraft:iron_bars"), v.fill(0, 10, 20, 1, 10, 22, wht.sl()), v.put(0, 10, 21, wht)
    v.fill(1, 11, 20, 1, 11, 22, AIR), v.put(0, 11, 21, "minecraft:lightning_rod")
    v.put(2, 10, 21, wht.st("east")), v.put(0, 10, 23, wht.st("south")), v.put(0, 10, 19, wht.st("north"))
    v.fill(-2, 8, 24, -2, 11, 24, BARS, False), v.put(-2, 12, 24, RED_LAMP, False)
    # traseira e saias
    spare(v, 0, 3, 26), v.put(2, 3, 25, RED_LAMP), v.fill(0, 1, 26, 2, 1, 26, dark.sl("top")), v.fill(0, 1, 25, 2, 1, 25, dark)
    v.fill(3, 1, 9, 3, 2, 13, dark), v.fill(2, 1, 9, 2, 1, 13, dark)
    fenders(v, 3, 3, (4,), cya), boarding(v), v.fill(3, 3, 16, 3, 3, 22, dark.sl()), v.put(3, 3, 17, AIR, False), v.put(3, 2, 17, AIR, False)
    v.put(3, 3, 17, AIR, False), v.put(4, 0, 17, dark, False), v.put(4, 1, 17, dark.st("west"), False), v.put(5, 0, 17, dark.st("west"), False)   # escada recolhível sob o toldo
    v.floors = [("Cabine e laboratório", 2, 6, 4)]
    land_text(v, "seis pneus grandes", mass="Bancada à esquerda e reservatórios à direita equilibram os bordos.",
              extra="Recolher o toldo, que é a parte leste acima da porta, antes de montar e rodar.",
              fuel="Os sensores solares do teto são cobertura decorativa. Computador sem programa e sem energia.")
    return v


@vehicle("p19_vehicle_crane_truck", validation="visual", title="Caminhão guindaste", function="Içamento de módulos em obra, com sapatas e lança treliçada", era=6,
         organization="Ascension Industries")
def crane_truck():
    v, yel, dark, red = V(8, 18, 36), painted("yellow"), painted("gray"), painted("red")
    chassis(v, 2, 27, (4, 8), (19, 23), drive=(19, 23))
    # cabine e plataforma plana
    cab(v, "yellow", "black", engine="yellow")
    v.fill(0, 2, 8, 2, 2, 27, yel), v.fill(2, 1, 11, 2, 1, 16, dark), v.fill(2, 1, 25, 2, 1, 27, dark), v.fill(0, 1, 27, 1, 1, 27, dark)
    for z in range(9, 28, 3):
        v.put(2, 2, z, painted("black"))
    v.fill(3, 2, 11, 3, 2, 16, dark.sl()), v.fill(3, 1, 12, 3, 1, 15, dark)
    fenders(v, 3, 3, (4,), yel), boarding(v), v.put(3, 3, 8, dark.sl()), v.put(3, 3, 7, dark.sl()), v.put(3, 3, 9, dark.sl()), v.fill(3, 3, 18, 3, 3, 24, dark.sl())
    v.fill(2, 3, 7, 2, 3, 7, yel), v.put(2, 2, 7, yel)
    # sapatas estendidas
    for z in (10, 26):
        v.fill(3, 2, z, 5, 2, z, yel), v.put(5, 1, z, st("create:piston_extension_pole", facing="up")), v.put(5, 0, z, FRAME)
        v.put(5, 3, z, yel.sl()), v.put(4, 0, z, k.slab("minecraft:smooth_stone_slab", "bottom"))
    # mesa giratória e superestrutura
    v.fill(0, 3, 17, 2, 3, 21, dark), v.fill(2, 3, 17, 2, 3, 17, AIR), v.fill(2, 3, 21, 2, 3, 21, AIR)
    v.eq(0, 2, 19, "create:mechanical_bearing", facing="up")
    v.fill(0, 4, 16, 2, 4, 24, yel), v.fill(1, 5, 21, 2, 6, 24, yel), v.fill(0, 5, 23, 0, 6, 24, yel), v.fill(0, 7, 21, 2, 7, 24, dark.sl())
    v.fill(0, 4, 25, 2, 6, 25, dark), v.fill(0, 7, 25, 2, 7, 25, dark.sl()), v.put(2, 5, 25, red)        # contrapeso
    v.fill(1, 5, 22, 1, 6, 22, AIR), v.eq(0, 5, 22, "simulated:rope_winch", facing="up", axis_along_first="false"), v.put(0, 5, 21, yel.sl())
    # cabine do operador do guindaste, a leste
    v.fill(2, 5, 16, 3, 7, 20, AIR, False), v.fill(3, 4, 16, 3, 4, 19, yel, False), v.fill(4, 4, 16, 4, 4, 19, yel, False)
    v.fill(2, 5, 16, 4, 6, 16, GLASS, False), v.fill(4, 5, 17, 4, 6, 18, GLASS, False), v.fill(2, 5, 19, 4, 6, 19, yel, False), v.fill(2, 5, 17, 2, 6, 18, GLASS, False)
    v.fill(2, 7, 16, 4, 7, 19, dark.sl(), False), v.fill(3, 5, 17, 3, 6, 18, AIR, False)
    v.seat(3, 5, 18, "yellow"), v.eq(3, 5, 17, "create:contraption_controls", facing="south", open="false", virtual="false"), v.put(4, 5, 18, AIR, False), v.put(4, 6, 18, AIR, False)
    v.door(4, 5, 18, "createdeco:zinc_door", "east")
    # lança treliçada: dois banzos e montantes, subindo para a frente
    for i in range(21):
        z = 20 - i
        y = 5 + int(round(i * .42))
        for x in (-1, 0):
            v.put(x, y, z, yel if i % 4 else dark, False)
            if i < 20:
                v.put(x, y + 1, z, BARS, False)
                v.put(x, y + 2, z, yel if (i + 2) % 4 else dark, False)
        if i % 2 == 0 and i < 20:
            v.put(-1, y + 1, z, yel, False), v.put(0, y + 1, z, yel, False)
    # polia, cabo e gancho
    v.put(0, 14, 0, red, False), v.put(-1, 14, 0, red, False), v.put(-1, 15, 0, red, False), v.put(0, 15, 0, red, False)
    v.fill(0, 11, 0, 0, 13, 0, st("minecraft:chain", axis="y"), False), v.put(0, 10, 0, "create:andesite_casing", False), v.put(0, 9, 0, st("minecraft:chain", axis="y"), False)
    v.put(0, 4, 25, dark), v.put(2, 2, 27, RED_LAMP), v.put(1, 7, 23, "create:rose_quartz_lamp", False)
    v.floors = [("Cabine e plataforma", 1, 6, 5)]
    land_text(v, "oito pneus grandes", mass="O contrapeso traseiro só equilibra a lança vazia. As sapatas precisam tocar o chão antes de içar.",
              extra="Para girar a lança, colar a superestrutura acima da mesa cinza à parte e usar o mechanical_bearing impresso no centro. "
                    "A lança passa um bloco à frente do para-choque.",
              control="A cabine leste recebe contraption_controls para giro e guincho.")
    v.part(0, 13, 0, "create:rope_pulley", 1, "eixo leste-oeste", "opcional, na ponta da lança, no lugar da primeira corrente")
    return v


@vehicle("p19_vehicle_bus", validation="visual", title="Ônibus rodoviário", function="Transporte de vinte passageiros entre cidade, porto e estação", era=4)
def bus():
    v, grn, wht, dark = V(7, 14, 34), painted("green"), painted("white"), painted("black")
    chassis(v, 2, 26, (5,), (21,), drive=(21,))
    v.body([(1, 1.4), (1, 6), (1.5, 7.5), (2.2, 8), (27, 8), (28, 7), (28, 1.4), (27.6, 1)], lambda Y, Z: np.where(Y > 7.5, 2.0, 2.5),
           lambda x, y, z: dark if y == 1 else grn if y < 4 else wht, max_hw=2.5, stair_cost=10)
    v.clear(0, 3, 2, 1, 6, 26), v.fill(0, 2, 2, 2, 2, 26, "minecraft:spruce_planks"), v.fill(2, 2, 2, 2, 2, 26, grn)
    for z in (4, 5, 6, 20, 21, 22):                               # caixas de roda
        v.put(2, 1, z, AIR) if z not in (5, 21) else None
    v.fill(0, 4, 1, 2, 6, 1, GLASS), v.put(2, 4, 1, wht), v.put(2, 6, 1, wht), v.put(2, 5, 1, wht), v.fill(0, 7, 1, 2, 7, 1, grn.sl())
    for z in range(3, 27):
        if (z - 3) % 4:
            v.put(2, 5, z, GLASS), v.put(2, 4, z, GLASS)
        v.put(2, 6, z, wht)
    v.fill(0, 5, 27, 1, 5, 27, GLASS), v.fill(0, 6, 27, 1, 6, 27, wht)
    # portas do lado leste e saída de emergência a oeste
    for z in (3, 16):
        v.put(2, 3, z, AIR, False), v.put(2, 4, z, AIR, False), v.door(2, 3, z, "createdeco:zinc_door", "east"), v.put(2, 5, z, wht, False)
        v.put(3, 1, z, st("create:andesite_ladder", facing="east"), False), v.put(3, 2, z, st("create:andesite_ladder", facing="east"), False)
    v.door(-2, 3, 24, "createdeco:zinc_door", "west"), v.put(-2, 5, 24, wht, False)
    # letreiro, faróis e grade
    v.fill(0, 7, 0, 1, 7, 0, dark), v.headlight(2, 3, 0), v.fill(0, 2, 1, 1, 2, 1, "create:andesite_bars")
    v.fill(0, 1, 0, 2, 1, 0, "minecraft:smooth_stone_slab"), v.fill(0, 1, 28, 2, 1, 28, "minecraft:smooth_stone_slab")
    v.put(2, 3, 27, RED_LAMP), v.fill(0, 3, 27, 1, 3, 27, "create:andesite_bars"), v.put(3, 6, 1, k.trapdoor("minecraft:iron_trapdoor", "south", "bottom", True))
    # interior: dez fileiras, corredor central, bagageiro
    for z in (5, 7, 9, 11, 13, 18, 20, 22):
        v.seat(1, 3, z, "green", True)
    v.put(1, 3, 24, "create:green_seat", False), v.fill(-1, 3, 26, 1, 3, 26, "create:green_seat", False), v.put(-1, 3, 15, "create:green_seat", False)
    for z in range(5, 26):
        v.put(1, 6, z, k.trapdoor("minecraft:spruce_trapdoor", "east", "top"))
    for z in (4, 9, 14, 19, 24):
        v.put(0, 7, z, "minecraft:sea_lantern")
    v.fill(0, 8, 8, 1, 8, 12, "minecraft:spruce_slab"), v.fill(0, 8, 9, 0, 9, 10, "minecraft:barrel"), v.put(1, 8, 11, "create:cardboard_block"), v.fill(0, 8, 18, 1, 8, 20, wht.sl())
    v.eq(-1, 3, 2, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(0, 3, 2, "simulated:throttle_lever", face="floor", facing="north"), v.seat(-1, 3, 3, "black")
    v.eq(0, 2, 25, "simulated:green_portable_engine", facing="north"), v.eq(0, 3, 25, "simulated:physics_assembler", face="floor", facing="north")
    fenders(v, 3, 3, (5, 21), grn)
    v.floors = [("Salão", 2, 6, 4)]
    land_text(v, "quatro pneus grandes", mass="Encher as fileiras do meio primeiro. O motor traseiro já pesa no eixo.",
              extra="O motor fica sob o piso da última fileira.", control="A porta dianteira e a do meio abrem para leste.")
    return v
