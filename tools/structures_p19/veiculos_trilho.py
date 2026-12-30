"""Trens da fase 19. Gabarito único para locomotivas e vagões do Create.

Gabarito: via do Create em y=0, truque em y=1, estrado e engate em y=2, piso em y=3, até 5 blocos de
largura e topo máximo em y=9. Engate no eixo, nas duas pontas, sempre a 2 blocos acima da via. Os
truques não entram no NBT, pois são criados pela Train Station: concreto amarelo marca o centro.
"""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import V, painted, vehicle, wood

BARS, LAMP = "minecraft:iron_bars", "create:rose_quartz_lamp"
FRAME = "create:railway_casing"
SEATS = "create:{}_seat"


def loco(color, kind="plated"):
    """Chapa ferroviária do Steam 'n' Rails; sem escada nem laje, usa as da tábua pintada da mesma cor."""
    return f"railways:{color}_{kind}_locometal" if color else f"railways:{kind}_locometal"


def rail_text(v, bogeys, drive, extra="", mass="", fuel="", control="", brake=""):
    v.text = {
        "Montagem": "1) Imprimir com a via reta já no lugar ou apoiar a planta sobre ela, eixo com eixo. 2) Pôr a Train Station e abrir o modo de "
                    f"montagem. 3) Retirar cada concreto amarelo e criar ali {bogeys}, usando o casing na via. 4) Colar só o carro com Super Glue, "
                    "da linha y=2 para cima, sem colar trilho. 5) Montar pela estação. " + extra,
        "Massa/equilíbrio": "Trem do Create não usa a física do Sable. A massa serve só para comparar modelos. " + mass,
        "Propulsão": drive,
        "Controle": control or "Rebocado. O carro obedece aos comandos da locomotiva.",
        "Combustível/energia": fuel or "Não usa energia. Iluminação decorativa.",
        "Segurança": "Gabarito de 5 blocos de largura e topo até y=9. Conferir túneis, plataformas e curvas antes da linha. Engate em y=2, no eixo, "
                     "igual em todos os modelos p19 de trilho. " + brake,
        "Desmontagem": "Parar alinhado na Train Station de montagem, esvaziar a carga e desmontar pela estação. Os truques voltam como blocos comuns.",
        "Pendências": "Bogeys, engates, portas em movimento e percurso ainda não foram testados no jogo. Conferir no Ponder a distância máxima entre truques.",
    }


def base(z1, z2, bogeys, front=True, width=2, bogey="create:small_bogey", skirt=(), steps=True):
    """Via, truques, estrado em y=2, engates e para-choques. bogeys = centros em z."""
    v = V(6, 16, z2 + 6)
    for z in range(z1 - 1, z2 + 2):
        v.put(0, 0, z, st("create:track", shape="zo", turn=False))
    v.fill(0, 2, z1, width, 2, z2, FRAME)
    for z, facing in ((z1, "north"), (z2, "south")):
        d = -1 if facing == "north" else 1
        v.fill(0, 2, z, width, 2, z, "create:industrial_iron_block")
        v.put(0, 2, z + d, st("railways:headstock", facing=facing, style="knuckle", upside_down=False))
        v.put(1, 2, z + d, st("railways:buffer", facing=facing, style="standard", diagonal=False))
    for i, z in enumerate(bogeys):
        item = bogey[i] if isinstance(bogey, (list, tuple)) else bogey
        v.mark(0, 1, z, item, 1, "eixo norte-sul, na via", "centro do truque")
        v.fill(1, 1, z - 1, 1, 1, z + 1, AIR)
        # longarina lateral do truque, visível de fora
        v.put(2, 1, z - 1, painted("gray").sl("top")), v.put(2, 1, z + 1, painted("gray").sl("top"))
        v.put(2, 1, z, "minecraft:gray_concrete")
    for a, z in skirt:
        v.fill(width, 1, a, width, 1, z, BARS)
    return v


