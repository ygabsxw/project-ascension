"""Veículos terrestres leves: batedor, safári e picape, mais o caminhão de mineração (Offroad)."""
from __future__ import annotations

import numpy as np

from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import STEEL, TIRE, V, painted, plastic, poly_in, vehicle, wood
from structures_p12 import kit as k

CLEAR = plastic("light_blue_plastic_transparent".replace("_plastic_transparent", ""))
CLEAR.full, CLEAR.stair, CLEAR.slab = ("mekanismadditions:light_blue_plastic_transparent" + s for s in ("", "_stairs", "_slab"))
RED_LAMP, STEP = "create:rose_quartz_lamp", "minecraft:spruce_slab"
BARS = "minecraft:iron_bars"


def land_text(v, tires, extra="", mass="", era="", control="", fuel=""):
    """Manual comum dos veículos de roda; cada modelo acrescenta o que muda."""
    v.text = {
        "Montagem": "1) Imprimir em piso plano e firme. 2) Retirar os gabaritos pretos e encaixar os pneus nos wheel_mount. "
                    "3) Completar eixo, engrenagens e sinal. 4) Colar o corpo inteiro com Super Glue numa só seleção, sem pegar o chão. "
                    "5) Ligar o physics_assembler. Ferramentas: Super Glue, Wrench e Engineer's Goggles. " + extra,
        "Massa/equilíbrio": f"Usa {tires}. Regular a força da suspensão na caixa de valor de cada wheel_mount até o corpo ficar nivelado. " + mass,
        "Propulsão": "O portable_engine gira o eixo traseiro já impresso. A ligação entre motor e eixo (corrente ou engrenagem) fica com o jogador, "
                     "pois o sentido e a rotação dependem da relação escolhida.",
        "Controle": "steering_wheel e throttle_lever no posto do piloto. Levar o sinal às laterais dos wheel_mount dianteiros para esterçar e ao "
                    "topo de cada um para frear, com redstone ou Redstone Link, como no Ponder do Offroad. " + control,
        "Combustível/energia": "portable_engine sai vazio e apagado. Abastecer com combustível de fornalha e conferir o consumo no Goggles. " + fuel,
        "Segurança": "Testar a direção em baixa rotação num pátio fechado. Não entrar em ladeira nem carregar antes de testar o freio.",
        "Desmontagem": "Parar no plano, cortar a rotação, esvaziar carga e motor e acionar o physics_assembler outra vez. Retirar os pneus por último.",
        "Pendências": "Montagem, tração, direção e frenagem não foram testadas no jogo. Confirmar a orientação do volante e a face de saída do motor. " + era,
    }


def axle(v, z, y=1, half=1):
    """Eixo motriz de lado a lado."""
    for x in range(-half, half + 1):
        v.eq(x, y, z, "create:shaft", axis="x")


def spare(v, cx, cy, cz, axis="z", r=1.4):
    """Estepe deitado (axis y) ou preso na traseira (axis z). É acabamento, não roda."""
    n = 1

    def f(X, Y, Z):
        a, d = (np.hypot(X - cx, Y - cy - .5), np.abs(Z - cz - .5)) if axis == "z" else (np.hypot(X - cx, Z - cz - .5), np.abs(Y - cy - .5))
        return (a <= r) & (d <= .5)
    dy, dz = (n, 0) if axis == "z" else (0, n)
    v.loft(f, (abs(cx) + n, cy - dy, cy + dy, cz - dz, cz + dz), TIRE, hollow=False, keep=True)
    v.put(cx, cy, cz, "minecraft:light_gray_concrete", False)


def fenders(v, x, y, zs, fam):
    for z in zs:
        v.put(x, y, z - 1, fam.sl())
        v.put(x, y, z, fam.sl())
        v.put(x, y, z + 1, fam.sl())


