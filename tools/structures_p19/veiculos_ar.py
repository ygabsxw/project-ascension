"""Aviões da fase 19: monomotor de mato, biplano, hidroavião e cargueiro (Aeronautics e Simulated)."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_nucleo import TIRE, V, curve, linear, painted, tube, vehicle, wood

BARS, LAMP, GLASS = "minecraft:iron_bars", "create:rose_quartz_lamp", "minecraft:glass"
FENCE = "minecraft:dark_oak_fence"
SC = 14   # nas fuselagens finas a laje fica mais limpa que a escada


def strut(v, x1, y1, n, z):
    """Montante diagonal contínuo, com dois blocos por coluna."""
    for i in range(n):
        v.fill(x1 + i, y1 + i, z, x1 + i, y1 + i + 1, z, FENCE)


def sail(color, axis="y"):
    """Vela simétrica do Simulated: superfície fina e muito leve. axis é a normal."""
    return st(f"simulated:{color}_symmetric_sail", axis=axis)


def wing(v, y, z1, chord, span, color, tip=None, start=0, sweep=0.0, taper=0.0, edge=None, dihedral=0.0):
    """Asa simétrica. edge=Fam desenha o bordo de ataque com meia altura."""
    for x in range(start, span + 1):
        a = z1 + int(round(sweep * x))
        b_ = z1 + chord - 1 + int(round((sweep - taper) * x))
        h = y + int(round(dihedral * x))
        for z in range(a, b_ + 1):
            v.put(x, h, z, sail(tip if tip and x >= span - 1 else color))
        if edge:
            v.put(x, h, a, edge.sl("bottom"))


def fin(v, x, y1, z1, h, chord, color, sweep=.5, sym=True, tip=None):
    """Deriva vertical com enflechamento."""
    for i in range(h):
        a = z1 + int(round(i * sweep))
        for z in range(a, z1 + chord):
            v.put(x, y1 + i, z, sail(tip if tip and i == h - 1 else color, "x"), sym)


def air_text(v, craft, extra="", mass="", drive="", control="", fuel="", safety="", pend=""):
    v.text = {
        "Montagem": "1) Imprimir em pista plana. 2) Retirar gabaritos e marcadores e instalar as peças manuais. 3) Ligar motor e hélice pelo eixo. "
                    "4) Colar fuselagem, asas e cauda com Super Glue numa seleção só, sem o chão. As velas precisam estar coladas. "
                    "5) Acionar o physics_assembler. Ferramentas: Super Glue, Wrench e Engineer's Goggles. " + extra,
        "Massa/equilíbrio": f"{craft} O centro de massa deve ficar sob o terço dianteiro da asa. Corrigir com lastro no nariz ou na cauda. " + mass,
        "Propulsão": drive,
        "Controle": control,
        "Combustível/energia": fuel or "Motores vazios e apagados. Abastecer com combustível de fornalha e levar reserva para a volta.",
        "Segurança": safety or "Primeiro teste preso ao chão ou em corrida curta de pista. Voar baixo sobre água ou campo e levar elytra, paraquedas ou cama de resgate.",
        "Desmontagem": "Pousar, parar as hélices, cortar redstone e acionar o physics_assembler. Recolher combustível antes dos blocos.",
        "Pendências": "Sustentação, empuxo, estabilidade e pouso não foram testados no jogo. A empuxo real depende da rotação e do número de velas. " + pend,
    }


def cockpit(v, y, z, seats=(-1, 1), sight="wooden"):
    """Posto de pilotagem comum: volante, manete, sensores e assentos."""
    v.eq(seats[0], y, z, "simulated:steering_wheel", facing="south", on_floor="true")
    if len(seats) > 1:
        v.eq(0, y, z, "simulated:throttle_lever", face="floor", facing="north")


@vehicle("p19_vehicle_bush_plane", validation="visual", title="Avião de mato", category="aviação", era=4, organization="Aether Institute",
         function="Pouso curto em clareira com quatro lugares e carga leve")
def bush_plane():
    v, yel, wht, dark = V(14, 14, 28), painted("yellow"), painted("white"), painted("black")
    w = curve((2, 1.3), (5, 2.2), (7, 2.55), (12, 2.55), (23, .55))
    top, bot = curve((2, 4.6), (5, 5.2), (6.5, 5.4), (7.6, 7), (11.6, 7), (14.5, 5.8), (23, 5.2)), curve((2, 2.6), (5, 2.05), (12, 2), (23, 4.2))
    v.loft(tube(w, top, bot, 3.2), (3, 2, 7, 2, 22), lambda x, y, z: wht if y == 4 and z > 4 else dark if z == 2 else yel, stair_cost=SC)
    # cabine
    v.clear(0, 3, 7, 1, 5, 11)
    v.fill(0, 2, 7, 1, 2, 11, "minecraft:spruce_planks")
    v.fill(0, 5, 6, 1, 5, 6, GLASS), v.fill(2, 5, 7, 2, 5, 11, GLASS), v.put(2, 5, 6, GLASS)
    v.fill(2, 4, 8, 2, 4, 9, GLASS)
    v.fill(0, 6, 7, 1, 6, 11, yel), v.fill(2, 6, 7, 2, 6, 11, yel)
    v.fill(0, 6, 6, 2, 6, 6, yel.sl("top")), v.fill(0, 5, 12, 1, 5, 12, GLASS), v.fill(0, 3, 12, 1, 4, 12, yel)
    v.door(2, 3, 10, "createdeco:zinc_door", "east", sym=True), v.put(2, 5, 10, yel)
    # asa alta com montantes
    wing(v, 7, 7, 5, 12, "yellow", tip="white", start=0)
    v.fill(0, 7, 7, 2, 7, 11, yel.sl())
    strut(v, 3, 3, 4, 9)
    v.put(6, 7, 9, sail("yellow")), v.mount(2, 3, 10, True)
    v.put(12, 7, 6, "create:rose_quartz_lamp", False), v.put(-12, 7, 6, "minecraft:sea_lantern", False)
    # cauda
    wing(v, 5, 20, 3, 4, "yellow", tip="white", start=1, taper=0)
    fin(v, 0, 5, 19, 4, 4, "yellow", .7, tip="white")
    v.put(0, 5, 19, yel), v.put(0, 5, 20, yel)
    # motor e hélice
    v.eq(0, 3, 1, "aeronautics:wooden_propeller", facing="north", reversed="false")
    v.eq(0, 3, 2, "simulated:yellow_portable_engine", facing="north")
    v.put(1, 3, 2, "create:andesite_bars"), v.put(0, 4, 2, dark)
    v.fill(2, 2, 4, 2, 2, 4, "minecraft:polished_basalt", True)
    # trem de pouso largo, com bequilha
    v.fill(2, 1, 7, 2, 1, 7, dark), v.wheel(2, 1, 7, "tire"), v.fill(1, 1, 7, 1, 1, 7, FENCE)
    v.put(0, 1, 7, FENCE)
    v.fill(0, 1, 19, 0, 3, 19, FENCE), v.put(0, 0, 19, TIRE)
    cockpit(v, 3, 7)
    v.seat(1, 3, 8, "brown", True), v.seat(1, 3, 11, "brown", True)
    v.eq(1, 3, 7, "simulated:altitude_sensor", face="floor", facing="south", dial="radial")
    v.eq(0, 3, 11, "simulated:physics_assembler", face="floor", facing="north")
    v.fill(0, 4, 13, 0, 4, 13, "minecraft:barrel")
    v.eq(0, 3, 12, "create_flight_control:attitude_hold", top="up")
    v.floors = [("Cabine", 2, 5, 4)]
    air_text(v, "Monomotor de asa alta.", drive="Hélice de madeira no nariz, com portable_engine logo atrás. Para mais empuxo, trocar por propeller_bearing com velas.",
             control="steering_wheel dá o rumo e throttle_lever regula o motor. attitude_hold ajuda a manter o nivelamento. As superfícies móveis pedem "
                     "swivel_bearing na deriva e no profundor, montagem opcional.",
             mass="Bagagem no máximo de um barril atrás da cabine.")
    v.part(0, 6, 22, "simulated:swivel_bearing", 1, "eixo vertical", "opcional, na deriva, para leme móvel")
    v.part(1, 5, 21, "simulated:swivel_bearing", 2, "eixo leste-oeste", "opcional, no profundor, uma peça por lado")
    return v


@vehicle("p19_vehicle_biplane", validation="visual", title="Biplano de acrobacia", category="aviação", era=3,
         function="Treino e correio leve, com dois postos abertos em linha")
def biplane():
    v, red, wht, dark = V(12, 14, 24), painted("red"), painted("white"), painted("black")
    w = curve((2, 1.55), (9, 1.55), (19, .5))
    top, bot = curve((2, 5.5), (5, 5.6), (11, 5.6), (19, 5)), curve((2, 2.6), (8, 2.4), (19, 4))
    v.loft(tube(w, top, bot, 3.4), (2, 2, 6, 2, 18), lambda x, y, z: wht if z in (12, 13) else red, stair_cost=SC)
    # motor radial aparente
    def cowl(X, Y, Z):
        return np.hypot(X, Y - 4.5) <= 2.35
    v.loft(cowl, (2, 2, 6, 2, 3), lambda x, y, z: "create:brass_block" if z == 2 and abs(x) + abs(y - 4) == 2 else dark, hollow=False)
    v.eq(0, 4, 1, "aeronautics:wooden_propeller", facing="north", reversed="false")
    v.eq(0, 4, 2, "simulated:red_portable_engine", facing="north")
    # postos abertos
    for z in (8, 11):
        v.clear(0, 3, z, 0, 6, z), v.seat(0, 3, z, "brown")
        v.put(0, 5, z - 1, red), v.put(0, 6, z - 1, "minecraft:glass_pane")
        v.fill(1, 5, z, 1, 5, z, AIR)
        v.put(1, 5, z, wood("dark_oak").sl())
        v.put(0, 2, z, red)
    v.eq(0, 4, 10, "simulated:steering_wheel", facing="south", on_floor="true")
    v.eq(0, 4, 7, "simulated:altitude_sensor", face="floor", facing="south", dial="radial")
    v.put(0, 3, 10, red), v.put(0, 3, 7, red)
    v.eq(0, 3, 9, "simulated:physics_assembler", face="floor", facing="north"), v.put(0, 2, 9, red)
    v.put(0, 5, 9, red), v.put(0, 4, 9, AIR)
    v.eq(1, 4, 11, "simulated:throttle_lever", face="wall", facing="west")
    # asas em par, montantes e cabos
    wing(v, 3, 6, 4, 9, "red", tip="white", start=2)
    wing(v, 7, 5, 4, 10, "red", tip="white")
    for x in (4, 8):
        for z in (6, 8):
            v.fill(x, 4, z, x, 6, z, FENCE)
    for z in (5, 7):
        v.put(1, 6, z, FENCE)
    v.put(1, 5, 5, red)
    v.fill(1, 3, 6, 1, 3, 9, red)
    # cauda
    wing(v, 5, 16, 3, 4, "red", tip="white", start=1)
    fin(v, 0, 5, 16, 4, 4, "red", .6, tip="white")
    v.put(0, 5, 16, red), v.put(0, 5, 17, red), v.put(0, 4, 18, red)
    # trem fixo
    v.put(1, 2, 6, red), v.fill(1, 1, 6, 1, 1, 6, dark), v.put(0, 1, 6, FENCE), v.wheel(2, 1, 6, "tire"), v.put(2, 2, 6, FENCE)
    v.fill(0, 1, 17, 0, 3, 17, FENCE), v.put(0, 0, 17, TIRE)
    v.floors = [("Postos", 2, 6, 4)]
    air_text(v, "Asa dupla e fuselagem estreita.",
             drive="Hélice de madeira única com portable_engine no nariz. O escape do motor precisa ficar livre.",
             control="Piloto no assento traseiro com steering_wheel e throttle_lever. O dianteiro leva passageiro ou carta.",
             mass="Com piloto sozinho, voar do assento traseiro e pôr lastro no dianteiro se o nariz subir.",
             safety="Cabine aberta, sem proteção contra queda. Primeira saída em linha reta, sem acrobacia.")
    v.part(0, 6, 18, "simulated:swivel_bearing", 1, "eixo vertical", "opcional, para leme móvel")
    return v


@vehicle("p19_vehicle_seaplane", validation="visual", title="Hidroavião bimotor", category="aviação", era=5, organization="Abyssal Research",
         function="Patrulha costeira e resgate com pouso na água")
def seaplane():
    v, blue, wht, dark = V(20, 18, 38), painted("blue"), painted("white"), painted("gray")
    w = curve((1, .6), (4, 2.5), (8, 3.5), (19, 3.5), (25, 2.5), (33, .8))
    top = curve((1, 4.2), (4, 5.2), (6.5, 5.6), (8.5, 7.4), (13, 7.4), (20, 6.8), (33, 7.2))
    keel = curve((1, 3), (4, 1.3), (8, .4), (17, .2), (17.9, .2), (18.4, 1.4), (25, 3.2), (33, 5.6))
    chine = curve((1, 3.6), (8, 2.0), (18, 1.8), (26, 3.6), (33, 6))

    def hull(X, Y, Z):
        a, half = np.abs(X), w(Z)
        t = top(Z)
        cap = Y <= t - (np.clip(a / half, 0, 1) ** 3.5) * 1.6
        vee = Y >= keel(Z) + (chine(Z) - keel(Z)) * np.clip(a / half, 0, 1)
        return (a <= half) & cap & vee
    v.loft(hull, (4, 0, 7, 1, 32), lambda x, y, z: blue if y < 3 + (z > 20) + (z > 27) else wht, stair_cost=SC)
    # cabine de comando envidraçada
    v.clear(0, 3, 8, 2, 5, 20), v.fill(0, 2, 7, 2, 2, 20, "minecraft:spruce_planks"), v.fill(0, 6, 8, 1, 6, 13, AIR)
    v.fill(0, 5, 7, 2, 5, 7, GLASS), v.fill(0, 6, 8, 1, 6, 8, GLASS), v.fill(0, 6, 7, 1, 6, 7, wht.sl()), v.put(0, 3, 7, wht), v.fill(0, 4, 7, 2, 4, 7, wht)
    v.fill(3, 5, 8, 3, 5, 10, GLASS), v.put(2, 6, 8, wht), v.fill(2, 6, 9, 2, 6, 10, wht)
    for z in (13, 15):
        v.put(3, 4, z, GLASS)
    # bolhas laterais de observação
    v.fill(3, 4, 18, 3, 5, 20, GLASS), v.fill(4, 4, 18, 4, 5, 20, "minecraft:light_blue_stained_glass")
    v.fill(4, 3, 18, 4, 3, 20, blue.sl("top")), v.fill(4, 6, 18, 4, 6, 20, wht.sl()), v.fill(3, 6, 18, 3, 6, 20, wht)
    v.fill(3, 4, 18, 3, 5, 20, AIR), v.fill(3, 3, 18, 3, 3, 20, wht), v.fill(3, 3, 21, 3, 6, 21, wht), v.fill(0, 2, 19, 2, 2, 20, blue)
    v.door(3, 3, 12, "createdeco:zinc_door", "east", sym=True), v.put(3, 5, 12, wht)
    v.put(4, 2, 12, "minecraft:spruce_slab")
    # pilone e asa parassol
    v.fill(0, 7, 11, 1, 8, 15, wht), v.fill(0, 7, 10, 0, 8, 10, wht), v.put(0, 8, 16, wht.st("north", "bottom"))
    wing(v, 9, 10, 6, 17, "white", tip="blue")
    v.fill(0, 9, 11, 2, 9, 15, wht.sl())
    strut(v, 3, 6, 3, 13)
    # motores na asa
    for z in range(8, 14):
        v.put(6, 9, z, dark), v.put(6, 10, z, dark.sl() if z in (8, 13) else dark), v.put(5, 9, z, dark), v.put(7, 9, z, dark)
    v.eq(6, 9, 7, "aeronautics:andesite_propeller", True, facing="north", reversed="false")
    v.eq(6, 9, 8, "simulated:blue_portable_engine", True, facing="north")
    # flutuadores das pontas
    for z in range(10, 15):
        v.put(16, 5, z, blue if 10 < z < 14 else blue.st("south" if z == 10 else "north", "top")), v.put(16, 6, z, wht if 10 < z < 14 else wht.st("south" if z == 10 else "north"))
    v.fill(16, 7, 11, 16, 8, 11, FENCE), v.fill(16, 7, 13, 16, 8, 13, FENCE)
    # cauda alta
    fin(v, 0, 7, 28, 6, 5, "white", .45, tip="blue")
    v.fill(0, 7, 29, 0, 7, 31, wht)
    wing(v, 10, 29, 3, 6, "white", tip="blue", start=1)
    v.put(0, 10, 30, wht), v.put(0, 10, 31, wht)
    v.fill(0, 13, 32, 0, 13, 32, LAMP)
    # posto e equipamento
    cockpit(v, 3, 8), v.seat(1, 3, 9, "blue", True)
    v.eq(1, 3, 8, "simulated:navigation_table", facing="up")
    v.eq(2, 3, 9, "simulated:altitude_sensor", face="floor", facing="south", dial="linear")
    v.eq(0, 3, 16, "create_flight_control:attitude_hold", top="up"), v.eq(0, 3, 17, "create_flight_control:altitude_hold", facing="north", top="up")
    v.eq(0, 3, 15, "simulated:physics_assembler", face="floor", facing="north")
    for z in (13, 14):
        v.seat(2, 3, z, "light_blue", True)
    v.seat(2, 3, 19, "light_blue", True)
    v.put(1, 3, 20, "minecraft:barrel"), v.put(0, 3, 20, "minecraft:barrel")
    v.headlight(0, 4, 0, sym=False)
    v.floors = [("Cabine e bolhas", 2, 6, 4)]
    air_text(v, "Asa sobre pilone e casco em V.",
             drive="Duas hélices de andesito, uma por motor. Girar em sentidos opostos para anular o torque.",
             control="Dois lugares lado a lado. steering_wheel à esquerda, throttle_lever no centro para os dois motores. attitude_hold e altitude_hold do Flight Control "
                     "ficam no salão.",
             mass="O casco flutua pelo volume. Conferir a linha d'água com a fuselagem vazia e só depois embarcar carga.",
             safety="Pousar contra a onda e com o nariz levemente alto. Não abrir a porta lateral antes de parar. Levar boia e respirador.",
             pend="Vedação do casco e altura da linha d'água precisam de teste na água.")
    v.part(2, 3, 11, "create_high_seas:anchor", 1, "no piso, com corda pela porta", "opcional, pesa 20 e exige compensar o equilíbrio")
    return v


@vehicle("p19_vehicle_cargo_plane", validation="visual", title="Cargueiro quadrimotor", category="aviação", era=7, organization="Atlas Aerospace",
         function="Transporte de máquinas e veículos leves com rampa traseira")
def cargo_plane():
    v, gray, wht, blue = V(26, 24, 60), painted("light_gray"), painted("white"), painted("blue")
    dark = painted("gray")
    w = curve((1, 1.0), (4, 3.2), (9, 4.5), (33, 4.5), (41, 3.0), (52, .8))
    top = curve((1, 4.6), (4, 6.6), (6.5, 7.6), (9, 10), (34, 10), (52, 10))
    bot = curve((1, 3.4), (4, 1.6), (9, 1), (31, 1), (52, 8.2))
    v.loft(tube(w, top, bot, 2.7), (5, 1, 9, 1, 51), lambda x, y, z: blue if y == 5 and z < 40 else gray if y < 5 else wht, stair_cost=SC)
    # porão: 7 de largura e 6 de altura
    v.clear(0, 3, 13, 3, 7, 33), v.clear(0, 8, 13, 2, 8, 33)
    v.fill(0, 2, 6, 3, 2, 33, "create:industrial_iron_block"), v.fill(0, 2, 13, 1, 2, 33, "create:andesite_casing")
    # rampa traseira baixada
    for i in range(6):
        v.fill(0, 3 + i, 34 + i, 2, 7 if i < 4 else 8, 34 + i, AIR)
    for i, (y, kind) in enumerate(((2, "top"), (2, "bottom"), (1, "top"), (1, "bottom"), (0, "top"), (0, "bottom"))):
        v.fill(0, y, 34 + i, 2, y, 34 + i, dark.sl(kind))
        v.fill(3, y, 34 + i, 3, y, 34 + i, dark.sl(kind))
    for z in range(34, 40):
        for y in range(0, 8):
            for x in range(0, 3):
                if v.get(x, y, z) != AIR and "gray_painted_slab" not in v.get(x, y, z) and y < 4 + (z - 34) // 2:
                    v.put(x, y, z, AIR)
    # cabine em nível com o porão, para-brisa em faixa
    v.clear(0, 3, 6, 2, 6, 11), v.clear(0, 7, 9, 2, 7, 11), v.fill(0, 3, 4, 1, 4, 5, dark), v.fill(0, 5, 4, 1, 5, 5, AIR)
    v.fill(0, 4, 6, 3, 4, 7, "create:andesite_casing"), v.fill(0, 3, 6, 3, 3, 7, dark)
    v.fill(0, 5, 6, 2, 7, 8, AIR)
    v.fill(0, 4, 8, 2, 4, 8, "create:andesite_casing"), v.fill(0, 3, 8, 2, 3, 8, dark)
    v.put(0, 3, 9, k.stair("minecraft:spruce_stairs", "north"))
    for x in range(0, 3):
        for y, z in ((7, 6), (6, 5), (6, 4), (7, 7), (8, 7), (8, 8)):
            if v.get(x, y, z) != AIR:
                v.put(x, y, z, "minecraft:light_blue_stained_glass")
    v.swap(3, 6, 5, 4, 7, 7, "minecraft:light_blue_stained_glass")
    v.fill(0, 3, 12, 3, 7, 12, wht), v.fill(0, 8, 12, 2, 8, 12, wht), v.door(0, 3, 12, "createdeco:zinc_door", "north")
    v.door(4, 3, 14, "createdeco:zinc_door", "east", sym=False), v.fill(4, 5, 14, 4, 5, 14, blue, False)
    for z in range(17, 32, 4):
        v.swap(4, 6, z, 4, 6, z, "minecraft:light_blue_stained_glass")
    # asa alta
    wing(v, 10, 15, 8, 24, "light_gray", tip="blue", taper=.16)
    v.fill(0, 10, 14, 3, 10, 23, wht), v.fill(0, 11, 15, 2, 11, 22, wht.sl())
    for x in (9, 17):
        for z in range(11, 19):
            end = z in (11, 18)
            v.fill(x - 1, 9, z, x + 1, 9, z, gray if not end else gray.sl("top"))
            v.put(x, 8, z, gray if not end else gray.st("south" if z == 11 else "north", "top"))
            v.put(x, 10, z, wht if z < 15 else wht.sl())
        v.eq(x, 9, 11, "simulated:gray_portable_engine", True, facing="north")
        v.eq(x, 9, 10, "aeronautics:propeller_bearing", True, facing="north")
        for d in (1, 2, 3):
            v.put(x, 9 + d, 9, sail("black", "z")), v.put(x, 9 - d, 9, sail("black", "z"))
            v.put(x + d, 9, 9, sail("black", "z")), v.put(x - d, 9, 9, sail("black", "z"))
        v.put(x, 9, 9, "create:andesite_casing")
    # cauda
    fin(v, 0, 10, 43, 9, 9, "light_gray", .6, tip="blue")
    v.fill(0, 10, 41, 0, 10, 51, wht)
    wing(v, 9, 46, 5, 10, "light_gray", tip="blue", start=1, taper=.2)
    v.put(0, 18, 51, LAMP)
    v.put(24, 10, 14, LAMP, False), v.put(-24, 10, 14, "minecraft:sea_lantern", False)
    # trem: quatro rodas principais em carenagem e bequilha
    for z in (19, 23):
        v.wheel(4, 1, z)
    v.fill(4, 1, 17, 4, 2, 25, gray), v.fill(5, 3, 17, 5, 3, 25, gray.sl()), v.fill(5, 2, 21, 5, 2, 21, gray)
    for z in (19, 23):
        v.eq(4, 1, z, "offroad:wheel_mount", True, facing="east")
    v.fill(4, 2, 18, 4, 2, 24, gray)
    v.fill(0, 1, 6, 0, 1, 7, dark), v.wheel(1, 1, 7, "tire")
    # postos, assentos dobráveis e carga
    cockpit(v, 5, 6), v.seat(1, 5, 7, "blue", True), v.seat(2, 3, 11, "blue", True)
    v.eq(1, 5, 6, "create_flight_control:attitude_display", facing="south")
    v.eq(2, 5, 6, "simulated:navigation_table", facing="up"), v.eq(-2, 5, 6, "simulated:altitude_sensor", face="floor", facing="south")
    v.eq(2, 3, 10, "create_flight_control:flight_control_computer", facing="north", top="up")
    v.eq(-2, 3, 10, "create_flight_control:altitude_hold", facing="north", top="up"), v.eq(-2, 3, 9, "create_flight_control:attitude_hold", top="up")
    v.eq(2, 3, 9, "simulated:physics_assembler", face="floor", facing="north")
    for z in range(16, 32, 2):
        v.seat(3, 3, z, "blue", True)
    for z in (18, 24):
        v.fill(-1, 3, z, 1, 4, z + 2, "create:cardboard_block" if z == 18 else "minecraft:barrel", False)
        v.put(0, 5, z + 1, "create:cardboard_block")
    for z in (15, 20, 25, 30):
        v.put(0, 9, z, "minecraft:sea_lantern")
    v.floors = [("Porão e cabine", 2, 8, 5)]
    air_text(v, "Asa alta e porão longo.",
             drive="Quatro propeller_bearing com quatro pás de vela cada. As pás são coladas entre si e ao centro, nunca à asa. Girar os pares em sentidos opostos.",
             control="flight_control_computer na antecâmara, com attitude_hold e altitude_hold. steering_wheel e throttle_lever no comando elevado. Programar limites "
                     "e testar um eixo por vez.",
             mass="Centralizar a carga entre as duas fileiras de rodas principais. As caixas do porão são amostra e saem antes do primeiro voo.",
             fuel="Um portable_engine por hélice, todos vazios. Verificar autonomia no Goggles antes de atravessar o mar.",
             safety="Fechar a rampa antes de voar. Não transportar passageiro com carga solta.",
             pend="A rampa é fixa e aberta. Para fechar, montar um swivel_bearing na dobradiça.")
    v.part(0, 2, 34, "simulated:swivel_bearing", 2, "eixo leste-oeste", "dobradiça da rampa, uma por lado")
    return v
