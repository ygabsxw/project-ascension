"""Plantas de trabalho em órbita: cargueiro, rebocador minerador e satélite meteorológico."""
import random

from structures_p19.espaco_kit import *
from structures_p19.espaco_naves import COMMON, THRUST, seat

BLACK, GRAY, ORANGE, YELLOW = "minecraft:black_concrete", "minecraft:gray_concrete", "minecraft:orange_concrete", "minecraft:yellow_concrete"
TANK = S("create:fluid_tank", bottom=False, top=False, shape="plain")


@plan("p19_space_plan_orbital_freighter", title="Cargueiro orbital de espinha", category="naves", function="Transporte de oito contêineres entre órbitas",
      era=8, organization="Ascension Industries", dimension="ad_astra:earth_orbit", validation="visual", floating_ok=True,
      floors=[("Porões", 3, 9, 6), ("Passagem e comando", 10, 15, 12), ("Passadiço", 16, 21, 18)],
      manual=["Insumos principais: sheetmetal_iron e sheetmetal_steel, andaimes de aço, contêineres do Create Deco, concreto laranja, ad_astra:iron_plating. Lista exata na mesa do Schematicannon.",
              "Orientação: proa para o norte (z=0). A doca da proa usa o conector único: vão 3x3 com centro em (17,12,0) e piso em y=10. Alinhar a altura de y=12 com o y=7 da estação.",
              "Tripulação entra pela doca, passa pela eclusa e segue pelo túnel central até a sala de máquinas.",
              "Motores: 4 rocketnautics:rocket_thruster com facing=south em (12,8,66), (22,8,66), (12,16,66) e (22,16,66). 8 rcs_thruster nas quinas dos anéis em z=17 e z=53. Se o canhão recusar, montar à mão.",
              "Carga: oito berços de 4x4x8. Cada contêiner é chapa decorativa; para carga real, trocar o miolo por create:item_vault e deixar a face interna livre.",
              "Combustível: duas esferas e o par de fluid_tank da popa. Ligar por fluid_pipe aos motores, tudo vazio na entrega.",
              "Feito para montar e operar em órbita: não tem trem de pouso nem asa.", *COMMON],
      compatibility="Create Cosmonautics + Ad Astra · impressão, massa e voo pendentes")
