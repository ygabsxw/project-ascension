"""Plantas de naves: foguete pesado, ônibus espacial e módulo de pouso. Cascos redondos e interior útil."""
import random

from structures_p19.espaco_kit import *

BLACK, GRAY, ORANGE = "minecraft:black_concrete", "minecraft:gray_concrete", "minecraft:orange_concrete"
THRUST = "rocketnautics:rocket_thruster"
COMMON = ["Motores e computador de voo contam como não operados até o teste de voo em mundo de criação ou cópia do save.",
          "Ligar o corpo com o Physics Assembler (Simulated) ou o montador do Cosmonautics e conferir massa, centro de empuxo e colisão antes de embarcar."]


def seat(c, x, y, z, color="light_blue"):
    k.put(c, x, y, z, f"create:{color}_seat")


@plan("p19_space_plan_heavy_lifter", title="Foguete pesado de dois estágios", category="foguetes", function="Lançamento de módulos e carga pesada",
      era=7, organization="Atlas Aerospace", dimension="minecraft:overworld", validation="visual",
      floors=[("Baía dos motores", 6, 10, 8), ("Intertanque", 26, 31, 28), ("Eletrônica e tripulação", 56, 61, 58), ("Compartimento de carga", 62, 72, 64)],
      manual=["Insumos principais: concreto branco e cinza, sheetmetal_iron e sheetmetal_steel do Immersive Engineering, ad_astra:iron_plating, andaimes de aço. Lista exata na mesa do Schematicannon.",
              "Orientação: porta de serviço e escada externa voltadas para o sul. Imprimir sobre mesa de lançamento plana de 27x27; os sinos ficam 2 blocos acima do chão.",
              "Motores: 5 rocketnautics:rocket_thruster no núcleo, em (16,6,16), (13,6,16), (19,6,16), (16,6,13) e (16,6,19), e 2 por foguete lateral, em (6,6,15), (6,6,17), (26,6,15) e (26,6,17), todos com facing=down. Se o canhão recusar, colocar à mão nas mesmas células.",
              "Separação: anéis de rocketnautics:separator em y=43 (entre estágios). O laranja em y=42 marca a linha de corte.",
              "Combustível: ligar tanque de fluido do Create ou fluid_tank do TFMG nos vãos entre anteparas (y=11 a 25 e y=32 a 41) e levar rocket_fuel e oxidizer por fluid_pipe até os motores. Nada vem cheio.",
              "Energia e controle: computador avançado em (16,57,12); usar sputnik do Cosmonautics como periférico na bancada ao lado.",
              "Partida: abastecer, testar um motor por vez com o foguete preso, retirar a torre e só então montar o corpo físico.", *COMMON],
      compatibility="Create Cosmonautics + Ad Astra · impressão, massa e voo pendentes")
