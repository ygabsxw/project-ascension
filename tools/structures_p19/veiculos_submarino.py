"""Submarinos da fase 19: submersível de dois lugares e cargueiro submerso (Create Deep Seas)."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import V, curve, painted, plastic, vehicle

IE = "immersiveengineering:sheetmetal_colored_"
BARS, LAMP = "minecraft:iron_bars", "create:rose_quartz_lamp"


def dive_text(v, craft, drive, control, extra="", mass="", safety="", pend=""):
    v.text = {
        "Montagem": "1) Imprimir em doca seca. 2) Ligar ballast_vent, pump_controller e ballast_tank com fluid_pipe. 3) Trocar os marcadores. "
                    "4) Colar casco e equipamento com Super Glue numa seleção só. 5) Acionar o physics_assembler e só então alagar a doca. "
                    "Ferramentas: Super Glue, Wrench, Pressure Goggles. " + extra,
        "Massa/equilíbrio": craft + " O número de tanques precisa crescer com a massa. Comparar a força de lastro no Goggles. " + mass,
        "Propulsão": drive, "Controle": control,
        "Combustível/energia": "Tudo vazio. O electrolyzer pede água e FE, ou eixo com o módulo instalado. O oxygene_diffuser pede oxigênio e sinal de redstone.",
        "Segurança": safety or "Primeira descida a 10 blocos, com a escotilha voltada para a superfície e traje de mergulho. Ler o barometer e subir quando a margem cair.",
        "Desmontagem": "Emergir, esvaziar o lastro, entrar na doca, secar e acionar o physics_assembler.",
        "Pendências": "Estanqueidade, profundidade máxima de cada bloco, lastro e oxigênio não foram testados no jogo. " + pend,
    }


@vehicle("p19_vehicle_micro_submersible", validation="visual", title="Submersível de observação", category="submarino", era=5, organization="Abyssal Research",
         function="Mergulho de pesquisa para dois, com bolha frontal e lastro lateral")
def micro_submersible():
    v = V(8, 14, 20)
    yel, blk = "mekanismadditions:yellow_plastic", IE + "black"
    dark = painted("black")
    r = curve((3, .4), (4, 1.75), (5.6, 2.6), (10, 2.6), (14, 1.1))

    def pod(X, Y, Z):
        return (np.hypot(X, Y - 4.5) <= r(Z)) & (Z >= 3) & (Z <= 14)

    def skin(x, y, z):
        return "minecraft:glass" if z < 6 and y > 2 else blk if z in (6, 11) or z < 6 else yel
    v.loft(pod, (3, 1, 7, 3, 13), skin, smooth=False)
    v.clear(0, 3, 5, 1, 5, 11), v.fill(0, 2, 5, 1, 2, 11, blk), v.fill(0, 3, 12, 1, 5, 12, yel)
    # escotilha com braçola
    v.fill(-1, 7, 8, 1, 7, 10, yel, False), v.put(0, 7, 9, AIR), v.put(0, 6, 9, AIR)
    v.put(0, 8, 9, k.trapdoor("minecraft:dark_oak_trapdoor", "north"))
    v.put(0, 8, 10, blk), v.put(0, 8, 8, dark.sl())
    v.put(0, 6, 10, yel)
    for y in (3, 4, 5, 6, 7):
        v.put(0, y, 9, k.S("minecraft:ladder", facing="north", waterlogged=False)), v.put(0, y, 10, blk)
    # esquis e estrutura externa
    v.fill(3, 0, 3, 3, 0, 13, "create:industrial_iron_block"), v.put(3, 0, 2, dark.st("south")), v.put(3, 0, 14, dark.st("north"))
    for z in (6, 11):
        v.fill(3, 1, z, 3, 2, z, "create:industrial_iron_block"), v.put(2, 1, z, "create:industrial_iron_block")
    # lastro lateral em carenagem
    v.fill(3, 3, 6, 4, 5, 11, yel), v.fill(4, 3, 6, 4, 5, 6, dark.st("south", "bottom")), v.fill(4, 5, 7, 4, 5, 10, painted("yellow").st("west"))
    v.fill(4, 3, 7, 4, 3, 10, painted("yellow").st("west", "top")), v.put(4, 3, 6, dark.st("south", "top")), v.put(4, 4, 6, blk)
    for z in (7, 8, 9, 10):
        v.eq(3, 3, z, "create_submarine:ballast_tank", True, bottom="true", top="false")
        v.eq(3, 4, z, "create_submarine:ballast_tank", True, bottom="false", top="true")
    # propulsão: hélice central com duto e duas laterais
    v.eq(0, 4, 14, "create_submarine:submarine_propeller", facing="south", reversed="false")
    for x, y in ((0, 2), (0, 6), (2, 4)):
        v.fill(x, y, 13, x, y, 15, dark)
    for y in (3, 5):
        v.put(1, y, 13, dark), v.put(2, y, 14, dark), v.put(1, 2 if y == 3 else 6, 14, dark)
        v.put(2, y, 13, dark, keep=True)
    v.eq(4, 4, 12, "create_submarine:submarine_propeller", True, facing="south", reversed="false"), v.put(4, 4, 11, blk), v.put(3, 4, 12, blk)
    v.fill(0, 7, 13, 0, 8, 14, painted("yellow")), v.put(0, 7, 12, painted("yellow").st("south"))
    # luzes e braços de coleta
    v.fill(0, 7, 6, 2, 7, 6, blk), v.put(2, 7, 5, "minecraft:sea_lantern"), v.put(0, 7, 7, blk)
    v.put(2, 1, 5, "create:industrial_iron_block"), v.put(2, 1, 4, st("create:piston_extension_pole", facing="north")), v.put(2, 1, 3, st("create:piston_extension_pole", facing="north"))
    v.eq(2, 1, 2, "create:sticker", True, facing="north")
    v.put(0, 1, 5, "create:andesite_casing"), v.put(1, 1, 5, "create:andesite_casing"), v.put(0, 1, 4, "minecraft:sea_lantern")
    v.fill(0, 1, 6, 1, 1, 6, blk)
    # posto e vida a bordo
    v.eq(-1, 3, 5, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(1, 3, 5, "simulated:throttle_lever", face="floor", facing="north")
    v.seat(1, 3, 7, "yellow", True)
    v.eq(0, 3, 5, "create_submarine:sonar", face="floor", facing="south"), v.eq(1, 3, 10, "create_submarine:barometer", facing="north")
    v.eq(-1, 3, 10, "create_submarine:electrolyzer", facing="north"), v.eq(1, 3, 11, "create_submarine:oxygene_diffuser"), v.eq(-1, 3, 11, "create_submarine:iron_pressurizer")
    v.eq(0, 3, 11, "create_submarine:pump_controller", facing="east"), v.eq(0, 2, 11, "create_submarine:ballast_vent")
    v.eq(1, 3, 8, "simulated:physics_assembler", face="floor", facing="north")
    v.mark(-1, 3, 8, "create_submarine:command_sub", 1, "tela para o oeste, voltada ao piloto", "computador de bordo, com receita própria")
    v.floors = [("Cabine", 2, 5, 4)]
    dive_text(v, "Dezesseis tanques de lastro nas laterais.",
              "Três submarine_propeller, uma central com duto e duas laterais. Precisam de rotação por eixo ou motor do jogador.",
              "steering_wheel e throttle_lever na bolha. O computador de bordo ajusta profundidade quando ballast_vent e pump_controller estão ligados.",
              mass="Pilotos à frente e eletrólise atrás equilibram o casco.",
              extra="Abrir a escotilha só na superfície. Se a bolha de vidro limitar a profundidade, usar o iron_pressurizer.",
              pend="A bolha não tem comporta: sair debaixo d'água exige alagar a cabine.")
    v.part(3, 2, 8, "create:fluid_pipe", 8, "do ballast_vent aos dois lados, sob o piso", "rede de lastro")
    return v


@vehicle("p19_vehicle_cargo_submarine", validation="visual", title="Submarino cargueiro", category="submarino", era=7, organization="Abyssal Research",
         function="Abastecimento de bases submersas com porão central e escotilhas largas")
def cargo_submarine():
    v = V(12, 26, 62)
    blk, red, wht = plastic("gray"), plastic("red"), plastic("white")
    dark, gray = painted("black"), painted("gray")
    w = curve((2, .8), (5, 3.6), (10, 5.5), (40, 5.5), (54, .9))
    cy = 6.5
    h = curve((2, .8), (5, 3.4), (10, 5.5), (40, 5.5), (54, .9))
    flat = 11.2                                                   # convés externo plano

    def hull(X, Y, Z):
        return ((X / w(Z)) ** 2 + ((Y - cy) / h(Z)) ** 2 <= 1) & (Y <= flat) & (Z >= 2) & (Z <= 54)
    v.loft(hull, (6, 1, 12, 2, 53), lambda x, y, z: red if y < 4 else wht if y == 4 else blk, tight=True, stair_cost=4)
    # piso único e anteparas
    for z in range(6, 48):
        for x in range(0, 5):
            if v.get(x, 3, z) == AIR and hull(x + .4, 3.5, z + .5):
                v.put(x, 3, z, "create:andesite_casing" if 25 <= z <= 39 else "create:industrial_iron_block")
    for z in (9, 17, 24, 40):
        for x in range(0, 6):
            for y in range(4, 11):
                if v.get(x, y, z) == AIR and hull(x + .4, y + .5, z + .5):
                    v.put(x, y, z, "create:industrial_iron_block")
        v.door(0, 4, z, "createdeco:industrial_iron_door", "north")
    # torre de comando com lemes horizontais
    def tower(X, Y, Z):
        a = np.clip((Z - 14) / 3.2, 0, 1)
        c_ = np.clip((23.5 - Z) / 4.2, 0, 1)
        return (np.abs(X) <= 1.55 * np.sqrt(np.minimum(a, c_)) + .02) & (Y >= 11) & (Y <= 16) & (Z >= 14 + (Y - 11) * .12) & (Z <= 23.5)
    v.loft(tower, (2, 11, 15, 14, 23), lambda x, y, z: dark if y == 15 else gray, stair_cost=20)
    v.clear(0, 12, 17, 0, 14, 20), v.fill(0, 15, 18, 0, 15, 20, AIR), v.fill(1, 15, 17, 1, 15, 21, dark), v.fill(0, 11, 17, 0, 11, 21, blk)
    v.put(1, 14, 16, "minecraft:glass"), v.put(0, 14, 16, "minecraft:glass"), v.put(0, 14, 15, "minecraft:glass")
    for x in (2, 3, 4, 5):
        v.fill(x, 13, 17 + (x > 3), x, 13, 19, gray.sl("top") if x < 5 else dark.sl("top"))
    v.fill(0, 16, 21, 0, 20, 21, "minecraft:polished_basalt"), v.put(0, 20, 20, "minecraft:tinted_glass"), v.fill(0, 16, 22, 0, 18, 22, BARS)
    v.put(0, 16, 16, "minecraft:sea_lantern")
    # escada da torre até a sala de controle
    for y in range(4, 16):
        v.put(0, y, 19, k.S("minecraft:ladder", facing="north", waterlogged=False)), v.put(0, y, 20, "create:industrial_iron_block")
    v.put(0, 15, 19, k.trapdoor("minecraft:dark_oak_trapdoor", "north", "top"))
    v.fill(0, 12, 18, 0, 14, 18, AIR), v.put(0, 11, 18, blk)
    # sala de controle
    v.eq(0, 4, 11, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(1, 4, 11, "simulated:throttle_lever", face="floor", facing="north")
    v.seat(0, 4, 12, "gray"), v.seat(2, 4, 12, "gray", True)
    v.eq(-2, 4, 11, "create_submarine:sonar", face="floor", facing="south"), v.eq(2, 4, 11, "create_submarine:barometer", facing="south")
    v.mark(-1, 4, 11, "create_submarine:command_sub", 1, "tela para o sul, voltada ao piloto", "computador de bordo")
    v.eq(3, 4, 14, "create_submarine:electrolyzer", facing="west"), v.eq(3, 4, 15, "create_submarine:oxygene_diffuser"), v.eq(-3, 4, 14, "create_submarine:iron_pressurizer")
    v.eq(-3, 4, 15, "create_submarine:industrial_alarm", facing="east", lit="false"), v.eq(3, 4, 13, "simulated:physics_assembler", face="floor", facing="north")
    # alojamento: quatro beliches, mesa e cozinha
    for x, s in ((4, 1), (-4, -1)):
        for y in (5, 7):
            v.put(x, y, 21, k.S("minecraft:cyan_bed", facing="south", part="foot", occupied=False), False), v.put(x, y, 22, k.S("minecraft:cyan_bed", facing="south", part="head", occupied=False), False)
        v.put(x, 4, 21, "minecraft:barrel", False), v.put(x, 4, 22, "minecraft:barrel", False)
        v.put(x, 6, 21, "minecraft:spruce_slab", False), v.put(x, 6, 22, "minecraft:spruce_slab", False)
    v.put(3, 4, 18, "minecraft:smoker", False), v.put(4, 4, 18, "minecraft:barrel", False), v.put(-3, 4, 18, "minecraft:spruce_slab", False), v.seat(-2, 4, 18, "cyan")
    # porão com escotilhas e carga presa nos bordos
    for z0 in (27, 34):
        v.fill(0, 11, z0 - 1, 2, 11, z0 + 4, dark), v.fill(0, 12, z0 - 1, 2, 12, z0 + 4, dark.sl())
        v.fill(0, 11, z0, 1, 11, z0 + 3, k.trapdoor("minecraft:iron_trapdoor", "north", "top")), v.fill(0, 12, z0, 1, 12, z0 + 3, AIR), v.fill(0, 10, z0, 1, 10, z0 + 3, AIR)
    for z in (26, 27, 30, 31, 34, 35, 38):
        v.fill(3, 4, z, 4, 5 + (z % 3 == 0), z, "minecraft:barrel" if z % 4 < 2 else "create:cardboard_block")
    v.eq(2, 4, 39, "create:portable_storage_interface", facing="north")
    v.fill(2, 9, 26, 2, 9, 39, "create:metal_girder")
    # praça de máquinas
    for z in (42, 44):
        v.eq(2, 4, z, "simulated:black_portable_engine", True, facing="south")
    v.eq(0, 3, 43, "create_submarine:ballast_vent"), v.eq(0, 3, 14, "create_submarine:ballast_vent")
    v.eq(1, 4, 45, "create_submarine:pump_controller", True, facing="north")
    # tanques de sela nos dois bordos
    def saddle(X, Y, Z):
        end = np.minimum(Z - 13, 41 - Z)
        q = 2.3 * np.sqrt(np.clip(end / 3, 0, 1))
        return (((np.abs(X) - 5.6) / 1.9) ** 2 + ((Y - 5.5) / np.maximum(q, .01)) ** 2 <= 1) & (end >= 0)
    v.loft(saddle, (8, 3, 8, 13, 40), lambda x, y, z: red if y < 4 else wht if y == 4 else blk, smooth=False, hollow=False, keep=True)
    for z in range(18, 36, 2):
        v.eq(6, 5, z, "create_submarine:ballast_tank", True, bottom="true", top="false"), v.eq(6, 6, z, "create_submarine:ballast_tank", True, bottom="false", top="true")
    # lemes de cauda em cruz e dois hélices compostos
    for i in range(5):
        v.fill(0, 8 + i, 46 + i // 2, 0, 8 + i, 50, dark if i == 4 else gray), v.fill(0, 5 - i, 46 + i // 2, 0, 5 - i, 50, dark if i == 4 else gray)
        v.fill(2 + i, 6, 45 + i // 2, 2 + i, 6, 49, dark if i == 4 else gray)
    v.fill(2, 5, 48, 3, 6, 50, gray)
    for x in (2, 3):
        for y in (5, 6):
            v.eq(x, y, 51, "create_submarine:submarine_propeller", True, facing="south", reversed="false")
    for z in (12, 21, 29, 36, 44):
        v.put(0, 10, z, "minecraft:sea_lantern") if v.get(0, 10, z) == AIR and v.get(0, 11, z) != AIR else None
        v.put(4, 8, z, "minecraft:sea_lantern", keep=True)
    v.fill(0, 5, 2, 0, 5, 2, "minecraft:sea_lantern"), v.fill(1, 5, 3, 1, 5, 3, "minecraft:sea_lantern")
    # embarque pela água: degraus no costado, sobre o tanque de sela, e na torre
    rung = st("create:andesite_ladder", facing="east")
    v.fill(4, 9, 20, 4, 10, 20, blk), v.put(5, 9, 20, rung), v.put(5, 10, 20, rung)
    v.fill(2, 11, 20, 2, 15, 20, rung)
    # corrimão do convés
    for z in list(range(9, 14)) + list(range(41, 45)):
        x = max((x for x in range(5) if v.get(x, 11, z) != AIR), default=None)
        if x is not None:
            v.put(x, 12, z, BARS)
    v.floors = [("Piso único", 3, 8, 6)]
    dive_text(v, "Trinta e seis tanques em dois bordos.",
              "Dois conjuntos de quatro submarine_propeller em quadrado, que se fundem em hélices grandes. Quatro portable_engine na popa fornecem rotação.",
              "Controle na proa com steering_wheel, throttle_lever, sonar e barometer. pump_controller na popa, comandados pelo computador de bordo.",
              mass="Distribuir a carga ao longo do porão. A carga impressa é amostra e pode sair.",
              extra="A torre tem escada até o alojamento. Vedar as escotilhas do porão com blocos cheios antes de mergulhar, pois alçapão não veda.",
              safety="Mergulho inicial sem carga e com porão vedado. Não abrir a escotilha da torre abaixo da superfície.",
              pend="Número de tanques e margem de pressão precisam de ajuste com a massa real.")
    v.part(5, 3, 26, "create:fluid_pipe", 40, "coletor longitudinal sob o piso, dos dois bordos", "rede de lastro")
    v.part(0, 11, 27, "create:industrial_iron_block", 16, "em cada retângulo de alçapões", "vedação para mergulho")
    return v