def boiler(v, cy, r, z1, z2, mat, bands=(), band="create:brass_block", n=2.0):
    """Caldeira cilíndrica ao longo da via."""
    def f(X, Y, Z):
        return (np.hypot(X, Y - cy) <= r) & (Z >= z1) & (Z <= z2)
    v.loft(f, (int(np.ceil(r)), int(cy - r), int(np.ceil(cy + r)), int(z1), int(z2)),
           lambda x, y, z: band if z in bands else mat, hollow=True)


def drivers(v, zs, y=2, r=1.45, x=2, rod=True):
    """Rodas motrizes aparentes: volantes de latão e aço presos ao estrado, com biela."""
    dark = painted("red")
    for z in zs:
        def f(X, Y, Z):
            d = np.hypot(Y - y - .5, Z - z - .5)
            return (np.abs(np.abs(X) - x) <= .5) & (d <= r)
        v.loft(f, (x, y - 1, y + 1, z - 1, z + 1), dark, hollow=False)
        v.put(x, y, z, "create:brass_block")
    if rod:
        a, b = min(zs), max(zs)
        for z in range(a, b + 1):
            v.put(x + 1, y, z, st("create:shaft", axis="z"))


@vehicle("p19_vehicle_steam_locomotive", validation="visual", title="Locomotiva a vapor 2-4-0", category="ferrovia", era=4, organization="Ascension Industries",
         function="Tração de linha com caldeira, cabine e carvoeira")
