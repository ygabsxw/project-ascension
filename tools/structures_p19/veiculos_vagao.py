"""Segunda leva de trilho da fase 19: manobreira, carro-leito, prancha, vagão tremonha e metrô."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import painted, vehicle, wood
from structures_p19.veiculos_trilho import BARS, FRAME, LAMP, base, rail_text

GLASS, PANE = "minecraft:glass", "minecraft:glass_pane"
TOWED = "Rebocado por locomotiva do Create."


def stripes(v, z, d, y=2):
    """Faixa de alerta na testeira do estrado."""
    for x in range(-2, 3):
        v.put(x, y, z, painted("yellow" if (x + d) % 2 else "black"), False)


@vehicle("p19_vehicle_shunter", validation="visual", title="Locomotiva manobreira", category="ferrovia", era=5, organization="Ascension Industries",
         function="Manobra de vagões em pátio e porto, com visão para os dois lados")
def shunter():
    v = base(2, 15, (5, 12), bogey="create:small_bogey")
    blu, dark, yel = painted("blue"), painted("gray"), painted("yellow")
    stripes(v, 2, 0), stripes(v, 15, 1)
    v.fill(2, 2, 3, 2, 2, 14, dark)
    v.fill(1, 1, 8, 2, 1, 9, dark)                                # tanque entre os truques
    # capô frontal longo e capô traseiro curto
    v.body([(3, 3), (3, 5.5), (3.6, 6), (8, 6), (8, 3)], lambda Y, Z: np.where(Y > 5.5, 1.0, 1.5), blu, max_hw=1.5)
    v.body([(12, 3), (12, 5), (14.4, 5), (15, 4.5), (15, 3)], 1.5, blu)
    v.fill(0, 3, 3, 1, 4, 3, "create:andesite_bars"), v.put(0, 5, 3, blu)
    for z in (4, 5, 6):
        v.put(1, 4, z, "railways:locometal_vent"), v.put(1, 3, z, blu)
    v.headlight(1, 4, 2), v.headlight(1, 4, 15, "south")
    v.fill(0, 6, 5, 0, 7, 5, "minecraft:polished_basalt")
    # cabine central com vidro em volta
    v.fill(0, 3, 8, 2, 7, 11, blu), v.clear(0, 4, 9, 1, 7, 10), v.fill(0, 3, 9, 1, 3, 10, "minecraft:spruce_planks")
    for z in (8, 11):
        v.fill(0, 6, z, 1, 7, z, GLASS), v.put(2, 7, z, yel), v.put(2, 6, z, yel)
    v.put(2, 6, 9, GLASS), v.put(2, 7, 9, GLASS), v.put(2, 7, 10, yel)
    v.door(2, 4, 10, "createdeco:zinc_door", "east", sym=True), v.put(2, 6, 10, yel)
    v.fill(0, 8, 8, 2, 8, 11, dark.sl()), v.fill(0, 8, 7, 2, 8, 7, dark.sl()), v.fill(0, 8, 12, 2, 8, 12, dark.sl())
    v.put(1, 8, 9, LAMP, False)
    # passarela e guarda-corpo
    v.fill(2, 3, 3, 2, 3, 7, dark.sl()), v.fill(2, 3, 12, 2, 3, 14, dark.sl())
    for z in (3, 5, 7, 12, 14):
        v.put(2, 4, z, BARS)
    v.fill(2, 4, 3, 2, 4, 7, BARS), v.fill(2, 4, 12, 2, 4, 14, BARS)
    for z in (4, 10, 13):
        v.put(3, 2, z, st("bellsandwhistles:andesite_bogie_steps", facing="east"))
    v.eq(-1, 4, 9, "create:controls", facing="north", open="false"), v.eq(1, 4, 9, "create:contraption_controls", facing="south", open="false", virtual="false")
    v.seat(-1, 4, 10, "blue"), v.eq(0, 4, 5, "tfmg:steel_fluid_tank", bottom="true", top="true")
    v.eq(0, 6, 7, "create:steam_whistle", facing="north", size="small", wall="false")
    v.floors = [("Cabine", 3, 7, 5)]
    rail_text(v, "um small_bogey em cada marcador", "Trem do Create com um condutor. Curta para caber em desvio, mesma altura de engate dos vagões.",
              control="Um posto de create:controls. O trem do Create aceita marcha a ré, por isso basta um posto. contraption_controls aciona portas e luz.",
              fuel="Combustível de fornalha em baú a bordo dá bônus de velocidade. O tanque TFMG do capô sai vazio e é cenográfico.",
              brake="Manobrar devagar e com a via do pátio livre.")
    return v


@vehicle("p19_vehicle_sleeper_car", validation="visual", title="Carro-leito", category="ferrovia", era=5,
         function="Viagem noturna com quatro cabines de duas camas, lavatório e corredor lateral")
def sleeper_car():
    v = base(2, 27, (6, 23))
    nav, crm, gry = painted("blue"), wood("birch"), painted("gray")
    v.fill(2, 2, 3, 2, 2, 26, painted("black")), v.fill(0, 3, 2, 2, 3, 27, "minecraft:dark_oak_planks"), v.fill(2, 3, 2, 2, 3, 27, nav)
    v.fill(2, 4, 2, 2, 7, 27, nav), v.fill(0, 4, 2, 1, 7, 2, nav), v.fill(0, 4, 27, 1, 7, 27, nav)
    v.fill(2, 7, 2, 2, 7, 27, crm)
    v.swap(0, 7, 2, 1, 7, 2, crm), v.swap(0, 7, 27, 1, 7, 27, crm)
    for z in (2, 27):
        v.door(0, 4, z, "minecraft:dark_oak_door", "north" if z == 2 else "south"), v.put(1, 6, z, PANE), v.put(2, 4, z, nav), v.put(0, 6, z, nav)
    # teto em arco com lanternim
    def roof(X, Y, Z):
        end = np.minimum(Z - 2, 28 - Z)
        return (Y >= 8) & (np.hypot(X, (Y - 5.4) * .9) <= 3.8) & (end >= 0) & (Y <= 8.6 + end * .5)
    v.loft(roof, (3, 8, 9, 2, 27), gry, hollow=False)
    for z in (6, 11, 16, 21):
        v.fill(0, 9, z, 0, 9, z + 1, gry), v.fill(0, 10, z, 0, 10, z + 1, gry.sl())
    # cabines: divisórias a leste, corredor a oeste
    walls = (4, 9, 14, 19, 24)
    for z in walls:
        v.fill(0, 4, z, 1, 7, z, crm, False)
    for z in range(4, 25):
        if z not in walls:
            v.fill(0, 4, z, 0, 7, z, crm, False)
    for i, z0 in enumerate(walls[:-1]):
        v.put(0, 4, z0 + 2, AIR, False), v.put(0, 5, z0 + 2, AIR, False)
        v.door(0, 4, z0 + 1, "minecraft:birch_door", "west"), v.put(0, 4, z0 + 2, crm, False), v.put(0, 5, z0 + 2, crm, False)
        # beliche: cama de baixo azul, cama de cima branca
        v.put(1, 4, z0 + 3, k.S("minecraft:light_blue_bed", facing="south", part="foot", occupied=False), False)
        v.put(1, 4, z0 + 4, k.S("minecraft:light_blue_bed", facing="south", part="head", occupied=False), False)
        v.put(1, 7, z0 + 2, "minecraft:barrel", False)            # bagageiro no alto
        v.put(1, 7, z0 + 1, k.lantern(True), False)
        v.put(2, 5, z0 + 2, PANE, False), v.put(2, 5, z0 + 3, PANE, False), v.put(2, 6, z0 + 2, PANE, False), v.put(2, 6, z0 + 3, PANE, False)
        v.put(1, 6, z0 + 3, k.S("minecraft:white_bed", facing="south", part="foot", occupied=False), False)
        v.put(1, 6, z0 + 4, k.S("minecraft:white_bed", facing="south", part="head", occupied=False), False)
        v.put(-1, 7, z0 + 2, st("minecraft:redstone_lamp", lit=False), False)
    for z in range(4, 26):
        if z % 4 != 0:
            v.put(-2, 5, z, PANE, False), v.put(-2, 6, z, PANE, False)
    for z in range(3, 27):                                       # friso dourado
        v.put(2, 4, z, painted("light_blue"))
    v.fill(-1, 4, 3, -1, 4, 26, "minecraft:blue_carpet", False)
    # lavatório e copa nas pontas
    v.eq(1, 4, 26, "minecraft:cauldron"), v.eq(1, 4, 25, "minecraft:smoker", facing="west", lit="false"), v.put(1, 4, 3, "minecraft:barrel", False), v.put(1, 5, 3, "minecraft:barrel", False)
    v.fill(1, 1, 12, 2, 1, 13, "minecraft:gray_concrete"), v.fill(1, 1, 15, 2, 1, 17, gry)
    for z in (3, 26):
        v.put(3, 2, z, st("bellsandwhistles:brass_bogie_steps", facing="east"))
    v.put(1, 5, 28, LAMP)
    v.floors = [("Cabines e corredor", 3, 7, 5)]
    rail_text(v, "um small_bogey em cada marcador", TOWED, extra="Usar a cama só com o trem parado e desmontado, pois blocos de contraption não aceitam dormir.",
              mass="Cabines a leste e corredor a oeste. Isso não muda o andar do trem.")
    return v


@vehicle("p19_vehicle_flat_wagon", validation="visual", title="Vagão prancha", category="ferrovia", era=4, organization="Ascension Industries",
         function="Transporte de vigas, tubos, veículos e módulos")
def flat_wagon():
    v = base(2, 23, (5, 20))
    red, dark = painted("red"), painted("gray")
    v.fill(2, 2, 2, 2, 2, 23, red)
    v.fill(0, 3, 2, 2, 3, 23, "minecraft:spruce_slab"), v.fill(0, 2, 3, 1, 2, 22, "create:industrial_iron_block")
    # viga barriga de peixe entre os truques
    v.body([(8, 2), (9.5, 1), (16.5, 1), (18, 2)], 1.5, red, hollow=False)
    for z in (2, 8, 13, 18, 23):                                  # fueiros
        v.put(2, 3, z, red), v.fill(2, 4, z, 2, 5, z, "create:metal_girder")
    # carga: tubos em pirâmide e caixa de máquina
    for x, y in ((-1, 3), (0, 3), (1, 3), (0, 4)):
        for z in range(4, 12):
            v.put(x, y, z, k.S("minecraft:stripped_spruce_log", axis="z"), False)
    v.fill(0, 3, 14, 1, 3, 20, "minecraft:spruce_planks"), v.fill(0, 4, 15, 1, 5, 19, "create:industrial_iron_block"), v.fill(0, 6, 15, 1, 6, 19, painted("orange").sl())
    v.fill(0, 4, 17, 1, 5, 17, painted("orange")), v.put(1, 4, 14, BARS), v.put(1, 4, 20, BARS)
    for z in (6, 10):
        v.put(0, 5, z, "minecraft:spruce_slab"), v.put(1, 4, z, "minecraft:spruce_slab")
    # testeiras e volante de freio
    v.fill(0, 4, 2, 1, 4, 2, BARS), v.fill(0, 4, 23, 1, 4, 23, BARS)
    v.eq(0, 4, 12, "create:portable_storage_interface", facing="up"), v.put(0, 3, 12, "create:andesite_casing")
    v.eq(2, 4, 3, "create:hand_crank", facing="up"), v.put(2, 3, 3, red, False)
    v.floors = [("Plataforma", 3, 6, 4)]
    rail_text(v, "um small_bogey em cada marcador", TOWED, extra="As toras e a caixa de máquina são carga de amostra. Retirar antes de carregar outra coisa.",
              mass="Carga comprida centralizada entre os truques.", brake="Fueiros dos dois lados seguram a carga. Altura livre da carga: até y=9.")
    return v


@vehicle("p19_vehicle_hopper_wagon", validation="visual", title="Vagão tremonha", category="ferrovia", era=5, organization="Ascension Industries",
         function="Transporte de minério e carvão a granel com descarga inferior")
def hopper_wagon():
    v = base(2, 21, (5, 18))
    brn, dark = painted("brown"), painted("gray")
    v.fill(2, 2, 3, 2, 2, 20, brn), v.fill(0, 2, 7, 1, 2, 16, AIR), v.fill(0, 2, 11, 1, 2, 12, "create:industrial_iron_block")
    # caixa aberta em V: testeiras inclinadas e dois funis entre os truques
    def tub(X, Y, Z):
        a, b_ = 3 + np.clip(6 - Y, 0, 4) * 1.1, 21 - np.clip(6 - Y, 0, 4) * 1.1
        hw = np.where(Y >= 5, 2.5, np.maximum(2.5 - (5 - Y) * .4, 1.5))
        return (np.abs(X) <= hw) & (Z >= a) & (Z <= b_) & (Y >= 3) & (Y <= 8)
    v.loft(tub, (3, 3, 7, 2, 21), brn, hollow=False)
    v.fill(0, 5, 5, 1, 7, 18, AIR), v.fill(0, 4, 7, 1, 4, 16, AIR), v.fill(0, 6, 4, 1, 7, 19, AIR)
    # crista entre os dois funis
    v.fill(0, 4, 11, 1, 4, 12, brn), v.fill(0, 5, 11, 1, 5, 11, brn.st("south")), v.fill(0, 5, 12, 1, 5, 12, brn.st("north"))
    v.fill(0, 3, 7, 1, 3, 16, brn)
    for z in (8, 9, 14, 15):                                      # bocas de descarga
        v.put(0, 3, z, AIR)
    for z in (8, 14):
        v.fill(0, 3, z, 0, 3, z + 1, k.S("minecraft:hopper", facing="down", enabled=True)), v.fill(1, 2, z - 1, 1, 2, z + 2, dark)
        v.fill(0, 2, z, 0, 2, z + 1, st("create:chute", facing="down", shape="normal"))
    # nervuras e borda
    for z in (4, 7, 10, 13, 16, 19):
        v.fill(3, 4, z, 3, 7, z, dark)
    v.fill(2, 8, 3, 2, 8, 20, dark.sl()), v.fill(0, 8, 3, 1, 8, 3, dark.sl()), v.fill(0, 8, 20, 1, 8, 20, dark.sl())
    # carga em monte
    def pile(X, Y, Z):
        z = np.minimum(np.abs(Z - 8), np.abs(Z - 16))
        return (Y <= 7.6 - z * .32 - np.abs(X) * .35) & (np.abs(X) <= 1.5) & (Z >= 4) & (Z <= 20) & (Y >= 4)
    v.loft(pile, (1, 4, 7, 4, 19), lambda x, y, z: "minecraft:black_concrete_powder" if (x * 7 + y * 5 + z * 3) % 4 else "minecraft:gravel", hollow=False, smooth=False, keep=True)
    # pontas: passadiço, escadas e freio
    for z, f, d in ((2, "north", -1), (21, "south", 1)):
        v.fill(0, 3, z, 2, 3, z, dark.sl()), v.fill(2, 3, z, 2, 7, z, st("create:andesite_ladder", facing=f)), v.put(2, 7, z - d, brn), v.fill(2, 4, z - d, 2, 6, z - d, brn)
        v.fill(2, 3, z - d, 2, 3, z - d, brn)
    v.eq(1, 4, 21, "create:hand_crank", facing="up"), v.put(1, 3, 21, dark, False)
    v.eq(0, 1, 11, "create:portable_storage_interface", facing="down")
    v.fill(0, 1, 12, 0, 1, 12, "create:andesite_casing")
    v.floors = [("Funis", 3, 7, 5)]
    rail_text(v, "um small_bogey em cada marcador", TOWED,
              extra="A carga escura é amostra em pó de concreto e cascalho. Retirar antes de montar. Item a granel do Create viaja dentro de baú, barril ou vault: "
                    "acrescentar item_vault na caixa se quiser automação.",
              mass="Encher os dois funis por igual.",
              fuel="A descarga automática usa a portable_storage_interface inferior, que precisa de par na mesma altura do terminal.")
    v.part(0, 5, 8, "create:item_vault", 2, "eixo norte-sul", "opcional, no lugar da carga de amostra, para inventário do trem")
    return v


@vehicle("p19_vehicle_metro_unit", validation="visual", title="Unidade de metrô", category="ferrovia", era=6, organization="Aether Institute",
         function="Transporte urbano com seis portas, salão de pé e cabine nas duas pontas")
def metro_unit():
    v = base(2, 27, (6, 23), bogey="create:small_bogey")
    case, dark, cya, wht = painted("light_gray"), painted("black"), painted("cyan"), painted("white")
    v.fill(2, 2, 3, 2, 2, 26, dark), v.fill(0, 3, 2, 1, 3, 27, "minecraft:smooth_quartz"), v.fill(2, 3, 2, 2, 3, 27, case)
    # caixa com testeira arredondada e inclinada
    def shell(X, Y, Z):
        end = np.minimum(Z - 2, 28 - Z)
        hw = np.where(Y > 8.4, 2.0, 2.5)
        return (np.abs(X) <= hw) & (end >= np.clip(Y - 5.5, 0, 9) * .42) & (Y >= 3) & (Y <= 9)
    v.loft(shell, (3, 3, 8, 2, 27), lambda x, y, z: case if y in (3, 4) else cya if y == 7 else wht if y == 8 else case)
    v.clear(0, 4, 3, 1, 7, 26), v.fill(0, 3, 3, 1, 3, 26, "minecraft:smooth_quartz")
    # testeiras: para-brisa grande, máscara preta e luzes
    for z, d, f in ((2, 1, "north"), (27, -1, "south")):
        v.fill(0, 4, z, 2, 4, z, cya), v.fill(0, 3, z, 2, 3, z, dark), v.fill(0, 5, z, 1, 6, z, GLASS), v.fill(2, 5, z, 2, 6, z, dark), v.fill(2, 5, z + d, 2, 6, z + d, GLASS)
        v.fill(0, 7, z, 2, 7, z, AIR), v.fill(0, 7, z, 1, 7, z, dark.st({"north": "south", "south": "north"}[f])), v.put(2, 7, z, dark.st({"north": "south", "south": "north"}[f]))
        v.headlight(2, 4, z - d, f)
        # divisória da cabine
        w = z + 4 * d
        v.fill(1, 4, w, 1, 7, w, case), v.put(0, 6, w, case), v.put(0, 7, w, case), v.door(0, 4, w, "createdeco:zinc_door", "north")
        v.eq(-1, 4, z + d, "create:controls", facing=f, open="false"), v.seat(-1, 4, z + 2 * d, "cyan")
        v.put(1, 4, z + d, "create:andesite_casing", False), v.put(1, 4, z + 2 * d, "minecraft:barrel", False)
    # três pares de portas por lado e janelas entre elas
    doors = (8, 14, 20)
    for z in doors:
        for dz, h in ((0, "left"), (1, "right")):
            v.fill(2, 4, z + dz, 2, 5, z + dz, AIR)
            v.door(2, 4, z + dz, "railways:white_sliding_locometal_door", "east", h, sym=True), v.put(2, 6, z + dz, cya)
    for z in (10, 11, 12, 13, 16, 17, 18, 19):
        v.put(2, 5, z, GLASS), v.put(2, 6, z, GLASS)
    for z in (7, 22):
        v.put(2, 5, z, GLASS), v.put(2, 6, z, GLASS)
    # salão: bancos longitudinais, balaústres e luz contínua
    for z in (10, 11, 12, 16, 17, 18):
        v.seat(1, 4, z, "cyan", True)
    for z in (9, 15, 20):
        v.fill(0, 4, z, 0, 7, z, "minecraft:iron_bars")
    v.fill(0, 8, 7, 0, 8, 22, "minecraft:sea_lantern")
    for z in (8, 10, 12, 14, 16, 18, 20, 22):
        v.put(0, 8, z, wht)
    # climatização e saias
    for z in (9, 18):
        v.fill(0, 9, z, 1, 9, z + 2, painted("gray").sl()), v.put(0, 9, z + 1, painted("gray"))
    v.fill(2, 1, 10, 2, 1, 19, dark), v.fill(1, 1, 11, 1, 1, 18, painted("gray"))
    v.eq(1, 4, 7, "create:contraption_controls", facing="south", open="false", virtual="false")
    v.floors = [("Salão e cabines", 3, 8, 5)]
    rail_text(v, "um small_bogey em cada marcador",
              "Unidade do Create com posto nas duas pontas. Duas unidades acopladas formam composição.",
              extra="Portas alinhadas a plataformas com piso em y=4, um bloco e meio acima do estrado.",
              control="create:controls nas duas cabines. Schedule recomendado, com porta automática pelas portas deslizantes do Steam and Rails.",
              fuel="A tração do Create não gasta FE. Terceiro trilho e coletor são só cenário.",
              brake="Portas abertas em curva deixam vão com a plataforma.")
    return v