@vehicle("p19_vehicle_scout_car", validation="visual", title="Carro batedor", function="Reconhecimento leve de dois lugares fora de estrada", era=3)
def scout_car():
    v, body, dark = V(5, 9, 16), painted("green"), painted("black")
    v.body([(1, 1), (1, 2.6), (1.5, 3), (5, 4), (6, 4), (6, 3), (13, 3), (13, 1.5), (12.6, 1)], 2.5, body)
    v.clear(0, 2, 6, 1, 3, 9)
    v.fill(0, 1, 2, 1, 1, 12, "minecraft:spruce_planks")
    v.fill(2, 2, 6, 2, 2, 7, body.sl("bottom"))                # recorte da porta
    v.put(0, 2, 5, dark), v.put(1, 2, 5, dark)
    v.fill(0, 4, 5, 2, 4, 5, "minecraft:glass_pane")
    # gaiola
    fence = "minecraft:dark_oak_fence"
    v.fill(2, 3, 9, 2, 5, 9, fence)
    v.fill(0, 5, 9, 1, 5, 9, fence)
    v.fill(2, 5, 5, 2, 5, 8, fence)
    v.fill(0, 5, 5, 1, 5, 5, fence)
    v.fill(0, 6, 9, 2, 6, 9, dark.sl())
    v.headlight(1, 6, 8)
    # frente
    v.headlight(2, 2, 0)
    v.swap(0, 2, 1, 1, 2, 1, "create:andesite_bars")
    v.fill(0, 1, 0, 2, 1, 0, dark.sl("top"))
    v.eq(0, 1, 0, "simulated:rope_winch", facing="north", axis_along_first="false")
    v.wheel(2, 1, 3), v.wheel(2, 1, 11)
    fenders(v, 3, 3, (3, 11), dark)
    v.fill(3, 1, 6, 3, 1, 8, "minecraft:dark_oak_slab")
    axle(v, 11)
    # traseira
    v.eq(0, 2, 12, "simulated:green_portable_engine", facing="south")
    v.swap(1, 2, 12, 1, 2, 12, "create:andesite_bars")
    v.put(2, 2, 12, RED_LAMP)
    spare(v, 0, 3, 11, "y")
    v.fill(-2, 3, 12, -2, 7, 12, BARS, False)                    # antena
    v.put(2, 3, 10, "minecraft:barrel", False)
    v.seat(1, 2, 8, "brown", True)
    v.eq(-1, 2, 6, "simulated:steering_wheel", facing="south", on_floor="true")
    v.eq(0, 2, 7, "simulated:throttle_lever", face="floor", facing="north")
    v.eq(1, 2, 6, "simulated:altitude_sensor", face="floor", facing="south")
    v.eq(0, 2, 10, "simulated:physics_assembler", face="floor", facing="north")
    land_text(v, "quatro pneus grandes", mass="Peso concentrado atrás, por causa do motor. Levar no máximo um barril de carga.")
    return v


@vehicle("p19_vehicle_safari_jeep", validation="visual", title="Jipe de safári", function="Passeio e observação com três fileiras elevadas para o Genesis",
         era=4, organization="Genesis Corporation")