def steam_locomotive():
    v = base(2, 25, (6, 14, 22), bogey=("railways:singleaxle_bogey", "railways:large_create_styled_0_4_0", "create:small_bogey"))
    black, red, green = painted("black"), painted("red"), painted("green")
    v.fill(2, 2, 2, 2, 2, 25, red), v.fill(0, 2, 2, 2, 2, 2, red)
    # rodas motrizes no lugar das saias
    v.fill(2, 1, 13, 2, 1, 15, AIR), v.fill(2, 1, 5, 2, 1, 7, AIR)
    drivers(v, (11, 15))
    # limpa-trilhos
    v.fill(0, 1, 1, 2, 1, 1, black.st("south", "top")), v.fill(0, 1, 2, 2, 1, 2, black)
    # estribo sobre as rodas, com cilindros à frente
    v.fill(2, 3, 2, 3, 3, 8, black.sl()), v.fill(2, 4, 9, 3, 4, 17, black.sl())
    v.fill(3, 1, 5, 3, 2, 7, black), v.put(3, 2, 4, "create:brass_block"), v.fill(3, 3, 5, 3, 3, 7, black.sl())
    v.fill(2, 3, 8, 2, 3, 9, black)
    # caldeira com faixas de latão e caixa de fumaça
    boiler(v, 5.5, 2.55, 5, 18, green, bands=(8, 12, 16))
    boiler(v, 5.5, 2.55, 2, 5, black)
    v.fill(0, 3, 3, 1, 3, 17, black)
    v.put(0, 5, 2, "create:brass_block"), v.headlight(0, 6, 1, sym=False), v.put(0, 6, 2, black)
    v.fill(0, 8, 2, 0, 8, 2, "minecraft:lantern")
    # chaminé, domos, sino e apito
    v.fill(0, 8, 4, 0, 10, 4, black), v.put(0, 11, 4, "create:brass_block")
    for f, (dx, dz) in {"south": (0, 3), "north": (0, 5)}.items():
        v.put(dx, 11, dz, black.st(f, "top"))
    v.put(1, 11, 4, black.st("west", "top"))
    v.fill(0, 8, 9, 0, 8, 10, "create:brass_block"), v.put(0, 9, 9, "minecraft:cut_copper_slab"), v.put(0, 9, 10, "minecraft:cut_copper_slab")
    v.put(0, 8, 14, black), v.put(0, 9, 14, "minecraft:cut_copper_slab")
    v.eq(0, 8, 12, "minecraft:bell", facing="north", attachment="floor", powered="false")
    v.eq(0, 8, 16, "create:steam_whistle", facing="north", size="small", wall="false")
    # cabine aberta atrás, com teto curvo
    v.fill(-2, 3, 18, 2, 3, 22, "minecraft:spruce_planks", False)
    v.fill(2, 4, 18, 2, 7, 21, green), v.fill(0, 4, 18, 1, 7, 18, black)
    v.fill(2, 6, 19, 2, 6, 20, "minecraft:glass_pane"), v.put(2, 6, 18, "minecraft:glass_pane")
    v.clear(2, 4, 21, 2, 7, 21)
    v.fill(2, 4, 22, 2, 7, 22, "minecraft:dark_oak_fence")

    def roof(X, Y, Z):
        return (Y >= 8) & (np.hypot(X, (Y - 4.6) * .86) <= 3.75) & (Z >= 17.5) & (Z <= 23)
    v.loft(roof, (3, 8, 9, 17, 22), black, hollow=False)
    v.eq(0, 4, 19, "create:blaze_burner"), v.put(0, 5, 18, st("minecraft:blast_furnace", facing="south", lit=False))
    v.put(1, 5, 18, st("create:fluid_tank", bottom=True, top=True), False), v.put(-1, 6, 18, "create:brass_block", False)
    v.eq(1, 4, 19, "create:controls", facing="north", open="false")
    v.seat(1, 4, 20, "black"), v.seat(-1, 4, 20, "black")
    # carvoeira integrada
    v.fill(2, 3, 23, 2, 6, 25, green), v.fill(0, 3, 25, 1, 6, 25, green), v.fill(0, 3, 23, 1, 3, 24, FRAME)
    v.fill(0, 4, 23, 1, 4, 24, "minecraft:coal_block"), v.fill(0, 5, 23, 1, 5, 24, "minecraft:black_concrete")
    v.put(0, 6, 24, "minecraft:black_concrete"), v.put(1, 6, 24, "minecraft:blackstone_slab")
    v.fill(2, 7, 23, 2, 7, 25, BARS)
    v.fill(0, 5, 23, 0, 5, 23, "minecraft:blackstone_slab")
    v.put(2, 4, 26, LAMP), v.put(1, 6, 26, st("railways:black_locometal_rung_ladder", facing="south"), False)
    v.fill(1, 3, 26, 1, 5, 26, st("railways:black_locometal_rung_ladder", facing="south"), False)
    v.fill(3, 2, 21, 3, 2, 21, st("bellsandwhistles:brass_bogie_steps", facing="east"))
    v.floors = [("Cabine", 3, 7, 6)]
    rail_text(v, "um truque guia de um eixo em z menor, um truque 0-4-0 grande no meio e um small_bogey atrás",
              "Trem do Create. O vapor é visual: a tração vem do controle do trem e aceita combustível só para bônus de velocidade.",
              extra="As rodas motrizes com biela são acabamento. Se o truque 0-4-0 já mostrar rodas grandes, retirar as de tábua para não atravessar.",
              control="create:controls na cabine, assento à direita. Também aceita Schedule com maquinista.",
              fuel="O blaze_burner está vazio. A pilha de carvão é bloco comum e pode ser trocada por barris.",
              brake="Frear cedo com vagões pesados na descida.")
    return v


@vehicle("p19_vehicle_diesel_locomotive", validation="visual", title="Locomotiva diesel de linha", category="ferrovia", era=6, organization="Ascension Industries",
         function="Tração de cargueiros longos com cabine elevada e casa de motores")