def orbital_freighter():
    rng = random.Random(1913)
    c = canvas(35, 25, 72)
    cx, cy = 17, 12
    # Forward hull: command cylinder with a raised bridge.
    H = Hull(c).tube("z", 5, 16, cx, cy, 5).tube("z", 4, 3, cx, cy, 4.4, 3.6).tube("z", 1, 3, cx, cy, 2.9)
    H.box(cx - 3, 16, 7, cx + 3, 20, 14)
    H.tube("z", 17, 54, cx, cy, 2.4, octagon=True)
    E_ = H.tube("z", 54, 63, cx, cy, 6)
    E_.tube("z", 64, 65, cx, cy, 5.4, 4.6)

    def skin(x, y, z):
        if z <= 16:
            if y >= 17 and 7 <= z <= 14:
                if y in (18, 19) and (z == 7 or abs(x - cx) == 3 and 8 <= z <= 11):
                    return GLASS2
                return ORANGE if y == 20 and z < 9 else WHITE
            return STEEL if z in (5, 16) else ORANGE if z in (14, 15) and y > 9 else GLASS if y == 13 and abs(x - cx) == 5 and z in (8, 9, 11, 12) else IRON if y > 9 else ALU
        if z < 54:
            return PANEL if z % 9 == 0 else GLASS if y == cy + 1 and abs(x - cx) == 2 and z % 9 in (4, 5) else STEEL
        return STEEL if z in (54, 63) else ORANGE if z == 58 else GRAY if z > 63 else IRON
    H.shell(skin)
    H.deck(10, PLATE, below=STEELSCAF)
    H.deck(16, PLATE)
    port(c, "north", cx, cy, 0, "light_blue", deep=2)
    H.bulkhead("z", 6, WHITE, (cx, 6), 11, "north")
    k.fill(c, cx - 1, 11, 3, cx + 1, 13, 5, AIR)
    H.bulkhead("z", 16, WHITE, (cx, 16), 11, "south")
    H.bulkhead("z", 54, WHITE, (cx, 54), 11, "south")
    # Bridge above, wardroom below.
    ladder(c, cx - 3, 11, 16, 14, "east")
    k.fill(c, cx - 4, 11, 14, cx - 4, 16, 14, STEEL)
    k.put(c, cx - 3, 17, 14, AIR)
    ladder(c, cx - 2, 11, 16, 13, "south")
    k.fill(c, cx - 2, 11, 12, cx - 2, 15, 12, STEELSCAF)
    k.fill(c, cx - 3, 11, 14, cx - 3, 16, 14, AIR)
    k.put(c, cx - 3, 16, 14, STEEL)
    k.put(c, cx - 2, 17, 13, AIR)
    for x in range(cx - 2, cx + 3):
        k.put(c, x, 17, 8, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
    eq(c, cx, 18, 8, "computercraft:computer_advanced", facing="south", state="off")
    for x in (cx - 2, cx + 2):
        eq(c, x, 18, 8, "computercraft:monitor_advanced", facing="south")
        seat(c, x + (1 if x < cx else -1), 17, 10, "orange")
    rack(c, cx + 2, 17, 13, "north", 2)
    k.put(c, cx, 20, 11, CEIL)
    bunk(c, cx + 3, 11, 13, "north", "orange", "spruce")
    bunk(c, cx + 3, 11, 9, "north", "orange", "spruce")
    k.put(c, cx - 3, 11, 9, S("refurbished_furniture:light_stove", facing="east", lit=False, open=False))
    k.put(c, cx - 3, 11, 10, S("refurbished_furniture:light_fridge", facing="east", open=False))
    k.put(c, cx - 3, 11, 8, S("minecraft:barrel", facing="up", open=False))
    eq(c, cx + 3, 11, 7, "ad_astra:oxygen_loader", facing="west")
    eq(c, cx - 3, 11, 7, "ad_astra:energizer", facing="east")
    hang(c, cx, 8, cx, 14, 11)
    hang(c, cx, 20, cx, 52, 11)
    # Eight cargo cradles: clamps top and bottom, containers in two decks each side.
    cols = ("blue", "brown", "cyan", "gray")
    for z0 in (19, 28, 37, 46):
        for z in (z0 - 1, z0 + 7):
            for s in (-1, 1):
                for y in range(4, 21):
                    k.put(c, cx + s * 5, y, z, STEELSCAF, keep=True)
                for x in range(3, 11):
                    k.put(c, cx + s * x, cy, z, STEELSCAF, keep=True)
                for y in (3, 21):
                    for x in range(5, 11):
                        k.put(c, cx + s * x, y, z, STEEL)
                k.put(c, cx + s * 11, cy, z, ORANGE)
                for y in (4, 5, 19, 20):
                    k.put(c, cx + s * 11, y, z, STEEL)
        for s in (-1, 1):
            for j, y in enumerate((6, 13)):
                n = (z0 // 9 + j + (s > 0)) % 4
                x1, x2 = sorted((cx + s * 6, cx + s * 10))
                k.fill(c, x1, y, z0, x2, y + 4, z0 + 6, S(f"createdeco:{cols[n]}_shipping_container", axis="z", large=False))
                k.fill(c, x1 + 1, y + 1, z0 + 1, x2 - 1, y + 3, z0 + 5, AIR)
                for z in (z0, z0 + 6):
                    for x in (x1, x2):
                        for v in (y, y + 4):
                            k.put(c, x, v, z, STEEL)
                k.fill(c, x1 + 2, y + 1, z0 + 6, x1 + 2, y + 3, z0 + 6, IRON)
    # Keel and dorsal trusses bind the cradles.
    for y in (3, 21):
        for x in (cx - 5, cx + 5):
            k.fill(c, x, y, 17, x, y, 54, STEELSCAF)
        for i, z in enumerate((18, 27, 36, 45)):  # zigzag between cradle frames
            s = 1 if i % 2 == 0 else -1
            strut(c, (cx - 5 * s, y, z), (cx + 5 * s, y, z + 9), ALUSCAF, keep=True)
    # RCS on the end frames.
    for z in (17, 53):
        for s in (-1, 1):
            for y in (3, 21):
                k.put(c, cx + s * 6, y, z, STEEL)
                eq(c, cx + s * 7, y, z, "rocketnautics:rcs_thruster", facing="west" if s < 0 else "east")
    # Machinery: saddle spheres, engine room, four bells, radiators.
    for s in (-1, 1):
        T = Hull(c).ball(cx + s * 10, cy, 59, 4)
        T.shell(lambda x, y, z: ORANGE if y == cy else WHITE, STEELSCAF)
        k.fill(c, cx + s * 5, cy, 59, cx + s * 6, cy, 59, STEEL)
        k.fill(c, cx + s * 3, 11, 61, cx + s * 4, 13, 62, TANK)
        for i in range(8):
            k.fill(c, cx + s * (7 + i), 17 + i // 2, 55, cx + s * (7 + i), 17 + i // 2, 63, k.slab("minecraft:smooth_quartz_slab", "top" if i % 2 else "bottom"))
        k.put(c, cx + s * 6, 17, 59, STEEL)
    for x in (cx - 5, cx + 5):
        for y in (8, 16):
            k.fill(c, x, y, 63, x, y, 64, GRAY)
            k.put(c, x, y, 65, S("rocketnautics:thruster_mount", facing="south"))
            eq(c, x, y, 66, THRUST, facing="south")
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k.put(c, x + u, y + v, 66, DARK, keep=True)
                k.put(c, x + u, y + v, 65, STEEL, keep=True)
            bell(c, "z", 67, 1, x, y, 1, 2.5, 5)
    console(c, cx + 1, 11, 63, "north", 3) if k.is_air(c, cx, 11, 63) else None
    eq(c, cx - 4, 11, 57, "ad_astra:oxygen_distributor", face="floor", facing="east")
    eq(c, cx + 4, 11, 57, "mekanism:electric_pump", facing="west")
    rack(c, cx - 4, 11, 56, "east", 3)
    hang(c, cx, 57, cx, 61, 11)
    # Dish on the bridge roof.
    k.fill(c, cx, 21, 12, cx, 21, 12, STEEL)
    dish(c, cx, 22, 12, 2.4, 1, QUARTZ, IRON, feed=False)
    k.put(c, cx, 23, 12, ALUFENCE)
    return c


@plan("p19_space_plan_mining_tug", title="Rebocador minerador Cinzel", category="naves", function="Lavra e reboque de blocos em baixa gravidade",
      era=8, organization="Ascension Industries", dimension="ad_astra:earth_orbit", validation="visual",
      floors=[("Cabine e corredor", 5, 10, 7)],
      manual=["Insumos principais: concreto amarelo, sheetmetal_steel, vidro escuro, andaimes de aço, ad_astra:iron_plating. Lista exata na mesa do Schematicannon.",
              "Orientação: brocas para o norte. Entrada pela escotilha traseira em (15,6,28), com escada até o patim.",
              "Brocas: seis create:mechanical_drill com facing=north em (4..6,8,2), (24..26,8,2). Cada trio recebe eixo do gearbox atrás; a rotação vem de motor elétrico ou de hélice do próprio jogador.",
              "Coleta: ligar funil do Create ou dreno do Mekanism às duas caçambas de 5x6x9. Elas são vazias e abertas por cima.",
              "Motores: 2 rocketnautics:rocket_thruster com facing=south em (11,9,31) e (19,9,31). 4 rcs_thruster em (9,12,8), (21,12,8), (9,12,27) e (21,12,27).",
              "Guincho: simulated:rope_winch em (15,14,22), sem corda. Passar rope_connector no alvo antes de puxar.",
              "Energia e ar: energizer e oxygen_loader atrás da cabine, sem carga.", *COMMON],
      compatibility="Create + Cosmonautics + Simulated · impressão, rotação e voo pendentes")
def mining_tug():
    c = canvas(31, 20, 37)
    cx = 15
    H = Hull(c).tube("z", 9, 27, cx, 8, 4.4, octagon=True)
    H.tube("z", 9, 5, cx, 8, 4.6, 2.8, octagon=True)
    H.box(cx - 5, 5, 10, cx + 5, 9, 26)

    def skin(x, y, z):
        if z <= 9 and y >= 7 and (abs(x - cx) < 4 or z < 9) and not (abs(x - cx) == 2 and y > 10):
            return GLASS2 if (x - cx) % 3 or z < 6 else STEEL
        if y <= 5:
            return STEEL
        return BLACK if y == 9 and (z // 2) % 2 else STEEL if z in (10, 18, 26) else YELLOW
    H.shell(skin)
    H.deck(5, PLATE, below=STEELSCAF)
    H.bulkhead("z", 13, WHITE, (cx, 13), 6, "north")
    H.bulkhead("z", 24, WHITE, (cx, 24), 6, "south")
    # Rear hatch, small lock, porch.
    k.fill(c, cx - 1, 5, 27, cx + 1, 9, 28, STEEL)
    k.fill(c, cx, 6, 27, cx, 7, 27, AIR)
    k.door(c, cx, 6, 28, DOOR, "south")
    k.put(c, cx, 8, 28, BLUE)
    k.fill(c, cx - 1, 5, 29, cx + 1, 5, 30, GRATE)
    k.fill(c, cx, 1, 30, cx, 4, 30, STEELSCAF)
    ladder(c, cx, 1, 5, 31, "south")
    # Cockpit: single central seat, side consoles, overhead lamp.
    for x in range(cx - 2, cx + 3):
        k.put(c, x, 6, 7, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
    eq(c, cx - 2, 7, 7, "computercraft:computer_advanced", facing="south", state="off")
    eq(c, cx + 2, 7, 7, "computercraft:monitor_advanced", facing="south")
    seat(c, cx, 6, 9, "yellow")
    k.put(c, cx - 1, 6, 10, S("simulated:throttle_lever", face="floor", facing="north", inverted=False))
    c.equipment.add("simulated:throttle_lever")
    eq(c, cx - 4, 6, 15, "ad_astra:energizer", facing="east")
    eq(c, cx - 4, 6, 16, "ad_astra:oxygen_loader", facing="east")
    eq(c, cx + 4, 6, 15, "mekanism:basic_energy_cube", facing="west")
    bunk(c, cx + 3, 6, 19, "east", "yellow", "spruce")
    k.put(c, cx + 4, 6, 21, S("minecraft:barrel", facing="up", open=False))
    k.put(c, cx - 4, 6, 19, "minecraft:crafting_table")
    k.put(c, cx - 4, 6, 20, S("minecraft:barrel", facing="up", open=False))
    rack(c, cx - 4, 6, 22, "east", 3)
    hang(c, cx, 10, cx, 26, 6)
    # Twin boom arms: shoulder, elbow, gearbox and a triple cutter head.
    for s in (-1, 1):
        ax = cx + s * 10
        k.fill(c, cx + s * 6, 7, 11, cx + s * 7, 9, 13, STEEL)
        line(c, (cx + s * 8, 8, 12), (ax, 11, 9), YELLOW, thick=0)
        line(c, (cx + s * 8, 7, 12), (ax, 10, 9), YELLOW)
        k.fill(c, ax - 1, 10, 8, ax + 1, 12, 9, STEEL)
        line(c, (ax, 11, 7), (ax, 9, 5), YELLOW)
        line(c, (ax, 10, 7), (ax, 8, 5), YELLOW)
        k.fill(c, ax - 1, 7, 4, ax + 1, 9, 5, STEEL)
        k.fill(c, ax - 1, 8, 3, ax + 1, 8, 3, S("create:industrial_iron_block"))
        for x in (ax - 1, ax, ax + 1):
            eq(c, x, 8, 2, "create:mechanical_drill", facing="north")
        k.put(c, ax, 10, 4, S("minecraft:sea_lantern"))
        # Open ore hopper on each flank, ribbed and braced.
        hx1, hx2 = sorted((cx + s * 7, cx + s * 11))
        for y in range(4, 10):
            t = 0 if y > 6 else 7 - y
            a, b_ = (hx1, hx2 - t) if s > 0 else (hx1 + t, hx2)
            for x in range(a, b_ + 1):
                for z in range(15 + t, 26 - t):
                    edge = x in (a, b_) or z in (15 + t, 25 - t) or y == 4
                    k.put(c, x, y, z, (BLACK if y == 9 and (x + z) % 4 < 2 else YELLOW if y == 9 else STEEL if (z - 15) % 5 == 0 else IRON) if edge else AIR)
        for z in (17, 23):
            k.fill(c, cx + s * 6, 8, z, cx + s * 6, 8, z, STEEL)
        # Skids.
        k.fill(c, cx + s * 6, 0, 8, cx + s * 6, 0, 30, STEEL)
        k.put(c, cx + s * 6, 1, 7, STEEL)
        for z in (12, 26):
            line(c, (cx + s * 6, 1, z), (cx + s * 4, 4, z), STEELSCAF)
        # Engine nacelle on a short pylon.
        ex = cx + s * 4
        N = Hull(c).tube("z", 28, 30, ex, 9, 1.9)
        N.shell(lambda x, y, z: BLACK if z == 30 else GRAY, GRAY)
        k.put(c, ex, 9, 30, S("rocketnautics:thruster_mount", facing="south"))
        eq(c, ex, 9, 31, THRUST, facing="south")
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.put(c, ex + u, 9 + v, 31, DARK, keep=True)
        bell(c, "z", 32, 1, ex, 9, 1, 2.2, 4)
        for z in (8, 27):
            k.put(c, cx + s * 5, 12, z, STEEL)
            k.put(c, cx + s * 4, 12, z, STEEL)
            eq(c, cx + s * 6, 12, z, "rocketnautics:rcs_thruster", facing="west" if s < 0 else "east")
    # Roof: winch, tanks, light bar, whip aerial.
    for x in (cx - 2, cx + 2):
        k.fill(c, x, 13, 15, x, 14, 20, TANK)
    k.fill(c, cx - 1, 13, 21, cx + 1, 13, 23, STEEL)
    eq(c, cx, 14, 22, "simulated:rope_winch", facing="up", axis_along_first=False)
    for x in range(cx - 3, cx + 4):
        k.put(c, x, 13, 10, LAMP if x % 2 == 0 else STEEL)
    k.fill(c, cx + 3, 13, 25, cx + 3, 17, 25, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    return c


@plan("p19_space_plan_weather_satellite", title="Satélite meteorológico", category="satélites", function="Leitura de bioma e retransmissão sem fio",
      era=6, organization="Atlas Aerospace", dimension="ad_astra:earth_orbit", validation="visual", floating_ok=True,
      floors=[("Barramento", 6, 12, 9)],
      manual=["Insumos principais: brass_sheet_metal (manta dourada), slab_sheetmetal_colored_blue, andaimes de alumínio, quartzo liso. Lista exata na mesa do Schematicannon.",
              "Orientação: prato para baixo, na direção do planeta. Asas de leste a oeste, 45 blocos de envergadura.",
              "Eletrônica real, no vão de serviço da face sul: computer_advanced em (22,9,14), rocketnautics:sputnik em (21,9,14), wireless_modem_advanced em (23,9,14) e environment_detector em (22,10,14).",
              "Energia: dois ad_astra:solar_panel em (19,14,12) e (25,14,12); ligar por steel_cable ao energy_detector ou bateria que preferir.",
              "Partida: colocar em órbita, ligar o computador, gravar programa que leia sputnik.getBiomeName() e transmita por rednet. Nenhum programa acompanha a planta.",
              "Limitações: não há propulsão. A leitura do Sputnik depende de corpo físico montado; conferir em teste.",
              "Fechar a tampa de serviço só depois de ligar os cabos."],
      compatibility="CC:Tweaked + Cosmonautics + Ad Astra · leitura e alcance pendentes")
def weather_satellite():
    c = canvas(45, 22, 25)
    cx, cz = 22, 12
    # Octagonal foil bus with recessed service bay.
    H = Hull(c).tube("y", 7, 12, cx, cz, 3.4, octagon=True)
    H.shell(lambda x, y, z: STEEL if y in (7, 12) else FOIL if (x + y * 2 + z) % 7 else ALU, STEELSCAF)
    k.fill(c, cx - 1, 9, cz + 2, cx + 1, 10, cz + 3, AIR)
    eq(c, cx, 9, cz + 2, "computercraft:computer_advanced", facing="south", state="off")
    eq(c, cx - 1, 9, cz + 2, "rocketnautics:sputnik")
    eq(c, cx + 1, 9, cz + 2, "computercraft:wireless_modem_advanced", facing="north", on=False)
    eq(c, cx, 10, cz + 2, "advancedperipherals:environment_detector")
    for x in (cx - 2, cx + 2):
        k.fill(c, x, 8, cz + 3, x, 11, cz + 3, STEEL)
    k.fill(c, cx - 1, 8, cz + 4, cx + 1, 8, cz + 4, k.slab(RIM, "top"))
    # Earth-facing reflector hung from a ring, feed on a tripod.
    k.fill(c, cx, 5, cz, cx, 6, cz, STEEL)
    for u in range(-6, 7):
        for v in range(-6, 7):
            d = math.hypot(u, v)
            if d <= 6.3:
                y = 5 - round((d / 6) ** 2 * 3)
                y2 = 5 - round((max(0, d - 1) / 6) ** 2 * 3)
                for w in range(y, y2 + 1):
                    k.put(c, cx + u, w, cz + v, IRON if d > 5.4 else QUARTZ if (round(math.degrees(math.atan2(v, u))) % 60 > 8) else ALU)
    for a in (90, 210, 330):
        strut(c, (cx + round(4 * math.cos(math.radians(a))), 3, cz + round(4 * math.sin(math.radians(a)))), (cx, 0, cz), ALUFENCE, keep=True)
    k.fill(c, cx, 0, cz, cx, 1, cz, ORANGE)
    # Wings: yoke, three hinged panels each side, gaps between them.
    for s in (-1, 1):
        k.fill(c, cx + s * 4, 10, cz, cx + s * 6, 10, cz, ALUSCAF)
        k.fill(c, cx + s * 6, 10, cz - 2, cx + s * 6, 10, cz + 2, ALUSCAF)
        for n in range(3):
            x0 = cx + s * (7 + n * 5)
            for i in range(5):
                for z in range(cz - 4, cz + 5):
                    x = x0 + s * i
                    rim = i == 4 or z in (cz - 4, cz, cz + 4)
                    if i == 4 and z not in (cz - 2, cz + 2):
                        continue
                    k.put(c, x, 10, z, k.slab(RIM if rim else CELL))
        k.put(c, cx + s * 22, 10, cz, "minecraft:red_stained_glass" if s < 0 else "minecraft:lime_stained_glass")
        eq(c, cx + s * 3, 14, cz, "ad_astra:solar_panel", facing="south")
        k.put(c, cx + s * 3, 13, cz, STEEL)
    # Top deck: star trackers, spare feed horns, boom with magnetometer.
    k.fill(c, cx - 1, 13, cz - 1, cx + 1, 13, cz + 1, IRON)
    k.put(c, cx - 1, 14, cz - 1, S("minecraft:observer", facing="up", powered=False))
    k.put(c, cx + 1, 14, cz + 1, PANEL)
    k.put(c, cx + 1, 15, cz + 1, S("minecraft:end_rod", facing="up"))
    k.fill(c, cx, 14, cz, cx, 20, cz, ALUFENCE)
    k.put(c, cx, 21, cz, ORANGE)
    for z in range(cz - 4, 1, -1):
        k.put(c, cx, 11, z, ALUFENCE)
    k.put(c, cx, 11, 1, PANEL)
    for a in (cx - 2, cx + 2):
        k.fill(c, a, 8, cz - 4, a, 11, cz - 4, k.slab("minecraft:smooth_quartz_slab"))
    return c
