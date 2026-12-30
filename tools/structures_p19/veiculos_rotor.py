"""Helicópteros, VTOL e dirigível da fase 19 (Aeronautics, Simulated e Create Propulsion)."""
from __future__ import annotations

import numpy as np

from structures_p12 import kit as k
from structures_p19.base import AIR, st
from structures_p19.veiculos_ar import SC, air_text, cockpit, fin, sail, wing
from structures_p19.veiculos_nucleo import V, curve, linear, painted, plastic, tube, vehicle

BARS, LAMP, GLASS, LAND = "minecraft:iron_bars", "create:rose_quartz_lamp", "minecraft:glass", "minecraft:sea_lantern"
FENCE = "minecraft:dark_oak_fence"
BLUE_GLASS = "minecraft:light_blue_stained_glass"


def rotor(v, y, z, r, blades=4, color="black", tip="yellow", x=0, wide=1):
    """Mastro, mancal giroscópico e pás de vela. As pás se ligam só ao cubo."""
    v.eq(x, y, z, "aeronautics:gyroscopic_propeller_bearing", bool(x), facing="up")
    v.put(x, y + 1, z, "create:andesite_casing")
    for i in range(1, r + 1):
        s = sail(tip if i == r else color)
        for w in range(wide):
            v.put(x + i, y + 1, z + w, s), v.put(x - i, y + 1, z - w, s) if x or w else None
            if blades == 4:
                v.put(x + w, y + 1, z - i, s), v.put(x - w, y + 1, z + i, s)


