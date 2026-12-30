"""Terceira leva de trilho da fase 19: automotriz aerodinâmica e carro limpa-neve."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import painted, vehicle
from structures_p19.veiculos_trilho import LAMP, base, rail_text
from structures_p19.veiculos_vagao import stripes

GLASS, PANE = "minecraft:glass", "minecraft:glass_pane"


@vehicle("p19_vehicle_railcar", validation="visual", title="Automotriz aerodinâmica", category="ferrovia", era=5, organization="Aether Institute",
         function="Ligação rápida entre cidades sem locomotiva, com posto de comando nas duas pontas")
def railcar():
    v = base(2, 25, (6, 21))
    grn, wht, gry, yel = painted("green"), painted("white"), painted("gray"), painted("yellow")
    v.fill(2, 2, 3, 2, 2, 24, grn)

    def end(Z):
        return np.minimum(Z - 2, 26 - Z)

    # casco em gota: pontas redondas na planta e inclinadas no perfil
    def shell(X, Y, Z):
        e = end(Z)
        w = 1.2 + 1.3 * np.sqrt(np.clip(1 - (1 - np.clip(e / 3, 0, 1)) ** 2, 0, 1))
        top = np.interp(e, (0, 1, 3, 5), (5.2, 6, 8.2, 8.9))
        return (np.abs(X) <= w - np.clip(Y - 8, 0, 1) * 1.2) & (Y >= 3) & (Y <= top) & (e >= 0)

    def paint(x, y, z):
        nose = z < 4 or z > 23
        return gry if y == 8 else yel if nose and y == 4 else grn if y < 5 or nose and y == 5 else wht
    v.loft(shell, (3, 3, 8, 2, 25), paint)
    v.fill(0, 3, 3, 1, 3, 24, "minecraft:spruce_planks")
    for a, b_ in ((3, 4), (24, 23)):                             # para-brisa em dois degraus
        v.fill(0, 6, a, 1, 6, a, GLASS), v.fill(0, 7, b_, 1, 7, b_, GLASS)
    for z in range(5, 23):                                       # janelas largas com montante fino
        if z not in (8, 13, 14, 19):
            v.put(2, 5, z, GLASS), v.put(2, 6, z, GLASS)
    for z in (8, 19):
        v.fill(2, 4, z, 2, 5, z, AIR), v.door(2, 4, z, "createdeco:zinc_door", "east", sym=True), v.put(2, 6, z, wht)
        v.put(3, 2, z, st("bellsandwhistles:andesite_bogie_steps", facing="east"))
    v.headlight(1, 4, 1), v.headlight(1, 4, 26, "south")
    # postos de comando
    for z, d, f in ((4, 1, "north"), (23, -1, "south")):
        v.eq(0, 4, z, "create:controls", facing=f, open="false"), v.seat(0, 4, z + d, "green")
    v.eq(1, 4, 5, "create:contraption_controls", facing="south", open="false", virtual="false"), v.put(-1, 4, 5, "minecraft:barrel", False)
    # salão: poltronas frente a frente com mesa
    for z in (10, 12, 15, 17):
        v.seat(1, 4, z, "green", True)
    for z in (11, 16):
        v.put(1, 4, z, k.trapdoor("minecraft:spruce_trapdoor", "north", "top"))
    v.put(1, 4, 21, "minecraft:barrel"), v.put(1, 4, 6, "minecraft:barrel", False)
    v.fill(0, 4, 7, 0, 4, 20, "minecraft:green_carpet")
    for z in (9, 14, 18):
        v.put(0, 7, z, k.lantern(True))
    # radiador, escape e apito no teto; motor sob o piso
    v.fill(0, 9, 11, 1, 9, 16, gry.sl()), v.fill(0, 9, 12, 0, 9, 12, "factory_blocks:fan"), v.fill(0, 9, 15, 0, 9, 15, "factory_blocks:fan")
    v.put(1, 9, 18, "minecraft:polished_basalt", False), v.eq(0, 9, 7, "create:steam_whistle", facing="north", size="small", wall="false")
    v.fill(1, 1, 10, 1, 1, 17, "create:industrial_iron_block"), v.fill(2, 1, 10, 2, 1, 17, gry)
    v.fill(2, 1, 12, 2, 1, 15, "railways:locometal_vent")
    v.floors = [("Salão e postos", 3, 8, 5)]
    rail_text(v, "um small_bogey em cada marcador", "Trem do Create de um carro só, com um condutor. Dispensa locomotiva e não precisa virar no fim da linha.",
              control="create:controls nas duas pontas. Usar o da frente no sentido da viagem. Aceita Schedule.",
              fuel="Combustível de fornalha em baú ou barril a bordo dá bônus de velocidade. Motor, radiador e escape são cenográficos.",
              brake="Oito poltronas no salão e um assento em cada posto. Portas laterais pedem plataforma baixa.")
    return v


@vehicle("p19_vehicle_snowplow", validation="visual", title="Carro limpa-neve", category="ferrovia", era=4, organization="Ascension Industries",
         function="Abertura de linha em bioma nevado, empurrado por locomotiva, com mirante para o vigia")
def snowplow():
    v = base(6, 20, (10, 17))
    yel, brn, gry = painted("yellow"), painted("brown"), painted("gray")
    v.fill(0, 2, 5, 1, 2, 5, AIR)                                # a ponta da lâmina não leva engate
    for z in range(5):
        v.put(0, 0, z, st("create:track", shape="zo", turn=False))
    v.fill(2, 2, 7, 2, 2, 19, brn), stripes(v, 20, 0)

    # lâmina em cunha a 45°: corta embaixo e joga a neve para os lados
    for x in range(3):
        v.fill(x, 1, x, x, 1, 6, gry)
        for y in range(2, 7):
            m, z = painted("black") if y == 4 else yel, x + y - 2
            v.put(x, y, z, m.st("south", shape="outer_right" if x else "straight"))
            if z < 6:
                v.fill(x, y, z + 1, x, y, 6, m)
    v.eq(1, 1, 0, "create:mechanical_plough", True, facing="north"), v.eq(2, 1, 1, "create:mechanical_plough", True, facing="north")

    # casa do vigia com teto arqueado
    v.fill(2, 3, 7, 2, 6, 20, brn), v.fill(0, 4, 7, 1, 6, 7, brn), v.fill(0, 4, 20, 1, 6, 20, brn)
    v.fill(0, 3, 7, 1, 3, 20, "minecraft:spruce_planks")

    def roof(X, Y, Z):
        return (np.abs(X) <= 3.3 - (Y - 7) * 1.3) & (Y >= 7) & (Y <= 8) & (Z >= 7) & (Z <= 21)
    v.loft(roof, (3, 7, 7, 7, 20), gry, hollow=False)
    # mirante sobre a lâmina
    v.fill(0, 7, 7, 2, 8, 12, brn), v.clear(0, 7, 8, 1, 8, 11), v.put(0, 7, 12, AIR)
    v.fill(0, 7, 7, 1, 8, 7, GLASS), v.fill(2, 7, 8, 2, 8, 11, GLASS), v.fill(0, 8, 12, 1, 8, 12, GLASS)
    v.fill(0, 9, 6, 2, 9, 12, gry.sl())
    v.fill(0, 4, 8, 1, 4, 10, "create:andesite_casing"), v.fill(0, 5, 8, 1, 5, 10, "minecraft:spruce_planks")
    v.put(0, 5, 11, k.stair("minecraft:spruce_stairs", "north")), v.put(0, 4, 11, "minecraft:spruce_planks")
    v.put(0, 4, 12, k.stair("minecraft:spruce_stairs", "north"))
    v.put(1, 4, 11, "minecraft:barrel"), v.put(1, 5, 11, "minecraft:barrel")
    v.eq(0, 6, 8, "create:controls", facing="north", open="false"), v.seat(0, 6, 9, "yellow")
    v.eq(1, 6, 8, "create:contraption_controls", facing="south", open="false", virtual="false"), v.seat(-1, 6, 9, "yellow")
    v.headlight(2, 8, 6)
    # sala de apoio: fogareiro com chaminé, areia, banco e ferramentas
    v.eq(1, 4, 13, "minecraft:furnace", facing="west", lit="false"), v.fill(1, 5, 13, 1, 9, 13, "minecraft:polished_basalt", False)
    v.fill(-1, 4, 13, -1, 4, 14, "minecraft:barrel", False), v.put(-1, 5, 13, "minecraft:barrel", False)
    v.seat(1, 4, 15, "brown"), v.seat(1, 4, 16, "brown"), v.seat(-1, 4, 16, "brown")
    v.put(0, 6, 15, k.lantern(True)), v.eq(-1, 4, 19, "minecraft:crafting_table")
    v.fill(2, 5, 14, 2, 5, 16, PANE)
    v.door(2, 4, 18, "minecraft:dark_oak_door", "east", sym=True)
    v.put(3, 2, 18, st("bellsandwhistles:andesite_bogie_steps", facing="east"))
    # asas laterais recolhidas rente à caixa, cauda e apito
    for z in range(7, 13):
        for y in (2, 3, 4):
            v.put(2, y, z, painted("black") if (z + y) % 4 == 0 else yel)
    v.put(1, 4, 21, LAMP), v.fill(2, 3, 21, 2, 6, 21, st("create:andesite_ladder", facing="south"))
    v.eq(0, 8, 15, "create:steam_whistle", facing="north", size="small", wall="false")
    v.floors = [("Sala e plataforma", 3, 6, 5), ("Mirante", 5, 8, 8)]
    rail_text(v, "um small_bogey em cada marcador", "Empurrado: vai na ponta da composição, com a locomotiva engatada atrás. Não tem engate na frente.",
              extra="Os quatro mechanical_plough ficam no pé da lâmina e fazem o trabalho de verdade. A cunha amarela é forma.",
              control="create:controls no mirante permite conduzir a composição olhando a linha. contraption_controls liga e desliga os arados.",
              fuel="O fogareiro e os barris saem vazios. Levar combustível para o apoio.",
              brake="Os arados quebram camadas de neve e plantas ao lado da via. Testar em trecho curto e conferir trilhos, sinais e tochas antes da linha toda. "
                    "As asas laterais listradas são pintura na caixa, sem movimento.")
    return v