def safari_jeep():
    v, tan, green, dark = V(6, 14, 22), wood("birch"), painted("green"), painted("black")

    def paint(x, y, z):
        return green if y == 1 or z in (12, 13) and y > 1 else tan
    # capô reto, cabine baixa e três fileiras em degrau
    v.body([(2, 1), (2, 4), (6.5, 4.5), (7, 4.5), (7, 3), (10, 3), (10, 4), (13, 4), (13, 5), (18, 5), (18, 1.5), (17.5, 1)], 2.5, paint)
    v.clear(0, 2, 7, 1, 6, 16)
    plank = "minecraft:spruce_planks"
    v.fill(0, 1, 3, 1, 1, 17, plank)
    v.fill(0, 2, 12, 1, 2, 16, plank)                            # degrau da 2ª fileira
    v.fill(0, 3, 15, 1, 3, 16, plank)                            # degrau da 3ª fileira
    for z, y in ((8, 2), (11, 2), (13, 3), (16, 4)):
        v.seat(1, y, z, "green", True)
    v.seat(0, 4, 16, "green")
    v.put(1, 2, 12, plank), v.put(0, 2, 14, plank)
    v.clear(2, 2, 9, 2, 3, 9)                                     # entrada lateral atrás do motorista
    v.fill(3, 1, 7, 3, 1, 10, "minecraft:dark_oak_slab")
    v.fill(0, 2, 6, 1, 3, 6, dark)
    v.put(2, 4, 6, tan)
    v.fill(0, 5, 6, 2, 5, 6, "minecraft:glass_pane")
    # toldo listrado em postes
    fence = "minecraft:dark_oak_fence"
    v.fill(2, 4, 10, 2, 6, 10, fence), v.fill(2, 5, 14, 2, 6, 14, fence), v.fill(2, 5, 17, 2, 6, 17, fence)
    v.fill(2, 6, 6, 2, 6, 6, fence), v.fill(0, 6, 6, 1, 6, 6, fence)
    v.fill(2, 5, 11, 2, 5, 13, fence), v.fill(2, 6, 15, 2, 6, 16, fence)
    for z in range(5, 19):
        v.fill(0, 7, z, 3 if 6 < z < 18 else 2, 7, z, (green if z % 4 < 2 else tan).sl())
    v.fill(1, 8, 9, 1, 8, 13, "minecraft:spruce_slab")            # bagageiro
    v.put(0, 8, 9, "minecraft:spruce_slab"), v.put(0, 8, 13, "minecraft:spruce_slab")
    v.fill(0, 8, 10, 0, 8, 12, "minecraft:barrel"), v.put(1, 8, 11, "minecraft:hay_block", False)
    v.fill(0, 8, 6, 1, 8, 6, dark.sl()), v.headlight(1, 8, 5)
    # frente com quebra-mato e guincho
    v.headlight(2, 3, 1)
    v.swap(0, 2, 2, 1, 3, 2, "create:andesite_bars")
    v.fill(0, 1, 1, 2, 1, 1, dark), v.fill(0, 2, 0, 2, 2, 0, BARS), v.fill(0, 1, 0, 2, 1, 0, dark.sl("top"))
    v.put(1, 3, 0, BARS)
    v.eq(0, 1, 0, "simulated:rope_winch", facing="north", axis_along_first="false")
    v.wheel(2, 1, 4), v.wheel(2, 1, 15)
    fenders(v, 3, 3, (4, 15), dark)
    axle(v, 15)
    v.fill(3, 4, 6, 3, 6, 6, "minecraft:lightning_rod", False)    # tomada de ar elevada
    v.put(3, 3, 6, dark, False)
    # traseira
    spare(v, 0, 3, 18)
    v.put(2, 2, 17, RED_LAMP)
    v.put(2, 2, 18, "minecraft:barrel"), v.put(2, 1, 18, dark.sl("top"))
    v.put(1, 1, 18, dark.sl("top")), v.put(0, 1, 18, dark.sl("top"))
    v.eq(0, 2, 15, "simulated:brown_portable_engine", facing="south")
    v.eq(-1, 2, 7, "simulated:steering_wheel", facing="south", on_floor="true")
    v.eq(0, 2, 7, "simulated:throttle_lever", face="floor", facing="north")
    v.eq(1, 2, 7, "simulated:navigation_table", facing="up")
    v.eq(0, 2, 13, "simulated:physics_assembler", face="floor", facing="north")
    v.floors = [("Cabine e fileiras", 1, 6, 4)]
    land_text(v, "quatro pneus grandes", mass="As fileiras altas sobem o centro. Conferir tombamento com passageiros antes do passeio.",
              extra="O motor fica sob a segunda fileira, com acesso pela retirada do assento central.")
    return v