def skin(v, inside, hw, y1, y2, z1, z2, mat):
    """Fecha a pele da fuselagem onde o recorte da cabine abriu buraco."""
    ok = lambda x, y, z: bool(inside(np.float64(x), np.float64(y + .5), np.float64(z + .5)))
    for x in range(0, hw + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                if ok(x, y, z) and not all(ok(x + a, y + b_, z + c) for a, b_, c in ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    v.put(x, y, z, mat, keep=True)


HELI = ("O gyroscopic_propeller_bearing gira só o cubo e as pás. As pás são velas coladas entre si e ao cubo, nunca à fuselagem.")


@vehicle("p19_vehicle_utility_helicopter", validation="visual", title="Helicóptero utilitário", category="aviação", era=5, organization="Aether Institute",
         function="Resgate, ligação entre bases e carga leve com quatro lugares")
def utility_helicopter():
    v, red, wht, dark = V(12, 16, 32), painted("red"), painted("white"), painted("gray")
    w = curve((3, .9), (6, 2.4), (8, 2.55), (13, 2.55), (17, 1.1), (28, .6))
    top = curve((3, 3.6), (6, 5.6), (8, 7), (14, 7), (18, 6.3), (28, 6))
    bot = curve((3, 2.6), (6, 2), (12, 2), (17, 4.2), (28, 5))
    v.loft(tube(w, top, bot, 2.8), (3, 2, 7, 3, 27), lambda x, y, z: wht if y == 4 and z > 8 else red, stair_cost=SC)
    # bolha de vidro
    v.clear(0, 3, 6, 1, 5, 12), v.fill(0, 2, 6, 1, 2, 12, "minecraft:spruce_planks")
    v.swap(0, 4, 4, 2, 6, 7, GLASS), skin(v, tube(w, top, bot, 2.8), 3, 4, 7, 4, 8, GLASS), v.swap(2, 5, 8, 2, 5, 11, GLASS)
    v.fill(0, 6, 8, 1, 6, 12, red), v.put(2, 5, 8, red), v.put(2, 4, 7, red), v.put(2, 6, 7, red)
    v.fill(0, 3, 13, 1, 5, 13, wht)
    v.door(2, 3, 8, "createdeco:zinc_door", "east", sym=True), v.door(2, 3, 10, "createdeco:zinc_door", "east", sym=True), v.put(2, 5, 10, GLASS), v.put(2, 5, 9, red), v.mount(2, 3, 8, True)
    # casa do rotor com motores e escapes
    v.body([(8, 7), (9, 8), (9.6, 8.5), (13, 8.5), (15, 7.5), (16.5, 6.5), (16.5, 6)], 1.5, red, hollow=False)
    v.put(1, 7, 8, dark.st("south")), v.put(0, 7, 8, "create:andesite_bars")
    v.put(1, 7, 10, "create:andesite_bars"), v.put(2, 7, 12, "minecraft:polished_basalt"), v.put(1, 7, 12, dark)
    v.eq(0, 7, 11, "simulated:red_portable_engine", facing="south")
    v.fill(0, 8, 11, 0, 8, 11, st("create:shaft", axis="y")), v.put(0, 8, 10, red), v.put(0, 8, 12, red)
    rotor(v, 9, 11, 9)
    # cauda: estabilizador, deriva e rotor lateral
    v.fill(0, 5, 18, 0, 5, 27, red), v.swap(0, 5, 22, 1, 6, 22, wht)
    wing(v, 5, 22, 2, 3, "white", tip="red", start=1)
    fin(v, 0, 6, 25, 4, 3, "red", .6, tip="white")
    v.fill(0, 6, 26, 0, 8, 26, red), v.fill(0, 4, 27, 0, 4, 27, FENCE)
    v.eq(1, 8, 26, "aeronautics:propeller_bearing", facing="east")
    v.put(2, 8, 26, "create:andesite_casing", False)
    for d in (1, 2):
        s = sail("black" if d == 1 else "yellow", "x")
        v.put(2, 8 + d, 26, s, False), v.put(2, 8 - d, 26, s, False), v.put(2, 8, 26 + d, s, False), v.put(2, 8, 26 - d, s, False)
    # esquis
    v.fill(2, 0, 4, 2, 0, 14, dark.sl("top")), v.put(2, 1, 3, dark.sl("bottom"))
    for z in (7, 12):
        v.put(2, 1, z, FENCE), v.put(1, 1, z, FENCE)
    # posto, assentos e serviço
    cockpit(v, 3, 6), v.seat(1, 3, 7, "black", True), v.seat(1, 3, 11, "black", True), v.seat(0, 3, 11, "black")
    v.eq(1, 3, 6, "simulated:altitude_sensor", face="floor", facing="south"), v.eq(0, 3, 12, "create_flight_control:attitude_hold", top="up")
    v.eq(1, 3, 12, "simulated:physics_assembler", face="floor", facing="north"), v.eq(-1, 3, 12, "create_flight_control:altitude_hold", facing="north", top="up")
    v.eq(2, 7, 9, "simulated:rope_winch", facing="east", axis_along_first="false"), v.put(0, 10, 11, "create:andesite_casing")
    v.put(0, 2, 5, LAND)
    v.floors = [("Cabine", 2, 6, 5)]
    air_text(v, "Rotor sobre a cabine.", drive="Rotor principal de quatro pás e nove velas por pá, movido pelo portable_engine da casa superior. " + HELI,
             control="throttle_lever regula a rotação e a altura. O rotor de cauda, no propeller_bearing leste, segura o giro. steering_wheel controla o rotor de cauda. "
                     "attitude_hold e altitude_hold ajudam no pairado.",
             mass="O rotor fica logo acima do meio da cabine. Lastro no nariz se a cauda baixar.",
             safety="Área livre de 21 blocos em volta do rotor. Primeiro teste a dois blocos do chão e com corda de segurança.",
             pend="A força do rotor de cauda precisa de ajuste em voo.")
    return v


@vehicle("p19_vehicle_heavy_helicopter", validation="visual", title="Helicóptero pesado", category="aviação", era=7, organization="Ascension Industries",
         function="Içamento de módulos e tropa com dois rotores em tandem e rampa traseira")
def heavy_helicopter():
    v, oli, dark, yel = V(14, 22, 50), painted("green"), painted("black"), painted("yellow")
    w = curve((3, 1.2), (6, 2.9), (9, 3.55), (34, 3.55), (41, 2.6))
    top = curve((3, 4.2), (6, 6.2), (9, 8), (34, 8), (41, 8))
    bot = curve((3, 3), (7, 2), (30, 2), (41, 5.6))
    v.loft(tube(w, top, bot, 3.2), (4, 2, 8, 3, 40), lambda x, y, z: oli, stair_cost=SC)
    v.clear(0, 3, 11, 2, 6, 32), v.fill(0, 2, 11, 2, 2, 33, "create:andesite_casing")
    # cabine envidraçada
    v.clear(0, 3, 6, 1, 5, 9), v.fill(0, 2, 6, 2, 2, 10, "create:industrial_iron_block"), v.clear(2, 3, 8, 2, 5, 9), v.clear(0, 6, 8, 2, 6, 9)
    for x in range(0, 5):
        for y in range(4, 8):
            for z in range(3, 10):
                if v.get(x, y, z) != AIR and "green" in v.get(x, y, z) and not (z == 9 or y == 7 and z > 7 or x == 1 and z < 5 and y > 5):
                    v.put(x, y, z, BLUE_GLASS)
    skin(v, tube(w, top, bot, 3.2), 4, 4, 8, 3, 9, BLUE_GLASS)
    v.fill(0, 3, 10, 2, 6, 10, oli), v.door(0, 3, 10, "createdeco:zinc_door", "north")
    v.fill(0, 7, 9, 3, 7, 9, oli)
    # pilones dos rotores: o de trás é mais alto
    v.body([(6, 7.6), (7.4, 9.4), (8.4, 10), (11.5, 10), (13, 8.6), (15, 7.8)], 1.5, oli, hollow=False)
    v.body([(29, 7.6), (31.5, 11.4), (33, 12.6), (34, 13), (39.5, 13), (41, 12), (41.5, 7.6)], lambda Y, Z: np.where(Y > 11.5, 1.0, 1.5), oli, max_hw=1.5, hollow=False)
    v.fill(0, 8, 14, 0, 8, 30, oli), v.fill(1, 8, 14, 1, 8, 30, oli.sl())                      # túnel do eixo
    for z in range(15, 30):
        v.put(0, 8, z, oli)
    rotor(v, 10, 10, 10), rotor(v, 13, 36, 10)
    # motores laterais traseiros
    for z in range(31, 38):
        v.fill(2, 9, z, 3, 10, z, dark if z in (31, 37) else oli)
    v.eq(2, 9, 33, "simulated:green_portable_engine", True, facing="south"), v.put(3, 9, 38, "minecraft:polished_basalt"), v.put(2, 9, 38, "minecraft:polished_basalt")
    v.fill(3, 8, 31, 3, 8, 37, oli), v.fill(2, 8, 31, 2, 8, 37, oli), v.put(3, 10, 31, "create:andesite_bars"), v.put(2, 10, 31, "create:andesite_bars")
    # rampa traseira baixada
    v.clear(0, 3, 33, 2, 6, 41)
    for i, (y, kind) in enumerate(((2, "bottom"), (1, "top"), (1, "bottom"), (0, "top"), (0, "bottom"))):
        v.fill(0, y, 34 + i, 2, y, 34 + i, painted("gray").sl(kind)), v.put(3, y, 34 + i, AIR)
        v.fill(0, y + 1, 34 + i, 2, y + 2, 34 + i, AIR)
    v.fill(3, 3, 34, 3, 6, 38, oli), v.fill(3, 7, 33, 3, 7, 39, oli), v.fill(0, 7, 33, 2, 7, 41, oli)
    v.fill(3, 2, 33, 3, 2, 34, oli), v.put(3, 3, 38, AIR), v.put(3, 3, 37, oli.st("north", "top")), v.put(3, 4, 38, oli.st("north", "top"))
    v.fill(0, 8, 41, 1, 11, 41, AIR), v.fill(0, 8, 40, 1, 11, 40, oli)
    # tanques laterais, janelas e trem
    def pod(X, Y, Z):
        e = np.minimum(Z - 13, 31 - Z)
        return (np.hypot(np.abs(X) - 4.0, (Y - 3)) <= np.minimum(1.5, .7 + e * .6)) & (e >= 0)
    v.loft(pod, (5, 1, 4, 13, 30), oli, hollow=False, keep=True, stair_cost=SC)
    for z in (13, 17, 21, 25, 29):
        v.swap(3, 5, z, 4, 5, z, "minecraft:glass")
    v.door(3, 3, 12, "createdeco:zinc_door", "east"), v.put(4, 3, 12, AIR, False), v.put(4, 4, 12, AIR, False), v.put(3, 5, 12, oli, False)
    for z in (14, 29):
        v.fill(3, 1, z, 3, 1, z, dark), v.wheel(3, 1, z, "tire")
    # bancos de lona, guincho e gancho de carga
    for z in range(14, 32, 2):
        v.seat(2, 3, z, "green", True)
    cockpit(v, 3, 6), v.seat(1, 3, 7, "black", True), v.eq(1, 3, 6, "create_flight_control:attitude_display", facing="south")
    v.eq(2, 3, 9, "create_flight_control:flight_control_computer", facing="north", top="up"), v.eq(-2, 3, 9, "create_flight_control:altitude_hold", facing="north", top="up")
    v.eq(0, 6, 22, "simulated:rope_winch", facing="down", axis_along_first="false"), v.eq(2, 3, 11, "simulated:physics_assembler", face="floor", facing="north")
    v.put(0, 2, 22, k.trapdoor("minecraft:iron_trapdoor", "north", "top"))
    for z in (12, 18, 26, 31):
        v.put(0, 7, z, LAND)
    v.put(0, 2, 5, LAND)
    v.floors = [("Porão e cabine", 2, 7, 5)]
    air_text(v, "Dois rotores iguais, um em cada ponta.", drive="Dois gyroscopic_propeller_bearing com quatro pás de dez velas. Devem girar em sentidos opostos. " + HELI,
             control="flight_control_computer na antecâmara, com altitude_hold. steering_wheel e throttle_lever no comando. Inclinar pela diferença entre o rotor da frente e o de trás.",
             mass="Carga interna entre as rodas. A carga externa pende do rope_winch, no centro do piso, sob o alçapão.",
             safety="Rotores em alturas diferentes, três blocos entre os discos. Área livre de 30 por 60 blocos. Fechar o alçapão antes de levar passageiros.",
             pend="Conferir a capacidade do guincho com carga de teste. A transmissão entre o motor traseiro e o rotor dianteiro é percurso a montar no túnel superior.")
    v.part(0, 8, 15, "create:shaft", 15, "eixo norte-sul", "no túnel superior, trocando a tábua, entre os dois mastros")
    return v


@vehicle("p19_vehicle_vtol_transport", validation="visual", title="Transporte VTOL", category="aviação", era=8, organization="Ascension Industries",
         function="Ligação rápida entre torres, plataformas e bases sem pista")
def vtol_transport():
    v, wht, dark, ora = V(18, 18, 44), plastic("white"), plastic("gray"), plastic("orange")
    w = curve((2, .8), (7, 3.2), (12, 3.55), (28, 3.55), (38, 1.6))
    top = curve((2, 4), (6, 5.4), (9, 7.2), (13, 8), (28, 8), (38, 7))
    bot = curve((2, 3), (7, 2), (28, 2), (38, 5))
    v.loft(tube(w, top, bot, 2.6), (4, 2, 8, 2, 37), lambda x, y, z: dark if y < 3 else ora if y == 4 and z > 9 else wht, stair_cost=SC)
    v.clear(0, 3, 8, 2, 6, 27), v.fill(0, 2, 8, 2, 2, 27, "create:andesite_casing"), v.clear(0, 3, 6, 1, 4, 7), v.fill(0, 2, 6, 1, 2, 7, "create:andesite_casing")
    for x in range(0, 4):
        for y in range(5, 8):
            for z in range(4, 12):
                if v.get(x, y, z) != AIR and x * 1.2 + y * .3 < 4.6 and not (z == 11):
                    v.put(x, y, z, "minecraft:black_stained_glass")
    v.fill(0, 5, 7, 1, 6, 8, AIR)
    skin(v, tube(w, top, bot, 2.6), 4, 5, 8, 4, 11, "minecraft:black_stained_glass")
    v.fill(0, 3, 12, 2, 6, 12, wht), v.fill(0, 7, 11, 2, 7, 12, wht), v.door(0, 3, 12, "createdeco:zinc_door", "north")
    for z in (15, 18, 21, 24):
        v.swap(3, 5, z, 4, 5, z + 1, "minecraft:light_blue_stained_glass")
    v.fill(3, 3, 14, 3, 5, 14, AIR, False), v.fill(4, 3, 14, 4, 5, 14, AIR, False), v.door(3, 3, 14, "createdeco:zinc_door", "east"), v.put(3, 5, 14, wht, False), v.mount(3, 3, 14)
    # canards e asa principal com quatro nacelas basculadas para cima
    for x in range(3, 13):
        chord = 4 if x < 11 else 3
        v.fill(x, 7, 9, x, 7, 8 + min(chord, 3), wht.sl("bottom")) if x < 10 else None
        v.fill(x, 7, 22 + (x - 3) // 4, x, 7, 28, (ora if x == 12 else wht).sl("bottom"))
    for (x, z) in ((10, 10), (13, 26)):
        def pod(X, Y, Z, x=x, z=z):
            r = np.hypot(np.abs(X) - x, Z - z - .5)
            return (r <= np.where((Y > 5) & (Y < 9), 1.9, 1.35)) & (Y >= 4) & (Y <= 10)
        v.loft(pod, (x + 2, 4, 9, z - 2, z + 2), lambda X, Y, Z: ora if Y == 6 else dark if Y in (4, 9) else wht, hollow=False, stair_cost=6)
        v.eq(x, 4, z, "createpropulsion:vector_thruster", True, facing="down")
        v.put(x, 9, z, "create:andesite_bars"), v.put(x, 10, z, AIR)
        v.fill(x, 3, z, x, 3, z, AIR)
    # empuxo de cruzeiro e cauda em V
    v.eq(1, 6, 38, "createpropulsion:thruster", True, facing="south", multi="false"), v.fill(0, 5, 36, 1, 7, 37, dark), v.put(0, 6, 38, dark)
    for i in range(6):
        for z in range(31 + i, 37 + i // 3):
            v.fill(2 + (i - 1) // 2 if i > 1 else 2, 8 + i, z, 2 + i // 2, 8 + i, z, (ora if i == 5 else wht).full)
    v.fill(2, 7, 31, 2, 7, 36, wht)
    # tanques, trem retrátil baixado e luzes
    v.fill(0, 3, 28, 2, 6, 28, wht), v.fill(0, 7, 28, 2, 7, 28, wht)
    for x, z in ((2, 26), (2, 16)):
        v.fill(x, 1, z, x, 1, z, dark), v.wheel(x, 1, z, "tire")
    v.fill(0, 1, 6, 0, 1, 6, dark), v.wheel(1, 1, 6, "tire")
    cockpit(v, 3, 6), v.seat(1, 3, 8, "black", True), v.put(1, 3, 7, AIR)
    v.eq(1, 3, 6, "create_flight_control:attitude_display", facing="south"), v.eq(2, 3, 11, "create_flight_control:flight_control_computer", facing="north", top="up")
    v.eq(-2, 3, 11, "create_flight_control:altitude_hold", facing="north", top="up"), v.eq(2, 3, 10, "create_flight_control:attitude_hold", top="up"), v.eq(-2, 3, 10, "simulated:gimbal_sensor")
    v.eq(0, 3, 27, "mekanism:basic_energy_cube", facing="north"), v.eq(2, 3, 27, "simulated:physics_assembler", face="floor", facing="north")
    for z in range(15, 26, 2):
        v.seat(2, 3, z if z != 15 else 16, "orange", True)
    for z in (10, 16, 22, 26):
        v.put(0, 7, z, LAND)
    v.floors = [("Cabine e salão", 2, 7, 5)]
    air_text(v, "Quatro nacelas em volta do centro.",
             drive="Quatro vector_thruster voltados para baixo nas nacelas, para subida e pairado, e dois thruster na cauda para cruzeiro.",
             control="flight_control_computer com altitude_hold e attitude_hold. Cada nacela recebe um canal de redstone próprio. throttle_lever regula os dois da cauda.",
             fuel="vector_thruster usa FE: ligar as nacelas ao energy cube por createpropulsion:cable. Os thruster usam combustível líquido, turpentina pelo guia do mod. "
                  "Cubo e tanques saem vazios.",
             mass="As nacelas dianteiras têm menos braço que as traseiras. Nivelar com potência diferente por par.",
             safety="Decolar em plataforma livre de blocos inflamáveis, com 15 blocos em volta das nacelas. Prever pouso com um motor apagado.",
             pend="Conferir a face de saída do vector_thruster e do thruster com redstone baixa, preso ao chão.")
    v.part(0, 3, 29, "createpropulsion:platinum_fluid_tank", 2, "de pé", "opcional, atrás da antepara traseira, para turpentina")
    v.part(3, 7, 24, "createpropulsion:cable", 24, "pela asa", "do cubo às quatro nacelas")
    return v


@vehicle("p19_vehicle_scout_airship", validation="visual", title="Dirigível de reconhecimento", category="aviação", era=5, organization="Aether Institute",
         function="Mapeamento lento, observação e apoio a expedições")
def scout_airship():
    v, wood_, brass, dark = V(13, 34, 60), "minecraft:dark_oak_planks", "create:brass_casing", painted("brown")
    cy, L0, L1 = 20.5, 2, 52
    r = curve((2, 1.2), (8, 5.4), (18, 8.5), (32, 8.5), (46, 4), (52, 1.4))

    def cloth(x, y, z):
        c = "red" if abs(y - 20) <= 1 or z in (18, 32) else "white"
        return f"aeronautics:{c}_envelope"

    def balloon(X, Y, Z):
        return (np.hypot(X, (Y - cy) * 1.05) <= r(Z)) & (Z >= L0) & (Z <= L1)
    v.loft(balloon, (9, 11, 29, L0, L1 - 1), cloth, tight=True, smooth=False)
    # cauda em cruz
    for i in range(7):
        a = 41 + i // 2
        for z in range(a, 52):
            y0, x0 = int(cy + r(z)) - 1, int(r(z)) - 1
            s, t = sail("red" if i > 4 else "white", "x"), sail("red" if i > 4 else "white")
            v.put(0, y0 + i, z, s, keep=True), v.put(0, int(cy - r(z)) + 1 - i, z, s, keep=True) if i < 6 else None
            v.put(x0 + i, 20, z, t, keep=True)
    # gôndola com casco de barco
    w = curve((14, .7), (19, 2.6), (22, 2.6), (32, 2.6), (37, 1.4))
    top, bot = curve((14, 7), (18, 6), (37, 6)), curve((14, 4.6), (19, 3), (31, 3), (37, 4.4))

    def hull(X, Y, Z):
        q = np.clip((Y - bot(Z)) / 1.6, 0, 1) ** .5
        return (np.abs(X) <= w(Z) * q + .02) & (Y >= bot(Z)) & (Y <= top(Z)) & (Z >= 14) & (Z <= 37)
    v.loft(hull, (3, 3, 6, 14, 36), lambda x, y, z: painted("red") if y == 5 else dark, stair_cost=SC)
    v.clear(0, 5, 18, 1, 6, 34), v.fill(0, 4, 17, 2, 4, 35, wood_), v.put(2, 4, 17, AIR), v.put(2, 4, 35, AIR), v.put(2, 4, 34, AIR)
    # casa de comando envidraçada e convés aberto atrás
    for z in range(18, 27):
        v.put(2, 5, z, dark), v.put(2, 6, z, GLASS if z not in (18, 22, 26) else dark), v.put(2, 7, z, GLASS if z not in (18, 22, 26) else dark)
    for z in (18, 26):
        v.fill(0, 5, z, 1, 7, z, dark)
    v.fill(0, 6, 18, 1, 7, 18, GLASS), v.fill(1, 6, 26, 1, 7, 26, GLASS), v.door(0, 5, 26, "minecraft:dark_oak_door", "south")
    v.fill(0, 8, 17, 2, 8, 27, painted("red").sl()), v.fill(0, 8, 18, 1, 8, 26, wood_), v.fill(2, 8, 18, 2, 8, 26, wood_)
    v.clear(0, 5, 19, 1, 7, 25)
    for z in range(27, 35):
        v.put(2, 5, z, dark), v.put(2, 6, z, "minecraft:dark_oak_fence") if v.get(2, 5, z) != AIR else None
    v.fill(0, 5, 35, 1, 5, 35, dark), v.fill(0, 6, 35, 1, 6, 35, "minecraft:dark_oak_fence")
    # embarque: escada de mão a leste e portão na amurada
    v.fill(2, 3, 32, 2, 4, 32, dark, False), v.fill(3, 3, 32, 3, 5, 32, st("create:andesite_ladder", facing="east"), False)
    v.put(2, 6, 32, st("minecraft:dark_oak_fence_gate", facing="east", in_wall=False, open=False, powered=False), False)
    # cabos de sustentação até a barriga do balão
    for z in (18, 22, 26, 30, 34):
        y = 9 if z < 27 else 7
        while y < 30 and v.get(2, y, z) == AIR:
            v.put(2, y, z, st("minecraft:chain", axis="y") if y > 8 or z > 26 else wood_)
            y += 1
    # queimadores voltados para a boca do balão, sobre a cobertura e o convés
    for z in (22, 29):
        base_y = 9 if z == 22 else 9
        if z == 29:
            v.fill(0, 5, z, 0, 8, z, "minecraft:dark_oak_fence"), v.put(0, 8, z, brass)
        v.eq(0, base_y, z, "aeronautics:adjustable_burner", powered="false", variant="fire")
    # mangas de ar quente: abertura na barriga
    for z in (22, 29):
        for y in range(10, 14):
            if v.get(0, y, z) != AIR:
                v.put(0, y, z, AIR), v.put(1, y, z, "aeronautics:red_envelope"), v.put(0, y, z - 1, "aeronautics:red_envelope"), v.put(0, y, z + 1, "aeronautics:red_envelope")
    # propulsão lateral
    v.fill(3, 6, 28, 5, 6, 28, wood_), v.fill(3, 5, 28, 3, 5, 28, wood_), v.put(2, 6, 28, wood_)
    v.fill(6, 6, 27, 6, 6, 29, brass), v.eq(6, 6, 28, "simulated:red_portable_engine", True, facing="south"), v.eq(6, 6, 30, "aeronautics:propeller_bearing", True, facing="south")
    v.put(6, 6, 31, "create:andesite_casing")
    for d in (1, 2):
        for a, b_ in ((d, 0), (-d, 0), (0, d), (0, -d)):
            v.put(6 + a, 6 + b_, 31, sail("brown", "z"))
    # interior
    cockpit(v, 5, 19, seats=(0,)), v.seat(0, 5, 20, "red"), v.eq(1, 5, 19, "simulated:throttle_lever", face="floor", facing="north"), v.eq(-1, 5, 19, "simulated:altitude_sensor", face="floor", facing="south")
    v.eq(-1, 5, 22, "simulated:navigation_table", facing="up"), v.eq(1, 5, 22, "minecraft:cartography_table"), v.eq(1, 5, 21, "simulated:physics_assembler", face="floor", facing="north")
    v.put(1, 5, 24, k.S("minecraft:red_bed", facing="south", part="foot", occupied=False), False), v.put(1, 5, 25, k.S("minecraft:red_bed", facing="south", part="head", occupied=False), False)
    v.put(-1, 5, 25, "minecraft:barrel", False), v.put(-1, 5, 24, "minecraft:smoker", False), v.put(0, 7, 22, k.lantern(True))
    v.eq(0, 5, 33, "simulated:rope_winch", facing="up", axis_along_first="false"), v.put(1, 5, 34, "minecraft:barrel")
    v.put(0, 3, 24, LAND), v.put(0, 4, 13, st("bellsandwhistles:headlight", face="wall", facing="north")) if v.get(0, 4, 14) != AIR else None
    v.floors = [("Gôndola", 4, 8, 4)]
    air_text(v, "Balão grande sobre gôndola leve.", drive="Dois propeller_bearing laterais voltados para trás, com quatro pás de vela e um portable_engine cada.",
             control="Os dois adjustable_burner recebem redstone e definem a altitude pelo ar quente. O giro vem da diferença entre os motores. throttle_lever regula os dois.",
             extra="O balão precisa ficar oco e fechado, com abertura só sobre cada queimador. Reparar qualquer envelope que falte antes de aquecer.",
             fuel="Queimadores apagados e sem combustível. Consultar no Ponder do Aeronautics o combustível aceito e levar o dobro da ida.",
             mass="A gôndola pende no meio do balão. Baús perto do centro.",
             safety="Amarrar com o rope_winch de popa antes de aquecer. Evitar vento, teto baixo e fogo aberto perto do tecido.",
             pend="Volume de ar quente e teto de voo dependem da leitura do Goggles no queimador.")
    return v