def heavy_lifter():
    rng = random.Random(1912)
    c = canvas(33, 92, 33)
    m = 16

    def paint(x, y, z):
        a = math.atan2(z - m, x - m)
        if y in (42, 60):
            return ORANGE if y == 42 else STEEL
        if 43 <= y <= 47:
            return STEEL if y % 2 else GRAY
        if y <= 10:
            return GRAY if y % 3 else STEEL
        if 26 <= y <= 31:
            return "immersiveengineering:sheetmetal_colored_light_gray" if (round(a * 4)) % 2 else IRON
        if 34 <= y <= 40 or 50 <= y <= 54:
            return BLACK if (math.floor((a + math.pi) / (math.pi / 2)) + (y > 37)) % 2 else WHITE
        if y in (14, 22):
            return IRON
        return WHITE
    core = Hull(c).tube("y", 7, 60, m, m, 5).tube("y", 61, 63, m, m, 5, 6.2).tube("y", 64, 74, m, m, 6.2)
    core.tube("y", 74, 87, m, m, 6.2, curve=ogive)
    core.shell(lambda x, y, z: (WHITE if y < 74 else IRON if y % 5 == 0 else WHITE) if y > 60 else paint(x, y, z))
    # Fairing seam and service windows.
    for y in range(64, 86):
        for s in (-1, 1):
            for x in range(m + s, m + s * 8, s):
                if (x, y, m) in core.skin:
                    k.put(c, x, y, m, STEEL)
    core.glaze(lambda x, y, z: y in (58, 59) and (abs(x - m) <= 1 or abs(z - m) <= 1) and z < m + 2, GLASS)
    for y, s in ((7, DARK), (10, PLATE), (26, PLATE), (31, PLATE), (42, PLATE), (48, PLATE), (56, PLATE), (62, PLATE)):
        core.deck(y, s)
    # Tank domes seen from the intertank.
    disc(c, m, 25, m, 3, IRON)
    disc(c, m, 32, m, 3, IRON)
    # Vertical access: one ladder shaft along the south wall, hatches on every deck.
    lx, lz = m, m + 4
    for y in range(8, 72):
        k.put(c, lx, y, lz, S("minecraft:ladder", facing="north", waterlogged=False))
        k.protect(c, (lx, y, lz))
        if (lx, y, lz + 1) not in core.skin:
            k.put(c, lx, y, lz + 1, STEELSCAF)
    k.put(c, lx, 72, lz, AIR)
    # Engines and bells.
    spots = ((m, m), (m - 3, m), (m + 3, m), (m, m - 3), (m, m + 3))
    for x, z in spots:
        k.put(c, x, 7, z, S("rocketnautics:thruster_mount", facing="down"))
        eq(c, x, 6, z, THRUST, facing="down")
        for d in H4:
            k.put(c, x + VEC[d][0], 6, z + VEC[d][1], DARK, keep=True)
        bell(c, "y", 5, -1, x, z, 1, 1.5, 3)
    for x, z in ((m - 2, m - 2), (m + 2, m + 2), (m - 2, m + 2), (m + 2, m - 2)):
        k.fill(c, x, 8, z, x, 9, z, S("ad_astra:steel_pillar", axis="y"))
    # Side boosters with nose cones, struts and their own nozzles.
    for bx in (6, 26):
        B = Hull(c).tube("y", 7, 44, bx, m, 2.6).tube("y", 44, 51, bx, m, 2.6, curve=ogive)
        B.shell(lambda x, y, z: (GRAY if y < 10 else BLACK if y in (43, 44) else ORANGE if y == 42 else IRON if y % 8 == 0 else WHITE), STEELSCAF)
        s = 1 if bx < m else -1
        for y in (12, 13, 38, 39):
            for x in range(bx + 3 * s, m - 5 * s + s, s):
                k.put(c, x, y, m, STEEL if y % 2 else STEELSCAF, keep=True)
                if y % 2:
                    k.put(c, x, y, m - 1, STEELSCAF, keep=True)
                    k.put(c, x, y, m + 1, STEELSCAF, keep=True)
        for z in (m - 1, m + 1):
            eq(c, bx, 6, z, THRUST, facing="down")
        for z in range(m - 2, m + 3):
            for x in range(bx - 2, bx + 3):
                if math.hypot(x - bx, z - m) <= 2.6:
                    k.put(c, x, 6, z, DARK, keep=True)
        bell(c, "y", 5, -1, bx, m, 1.6, 2.4, 3)
        for z, f in ((m - 3, -1), (m + 3, 1)):  # tail fins
            for y in range(6, 14):
                for w in range(0, max(1, 4 - (y - 6) // 2)):
                    k.put(c, bx, y, z + f * w, BLACK if y < 8 else GRAY, keep=True)
    # Core fins and grid fins.
    for z, f in ((m - 6, -1), (m + 6, 1)):
        for y in range(6, 15):
            for w in range(0, max(1, 5 - (y - 6) // 2)):
                k.put(c, m, y, z + f * w, BLACK if y < 8 else GRAY, keep=True)
        for w in range(3):
            for x in range(m - 1, m + 2):
                k.put(c, x, 40, z + f * w, STEELSCAF, keep=True)
    # Raceway and feed lines on the outside.
    for y in range(11, 60):
        k.put(c, m + 4, y, m - 4, STEEL if y % 6 else ORANGE, keep=True)
        k.put(c, m - 4, y, m - 4, "tfmg:industrial_pipe", keep=True)
    # Interstage separators.
    for x, z in ((m - 5, m), (m + 5, m), (m, m - 5)):
        eq(c, x, 43, z, "rocketnautics:separator", facing="up")
    # Service door at the base and crew door at the avionics deck.
    y, z = 57, m + 5
    k.door(c, m - 2, y, z - 1, DOOR, "south")
    k.fill(c, m - 2, y, z, m - 2, y + 1, z, AIR)
    k.fill(c, m - 3, y - 1, z, m - 1, y - 1, z + 1, STEELSCAF)
    for x in (m - 3, m - 1):
        k.put(c, x, y, z + 1, GUARD)
    k.fill(c, m - 1, 8, m + 5, m + 1, 9, m + 5, AIR)
    k.fill(c, m - 1, 8, m + 5, m + 1, 10, m + 5, GRAY)
    k.door(c, m - 1, 8, m + 5, DOOR, "south")
    k.fill(c, m - 1, 8, m + 4, m - 1, 9, m + 4, AIR)
    k.put(c, m - 1, 7, m + 6, STEELSCAF)
    ladder(c, m - 1, 0, 7, m + 7, "south")
    k.fill(c, m - 1, 0, m + 6, m - 1, 7, m + 6, STEELSCAF)
    k.put(c, m - 1, 8, m + 6, AIR)
    # Avionics and crew: two couches, flight computer, supplies.
    eq(c, m, 57, m - 4, "computercraft:computer_advanced", facing="south", state="off")
    eq(c, m - 1, 57, m - 4, "computercraft:monitor_advanced", facing="south")
    eq(c, m + 1, 57, m - 4, "computercraft:monitor_advanced", facing="south")
    eq(c, m + 2, 57, m - 3, "rocketnautics:sputnik")
    eq(c, m - 4, 57, m, "ad_astra:oxygen_loader", facing="east")
    eq(c, m + 4, 57, m, "ad_astra:energizer", facing="west")
    for x in (m - 1, m + 1):
        seat(c, x, 57, m - 2)
    k.put(c, m, 61, m, CEIL)
    for x in (m - 3, m + 3):
        rack(c, x, 27, m - 2, "south")
        k.put(c, x, 27, m + 2, S("minecraft:barrel", facing="up", open=False))
    k.put(c, m, 30, m, CEIL)
    # Cargo bay: pallets lashed to the deck, payload adapter in the middle.
    for x, z in ((m - 3, m - 3), (m - 3, m - 1), (m + 3, m - 3), (m + 3, m - 1)):
        k.put(c, x, 63, z, S("createdeco:blue_shipping_container", axis="z", large=False))
        k.put(c, x, 64, z, k.slab("minecraft:smooth_stone_slab"))
    disc(c, m, 63, m, 1.2, STEELSCAF)
    for y in (68, 72):
        for x, z in ((m - 5, m), (m + 5, m), (m, m - 5)):
            k.put(c, x, y, z, BLUE)
    k.put(c, m, 88, m, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    return c


def wing(c, y, z0, z1, cx, root, tip, thick=1, top=WHITE, edge=BLACK, side=(-1, 1), sweep=1.0):
    """Asa em delta: corda de z0 a z1 na raiz, enflechada até a ponta."""
    n = tip - root
    for s in side:
        for i in range(n + 1):
            lead = z0 + round((z1 - z0) * .78 * (i / n) ** sweep)
            for z in range(lead, z1 + 1):
                e = z <= lead + 1 or i == n
                for t in range(thick if i < n * .6 else 1):
                    k.put(c, cx + s * (root + i), y - t, z, edge if e or t == thick - 1 and thick > 1 else top)
                if z >= z1 - 1 and i % 5:
                    k.put(c, cx + s * (root + i), y, z, GRAY)


@plan("p19_space_plan_crew_shuttle", title="Ônibus espacial tripulado", category="naves", function="Transporte de equipe e carga leve à órbita",
      era=7, organization="Atlas Aerospace", validation="visual",
      floors=[("Cabine e compartimento", 5, 10, 7)],
      manual=["Insumos principais: concreto branco, preto e cinza, sheetmetal_iron, vidro escuro, ad_astra:iron_plating. Quantidades exatas na mesa do Schematicannon.",
              "Orientação: nariz para o norte (z=0). Precisa de pista plana de 39x54. O trem de pouso é fixo, com a barriga 3 blocos acima do chão.",
              "Entrada pela porta lateral oeste, em (14,6,13), com escada dobrável de bloco comum.",
              "Motores: 3 rocketnautics:rocket_thruster com facing=south em (19,10,45), (16,7,45) e (22,7,45). 4 rocketnautics:rcs_thruster em (17,8,3), (21,8,3), (15,11,45) e (23,11,45). Colocar à mão se o canhão recusar.",
              "Baía central de 6x14: as portas do teto são blocos fixos em quartzo; trocar por contraption de Create para abrir.",
              "Energia e oxigênio: energizer e oxygen_loader na antessala; ligar cabos e tanque de oxigênio antes da partida. Computador avançado na cabine sem programa.",
              "Conector padrão da fase 19 no teto não incluído: acoplar pela porta lateral com passarela pressurizada ou transportar módulos na baía.", *COMMON],
      compatibility="Create Cosmonautics + Ad Astra · impressão, massa e voo pendentes")
def crew_shuttle():
    rng = random.Random(1915)
    c = canvas(39, 25, 54)
    cx, cy = 19, 8
    H = Hull(c).tube("z", 12, 44, cx, cy, 4.3)
    H.tube("z", 15, 1, cx, cy - .4, 4.3, curve=lambda t: math.sqrt(max(0, 1 - t ** 2.1)))
    H.box(cx - 4, 4, 12, cx + 4, 7, 44)
    for z in range(4, 12):  # flat belly runs forward and lifts into the nose
        w = 4 - (12 - z) * 3 // 8
        H.box(cx - w, 4 + (12 - z) // 4, z, cx + w, 7, z)

    def skin(x, y, z):
        if y <= 5 or z < 3:
            return BLACK
        if z >= 42:
            return GRAY
        if abs(x - cx) <= 3 and y >= 11 and 19 <= z <= 36:
            return QUARTZ if x != cx else STEEL
        return IRON if z % 9 == 0 else WHITE
    H.shell(skin)
    H.deck(5, PLATE, below=STEELSCAF)
    # Wrap-around cockpit glazing.
    H.glaze(lambda x, y, z: 6 <= z <= 9 and y in (9, 10, 11) and (z != 9 or y < 11 or abs(x - cx) <= 1) and not (abs(x - cx) == 0 and y == 11), GLASS2)
    H.glaze(lambda x, y, z: y == 8 and z in (14, 16) and abs(x - cx) >= 4, GLASS)
    # Delta wing with a strake forward, elevons, tail and engine pods.
    wing(c, 5, 22, 45, cx, 5, 18, 2, sweep=.85)
    for s in (-1, 1):
        for i, z0 in enumerate(range(13, 23)):
            k.fill(c, cx + s * 5, 5, z0, cx + s * (5 + i // 3), 5, z0, BLACK if i % 3 == 0 else WHITE)
        k.fill(c, cx + s * 18, 6, 41, cx + s * 18, 7, 46, BLACK)
        P = Hull(c).tube("z", 38, 46, cx + s * 4, 11, 1.7).tube("z", 38, 35, cx + s * 4, 11, 1.7, curve=ogive)
        P.shell(lambda x, y, z: GRAY if z >= 45 else WHITE, WHITE)
        k.put(c, cx + s * 4, 11, 47, S("rocketnautics:thruster_mount", facing="south"))
        eq(c, cx + s * 4, 11, 45, "rocketnautics:rcs_thruster", facing="south")
        eq(c, cx + s * 2, 8, 3, "rocketnautics:rcs_thruster", facing="west" if s < 0 else "east")
    for i in range(10):
        for z in range(37 + i, 47 + i // 3):
            k.put(c, cx, 12 + i, z, BLACK if z <= 38 + i else GRAY if z >= 45 + i // 3 else WHITE)
    k.put(c, cx, 22, 48, "minecraft:red_stained_glass")
    # Aft bulkhead: three main engines in a triangle.
    for x, y in ((cx, 10), (cx - 3, 7), (cx + 3, 7)):
        k.put(c, x, y, 44, S("rocketnautics:thruster_mount", facing="south"))
        eq(c, x, y, 45, THRUST, facing="south")
        bell(c, "z", 46, 1, x, y, 1, 1.6, 3)
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.put(c, x + d[0], y + d[1], 45, DARK, keep=True)
    k.fill(c, cx - 3, 4, 45, cx + 3, 4, 49, BLACK)
    # Landing gear.
    for x, z in ((cx, 8), (cx - 6, 36), (cx + 6, 36)):
        for w in ((0,) if x == cx else (0, 1)):
            k.fill(c, x + w, 2, z, x + w, 3, z, STEELSCAF)
            k.put(c, x + w, 4, z, STEEL, keep=True)
            for d in (-1, 1):
                k.put(c, x + w, 0, z + d, BLACK)
            k.put(c, x + w, 1, z, STEEL)
            k.put(c, x + w, 0, z, BLACK)
    # Cockpit: two couches, instrument arc, bulkheads and mid-deck.
    H.bulkhead("z", 11, WHITE, (cx, 11), 6, "north")
    H.bulkhead("z", 18, WHITE, (cx, 18), 6, "south")
    H.bulkhead("z", 37, GRAY, (cx, 37), 6, "south")
    for x in (cx - 1, cx, cx + 1):
        k.put(c, x, 6, 5, PANEL)
    eq(c, cx, 6, 6, "computercraft:computer_advanced", facing="south", state="off")
    for x in (cx - 2, cx + 2):
        eq(c, x, 7, 6, "computercraft:monitor_advanced", facing="south")
        k.put(c, x, 6, 6, PANEL)
    k.put(c, cx - 1, 6, 6, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
    k.put(c, cx + 1, 6, 6, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
    for x in (cx - 1, cx + 1):
        seat(c, x, 6, 8)
    rack(c, cx - 3, 6, 10, "east", 2)
    rack(c, cx + 3, 6, 10, "west", 2)
    for z in (15, 17):
        for x in (cx - 1, cx + 1, cx + 3):
            seat(c, x, 6, z)
    eq(c, cx + 3, 6, 12, "ad_astra:oxygen_loader", facing="west")
    eq(c, cx + 3, 6, 13, "ad_astra:energizer", facing="west")
    k.put(c, cx - 3, 6, 17, S("minecraft:barrel", facing="up", open=False))
    # Side hatch with steps.
    k.fill(c, cx - 5, 6, 13, cx - 4, 8, 13, WHITE)
    k.door(c, cx - 5, 6, 13, DOOR, "west")
    k.fill(c, cx - 4, 6, 13, cx - 4, 7, 13, AIR)
    k.put(c, cx - 5, 5, 13, WHITE)
    for i in range(6):
        k.put(c, cx - 6 - i, 5 - i, 13, k.stair("minecraft:polished_andesite_stairs", "east"))
        for v in range(1, 4):
            k.put(c, cx - 6 - i, 5 - i + v, 13, AIR)
    # Payload bay: rails, pallets and lashed containers.
    for x in (cx - 3, cx + 3):
        k.fill(c, x, 6, 19, x, 6, 36, k.slab("minecraft:smooth_stone_slab"))
    for z in (21, 24, 27):
        for x in (cx - 2, cx + 2):
            k.fill(c, x, 6, z, x, 6, z + 1, S("createdeco:cyan_shipping_container", axis="z", large=False))
    k.fill(c, cx - 1, 6, 31, cx + 1, 6, 33, STEELSCAF)
    eq(c, cx, 7, 32, "rocketnautics:sputnik")
    for z in (15, 22, 28, 34):
        k.put(c, cx, 11, z, CEIL, keep=True)
    # Engine room: tanks and feed pipes.
    for x in (cx - 3, cx + 3):
        k.fill(c, x, 6, 39, x, 8, 42, S("create:fluid_tank", bottom=False, top=False, shape="plain"))
    k.fill(c, cx - 2, 6, 43, cx + 2, 6, 43, "tfmg:industrial_pipe")
    return c


@plan("p19_space_plan_lander", title="Módulo de pouso Pioneiro", category="naves", function="Pouso leve em luas sem atmosfera",
      era=6, organization="Atlas Aerospace", validation="visual",
      floors=[("Estágio de descida", 4, 8, 6), ("Cabine", 9, 13, 11)],
      manual=["Insumos principais: createdeco:brass_sheet_metal (manta dourada), sheetmetal_iron, concreto branco, andaimes de alumínio. Quantidades na mesa do Schematicannon.",
              "Orientação: escotilha e escada para o sul. Base de 21x21 com quatro sapatas no mesmo nível; escolher terreno com desnível menor que 1 bloco.",
              "Motor de descida: rocketnautics:rocket_thruster em (10,4,10), facing=down. 4 rocketnautics:rcs_thruster em (4,12,10), (16,12,10), (10,12,4) e (13,14,15), voltados para fora.",
              "Tanques: quatro fluid_tank do Create nas quinas do estágio de descida; ligar por fluid_pipe ao motor. Chegam vazios.",
              "Vida a bordo: oxygen_loader e energizer dentro da cabine; carregar tanques pessoais antes de sair. A escotilha é uma porta comum, sem eclusa: despressuriza a cabine inteira.",
              "Partida: motor testado preso ao chão, cabine fechada, corpo montado, subida vertical.", *COMMON],
      compatibility="Create Cosmonautics + Ad Astra · impressão, massa e voo pendentes")
def lander():
    c = canvas(21, 21, 21)
    m = 10
    # Descent stage: octagonal foil box with corner tanks.
    D = Hull(c).tube("y", 5, 8, m, m, 5, octagon=True)
    D.shell(lambda x, y, z: IRON if y == 8 else FOIL if (x + z) % 5 else "createdeco:industrial_iron_sheet_metal")
    for x in (m - 3, m + 3):
        for z in (m - 3, m + 3):
            k.fill(c, x, 6, z, x, 7, z, S("create:fluid_tank", bottom=False, top=False, shape="plain"))
    k.fill(c, m - 1, 5, m - 1, m + 1, 7, m + 1, STEELSCAF)
    k.put(c, m, 5, m, S("rocketnautics:thruster_mount", facing="down"))
    eq(c, m, 4, m, THRUST, facing="down")
    for d in H4:
        k.put(c, m + VEC[d][0], 4, m + VEC[d][1], DARK, keep=True)
    bell(c, "y", 3, -1, m, m, 1, 2.1, 2)
    # Splayed legs with pads and probes.
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        strut(c, (m + 4 * dx, 7, m + 4 * dz), (m + 8 * dx, 1, m + 8 * dz), STEELSCAF)
        strut(c, (m + 3 * dx, 4, m + 3 * dz), (m + 7 * dx, 2, m + 7 * dz), ALUFENCE, keep=True)
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                k.put(c, m + 8 * dx + u, 0, m + 8 * dz + v, k.slab(RIM) if u or v else STEEL)
    # Ascent cabin: faceted, offset windows, docking tunnel, RCS quads.
    A = Hull(c).tube("y", 9, 14, m, m, 4.4, octagon=True).tube("y", 15, 15, m, m, 3.2, octagon=True)
    A.box(m - 2, 9, m + 4, m + 2, 13, m + 5)
    A.shell(lambda x, y, z: PLATE if y == 9 else FOIL if y in (10, 11) and abs(x - m) >= 4 else STEEL if y == 14 else IRON if (x - m) % 4 == 0 else WHITE)
    for s in (-1, 1):
        for x, y in ((m + s * 2, 12), (m + s, 12), (m + s * 2, 13), (m + s * 2, 11)):
            for z in range(0, m):
                if (x, y, z) in A.skin:
                    k.put(c, x, y, z, GLASS2)
                    break
    k.fill(c, m - 1, 16, m - 1, m + 1, 16, m + 1, IRON)
    eq(c, m, 17, m, "simulated:docking_connector", facing="up")
    for d in H4:
        dx, dz = VEC[d]
        k.put(c, m + dx * 5, 12, m + dz * 5, STEEL)
        if d != "south":
            eq(c, m + dx * 6, 12, m + dz * 6, "rocketnautics:rcs_thruster", facing=d)
    eq(c, m + 3, 14, m + 5, "rocketnautics:rcs_thruster", facing="south")
    k.put(c, m + 3, 14, m + 4, STEEL)
    # Porch, hatch and ladder down the front leg.
    k.door(c, m, 10, m + 5, DOOR, "south")
    k.put(c, m, 12, m + 5, BLUE)
    k.fill(c, m - 1, 9, m + 6, m + 1, 9, m + 7, STEELSCAF)
    for x in (m - 1, m + 1):
        k.put(c, x, 10, m + 7, ALUFENCE)
        k.put(c, x, 10, m + 6, ALUFENCE)
    k.fill(c, m, 1, m + 7, m, 8, m + 7, STEELSCAF)
    ladder(c, m, 0, 9, m + 8, "south")
    # Cabin interior: standing stations, computer, life support, stowage.
    eq(c, m, 10, m - 3, "computercraft:computer_advanced", facing="south", state="off")
    for x in (m - 1, m + 1):
        k.put(c, x, 10, m - 3, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
        seat(c, x, 10, m - 1)
    eq(c, m - 3, 10, m, "ad_astra:oxygen_loader", facing="east")
    eq(c, m + 3, 10, m, "ad_astra:energizer", facing="west")
    k.put(c, m - 3, 10, m + 1, S("minecraft:barrel", facing="up", open=False))
    rack(c, m + 3, 10, m + 1, "west", 2)
    k.put(c, m, 14, m + 1, CEIL)
    # Roof gear: small dish and whip aerials.
    k.put(c, m - 2, 16, m - 1, ALUFENCE)
    k.put(c, m - 2, 17, m - 1, k.slab("minecraft:smooth_quartz_slab"))
    k.fill(c, m + 2, 16, m + 1, m + 2, 19, m + 1, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    return c
