"""Plantas de infraestrutura: estaleiro orbital, plataforma de lançamento e base planetária pressurizada."""
import random

from structures_p19.espaco_kit import *

GRAY, LGRAY, ORANGE, YELLOW, AND = "minecraft:gray_concrete", "minecraft:light_gray_concrete", "minecraft:orange_concrete", "minecraft:yellow_concrete", "minecraft:polished_andesite"
TANK = S("create:fluid_tank", bottom=False, top=False, shape="plain")


@plan("p19_space_plan_orbital_shipyard", title="Estaleiro orbital", category="estações", function="Doca de montagem para naves de até 21x21x50",
      era=9, organization="Atlas Aerospace", dimension="ad_astra:earth_orbit", validation="visual", floating_ok=True,
      floors=[("Módulo de controle", 5, 10, 7), ("Eixo da doca", 18, 24, 21)],
      manual=["Insumos principais: andaimes de aço e alumínio, sheetmetal_iron, concreto branco e laranja, industrial_iron_block. Lista exata na mesa do Schematicannon.",
              "Orientação: boca da doca para o norte e o sul. Vão livre octogonal de 21 blocos, centro em (22,21).",
              "Módulo de controle: conector único na face leste, centro em (44,7,34) e piso em y=5. Encostar um módulo de estação da mesma série.",
              "Montagem: ancorar a nave nos seis berços laranja e só remover os andaimes depois de montar o corpo físico. O berço não pode entrar na seleção do Physics Assembler.",
              "Pontes rolantes: trilhos em y=33. A ponte é fixa; trocar por gantry_shaft e gantry_carriage do Create para mover.",
              "Energia: seis ad_astra:solar_panel no dorso, em y=38. Levar cabo pelo quadro de z=34 até o energizer em (36,6,31).",
              "Suprimento: schematicannon e baú vão no estrado em (10,6,34); não acompanham a planta.",
              "Limitações: braços e guinchos estruturais. A quilha dentro da doca é um gabarito opcional de 1 bloco por costela."],
      compatibility="Create + Ad Astra · impressão e montagem física pendentes")