@vehicle("p19_vehicle_pickup", validation="visual", title="Picape de serviço", function="Transporte de ferramentas e carga curta entre oficinas", era=4,
         organization="Ascension Industries")
def pickup():
    v, red, white, dark = V(6, 10, 22), painted("red"), painted("white"), painted("black")
    glass = "minecraft:glass"

    def paint(x, y, z):
        return dark if y == 1 else white if y == 2 and z < 17 and abs(x) == 2 else red
    v.body([(1, 1), (1, 3.4), (1.6, 3.6), (6, 4), (7, 5), (8, 6), (12, 6), (12, 4), (18, 4), (18, 1.4), (17.6, 1)], 2.5, paint)
    # cabine de 2 blocos livres com vidro em volta
    v.clear(0, 2, 7, 1, 4, 11)
    v.fill(0, 1, 2, 1, 1, 17, "minecraft:spruce_planks")
    v.fill(0, 2, 6, 1, 3, 6, dark)
    v.fill(0, 4, 6, 1, 4, 6, glass), v.fill(0, 5, 7, 1, 5, 7, red.sl())
    v.fill(0, 4, 7, 1, 4, 7, AIR)
    v.put(2, 4, 6, "minecraft:glass_pane"), v.put(2, 5, 7, red.sl())
    v.fill(2, 4, 8, 2, 4, 10, glass), v.put(2, 4, 7, red), v.put(2, 4, 11, red)
    v.fill(0, 5, 8, 2, 5, 11, red.sl())
    v.fill(0, 4, 11, 1, 4, 11, glass), v.fill(0, 2, 11, 1, 3, 11, red)
    v.door(2, 2, 8, "createdeco:zinc_door", "east", sym=True)
    v.put(2, 4, 8, glass)
    v.fill(3, 1, 7, 3, 1, 10, dark.sl("top"))
    v.seat(1, 2, 9, "red", True), v.seat(1, 2, 10, "red", True)
    # caçamba
    v.clear(0, 2, 12, 1, 4, 16)
    v.fill(0, 2, 17, 1, 3, 17, red), v.put(0, 3, 17, white)
    v.fill(2, 4, 12, 2, 4, 17, dark.sl())
    v.fill(-1, 2, 12, 0, 2, 12, "minecraft:barrel", False), v.put(-1, 3, 12, "minecraft:barrel", False)
    v.put(1, 2, 13, "create:andesite_casing", False), v.put(1, 2, 12, "create:cardboard_block", False)
    v.put(-1, 2, 15, "minecraft:hay_block", False)
    v.put(2, 4, 12, dark)
    v.fill(2, 5, 12, 2, 5, 12, "minecraft:dark_oak_fence"), v.fill(0, 6, 12, 2, 6, 12, dark.sl()), v.headlight(1, 6, 11), v.put(1, 5, 12, "minecraft:dark_oak_fence")
    v.put(0, 5, 12, "minecraft:dark_oak_fence")
    # frente e traseira
    v.headlight(2, 2, 0)
    v.swap(0, 2, 1, 1, 2, 1, "create:andesite_bars"), v.swap(2, 2, 1, 2, 2, 1, dark)
    v.fill(0, 1, 0, 2, 1, 0, "minecraft:smooth_stone_slab"), v.fill(0, 1, 18, 2, 1, 18, "minecraft:smooth_stone_slab")
    v.put(2, 3, 17, RED_LAMP)
    v.wheel(2, 1, 4), v.wheel(2, 1, 15)
    fenders(v, 3, 3, (4, 15), red)
    axle(v, 15)
    v.eq(0, 2, 3, "simulated:red_portable_engine", facing="north")
    v.eq(-1, 2, 7, "simulated:steering_wheel", facing="south", on_floor="true")
    v.eq(0, 2, 7, "simulated:throttle_lever", face="floor", facing="north")
    v.eq(1, 2, 7, "simulated:velocity_sensor", facing="up")
    v.eq(0, 2, 10, "simulated:physics_assembler", face="floor", facing="north")
    v.floors = [("Cabine e caçamba", 1, 4, 3)]
    land_text(v, "quatro pneus grandes", mass="Carga perto da cabine, nunca atrás do eixo.",
              extra="Abrir o capô (três tábuas) para alcançar o motor. Um eixo cardã sob o piso leva a rotação ao eixo traseiro.")
    return v


