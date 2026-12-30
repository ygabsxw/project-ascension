"""Barcos da fase 19: traineira, veleiro e rebocador (High Seas), com casco em V por fórmula."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import TIRE, V, curve, linear, painted, vehicle, wood

BARS, LAMP, GLASS = "minecraft:iron_bars", "create:rose_quartz_lamp", "minecraft:glass"
SPRUCE, DARK = wood("spruce"), wood("dark_oak")


def ship(v, z1, z2, beam, keel, deck, sheer, mat, bow=.42, stern=.75, tail=.72, rake=.55, fine=1.0, full=.32, plank="minecraft:spruce_planks",
         open_deck=True, wall=1.0):
    """Casco de deslocamento. keel e sheer são funções de Z; deck é a cota de aresta do convés.
    bow e stern são frações do comprimento onde a boca muda; fine e full regulam o V da proa e do meio."""
    n = z2 - z1

    def half(Y, Z):
        d, q = sheer(Z), keel(Z)
        zz = Z - rake * np.clip(d - Y, 0, None)
        t = np.clip((zz - z1) / n, 0, 1)
        plan_ = np.where(t < bow, np.sin(np.pi / 2 * np.clip(t / bow, 0, 1)) ** .85, 1.0)
        plan_ = np.where(t > stern, 1 - (1 - tail) * ((t - stern) / (1 - stern)) ** 2, plan_)
        p = np.where(t < bow, full + (fine - full) * (1 - t / bow), full)
        p = np.where(t > stern, full + .25 * (t - stern) / (1 - stern), p)
        return beam * plan_ * np.clip((Y - q) / np.maximum(d - q, .1), 0, 1) ** p, zz

    def hull(X, Y, Z):
        h, zz = half(Y, Z)
        solid = (np.abs(X) <= h) & (Y >= keel(Z)) & (Y <= sheer(Z)) & (zz >= z1) & (Z <= z2)
        if open_deck:
            solid &= ~((Y >= deck) & (np.abs(X) <= h - wall) & (Z <= z2 - 1) & (zz >= z1 + 1))
        return solid
    top = int(np.ceil(max(sheer(np.arange(z1, z2 + 1)))))
    v.loft(hull, (int(np.ceil(beam)), 0, top, z1, z2), mat, tight=True, stair_cost=10)
    for z in range(z1, z2 + 1):                                   # tabuado do convés
        for x in range(0, int(beam) + 1):
            inner = all(v.get(x + a, deck - 1, z + b) != AIR for a in (-1, 0, 1) for b in (-1, 0, 1))
            if inner and v.get(x, deck - 1, z) != AIR and v.get(x, deck, z) == AIR:
                v.put(x, deck - 1, z, plank)
    return half


def paint_out(v, y2, words, mat):
    """Repinta o que sobrou de piso ou móvel aparecendo do lado de fora do casco, abaixo de y2."""
    lo = [min(p[i] for p in v.c.blocks) - 1 for i in range(3)]
    hi = [max(p[i] for p in v.c.blocks) + 1 for i in range(3)]
    air = lambda p: v.c.blocks.get(p, (AIR,))[0] == AIR
    seen, todo, hit = {tuple(lo)}, [tuple(lo)], set()
    while todo:
        x, y, z = todo.pop()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p = (x + d[0], y + d[1], z + d[2])
            if p in seen or not lo[0] <= p[0] <= hi[0] or not lo[1] <= p[1] < y2 or not lo[2] <= p[2] <= hi[2]:
                continue
            if air(p):
                seen.add(p), todo.append(p)
            elif any(w in v.c.blocks[p][0] for w in words):
                hit.add(p)
    for x, y, z in hit:
        v.put(x - v.cx, y, z, mat(x, y, z) if callable(mat) else mat, False)


def rail(v, half, deck, z1, z2, state=BARS, sheer=None):
    """Balaustrada contínua sobre a borda."""
    for z in range(z1, z2 + 1):
        x = int(np.floor(half(deck + .4, z + .5)[0] + .5 - .3))
        y = deck
        while v.get(x, y, z) != AIR:
            y += 1
        v.put(x, y, z, state)


def sea_text(v, craft, drive, control, extra="", mass="", fuel="", safety="", pend=""):
    v.text = {
        "Montagem": "1) Imprimir em dique seco ou sobre a água rasa, com o casco livre dos lados. 2) Trocar os marcadores pelas peças reais. "
                    "3) Colar casco, convés, casas e mastros com Super Glue numa seleção só, sem o cais. 4) Acionar o physics_assembler com o "
                    "casco já apoiado na água. Ferramentas: Super Glue, Wrench, Engineer's Goggles e balde para secar o porão. " + extra,
        "Massa/equilíbrio": craft + " Marcar a linha d'água vazio e carregar aos poucos, sempre pelo centro. " + mass,
        "Propulsão": drive, "Controle": control,
        "Combustível/energia": fuel or "Motores vazios. Abastecer com combustível de fornalha e levar o dobro da ida.",
        "Segurança": safety or "Testar em água abrigada e rasa, com âncora pronta. Fechar as escotilhas antes de sair.",
        "Desmontagem": "Atracar em água rasa, parar o motor, recolher a âncora e acionar o physics_assembler. Esvaziar baús antes.",
        "Pendências": "Flutuação, estanqueidade, velocidade e governo não foram testados no jogo. " + pend,
    }


def hatch(v, x, deck, z, bottom, facing="north"):
    """Alçapão no convés com escada até o porão."""
    dz = {"north": 1, "south": -1}[facing]
    v.put(x, deck - 1, z, k.trapdoor("minecraft:spruce_trapdoor", facing, "top"), False)
    for y in range(bottom, deck - 1):
        v.put(x, y, z, k.S("minecraft:ladder", facing=facing, waterlogged=False), False)
        v.put(x, y, z + dz, "minecraft:spruce_planks", False)


@vehicle("p19_vehicle_fishing_trawler", validation="visual", title="Traineira de pesca", category="embarcação", era=4, organization="Abyssal Research",
         function="Pesca costeira com porão de peixe, guincho e pórtico de rede")
def fishing_trawler():
    v = V(8, 26, 36)
    red, blue, wht, dark = painted("red"), painted("blue"), painted("white"), painted("gray")
    keel, sheer = curve((2, 1.2), (6, 0), (24, 0), (30, 1.5)), curve((2, 9), (9, 7), (20, 6), (30, 6.5))
    half = ship(v, 2, 30, 4.5, keel, 5, sheer, lambda x, y, z: red if y < 3 else wht if y == 3 else blue)
    # casa do leme em dois níveis, recuada da proa
    v.fill(0, 5, 10, 2, 7, 16, wht), v.clear(0, 5, 11, 1, 7, 15), v.clear(0, 8, 11, 1, 8, 15)
    v.fill(0, 8, 10, 3, 8, 16, dark.sl()), v.fill(0, 8, 10, 2, 8, 16, dark)
    v.put(2, 6, 12, GLASS), v.put(2, 6, 14, GLASS)
    v.fill(0, 9, 10, 2, 11, 14, wht), v.clear(0, 9, 11, 1, 11, 13)
    v.fill(0, 10, 10, 2, 10, 10, GLASS), v.fill(2, 10, 11, 2, 10, 13, GLASS), v.put(1, 10, 14, GLASS)
    v.fill(0, 12, 9, 3, 12, 15, dark.sl()), v.fill(0, 11, 11, 1, 11, 13, AIR), v.fill(0, 11, 9, 2, 11, 9, blue.sl("top"))
    v.door(0, 5, 16, "minecraft:spruce_door", "south"), v.door(0, 9, 14, "minecraft:spruce_door", "south")
    v.fill(3, 8, 15, 3, 8, 16, dark.sl()), v.fill(2, 9, 16, 2, 9, 16, BARS), v.fill(2, 9, 15, 2, 9, 15, BARS)
    for y in range(5, 9):
        v.put(1, y, 17, k.S("minecraft:ladder", facing="south", waterlogged=False), False)
        v.put(1, y, 16, wht if y < 8 else dark, False)
    # posto de comando e beliches
    v.eq(0, 9, 11, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(1, 9, 11, "simulated:throttle_lever", face="floor", facing="north")
    v.eq(-1, 9, 11, "simulated:navigation_table", facing="up"), v.seat(0, 9, 12, "blue")
    v.eq(1, 5, 11, "minecraft:smoker", facing="south", lit="false"), v.eq(-1, 5, 11, "minecraft:barrel", facing="up", open="false")
    for x in (-1,):
        v.put(x, 5, 14, k.S("minecraft:blue_bed", facing="south", part="foot", occupied=False), False), v.put(x, 5, 15, k.S("minecraft:blue_bed", facing="south", part="head", occupied=False), False)
    v.seat(1, 5, 13, "blue"), v.put(0, 7, 13, k.lantern(True)), v.put(1, 11, 13, AIR)
    # mastro, radar e lança sobre o convés de trabalho
    v.fill(0, 13, 14, 0, 19, 14, "minecraft:stripped_spruce_log"), v.put(0, 12, 14, dark), v.put(0, 20, 14, "minecraft:lightning_rod")
    v.fill(0, 16, 13, 1, 16, 13, wht.sl()), v.put(0, 17, 13, "create:rose_quartz_lamp"), v.fill(1, 17, 14, 2, 17, 14, "minecraft:spruce_fence")
    for i in range(9):
        v.put(0, 13 + i // 2, 15 + i, "minecraft:spruce_fence"), v.put(0, 13 + (i + 1) // 2, 15 + i, "minecraft:spruce_fence")
    v.fill(0, 9, 23, 0, 16, 23, st("minecraft:chain", axis="y")), v.put(0, 8, 23, "create:andesite_casing")
    v.fill(0, 13, 10, 0, 13, 10, "minecraft:sea_lantern"), v.eq(1, 13, 11, "create_high_seas:wind_vane")
    # porão de peixe com braçola e redes
    v.fill(0, 5, 20, 2, 5, 23, DARK), v.fill(0, 5, 21, 1, 5, 22, k.trapdoor("minecraft:spruce_trapdoor", "north", "top"))
    v.fill(0, 6, 23, 0, 7, 23, st("minecraft:chain", axis="y"))
    v.fill(0, 4, 21, 1, 4, 22, AIR)
    v.put(3, 5, 19, "minecraft:barrel"), v.put(3, 6, 19, "minecraft:barrel", False), v.put(-3, 5, 20, "minecraft:barrel", False)
    # pórtico de popa e tambor da rede
    v.fill(4, 6, 27, 4, 11, 27, dark), v.fill(0, 11, 27, 3, 11, 27, dark), v.fill(3, 12, 27, 3, 12, 27, LAMP)
    v.put(3, 10, 27, dark.st("east", "top"))
    v.fill(0, 5, 26, 2, 6, 27, "minecraft:green_wool"), v.fill(3, 5, 26, 3, 7, 27, dark), v.fill(0, 7, 26, 2, 7, 27, "minecraft:green_carpet")
    v.eq(0, 5, 25, "simulated:rope_winch", facing="up", axis_along_first="false")
    rail(v, half, 5, 7, 25)
    v.fill(2, 9, 3, 2, 9, 3, AIR)
    v.eq(0, 5, 7, "create_high_seas:anchor", facing="north", has_cable="false"), v.eq(0, 5, 8, "simulated:rope_winch", facing="north", axis_along_first="false")
    v.put(-1, 5, 9, "minecraft:hay_block", False, keep=True)
    # popa: dois motores e leme
    v.put(2, 6, 30, AIR), v.eq(2, 5, 30, "create_high_seas:boat_engine", True)
    v.eq(0, 1, 31, "create_high_seas:rudder", axis="x"), v.eq(0, 2, 31, "create_high_seas:rudder", axis="x")
    v.put(0, 3, 31, dark), v.put(0, 3, 30, dark), v.put(0, 2, 30, dark)
    # acesso ao porão
    hatch(v, 1, 5, 18, 1)
    v.fill(0, 0, 11, 1, 0, 24, dark)
    for z in (10, 13, 23):
        v.put(1, 1, z, "minecraft:barrel", keep=True)
    v.eq(0, 1, 15, "simulated:physics_assembler", face="floor", facing="north")
    v.put(0, 3, 12, k.lantern(True)), v.put(0, 3, 20, k.lantern(True)) if v.get(0, 4, 20) != AIR else None
    v.floors = [("Porão", 0, 3, 2), ("Convés e cozinha", 4, 7, 6), ("Passadiço", 8, 11, 10)]
    sea_text(v, "Casco de 9 blocos de boca com porão central.",
             "Dois boat_engine na popa, com a hélice abaixo da linha d'água.",
             "steering_wheel e throttle_lever no passadiço. O leme já fica na popa. Montar sob swivel_bearing para governar.",
             mass="Peixe e gelo no porão, nunca no convés. O pórtico sobe o centro.",
             extra="A linha branca do casco é a altura prevista da água.")
    v.part(0, 3, 31, "simulated:swivel_bearing", 1, "face para baixo, sobre o leme", "no lugar do bloco cinza acima do rudder")
    return v


@vehicle("p19_vehicle_sailboat", validation="visual", title="Veleiro de cruzeiro", category="embarcação", era=2,
         function="Viagem costeira a vela com cabine para dois")
def sailboat():
    v = V(7, 36, 34)
    wht, blue, teak = painted("white"), painted("blue"), "minecraft:birch_planks"
    keel, sheer = curve((2, 5), (9, 3), (18, 3), (26, 5)), curve((2, 8.2), (12, 7), (26, 7.4))
    half = ship(v, 2, 26, 3.5, keel, 7, sheer, lambda x, y, z: blue if y in (6, 7) else wht, tail=.6, rake=.9, fine=.8, plank=teak)
    # quilha com lastro
    v.body([(11, 3.2), (12, .5), (12, 0), (17, 0), (17.5, 3.2)], .5, lambda x, y, z: "minecraft:iron_block" if y == 0 else wht, hollow=False)
    # cabine baixa com gaiutas
    v.body([(8, 7), (9.6, 8.5), (17, 8.5), (17, 7)], 1.5, wht)
    v.clear(0, 5, 10, 1, 7, 16)
    v.fill(0, 4, 10, 1, 4, 16, teak)
    v.fill(0, 8, 10, 1, 8, 16, teak.replace("planks", "slab")), v.put(0, 8, 13, "minecraft:glass")
    for z in (11, 13, 15):
        v.put(2, 7, z, "minecraft:glass_pane")
    for z in range(9, 17):
        if v.get(2, 7, z) == AIR:
            v.put(2, 7, z, wht)
    # cockpit
    v.clear(0, 6, 17, 1, 7, 23), v.fill(0, 5, 17, 1, 5, 23, teak), v.fill(2, 6, 18, 2, 6, 23, teak)
    v.put(1, 7, 17, wht), v.fill(0, 4, 17, 0, 5, 18, teak), v.door(0, 6, 17, "minecraft:spruce_door", "north")   # gaiuta acima do piso do cockpit
    v.eq(0, 6, 21, "simulated:steering_wheel", facing="south", on_floor="true"), v.seat(0, 6, 22, "blue"), v.seat(1, 6, 19, "white", True)
    # beliches e mesa
    v.put(-1, 5, 11, k.S("minecraft:blue_bed", facing="south", part="foot", occupied=False), False), v.put(-1, 5, 12, k.S("minecraft:blue_bed", facing="south", part="head", occupied=False), False)
    v.put(1, 5, 11, k.S("minecraft:blue_bed", facing="south", part="foot", occupied=False), False), v.put(1, 5, 12, k.S("minecraft:blue_bed", facing="south", part="head", occupied=False), False)
    v.put(1, 5, 15, "minecraft:barrel", False), v.put(-1, 5, 15, "minecraft:smoker", False)
    v.put(0, 7, 14, k.lantern(True))
    v.eq(0, 5, 10, "simulated:physics_assembler", face="floor", facing="north")
    # mastro, retranca e velas em escada, como pede o High Seas
    v.fill(0, 8, 9, 0, 30, 9, "minecraft:stripped_spruce_log"), v.fill(0, 5, 9, 0, 7, 9, "minecraft:stripped_spruce_log")
    v.fill(0, 10, 10, 0, 10, 21, "minecraft:spruce_fence")
    sheet = st("create_high_seas:white_sail", axis="x")
    for i in range(18):
        length = int(np.ceil(11 * (1 - i / 18)))
        v.fill(0, 11 + i, 10, 0, 11 + i, 9 + length, sheet if i not in (5, 11) else st("create_high_seas:blue_sail", axis="x"))
    # buja apoiada no estai: cada degrau encosta no anterior
    for i in range(14):
        z = 2 + int(round(i * 6 / 13))
        v.fill(0, 9 + i, z, 0, 9 + i, 8 if i < 13 else 8, sheet)
    v.put(0, 8, 2, blue), v.put(0, 8, 3, blue)
    v.put(0, 8, 8, wht), v.eq(0, 31, 9, "create_high_seas:wind_vane")
    rail(v, half, 7, 5, 8), rail(v, half, 7, 18, 24)
    v.eq(1, 8, 9, "simulated:rope_winch", facing="up", axis_along_first="false")
    # leme
    for y in (2, 3, 4):
        v.eq(0, y, 26, "create_high_seas:rudder", axis="x")
    v.put(0, 5, 26, wht), v.put(0, 5, 25, wht), v.put(0, 6, 26, blue)
    v.eq(1, 7, 4, "create_high_seas:anchor", facing="north", has_cable="false")
    paint_out(v, 6, ("birch_planks",), wht)
    v.floors = [("Cabine", 4, 7, 6)]
    sea_text(v, "Quilha com cinco blocos de ferro de lastro, 4 de massa cada.",
             "Vela grande e buja do High Seas ao longo do convés. As bordas em escada cortam sozinhas em diagonal, conforme o Ponder. Sem motor.",
             "O leme sob a popa define a proa. Montar em swivel_bearing para virar. wind_vane no topo mostra a direção do vento. rope_winch serve de adriça.",
             fuel="Vento. Levar remos do High Seas para calmaria.", mass="Não retirar o ferro da quilha.",
             safety="Rizar com vento forte. Sair do vento quase de proa, pois a vela perde rendimento.")
    v.part(0, 5, 26, "simulated:swivel_bearing", 1, "face para baixo, sobre o leme", "no lugar do bloco branco acima do rudder")
    return v


@vehicle("p19_vehicle_tugboat", validation="visual", title="Rebocador de porto", category="embarcação", era=5, organization="Ascension Industries",
         function="Manobra e reboque de cargueiros no porto")
def tugboat():
    v = V(9, 26, 32)
    grn, red, blk, wht, ora = painted("green"), painted("red"), painted("black"), painted("white"), painted("orange")
    keel, sheer = curve((2, 1.5), (7, 0), (20, 0), (25, 2)), curve((2, 9.2), (9, 7.2), (15, 6), (25, 6))
    half = ship(v, 2, 25, 5.5, keel, 5, sheer, lambda x, y, z: red if y < 3 else blk if y == 5 else grn, bow=.36, tail=.86, rake=.35, fine=.75, full=.26)
    # defensas de pneu na proa e nos costados
    for z in range(6, 24, 3):
        x = int(np.floor(half(5.4, z + .5)[0] + .5)) + 1
        while v.get(x - 1, 5, z) == AIR and x > 1:
            x -= 1
        v.fill(x, 4, z, x, 5, z, TIRE.full)
    for y in (5, 6, 7, 8):
        z = next(z for z in range(30) if v.get(0, y, z) != AIR)
        v.put(0, y, z - 1, TIRE.full), v.put(1, y, z, TIRE.full)
    # casa e passadiço alto
    v.fill(0, 5, 8, 3, 7, 16, wht), v.clear(0, 5, 9, 2, 7, 15), v.fill(3, 5, 8, 3, 7, 8, wht)
    v.fill(0, 8, 8, 4, 8, 16, blk.sl()), v.fill(0, 8, 8, 3, 8, 16, blk)
    for z in (10, 12, 14):
        v.put(3, 6, z, GLASS)
    v.fill(0, 9, 9, 2, 11, 13, wht), v.clear(0, 9, 10, 1, 11, 12)
    v.fill(0, 10, 9, 2, 11, 9, GLASS), v.fill(2, 10, 10, 2, 11, 12, GLASS), v.put(1, 10, 13, GLASS), v.fill(2, 11, 9, 2, 11, 9, GLASS)
    v.fill(0, 12, 8, 3, 12, 14, blk.sl()), v.fill(0, 12, 9, 2, 12, 13, ora)
    v.door(0, 5, 16, "createdeco:industrial_iron_door", "south"), v.door(0, 9, 13, "createdeco:industrial_iron_door", "south")
    for y in range(5, 9):
        v.put(-2, y, 17, k.S("minecraft:ladder", facing="south", waterlogged=False), False), v.put(-2, y, 16, wht if y < 8 else blk, False)
    v.fill(4, 9, 9, 4, 9, 16, BARS), v.fill(4, 8, 8, 4, 8, 16, blk.sl("top")), v.fill(-1, 9, 16, 3, 9, 16, BARS, False), v.put(-3, 9, 16, BARS, False)
    # chaminé dupla e mastro
    v.fill(2, 9, 15, 2, 12, 15, ora), v.put(2, 13, 15, blk), v.put(2, 14, 15, blk.sl())
    v.fill(2, 11, 15, 2, 11, 15, wht)
    v.fill(0, 13, 12, 0, 18, 12, "minecraft:stripped_spruce_log"), v.fill(1, 16, 12, 2, 16, 12, "minecraft:dark_oak_fence"), v.put(0, 19, 12, LAMP), v.put(0, 15, 11, "minecraft:sea_lantern")
    v.put(1, 13, 9, "minecraft:sea_lantern"), v.eq(0, 13, 10, "create:steam_whistle", facing="north", size="large", wall="false")
    # convés de reboque
    v.eq(0, 5, 19, "simulated:rope_winch", facing="up", axis_along_first="false"), v.eq(1, 5, 19, "simulated:rope_winch", True, facing="up", axis_along_first="false")
    v.fill(2, 5, 19, 2, 6, 19, "create:industrial_iron_block"), v.fill(0, 6, 21, 1, 6, 21, "create:industrial_iron_block"), v.fill(1, 5, 21, 1, 5, 21, "create:industrial_iron_block")
    v.put(3, 5, 22, "create:industrial_iron_block"), v.put(3, 5, 20, "create:industrial_iron_block")
    v.eq(0, 5, 6, "create_high_seas:anchor", facing="north", has_cable="false"), v.eq(1, 5, 6, "simulated:rope_winch", facing="north", axis_along_first="false")
    # comando e cozinha
    v.eq(0, 9, 10, "simulated:steering_wheel", facing="south", on_floor="true"), v.eq(1, 9, 10, "simulated:throttle_lever", face="floor", facing="north")
    v.eq(-1, 9, 10, "simulated:velocity_sensor", facing="up"), v.seat(0, 9, 11, "orange"), v.seat(1, 5, 11, "orange"), v.seat(-1, 5, 11, "orange")
    v.fill(-2, 5, 13, -2, 5, 14, "minecraft:barrel", False), v.put(2, 5, 13, "minecraft:smoker", False), v.put(2, 5, 14, "minecraft:crafting_table", False)
    v.fill(0, 5, 10, 0, 5, 10, "minecraft:spruce_slab"), v.put(0, 7, 12, k.lantern(True))
    # praça de máquinas
    hatch(v, 2, 5, 17, 1)
    v.fill(0, 0, 10, 2, 0, 20, "create:industrial_iron_block")
    v.eq(1, 1, 12, "simulated:black_portable_engine", True, facing="south"), v.eq(1, 1, 14, "simulated:black_portable_engine", True, facing="south")
    v.fill(2, 1, 11, 2, 2, 11, "minecraft:barrel", keep=True), v.eq(0, 1, 10, "simulated:physics_assembler", face="floor", facing="north")
    v.put(0, 3, 11, k.lantern(True)), v.put(0, 3, 16, k.lantern(True))
    # popa
    for x in (2, 4):
        for y in (5, 6):
            v.put(x, y, 25, AIR)
        v.eq(x, 5, 25, "create_high_seas:boat_engine", True)
    for y in (1, 2):
        v.eq(0, y, 26, "create_high_seas:rudder", axis="x")
    v.put(0, 3, 26, blk), v.put(0, 3, 25, blk)
    v.floors = [("Praça de máquinas", 0, 3, 2), ("Convés e casa", 4, 7, 6), ("Passadiço", 8, 11, 10)]
    sea_text(v, "Casco largo de 11 blocos, curto e fundo.",
             "Quatro boat_engine na popa. Os quatro portable_engine do porão acionam guinchos e podem mover hélices do Deep Seas numa versão mais forte.",
             "steering_wheel e throttle_lever no passadiço envidraçado. O cabo de reboque sai do guincho central e passa sob o pórtico.",
             mass="Manter o centro baixo. Não levar carga sobre a casa.",
             safety="Rebocar devagar e com cabo longo. Soltar o cabo se o casco inclinar mais de um bloco.",
             pend="Força de tração e resistência do cabo pedem ensaio com cargueiro vazio.")
    v.part(0, 3, 26, "simulated:swivel_bearing", 1, "face para baixo, sobre o leme", "no lugar do bloco preto acima do rudder")
    v.part(0, 6, 21, "create_submarine:steel_cable", 1, "do guincho central ao navio", "conferir o comprimento máximo")
    return v