def diesel_locomotive():
    v = base(2, 27, (6, 23), bogey="create:large_bogey")
    ora, dark, white = "railways:orange_plated_locometal", painted("gray"), "railways:white_plated_locometal"
    of, gf = painted("orange"), painted("gray")
    v.fill(2, 2, 3, 2, 2, 26, "minecraft:gray_concrete")
    v.fill(2, 1, 11, 2, 1, 18, "minecraft:gray_concrete")
    v.fill(1, 1, 11, 1, 1, 18, "minecraft:gray_concrete")           # tanque inferior
    # focinho baixo
    v.body([(2, 3), (2, 4.4), (2.8, 5), (6, 5), (6, 3)], 1.5, of)
    v.fill(2, 3, 2, 2, 3, 3, of.sl())
    v.swap(0, 3, 2, 1, 3, 2, white)
    v.headlight(1, 4, 1)
    # cabine larga com para-brisa inclinado
    v.body([(5, 3), (5, 6), (6, 8.4), (6.6, 9), (10.6, 9), (11, 8.4), (11, 3)], 2.5, lambda x, y, z: gf if y == 8 else of)
    v.clear(0, 4, 6, 1, 7, 9)
    v.fill(0, 3, 6, 1, 3, 9, "minecraft:spruce_planks")
    v.fill(0, 6, 5, 1, 7, 5, "minecraft:glass"), v.fill(0, 7, 6, 1, 7, 6, AIR), v.fill(2, 6, 6, 2, 7, 8, "minecraft:glass")
    v.put(2, 7, 5, of), v.put(0, 7, 5, of), v.put(0, 6, 5, of)
    v.door(2, 4, 9, "createdeco:industrial_iron_door", "east", sym=True)
    v.put(2, 6, 9, of)
    v.fill(0, 8, 5, 1, 8, 5, gf.sl())
    # casa de motores estreita com passarela
    v.body([(11, 3), (11, 7.6), (11.4, 8), (26.4, 8), (27, 7.4), (27, 3)], lambda Y, Z: np.where(Y < 7, 1.5, 1.5 - (Y - 7) * .55), of, max_hw=1.5)
    v.fill(1, 4, 12, 1, 4, 26, white)
    for z in (13, 14, 16, 17, 22, 23):
        v.fill(1, 5, z, 1, 6, z, "railways:orange_locometal_vent" if z > 20 else "railways:locometal_vent")
    v.fill(0, 7, 21, 0, 7, 21, "factory_blocks:fan"), v.fill(0, 7, 24, 0, 7, 24, "factory_blocks:fan")
    v.fill(2, 3, 12, 2, 3, 27, gf.sl())
    v.fill(2, 4, 12, 2, 4, 26, BARS)
    v.fill(0, 8, 14, 0, 8, 14, "minecraft:polished_basalt"), v.fill(0, 8, 17, 0, 8, 17, "minecraft:polished_basalt")
    v.fill(0, 8, 19, 0, 8, 25, gf.sl())
    v.fill(2, 4, 5, 2, 4, 8, white)
    v.put(0, 5, 27, LAMP), v.put(1, 5, 27, "minecraft:gray_concrete")
    # interior
    v.eq(-1, 4, 6, "create:controls", facing="north", open="false")
    v.eq(1, 4, 6, "create:controls", facing="north", open="false")
    v.eq(0, 4, 6, "create:stressometer", facing="south", axis_along_first="false")
    v.seat(-1, 4, 7, "black"), v.seat(1, 4, 7, "black")
    v.fill(0, 5, 14, 0, 5, 23, AIR)
    v.eq(0, 5, 14, "tfmg:steel_fluid_tank", bottom="true", top="true"), v.eq(0, 5, 19, "tfmg:steel_fluid_tank", bottom="true", top="true")
    v.eq(0, 9, 7, "create:steam_whistle", facing="north", size="medium", wall="false")
    v.fill(3, 1, 9, 3, 2, 9, st("railways:gray_locometal_rung_ladder", facing="east"))
    v.fill(2, 1, 9, 2, 1, 9, "minecraft:gray_concrete")
    v.fill(1, 9, 10, 1, 9, 10, "minecraft:lightning_rod")
    v.floors = [("Cabine", 3, 8, 6)]
    rail_text(v, "um large_bogey em cada ponta",
              "Trem do Create com um condutor. A casa de motores é cenográfica e guarda espaço para dois tanques.",
              control="Dois postos de create:controls na cabine, para manobra e linha. Aceita Schedule.",
              fuel="Combustível de fornalha em baú a bordo dá bônus de velocidade. Os tanques do TFMG saem vazios e não alimentam a tração.",
              brake="Usar outra unidade na cauda em composição longa.")
    return v