@vehicle("p19_vehicle_dump_truck", validation="visual", title="Caminhão fora de estrada", function="Transporte de minério entre a cava e o britador", era=6,
         organization="Ascension Industries")
def dump_truck():
    v, yel, dark = V(8, 16, 26), plastic("yellow"), plastic("gray")
    frame = "create:industrial_iron_block"
    # chassi e eixos
    v.fill(1, 2, 2, 1, 2, 20, frame), v.fill(0, 2, 2, 0, 2, 2, frame), v.fill(0, 2, 9, 0, 2, 9, frame), v.fill(0, 2, 20, 0, 2, 20, frame)
    v.fill(2, 2, 5, 2, 2, 5, frame), v.fill(2, 2, 16, 2, 2, 16, frame)
    v.fill(1, 3, 9, 1, 3, 19, frame)
    v.wheel(3, 2, 5, "monstrous_tire"), v.wheel(3, 2, 16, "monstrous_tire")
    v.fill(0, 2, 16, 2, 2, 16, AIR)
    axle(v, 16, 2, 2)
    # casa do motor com grade e para-choque
    v.fill(0, 3, 1, 2, 5, 8, yel)
    v.clear(0, 3, 2, 1, 4, 7)
    v.fill(0, 3, 1, 1, 5, 1, BARS), v.fill(2, 3, 1, 2, 5, 1, yel)
    v.fill(0, 2, 0, 4, 2, 1, yel), v.fill(0, 1, 0, 4, 1, 0, dark.sl("top")), v.fill(0, 3, 0, 4, 3, 0, dark.sl())
    v.fill(3, 3, 1, 4, 3, 1, yel), v.headlight(3, 4, 0), v.fill(3, 4, 1, 4, 4, 1, yel)
    # convés, guarda-corpo e escada frontal
    v.fill(0, 6, 0, 4, 6, 8, dark.sl())
    v.fill(0, 5, 1, 2, 5, 8, yel), v.fill(3, 5, 1, 4, 5, 1, yel), v.fill(3, 5, 8, 4, 5, 8, yel)
    v.fill(3, 5, 2, 4, 5, 7, yel.sl("top"))
    v.fill(0, 7, 0, 4, 7, 0, BARS), v.fill(4, 7, 1, 4, 7, 8, BARS)
    for y in range(3, 7):
        v.put(3, y, 0, st("create:andesite_ladder", facing="north"), False)
    v.put(3, 2, 0, yel, False), v.clear(3, 7, 0, 3, 7, 0, False), v.fill(4, 3, 0, 4, 6, 0, BARS, False)
    v.put(3, 4, 0, st("create:andesite_ladder", facing="north"), False)
    v.put(4, 2, 0, yel)
    # cabine à esquerda
    v.fill(-4, 6, 2, -1, 6, 6, dark, False)
    v.fill(-4, 7, 2, -1, 9, 6, yel, False)
    v.clear(-3, 7, 3, -2, 8, 5, False)
    v.fill(-3, 8, 2, -2, 8, 2, "minecraft:glass", False), v.fill(-4, 8, 3, -4, 8, 5, "minecraft:glass", False)
    v.put(-1, 8, 5, "minecraft:glass", False), v.fill(-3, 8, 6, -2, 8, 6, "minecraft:glass", False)
    v.door(-1, 7, 4, "createdeco:zinc_door", "east")
    v.fill(-4, 10, 1, -1, 10, 6, dark.sl(), False)
    v.seat(-3, 7, 5, "black"), v.seat(-2, 7, 5, "black")
    v.eq(-3, 7, 3, "simulated:steering_wheel", facing="south", on_floor="true")
    v.eq(-2, 7, 3, "simulated:throttle_lever", face="floor", facing="north")
    v.put(-3, 10, 1, "create:rose_quartz_lamp", False)
    # filtros, escapes e tanque à direita
    v.fill(2, 7, 4, 3, 7, 5, st("create:fluid_tank", bottom=True, top=False), False), v.fill(2, 8, 4, 3, 8, 5, st("create:fluid_tank", bottom=False, top=True), False)
    v.fill(3, 7, 7, 3, 9, 7, "minecraft:polished_basalt", False), v.fill(1, 7, 7, 1, 9, 7, "minecraft:polished_basalt", False)
    v.eq(0, 3, 4, "simulated:yellow_portable_engine", facing="south"), v.eq(1, 3, 4, "simulated:yellow_portable_engine", facing="south")
    v.eq(-1, 3, 6, "simulated:physics_assembler", face="floor", facing="north")
    # caçamba basculante com cobertura da cabine
    outer = [(0.5, 11), (0.5, 12), (9.5, 12), (21.5, 11), (23, 7.4), (18, 5.5), (10, 5), (8.6, 11)]
    inner = [(10, 13), (11, 6.5), (17.6, 6.7), (24, 8.6), (24, 13)]

    def bed(X, Y, Z):
        z, y = np.broadcast_arrays(Z, Y)
        a = np.abs(X)
        return poly_in(outer, z, y) & (a <= 5.5) & ~(poly_in(inner, z, y) & (a <= 4.5))
    v.loft(bed, (6, 5, 12, 0, 23), lambda x, y, z: dark if abs(x) == 5 and z in (12, 15, 18) else yel, hollow=False)
    for z in (12, 15, 18):
        v.fill(6, 6, z, 6, 10, z, dark)
        v.put(6, 11, z, dark.sl())
    v.fill(1, 4, 11, 1, 5, 12, frame)
    v.fill(1, 4, 18, 1, 5, 19, frame)                             # dobradiça
    v.fill(2, 3, 11, 2, 5, 11, "minecraft:quartz_pillar")         # cilindros
    v.put(2, 2, 11, frame)
    # carga
    for x, z, n in ((0, 14, 2), (1, 14, 1), (-1, 15, 2), (0, 15, 2), (2, 15, 1), (-2, 13, 1), (0, 13, 1), (1, 16, 1), (-1, 16, 1), (0, 16, 1), (-1, 14, 1), (1, 15, 2), (-2, 15, 1), (1, 13, 1), (-1, 13, 1)):
        for i in range(n):
            v.put(x, 7 + i, z, ("minecraft:cobblestone", "create:asurine", "minecraft:andesite")[(x + z + i) % 3], False, keep=True)
    v.put(4, 4, 20, RED_LAMP), v.fill(2, 3, 20, 4, 3, 20, frame), v.fill(0, 3, 20, 1, 3, 20, frame)
    v.floors = [("Convés e cabine", 5, 8, 7)]
    land_text(v, "quatro pneus monstruosos", mass="A carga de pedra é só amostra visual e pesa 2 por bloco. Testar vazio primeiro.",
              extra="A caçamba é fixa nesta planta. Para bascular, instalar um mechanical_bearing na dobradiça traseira e colar a caçamba à parte.",
              control="Dois operadores: piloto à esquerda, fiscal no convés.",
              fuel="O tanque de fluido do convés é reserva. Só alimenta motor do TFMG se o jogador fizer a troca.")
    v.part(0, 4, 19, "create:mechanical_bearing", 1, "eixo leste-oeste", "opcional, na dobradiça, para caçamba móvel")
    return v