def orbital_shipyard():
    c = canvas(47, 42, 68)
    cx, cy, R = 22, 21, 13
    oct_ = lambda u, v: max(abs(u), abs(v), (abs(u) + abs(v)) / 1.4)  # noqa: E731
    # Seven octagonal frames, two chords thick, joined by longerons at the eight corners.
    frames = list(range(3, 65, 10))
    for z in range(3, 64):
        fr = z in frames
        for u in range(-R - 3, R + 4):
            for v in range(-R - 3, R + 4):
                d = oct_(u, v)
                if fr and (R - .5 < d <= R + .5 or R + 1.6 < d <= R + 2.6):
                    k.put(c, cx + u, cy + v, z, STEELSCAF if d < R + 1 else IRON)
                elif fr and R + .5 < d <= R + 1.6 and (u + v) % 3 == 0:
                    k.put(c, cx + u, cy + v, z, ALUFENCE)
        for u, v in ((R, 5), (R, -5), (-R, 5), (-R, -5), (5, R), (-5, R), (5, -R), (-5, -R)):
            k.put(c, cx + u, cy + v, z, STEELSCAF, keep=True)
            if z % 10 in (7, 8, 9) and abs(u) == R:  # side bracing
                for w in (z % 10 - 7, z % 10 - 6):  # two steps per slice keep the brace continuous
                    k.put(c, cx + u, cy + (v - w if v > 0 else v + w), z, ALUFENCE, keep=True)
    for z in frames:  # beacon and flood lights
        for u, v in ((R + 2, 0), (-R - 2, 0)):
            k.put(c, cx + u, cy + v, z, BLUE)
        for u, v in ((9, 9), (-9, 9), (9, -9), (-9, -9)):
            k.put(c, cx + u, cy + v, z, LAMP)
    # Work decks along both walls at three levels, linked by ladders.
    for s in (-1, 1):
        for y in (15, 21, 27):
            x = cx + s * (R - 1)
            k.fill(c, x, y - 1, 4, x, y - 1, 62, GRATE)
            k.fill(c, x - s, y - 1, 4, x - s, y - 1, 62, GRATE)
            for z in range(4, 63):
                k.put(c, x - s, y, z, ALUFENCE)
        for z in (18, 48):
            for y in range(15, 28):
                k.put(c, cx + s * (R - 1), y, z, S("minecraft:ladder", facing="west" if s > 0 else "east", waterlogged=False))
                k.put(c, cx + s * R, y, z, STEEL)
    # Orange cradles holding a keel with open ribs: the ship being built.
    for z in (12, 32, 52):
        for s in (-1, 1):
            line(c, (cx + s * (R - 3), cy - 7, z), (cx + s * 4, cy - 4, z), ORANGE)
            k.put(c, cx + s * (R - 2), cy - 7, z, STEEL)
    k.fill(c, cx - 1, cy - 4, 10, cx + 1, cy - 4, 54, "create:industrial_iron_block")
    for z in range(12, 54, 4):
        r = 4.6 if z < 44 else 4.6 - (z - 44) * .28
        done = z >= 34
        for u in range(-6, 7):
            for v in range(-6, 7):
                d = math.hypot(u, v)
                if r - .65 < d <= r + .35 and (v < 3 or done or abs(u) > 3):
                    k.put(c, cx + u, cy + v, z, STEEL)
                    if done and v < 2 and z < 50:
                        for q in (1, 2, 3):
                            k.put(c, cx + u, cy + v, z + q, IRON if (z // 4 + u) % 3 else WHITE)
    k.fill(c, cx - 2, cy - 2, 34, cx + 2, cy - 2, 50, GRATE)
    # Overhead travelling cranes on twin rails.
    for x in (cx - 6, cx + 6):
        k.fill(c, x, cy + R - 1, 4, x, cy + R - 1, 62, "create:industrial_iron_block")
    for z in (24, 40):
        k.fill(c, cx - 7, cy + R - 2, z, cx + 7, cy + R - 2, z + 1, YELLOW)
        k.fill(c, cx - 1, cy + R - 3, z, cx + 1, cy + R - 3, z + 1, STEEL)
        k.fill(c, cx, cy + 6 + (z == 24) * 2, z, cx, cy + R - 4, z, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, cx, cy + 5 + (z == 24) * 2, z, "factory_blocks:hazard")
    k.fill(c, cx - 2, cy + 5, 23, cx + 2, cy + 6, 26, AIR)
    k.fill(c, cx - 2, cy + 6, 23, cx + 2, cy + 6, 25, WHITE)
    # Two articulated arms from the deck edge.
    for s, z in ((-1, 28), (1, 44)):
        a, b_, d = (cx + s * (R - 2), cy + 1, z), (cx + s * 9, cy + 7, z + 3), (cx + s * 5, cy + 4, z + 2)
        line(c, a, b_, WHITE)
        line(c, b_, d, WHITE)
        for p in (a, b_):
            k.put(c, *p, ORANGE)
        k.put(c, *d, S("minecraft:lightning_rod", facing="west" if s > 0 else "east", powered=False, waterlogged=False))
    # Control module slung below the south-east side with the standard port.
    mx, mz = 37, 34
    H = Hull(c).tube("x", 31, 42, 7, mz, 4.4).tube("x", 31, 28, 7, mz, 4.4, curve=ogive).tube("x", 41, 43, 7, mz, 2.9)
    H.shell(lambda x, y, z: STEEL if x in (31, 36, 41) else GLASS if y in (8, 9) and x in (32, 33, 34, 38, 39) else ORANGE if y == 10 and x < 41 else WHITE)
    H.deck(5, PLATE, below=STEELSCAF)
    port(c, "east", 44, 7, mz, deep=2)
    for x in (39, 40, 41):
        k.fill(c, x, 6, mz, x, 7, mz, AIR)
    console(c, 32, 6, mz - 3, "south", 3)
    console(c, 35, 6, mz + 3, "north", 3)
    eq(c, 36, 6, mz - 3, "ad_astra:energizer", facing="south")
    eq(c, 38, 6, mz - 3, "ad_astra:oxygen_loader", facing="south")
    eq(c, 38, 6, mz + 3, "ad_astra:oxygen_distributor", face="floor", facing="north")
    k.put(c, 39, 6, mz + 3, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 30, 6, mz, "create:light_blue_seat")
    hang(c, 32, mz, 40, mz, 6)
    # Access trunk from the control module up into the dock.
    k.fill(c, 33, 11, mz - 1, 35, 13, mz + 1, WHITE)
    k.fill(c, 34, 6, mz, 34, 13, mz, AIR)
    for y in range(6, 15):
        k.put(c, 34, y, mz, S("minecraft:ladder", facing="south", waterlogged=False))
        k.put(c, 34, y, mz - 1, STEEL)
    k.put(c, 34, 14, mz, S("minecraft:ladder", facing="south", waterlogged=False))
    k.put(c, 34, 15, mz, AIR)
    k.put(c, 34, 16, mz, AIR)
    k.put(c, 33, 15, mz, AIR)
    # Supply rack on the opposite side: container stack on its own pallet.
    k.fill(c, 5, 5, 26, 14, 5, 42, STEELSCAF)
    k.fill(c, 6, 5, 27, 13, 5, 41, GRATE)
    for y in (6, 7):
        for z, col in ((27, "blue"), (31, "brown"), (37, "gray")):
            for x in (6, 7) if y == 6 else (6,):
                k.fill(c, x, y, z, x, y, z + 2, S(f"createdeco:{col}_shipping_container", axis="z", large=False))
    for z in (28, 40):
        k.fill(c, 13, 6, z, 13, 8, z, STEELSCAF)
        line(c, (13, 8, z), (12, 14, z), STEELSCAF)
    # Solar back and fuel cylinders.
    for i, z in enumerate(range(8, 62, 10)):
        eq(c, cx, 38, z + 1, "ad_astra:solar_panel", facing="south")
        k.fill(c, cx, 35, z + 1, cx, 37, z + 1, ALUSCAF)
        if i % 2 == 0:
            for s in (-1, 1):
                solar(c, cx + s * 3, 37, z - 2, cx + s * 11, z + 4, "x")
                k.fill(c, cx + s, 37, z + 1, cx + s * 2, 37, z + 1, ALUSCAF)
    return c


@plan("p19_space_plan_launch_pad", title="Plataforma de lançamento terrestre", category="infraestrutura", function="Mesa, torre e abastecimento para foguetes de até 27x27",
      era=6, organization="Atlas Aerospace", dimension="minecraft:overworld", validation="visual",
      floors=[("Trincheira e base", 1, 7, 5), ("Mesa", 8, 13, 9)],
      manual=["Insumos principais: concreto cinza e branco, andesito polido, sheetmetal_iron, industrial_iron_block, andaimes de aço. Lista exata na mesa do Schematicannon.",
              "Orientação: trincheira de chamas aberta para o norte e o sul, com 5 blocos de largura. Torre a leste, tanques a oeste. Área de 65x61 nivelada; nada inflamável a 20 blocos das saídas.",
              "Mesa a 8 blocos do chão, livre em 29x29. Para foguete Ad Astra: os nove ad_astra:launch_pad estão no centro, em (31..33,9,29..31). Para foguete Cosmonautics: retirar os nove e apoiar o corpo no anel.",
              "Medidas do foguete pesado da série: base 27x27, porta de tripulação 57 blocos acima da base. A torre tem 60 blocos acima da mesa e braços em y=36, y=57 e y=64.",
              "Abastecimento: tanques vazios em (8,1..9,20) e (8,1..9,38). Ligar bomba mecânica em cada saída, tubo do Create pela ponte e hose_anchor em (40,36,30) e (40,57,30).",
              "Energia: quadro ao pé da torre, em (47,9,36). Elevador não incluído: há poço de 3x3 na torre para rope_pulley ou elevador do Create.",
              "Partida: evacuar, testar bombas sem foguete, conferir a trincheira livre, recolher os braços.",
              "Limitações: braços fixos. O dano do escapamento em concreto não foi medido."],
      compatibility="Create + Ad Astra + Cosmonautics · impressão e lançamento pendentes")
def launch_pad():
    rng = random.Random(1924)
    c = canvas(65, 80, 61)
    cx, cz, t = 32, 30, 8
    # Tapered octagonal mound with raking counterforts and a clean trench through it.
    for y in range(0, t + 1):
        r = 19.4 - y * .55 if y < t else 15.4
        for x in range(cx - 20, cx + 21):
            for z in range(cz - 20, cz + 21):
                d = max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) / 1.4)
                if d <= r:
                    if 0 < y < t - 1 and d < r - 2.2 and abs(x - cx) > 4:
                        continue
                    k.put(c, x, y, z, (AND if d > r - 1 else WHITE if abs(d - 10) < .5 else GRAY) if y == t else ORANGE if y == t - 1 and d > r - 1 else AND if (x + z) % 9 == 0 else LGRAY)
    for z in range(0, 61):
        e = abs(z - cz)
        for x in range(cx - 2, cx + 3):
            for y in range(0, t + 1):
                k.put(c, x, y, z, AIR)
            k.put(c, x, 0, z, "minecraft:smooth_basalt" if e < 28 else AND)
        for y in range(1, min(6, 6 - e) + 1):  # two-way flame deflector
            k.fill(c, cx - 2, y, z, cx + 2, y, z, "minecraft:smooth_basalt")
        for x in (cx - 3, cx + 3):
            if e > 15:
                k.fill(c, x, 0, z, x, max(1, 7 - (e - 15) // 2), z, AND)
    # Service galleries under the table: door from the trench, feed manifold west, switchgear east.
    for s in (-1, 1):
        side = "west" if s < 0 else "east"
        k.door(c, cx + s * 3, 1, cz - 10, DOOR, side)
        k.fill(c, cx + s * 4, 1, cz - 10, cx + s * 4, 2, cz - 10, AIR)
        for z in range(cz - 9, cz + 10, 6):
            k.fill(c, cx + s * 9, 1, z, cx + s * 9, t - 2, z, STEEL)
            k.put(c, cx + s * 7, t - 1, z, CEIL)
            k.put(c, cx + s * 11, t - 1, z + 2, CEIL)
        k.fill(c, cx + s * 5, 4, cz - 8, cx + s * 5, 4, cz + 8, "tfmg:industrial_pipe")
        for z in range(cz - 6, cz + 7, 4):
            if s < 0:
                k.fill(c, cx - 5, 1, z, cx - 5, 3, z, S("create:fluid_tank", bottom=False, top=False, shape="plain"))
            else:
                k.fill(c, cx + 5, 1, z, cx + 5, 2, z, PANEL)
    # Table over the trench: open ring, grating, hold-down posts, launch pads.
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 15, cz + 16):
            d = math.hypot(x - cx, z - cz)
            k.put(c, x, t, z, GRATE if d > 6 else STEEL if d > 4.5 else GRATE)
    disc(c, cx, t, cz, 7, "factory_blocks:hazard", 6.2)
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            k.put(c, x, t, z, STEEL)
            k.put(c, x, t + 1, z, "ad_astra:launch_pad")
    c.equipment.add("ad_astra:launch_pad")
    for a in range(0, 360, 45):
        x, z = round(cx + 9 * math.cos(math.radians(a))), round(cz + 9 * math.sin(math.radians(a)))
        k.put(c, x, t + 1, z, STEEL)
    # Stairs and vehicle ramp on the west side, railing on the rim.
    for x in range(cx - 16, cx + 17):
        for z in range(cz - 16, cz + 17):
            d = max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) / 1.4)
            if 14.4 < d <= 15.4 and abs(x - cx) > 2 and abs(z - cz) > 3:
                k.put(c, x, t + 1, z, GUARD)
    for i in range(18):
        y = t - i // 2
        x = cx - 15 - i
        for z in range(cz - 2, cz + 3):
            if y:
                k.fill(c, x, 0, z, x, y - 1, z, LGRAY)
            k.put(c, x, y, z, k.slab("minecraft:polished_andesite_slab", "top" if i % 2 == 0 else "bottom") if i else GRAY)
            for h in (1, 2, 3):
                k.put(c, x, y + h, z, AIR)
        for z in (cz - 3, cz + 3):
            k.fill(c, x, 0, z, x, y, z, AND)
    # Service tower: 7x7 shaft, landings every 7, open lift well, stair of ladders.
    gx, gz = 49, 30
    k.fill(c, gx - 4, 0, gz - 4, gx + 4, t, gz + 4, LGRAY)
    k.fill(c, gx - 4, t, gz - 4, gx + 4, t, gz + 4, GRAY)
    top = t + 63
    for y in range(t + 1, top + 1):
        lv = (y - t) % 7
        for a in (-3, 3):
            for b_ in (-3, 3):
                k.put(c, gx + a, y, gz + b_, "create:industrial_iron_block")
        for w in range(-2, 3):
            if lv == 0:
                for p in ((w, -3), (w, 3), (-3, w), (3, w)):
                    k.put(c, gx + p[0], y, gz + p[1], STEEL if (y - t) % 21 else ORANGE)
                for v in range(-2, 3):
                    if not (w >= 0 and v >= 0):
                        k.put(c, gx + w, y, gz + v, GRATE)
            elif lv == 1 and y > t + 1:
                for p in ((w, -3), (w, 3), (3, w), (-3, w)):
                    k.put(c, gx + p[0], y, gz + p[1], GUARD)
            elif lv < 6 and abs(w) == abs(lv - 3):
                for p in ((w, -3), (w, 3), (3, w)):
                    k.put(c, gx + p[0], y, gz + p[1], ALUFENCE)
    for y in range(t + 7, top, 7):  # guard around the lift well
        for w in (0, 1, 2):
            k.put(c, gx - 1, y + 1, gz + w, GUARD) if w else None
            k.put(c, gx + w, y + 1, gz - 1, GUARD) if w else None
    k.fill(c, gx - 2, t + 1, gz - 3, gx - 2, top, gz - 3, STEEL)
    ladder(c, gx - 2, t + 1, top, gz - 2, "south")
    for z in (gz + 1, gz + 2):
        k.fill(c, gx - 3, t + 1, z, gx - 3, t + 2, z, AIR)
    # Arms: crew arm with white room high, two service arms with hose anchors.
    for y, end, kind in ((t + 28, cx + 8, "hose"), (t + 49, cx + 8, "hose"), (t + 56, cx + 6, "crew")):
        for x in range(end, gx - 2):
            for z in (gz - 1, gz, gz + 1):
                k.put(c, x, y, z, GRATE if z == gz else STEELSCAF)
            for z in (gz - 1, gz + 1):
                k.put(c, x, y + 1, z, GUARD)
                if kind == "crew":
                    k.put(c, x, y + 3, z, STEELSCAF)
                    if x % 3 == 0:
                        k.put(c, x, y + 2, z, GUARD)
            if (x - end) % 4 == 1:
                k.put(c, x, y - 1, gz, STEELSCAF)
        k.fill(c, gx - 3, y + 1, gz, gx - 3, y + 2, gz, AIR)
        if kind == "hose":
            k.fill(c, end, y + 1, gz + 1, gx - 3, y + 1, gz + 1, "tfmg:industrial_pipe")
            eq(c, end, y, gz, "rocketnautics:hose_anchor", facing="west")
        else:
            k.fill(c, end - 1, y, gz - 2, end + 3, y, gz + 2, PANEL)
            k.fill(c, end - 1, y + 1, gz - 2, end + 3, y + 4, gz + 2, WHITE)
            k.fill(c, end - 1, y + 1, gz - 1, end + 3, y + 3, gz + 1, AIR)
            for z in (gz - 2, gz + 2):
                k.fill(c, end, y + 2, z, end + 2, y + 2, z, GLASS)
            k.put(c, end + 1, y + 4, gz, BLUE)
            k.put(c, end + 2, y + 1, gz + 1, "create:white_seat")
    k.fill(c, gx - 3, t + 1, gz + 2, gx - 3, t + 49, gz + 2, "tfmg:industrial_pipe", keep=True)
    # Tower head: hammerhead crane and lightning rod.
    k.fill(c, gx - 2, top + 1, gz - 2, gx + 2, top + 1, gz + 2, STEEL)
    for x in range(cx - 1, gx + 8):
        k.put(c, x, top + 3, gz, YELLOW)
        k.put(c, x, top + 5, gz, STEELSCAF) if x % 2 or abs(x - gx) < 3 else k.put(c, x, top + 4, gz, ALUFENCE)
    k.fill(c, gx, top + 2, gz, gx, top + 6, gz, STEEL)
    k.fill(c, gx + 5, top + 1, gz - 1, gx + 7, top + 2, gz + 1, GRAY)
    k.fill(c, cx, top - 2, gz, cx, top + 2, gz, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, cx, top - 3, gz, "factory_blocks:hazard")
    # Propellant farm to the west, bunded, with pipe bridge to the tower foot.
    for z, band in ((14, "minecraft:light_blue_concrete"), (46, ORANGE)):
        T = Hull(c).tube("y", 1, 11, 9, z, 4).tube("y", 12, 14, 9, z, 4, 1.8)
        T.shell(lambda x, y, zz: LGRAY if y == 1 else band if y == 9 else STEEL if y % 4 == 0 else WHITE)
        k.ring(c, 3, 0, z - 6, 15, z + 6, AND)
        k.fill(c, 4, 0, z - 5, 14, 0, z + 5, LGRAY)
        k.fill(c, 13, 2, z, 17, 2, z, "tfmg:industrial_pipe")
        s = 1 if z < cz else -1
        k.fill(c, 17, 2, z, 17, 2, cz - s * 6, "tfmg:industrial_pipe")
        eq(c, 15, 2, z, "create:mechanical_pump", facing="east")
        k.fill(c, 14, 1, z, 16, 1, z, AND)
    for z in (cz - 6, cz + 6):
        k.fill(c, 17, 2, z, 17, t + 1, z, "tfmg:industrial_pipe")
    # Water sphere on a stem and two lightning masts.
    wx, wz = 54, 8
    k.fill(c, wx - 2, 0, wz - 2, wx + 2, 0, wz + 2, AND)
    k.fill(c, wx, 1, wz, wx, 22, wz, IRON)
    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.fill(c, wx + u, 1, wz + v, wx + u, 20, wz + v, IRON)
    W = Hull(c).ball(wx, 26, wz, 5)
    W.shell(lambda x, y, z: ORANGE if y == 26 else WHITE)
    for x, z in ((54, 53),):
        lattice(c, x, z, 1, 50, 2, 1, STEELSCAF, GUARD, 7, tight=True)
        k.fill(c, x - 3, 0, z - 3, x + 3, 0, z + 3, AND)
        k.fill(c, x, 50, z, x, 56, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    lattice(c, 18, 54, 1, 50, 2, 1, STEELSCAF, GUARD, 7, tight=True)
    k.fill(c, 15, 0, 51, 21, 0, 57, AND)
    k.fill(c, 18, 50, 54, 18, 56, 54, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # Electrical board and flood lights.
    k.fill(c, gx - 2, t + 1, gz + 5, gx + 1, t + 2, gz + 5, STEEL)
    k.fill(c, gx - 3, 0, gz + 5, gx + 2, t, gz + 6, LGRAY)
    eq(c, gx - 2, t + 1, gz + 6, "immersiveengineering:capacitor_mv")
    eq(c, gx, t + 1, gz + 6, "computercraft:computer_normal", facing="south", state="off")
    for a in (45, 135, 225, 315):
        x, z = round(cx + 13.6 * math.cos(math.radians(a))), round(cz + 13.6 * math.sin(math.radians(a)))
        k.fill(c, x, t + 1, z, x, t + 5, z, STEELSCAF)
        k.fill(c, x - 1, t + 6, z, x + 1, t + 6, z, LAMP)
    return c


@plan("p19_space_plan_planet_base", title="Base planetária pressurizada", category="bases", function="Moradia, estufa, energia e comunicação para quatro pessoas",
      era=7, organization="Atlas Aerospace", dimension="ad_astra:mars", validation="visual",
      floors=[("Base", 1, 7, 3)],
      manual=["Insumos principais: concreto branco, sheetmetal_iron, vidro azul-claro, andesito polido, ad_astra:iron_plating, terra e sementes. Lista exata na mesa do Schematicannon.",
              "Orientação: eclusa principal para o norte, com rampa. Terreno plano de 59x55; o piso interno fica 1 bloco acima do solo e as sapatas vão até y=0.",
              "Conector único nas pontas leste, oeste e sul: vão 3x3 com centro em y=4 e piso em y=2, em (0,4,27), (58,4,27) e (29,4,54). Módulos orbitais da série encaixam subindo ou descendo 3 blocos.",
              "Suporte à vida: oxygen_loader em (24,3,22) e (34,3,22), um oxygen_distributor por ala. Encher com oxigênio de compressor ou canalização. Manter portas das alas fechadas.",
              "Energia: oito ad_astra:solar_panel no campo norte e três capacitor_mv na sala técnica. Puxar steel_cable pelo rodapé, cobrindo com chapas.",
              "Estufa: ala sul. Pôr terra, água e sementes à mão se o canhão recusar.",
              "Comunicação: mastro com wireless_modem_advanced em (43,15,14). Gravar programa próprio.",
              "Partida: energia, oxigênio, distribuidores, teste com oxygen_sensor, só então tirar o capacete.",
              "Limitações: em mundos com chuva ácida ou calor extremo, conferir temperatura além do oxigênio."],
      compatibility="Ad Astra + CC:Tweaked · impressão, vedação e suporte à vida pendentes")
def planet_base():
    rng = random.Random(1925)
    c = canvas(59, 22, 55)
    cx, cz, f = 29, 27, 2
    # Central hall under a ribbed dome; three wings and the entrance lock.
    H = Hull(c).tube("y", 1, 6, cx, cz, 9).ball(cx, 6, cz, 9, 6, ymin=6)
    H.tube("x", 5, 53, f + 2, cz, 4).tube("x", 1, 57, f + 2, cz, 2.9)
    H.tube("z", cz, 47, cx, f + 2, 5).tube("z", 47, 53, cx, f + 2, 2.9)
    H.cells = {p for p in H.cells if p[1] >= 1}

    def skin(x, y, z):
        d = math.hypot(x - cx, z - cz)
        if d <= 9.4:
            a = math.degrees(math.atan2(z - cz, x - cx)) % 45
            if y <= 2:
                return AND
            if y == 6:
                return "minecraft:light_blue_concrete"
            return IRON if min(a, 45 - a) < 5 or y >= 11 else GLASS if y > 6 else WHITE
        if z > cz + 6 and abs(x - cx) <= 6:
            return IRON if z % 5 == 0 or z > 46 else AND if y <= 2 else GLASS if y >= 4 else WHITE
        if y <= 1:
            return AND
        return STEEL if x % 6 == 5 else GLASS if y in (4, 5) and x % 6 in (1, 2, 3) and abs(z - cz) == 4 else WHITE if y < 6 else IRON
    H.shell(skin)
    H.deck(f, AND)
    for side, x, z in (("west", 0, cz), ("east", 58, cz), ("south", cx, 54)):
        port(c, side, x, 4, z, deep=2)
        dx, dz = VEC[side]
        for d in range(3, 7):
            k.fill(c, x - dx * d, 3, z - dz * d, x - dx * d, 4, z - dz * d, AIR)
    for x, z in [(x, z) for x in range(6, 54, 6) for z in (cz - 3, cz + 3)] + [(x, z) for z in range(38, 48, 4) for x in (cx - 3, cx + 3)]:
        if not k.is_air(c, x, 1, z):  # footings
            k.put(c, x, 0, z, AND)
    disc(c, cx, 0, cz, 8, AND, 6)
    ax, az = airlock(c, cx, f + 1, cz - 9, "north", 6, 3, 3, WHITE, AND)
    k.fill(c, cx - 1, 1, az - 1, cx + 1, 1, az - 1, AND)
    k.fill(c, cx - 1, 2, az - 1, cx + 1, 2, az - 1, AND)
    for i in (0, 1):
        k.fill(c, cx - 1, 1 - i, az - 3 - i + 1, cx + 1, 1 - i, az - 3 - i + 1, k.stair("minecraft:polished_andesite_stairs", "south"))
    k.fill(c, cx - 1, 0, az - 2, cx + 1, 0, az - 1, AND)
    for x in (cx - 2, cx + 2):  # suit lockers inside the lock
        for z in (cz - 13, cz - 12):
            k.put(c, x, f + 1, z, S("minecraft:barrel", facing="up", open=False))
    # Wing doors.
    for x, face in ((cx - 9, "west"), (cx + 9, "east")):
        k.fill(c, x, f + 1, cz - 3, x, f + 4, cz + 3, WHITE)
        for (a, y, z) in H.cells:
            if a == x and y > f and k.is_air(c, a, y, z):
                k.put(c, a, y, z, WHITE)
        k.door(c, x, f + 1, cz, DOOR, face)
        k.put(c, x, f + 3, cz, BLUE)
    for (x, y, a) in H.cells:
        if a == cz + 9 and y > f and k.is_air(c, x, y, a):
            k.put(c, x, y, a, GLASS)
    k.door(c, cx, f + 1, cz + 9, DOOR, "south")
    k.put(c, cx, f + 3, cz + 9, BLUE)
    # Hall: round table, lounge arc, life support by the entrance.
    k.fill(c, cx - 1, f + 1, cz - 3, cx + 1, f + 1, cz - 1, "minecraft:smooth_quartz")
    k.put(c, cx, f + 1, cz - 2, "minecraft:moss_block")
    k.put(c, cx, f + 2, cz - 2, "minecraft:flowering_azalea")
    for x in (cx - 2, cx + 2):
        for z in (cz - 3, cz - 2, cz - 1):
            k.put(c, x, f + 1, z, k.stair("minecraft:quartz_stairs", "east" if x < cx else "west"))
    for u, v in ((0, 0), (1, 0), (0, 1), (1, 1)):
        k.put(c, cx + 3 + u, f + 1, cz + 3 + v, S("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False))
    for u, v, fc in ((2, 3, "east"), (2, 4, "east"), (5, 3, "west"), (5, 4, "west")):
        k.put(c, cx + u, f + 1, cz + v, S("refurbished_furniture:birch_chair", facing=fc, tucked=False))
    for x, z, fc in ((cx - 6, cz + 3, "east"), (cx - 6, cz + 4, "east"), (cx - 5, cz + 5, "north"), (cx - 4, cz + 5, "north")):
        k.put(c, x, f + 1, z, k.stair("minecraft:quartz_stairs", OPP[fc]))
    k.put(c, cx - 4, f + 1, cz + 3, "minecraft:light_blue_carpet")
    for x, fc in ((cx - 5, "south"), (cx + 5, "south")):
        eq(c, x, f + 1, cz - 5, "ad_astra:oxygen_loader", facing=fc)
        eq(c, x + (1 if x < cx else -1), f + 1, cz - 6, "ad_astra:energizer", facing=fc)
    eq(c, cx + 6, f + 1, cz - 3, "ad_astra:oxygen_distributor", face="floor", facing="west")
    k.put(c, cx, 11, cz, CEIL)
    for x, z in ((cx - 6, cz - 2), (cx + 6, cz - 2)):
        k.put(c, x, f + 1, z, "minecraft:potted_azalea_bush")
    # West wing: four sleepers, washroom, small galley.
    for x in (13, 16):
        for z, fc in ((cz - 2, "north"), (cz + 2, "south")):
            bunk(c, x, f + 1, z, fc, "light_blue")
    k.fill(c, 11, f + 1, cz - 3, 11, f + 4, cz - 2, WHITE)
    k.put(c, 9, f + 1, cz - 3, S("refurbished_furniture:white_toilet", facing="south"))
    k.put(c, 8, f + 1, cz - 3, S("refurbished_furniture:white_basin", facing="south"))
    for i, s in enumerate(("light_stove", "white_kitchen_sink", "white_kitchen_drawer")):
        k.put(c, 8 + i, f + 1, cz + 3, S("refurbished_furniture:" + s, facing="north", lit=False, open=False))
    eq(c, 18, f + 1, cz - 3, "ad_astra:oxygen_distributor", face="floor", facing="south")
    # East wing: control and communication, then workshop and battery bank.
    console(c, 43, f + 1, cz - 3, "south", 5)
    rack(c, 40, f + 1, cz - 3, "south", 3)
    rack(c, 45, f + 1, cz + 3, "north", 3)
    for x in (46, 47, 48):
        eq(c, x, f + 1, cz + 3, "immersiveengineering:capacitor_mv")
    k.put(c, 40, f + 1, cz + 3, "minecraft:crafting_table")
    k.put(c, 41, f + 1, cz + 3, "minecraft:smithing_table")
    k.put(c, 42, f + 1, cz + 3, S("minecraft:barrel", facing="up", open=False))
    eq(c, 50, f + 1, cz - 3, "ad_astra:oxygen_distributor", face="floor", facing="south")
    eq(c, 50, f + 1, cz + 3, "ad_astra:compressor", facing="north")
    hang(c, 8, cz, 18, cz, f + 1)
    hang(c, 40, cz, 50, cz, f + 1)
    # South wing: two beds of crops and a potting end.
    for x1 in (cx - 4, cx + 2):
        k.fill(c, x1, f - 1, 38, x1 + 2, f - 1, 46, AND)
        crops(c, x1, f + 1, 38, x1 + 2, 46, rng)
    for z in (39, 42, 45):
        k.put(c, cx, 8, z, BLUE)
    eq(c, cx - 4, f + 1, 37, "ad_astra:oxygen_distributor", face="floor", facing="south")
    eq(c, cx + 4, f + 1, 37, "ad_astra:water_pump", facing="south")
    # Solar field, mast and tank outside, on their own footings.
    for z in (4, 10):
        solar(c, 40, 2, z - 2, 56, z + 2, "x")
    for i in range(8):
        x, z = 42 + (i % 4) * 4, 4 + (i // 4) * 6
        k.put(c, x, 0, z, AND)
        k.put(c, x, 1, z, STEELSCAF)
        eq(c, x, 2, z, "ad_astra:solar_panel", facing="south")
    k.fill(c, 43, 0, 13, 45, 0, 15, AND)
    mast(c, 44, 1, 14, 16)
    eq(c, 43, 15, 14, "computercraft:wireless_modem_advanced", facing="east", on=False)
    bullet(c, "x", 6, 16, 3, 14, 2, ALU, "minecraft:light_blue_concrete", -1, AND)
    pipe(c, [(17, 3, 14), (20, 3, 14), (20, 1, 14), (20, 1, 21)])
    k.fill(c, 20, 1, 21, 22, 1, 21, "tfmg:industrial_pipe")
    return c