@vehicle("p19_vehicle_passenger_car", validation="visual", title="Carro de passageiros", category="ferrovia", era=4,
         function="Viagem diurna para dezesseis passageiros com varandas nas pontas")
def passenger_car():
    v = base(2, 25, (6, 21))
    red, cream, roofm = painted("red"), wood("birch"), painted("gray")
    v.fill(2, 2, 3, 2, 2, 24, wood("dark_oak"))
    v.fill(0, 3, 2, 2, 3, 25, "minecraft:spruce_planks")
    # caixa com saia, cinta e vidro
    for z in range(5, 23):
        post = (z - 5) % 4 == 0 or z in (5, 22)
        v.put(2, 4, z, red), v.put(2, 7, z, cream)
        v.put(2, 5, z, red if post else "minecraft:glass_pane"), v.put(2, 6, z, cream if post else "minecraft:glass_pane")
        v.put(2, 3, z, red)
    for z in (5, 22):
        v.fill(1, 4, z, 1, 7, z, red), v.put(0, 6, z, "minecraft:glass_pane"), v.put(0, 7, z, red)
        v.put(1, 6, z, cream)
        v.door(0, 4, z, "minecraft:dark_oak_door", "south" if z == 22 else "north")

    def roof(X, Y, Z):
        end = np.minimum(Z - 2, 26 - Z)
        return (Y >= 8) & (np.hypot(X, (Y - 5.4) * .9) <= 3.8) & (end >= 0) & (Y <= 8.5 + np.minimum(end * .5, 1.5))
    v.loft(roof, (3, 8, 9, 2, 25), roofm, hollow=False)
    v.fill(0, 9, 7, 0, 9, 20, cream), v.fill(0, 10, 6, 0, 10, 21, roofm.sl())       # claraboia
    for z in (9, 12, 15, 18):
        v.put(0, 9, z, "minecraft:glass")
    v.fill(1, 1, 11, 2, 1, 12, "minecraft:gray_concrete"), v.fill(1, 1, 14, 2, 1, 16, painted("gray"))   # baterias e reservatório
    # varandas
    for z, f in ((2, "north"), (25, "south")):
        v.fill(2, 4, z, 2, 7, z, "minecraft:dark_oak_fence"), v.put(1, 4, z, "minecraft:dark_oak_fence")
        v.put(2, 2, z + (1 if f == "north" else -1), wood("dark_oak"))
        v.fill(3, 2, z + (1 if f == "north" else -1), 3, 2, z + (1 if f == "north" else -1), "minecraft:spruce_slab")
        v.fill(3, 1, z + (1 if f == "north" else -1), 3, 1, z + (1 if f == "north" else -1), AIR)
        v.put(0, 8, z, "minecraft:spruce_planks"), v.put(0, 7, z, k.lantern(True))
    # interior: bancos dois a dois, corredor central, bagageiro e luz
    for z in (7, 10, 13, 16, 19):
        v.put(1, 4, z, st("create:red_seat"))
        if z != 13:
            v.put(1, 4, z + 1 if z < 19 else z + 1, st("create:red_seat"))
    for z in (9, 12, 15, 18):
        v.put(1, 4, z, k.trapdoor("minecraft:spruce_trapdoor", "north", "top"))
    v.fill(0, 4, 6, 0, 4, 21, "minecraft:red_carpet")
    v.fill(1, 7, 6, 1, 7, 21, k.trapdoor("minecraft:spruce_trapdoor", "east", "top"))
    for z in (8, 13, 17):
        v.put(0, 8, z, st("minecraft:redstone_lamp", lit=False))
    v.eq(1, 4, 6, "create:contraption_controls", facing="south", open="false", virtual="false"), v.put(-1, 4, 6, "minecraft:barrel", False)
    v.floors = [("Salão", 3, 7, 5)]
    rail_text(v, "um small_bogey em cada marcador",
              "Rebocado por locomotiva do Create.", extra="Usar porta comum para passagem entre carros. Em composição, o jogador atravessa só parado.",
              mass="Distribuir passageiros não muda o comportamento do trem.")
    return v


@vehicle("p19_vehicle_tank_wagon", validation="visual", title="Vagão-tanque", category="ferrovia", era=5, organization="Helios Energy",
         function="Transporte de combustível e água entre terminais")
def tank_wagon():
    v = base(2, 21, (5, 18))
    white, dark, ora = painted("white"), painted("gray"), painted("orange")
    v.fill(2, 2, 3, 2, 2, 20, AIR), v.fill(1, 2, 3, 1, 2, 20, "create:industrial_iron_block")
    for z in (2, 21):
        v.fill(0, 3, z, 2, 3, z, dark.sl()), v.fill(2, 4, z, 2, 4, z, BARS), v.fill(1, 4, z, 1, 4, z, BARS)

    def shell(X, Y, Z):
        end = np.minimum(Z - 3, 21 - Z)
        r = np.where(end < 1, 1.75, 2.55)
        return np.hypot(X, Y - 5.5) <= r
    v.loft(shell, (3, 2, 8, 3, 20), lambda x, y, z: ora if z in (11, 12) else white)
    for z in (6, 17):                                            # berços
        v.fill(2, 2, z, 2, 3, z, dark), v.fill(0, 3, z, 1, 3, z, dark), v.put(2, 2, z, dark)
    # tanques reais dentro do casco
    v.fill(0, 4, 4, 1, 6, 19, "minecraft:white_wool")            # isolamento
    for z0 in (5, 16):
        for x in (-1, 0, 1):
            for y in (4, 5, 6):
                for z in range(z0, z0 + 3):
                    v.eq(x, y, z, "create:fluid_tank", bottom=str(y == 4).lower(), top=str(y == 6).lower(), shape="plain")
    # domo, passadiço, escada e válvulas
    v.put(0, 8, 11, "create:copper_casing"), v.put(0, 8, 12, "create:copper_casing")
    v.fill(0, 9, 11, 0, 9, 12, "minecraft:waxed_cut_copper_slab")
    for z in range(5, 19):
        if z not in (11, 12):
            v.put(0, 8, z, "minecraft:spruce_slab"), v.put(1, 8, z, "minecraft:spruce_slab") if z in (10, 13) else None
    v.fill(1, 8, 11, 1, 8, 12, "minecraft:spruce_slab")
    for y in range(2, 8):
        v.put(3, y, 11, st("create:andesite_ladder", facing="east"), False), v.put(3, y, 11, AIR, False) if y > 7 else None
        v.put(-3, y, 12, st("create:andesite_ladder", facing="west"), False)
    v.put(2, 7, 11, white, False), v.put(-2, 7, 12, white, False), v.put(2, 2, 11, dark, False), v.put(-2, 2, 12, dark, False)
    v.fill(2, 3, 11, 2, 3, 11, dark, False), v.fill(-2, 3, 12, -2, 3, 12, dark, False)
    v.eq(0, 2, 11, "create:fluid_valve", facing="west", axis_along_first="false", enabled="false")
    v.eq(1, 2, 11, "create:fluid_pipe", east="true", west="true"), v.eq(-1, 2, 11, "create:fluid_pipe", east="true", west="true")
    v.eq(0, 9, 14, "create:portable_fluid_interface", facing="up"), v.put(0, 8, 14, "create:copper_casing")
    v.put(2, 4, 22, AIR), v.put(1, 3, 22, LAMP)
    v.floors = [("Corte dos tanques", 2, 7, 5)]
    rail_text(v, "um small_bogey em cada marcador", "Rebocado por locomotiva do Create.",
              extra="Os dois tanques internos são 3×3×3, separados por isolamento de lã. Ligar o coletor inferior a eles com fluid_pipe.",
              fuel="Tanques vazios. Encher pela portable_fluid_interface no alto ou pela tubulação inferior e conferir o fluido aceito pelo destino.",
              brake="Não estacionar carga inflamável dentro de oficina.")
    v.part(0, 9, 14, "create:portable_fluid_interface", 1, "face para cima", "par no terminal, na mesma altura, para carga e descarga")
    return v
