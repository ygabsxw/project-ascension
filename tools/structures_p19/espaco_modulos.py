"""Módulos de estação com o conector único da fase 19: núcleo, habitação, laboratório, estufa e treliça.

Todo módulo tem a porta 3x3 centrada em y=7 da planta e no eixo da face. Colar 5x5 branco,
quinas azul-claras, piso em y=5. Basta encostar as faces: cada lado traz a sua porta interna.
"""
import random

from structures_p19.espaco_kit import *

PY = 7
CONNECT = ("Conector único: vão de 3x3 blocos centrado na face, com centro em y=7 da planta (7 blocos acima da base impressa) e piso em y=5. "
           "O colar 5x5 tem quinas de light_blue_concrete. Alinhar as quinas azuis dos dois módulos e encostar as faces, sem folga.")
SEAL = ("Eclusa: cada módulo traz uma porta comum 2 blocos para dentro. Com dois módulos encostados, a câmara entre elas mede 4 blocos. "
        "Para vedação automática, montar à mão uma ad_astra:iron_sliding_door (multibloco 3x3) no vão externo: um item por porta, com o centro em y=7. O canhão não a imprime.")
AIRTIGHT = ("Casco em duas camadas de lógica: não trocar blocos cheios por lajes. Testar vazamento com oxygen_distributor e oxygen_sensor antes de tirar o capacete.")
ORBIT = dict(era=8, organization="Atlas Aerospace", dimension="ad_astra:earth_orbit", validation="visual",
             compatibility="Ad Astra + Create · impressão, vedação e acoplamento pendentes", floating_ok=True)


def thrusterless(c, x, y, z, side):
    """Bloco de atitude cênico, com suporte livre para RCS real."""
    dx, dz = VEC[side]
    k.put(c, x, y, z, STEEL)
    k.put(c, x + dx, y, z + dz, S("rocketnautics:thruster_mount", facing=side))


@plan("p19_space_plan_station_core", title="Núcleo de estação", category="estações", function="Nó de seis portas, comando e cúpula de observação",
      floors=[("Comando", 5, 10, 7), ("Cúpula", 11, 17, 13)],
      manual=["Primeira peça da estação. Insumos: concreto branco, sheetmetal_iron e aluminum, ad_astra:iron_plating, vidro azul-claro. Quantidades na mesa do Schematicannon.",
              "Orientação: portas em norte, sul, leste e oeste. Centros em (14,7,0), (14,7,28), (0,7,14) e (28,7,14).", CONNECT, SEAL,
              "Energia: energizer em (9,6,10); trazer cabo do módulo de treliça pela face que receber os painéis.",
              "Oxigênio: oxygen_loader em (19,6,10) e oxygen_distributor no piso em (18,6,18). O distribuidor cobre o volume contínuo; portas abertas somam volume.",
              "Partida: ligar energia, encher o carregador com oxigênio de tanque ou canalização, fechar as quatro portas, ligar o distribuidor.", AIRTIGHT,
              "Limitações: sem propulsão. As quatro bases de RCS são suportes vazios."], **ORBIT)
def station_core():
    rng = random.Random(1931)
    c = canvas(29, 24, 29)
    m = 14
    H = Hull(c).tube("y", 4, 11, m, m, 8).tube("y", 3, 2, m, m, 7, 4.5).tube("y", 12, 14, m, m, 7.4, 5.4).tube("y", 15, 17, m, m, 4.6).tube("y", 18, 19, m, m, 4, 2)
    H.tube("z", 1, 27, m, PY, 2.9).tube("x", 1, 27, PY, m, 2.9)
    ang = lambda x, z: round(math.degrees(math.atan2(z - m, x - m))) % 90  # noqa: E731

    def skin(x, y, z):
        d = math.hypot(x - m, z - m)
        if d > 8.6:
            return STEEL if int(max(abs(x - m), abs(z - m))) % 4 == 0 else IRON
        if y in (15, 16, 17) and d > 3.6:
            return GLASS if (x + z) % 3 else IRON
        if y >= 18:
            return GLASS if d < 2.5 else IRON
        if y in (4, 11):
            return "minecraft:light_blue_concrete" if y == 11 and ang(x, z) % 45 < 6 else STEEL
        if y == 8 and 25 < ang(x, z) < 65:
            return GLASS
        return ALU if y < 4 or y > 11 else WHITE
    H.shell(skin)
    H.deck(5, PLATE, below=STEELSCAF)
    H.deck(11, PLATE)
    for side, x, z in (("north", m, 0), ("south", m, 28), ("west", 0, m), ("east", 28, m)):
        port(c, side, x, PY, z, deep=2)
        dx, dz = VEC[side]
        for d in range(3, 8):  # free passage from the vestibule to the hub
            for h in (6, 7):
                k.put(c, x - dx * d, h, z - dz * d, AIR)
    # Protective belts and handrails outside.
    for a in range(0, 360, 15):
        u, v = round(9 * math.cos(math.radians(a))), round(9 * math.sin(math.radians(a)))
        if k.is_air(c, m + u, 10, m + v):
            k.put(c, m + u, 10, m + v, ALUFENCE)
    # Hub: central ladder column, four work quadrants.
    k.fill(c, m, 6, m, m, 11, m, S("ad_astra:steel_pillar", axis="y"))
    k.put(c, m, 12, m, STEEL)
    ladder(c, m, 6, 11, m + 1, "south")
    k.put(c, m, 12, m + 1, AIR)
    for x, z in ((m - 1, m), (m + 1, m)):
        k.put(c, x, 10, z, BLUE)
    for x, z, f in ((m - 5, m - 5, "south"), (m + 3, m - 5, "south")):
        console(c, x + 2, 6, z, f, 3)
    eq(c, m - 5, 6, m - 4, "ad_astra:energizer", facing="east")
    eq(c, m + 5, 6, m - 4, "ad_astra:oxygen_loader", facing="west")
    eq(c, m, 6, m + 4, "ad_astra:oxygen_distributor", face="floor", facing="north")
    k.put(c, m, 6, m + 4, AIR)
    eq(c, m + 4, 6, m + 4, "ad_astra:oxygen_distributor", face="floor", facing="north")
    for x, z in ((m - 5, m + 4), (m - 4, m + 5)):
        rack(c, x, 6, z, "north", 3)
    for x, z in ((m + 5, m + 3), (m + 3, m + 5)):
        k.put(c, x, 6, z, S("minecraft:barrel", facing="up", open=False))
        k.put(c, x, 7, z, "factory_blocks:metalbox")
    for x, z in ((m - 4, m - 3), (m + 4, m - 3), (m - 4, m + 3), (m + 4, m + 3)):
        k.put(c, x, 10, z, CEIL)
    # Cupola deck: navigation table and seats facing out.
    for d in H4:
        dx, dz = VEC[d]
        k.put(c, m + dx * 3, 12, m + dz * 3, S("create:light_blue_seat"))
    k.put(c, m - 2, 12, m - 2, "supplementaries:globe") if "supplementaries:globe" in states() else None
    eq(c, m + 2, 12, m - 2, "computercraft:computer_advanced", facing="south", state="off")
    eq(c, m - 2, 12, m + 2, "ad_astra:radio", facing="north")
    # Belly tanks, attitude mounts and high-gain dish.
    for a in range(4):
        u, v = ((5, 5), (5, -5), (-5, 5), (-5, -5))[a]
        k.fill(c, m + u, 1, m + v, m + u, 3, m + v, S("create:fluid_tank", bottom=False, top=False, shape="plain"))
    for x, z, s in ((m - 7, m - 7, "west"), (m + 7, m - 7, "east"), (m - 7, m + 7, "west"), (m + 7, m + 7, "east")):
        k.put(c, x + (1 if x < m else -1), 9, z + (1 if z < m else -1), STEEL, keep=True)
        thrusterless(c, x, 9, z, s)
    k.fill(c, m + 6, 12, m, m + 6, 14, m, ALUFENCE)
    dish(c, m + 6, 15, m, 2.6, 2, QUARTZ, IRON, feed=False)
    k.put(c, m + 6, 16, m, ALUFENCE)
    k.fill(c, m - 6, 14, m, m - 6, 20, m, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    return c


@plan("p19_space_plan_station_habitat", title="Módulo inflável de habitação", category="estações", function="Moradia para seis pessoas em dois andares",
      floors=[("Convívio e cozinha", 5, 9, 7), ("Cabines", 10, 14, 12)],
      manual=["Insumos: lã branca e cinza (manta inflável), sheetmetal_iron nos anéis, ad_astra:iron_plating, móveis de bétula. Quantidades na mesa do Schematicannon.",
              "Orientação: eixo norte-sul. Centros das portas em (11,7,0) e (11,7,32).", CONNECT, SEAL,
              "Energia: um energizer em (8,6,9). Oxigênio: oxygen_loader em (14,6,9) e oxygen_distributor em (14,6,23).",
              "Água: a pia e o chuveiro são móveis; não há encanamento.", AIRTIGHT,
              "Limitações: a manta de lã queima. Trocar por white_concrete se houver fogo ou lava por perto."], **ORBIT)
def station_habitat():
    rng = random.Random(1932)
    c = canvas(23, 20, 33)
    cx, cy, L = 11, 9, 32
    H = Hull(c).ball(cx, cy, 16, 8, 7, 11)
    H.tube("z", 1, L - 1, cx, PY, 2.9)

    def skin(x, y, z):
        if z < 5 or z > L - 5:
            return STEEL if z in (4, L - 4) else IRON
        if y == 9 and z % 6 in (0, 1) and abs(x - cx) > 5:
            return GLASS
        return "minecraft:light_gray_wool" if z % 5 == 1 or abs(x - cx) < 1 and y > cy else "minecraft:white_wool"
    H.shell(skin)
    H.deck(5, PLATE, below=STEELSCAF)
    H.deck(10, "minecraft:birch_planks", where=lambda x, z: 6 <= z <= 26)
    for side, z in (("north", 0), ("south", L)):
        port(c, side, cx, PY, z, deep=2)
    for z in (6, 26):  # rigid rings carrying the fabric
        for (x, y, q) in H.skin:
            if q == z:
                k.put(c, x, y, q, IRON)
    k.fill(c, cx - 1, 6, 3, cx + 1, 7, 6, AIR)
    k.fill(c, cx - 1, 6, L - 6, cx + 1, 7, L - 3, AIR)
    # Lower deck: galley to the west, table, gym and hygiene to the east.
    eq(c, cx - 3, 6, 9, "ad_astra:energizer", facing="east")
    eq(c, cx + 3, 6, 9, "ad_astra:oxygen_loader", facing="west")
    eq(c, cx + 3, 6, 23, "ad_astra:oxygen_distributor", face="floor", facing="west")
    kit_ = [S("refurbished_furniture:light_fridge", facing="east", open=False), S("refurbished_furniture:white_kitchen_drawer", facing="east", open=False),
            S("refurbished_furniture:white_kitchen_sink", facing="east"), S("refurbished_furniture:light_stove", facing="east", lit=False, open=False), S("refurbished_furniture:white_kitchen_drawer", facing="east", open=False)]
    for i, s in enumerate(kit_):
        k.put(c, cx - 6, 6, 12 + i, s)
    k.put(c, cx - 6, 7, 12, S("refurbished_furniture:light_freezer", facing="east", open=False))
    for z in (13, 14, 15, 16):
        k.put(c, cx - 6, 8, z, S("refurbished_furniture:white_kitchen_storage_cabinet", facing="east", hinge="left", open=False))
    for z in (13, 14, 15):
        k.put(c, cx - 2, 6, z, S("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False))
        k.put(c, cx - 3, 6, z, S("refurbished_furniture:birch_chair", facing="east", tucked=False))
        k.put(c, cx - 1, 6, z, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    for z in (13, 15):
        k.fill(c, cx + 5, 6, z, cx + 6, 6, z, "minecraft:light_blue_wool")
    k.put(c, cx + 6, 6, 17, S("refurbished_furniture:white_basin", facing="west"))
    k.put(c, cx + 6, 6, 18, S("refurbished_furniture:white_toilet", facing="west"))
    k.fill(c, cx + 4, 6, 19, cx + 6, 8, 19, WHITE)
    k.fill(c, cx + 4, 6, 16, cx + 6, 8, 16, WHITE)
    for z in (17, 18, 19):
        k.put(c, cx - 6, 6, z, S("minecraft:barrel", facing="up", open=False))
    hang(c, cx - 4, 9, cx + 4, 23, 6)
    # Stair to the cabins.
    flight(c, cx + 2, 6, 24, "north", 5, "minecraft:birch_stairs")
    k.fill(c, cx + 2, 10, 19, cx + 2, 10, 23, AIR)
    k.put(c, cx + 2, 10, 20, k.stair("minecraft:birch_stairs", "north"))
    k.fill(c, cx + 1, 11, 20, cx + 1, 11, 24, S("minecraft:birch_fence", waterlogged=False))
    # Upper deck: six cabins either side of a corridor.
    for z in (8, 13, 18, 23):
        for x1, x2 in ((cx - 7, cx - 2), (cx + 4, cx + 7) if z > 13 else (cx + 2, cx + 7)):
            for x in range(x1, x2 + 1):
                for y in (11, 12, 13, 14, 15):
                    if (x, y, z) in H.void:
                        k.put(c, x, y, z, WHITE)
    for z in range(8, 24):
        for x in (cx - 2, cx + 2) if z < 14 else (cx - 2,):
            for y in (11, 12, 13, 14):
                if (x, y, z) in H.void:
                    k.put(c, x, y, z, "minecraft:light_gray_concrete" if y == 13 else WHITE)
    for x, f in ((cx - 2, "west"), (cx + 2, "east")):
        for z in (10, 15, 20):
            if x > cx and z > 13:
                continue
            k.door(c, x, 11, z, "minecraft:birch_door", f)
            dx = VEC[f][0]
            for part, a in (("foot", 1), ("head", 2)):
                k.put(c, x + dx * (a + 1), 11, z + 2, S("minecraft:light_blue_bed", facing=f, part=part, occupied=False))
            k.put(c, x + dx * 2, 11, z - 1, S("refurbished_furniture:birch_desk" if "refurbished_furniture:birch_desk" in states() else "refurbished_furniture:birch_table"))
            k.put(c, x + dx * 2, 12, z - 1, k.lantern(False))
    for z, col in ((16, "orange"), (20, "lime")):
        for part, a in (("foot", 0), ("head", 1)):
            k.put(c, cx + 5 + a, 11, z, S(f"minecraft:{col}_bed", facing="east", part=part, occupied=False))
    hang(c, cx, 10, cx, 22, 11)
    # Outside: handrails, radiator and folded lights.
    for z in range(9, 24, 2):
        k.put(c, cx, cy + 8, z, ALUFENCE)
    k.fill(c, cx, cy + 9, 9, cx, cy + 9, 23, k.slab("minecraft:smooth_quartz_slab"))
    return c


@plan("p19_space_plan_station_lab", title="Módulo de laboratório", category="estações", function="Bancadas, caixa de luvas e plataforma externa de ensaio",
      floors=[("Bancadas", 5, 9, 7)],
      manual=["Insumos: concreto branco e azul-claro, sheetmetal_aluminum, vidro azul-claro, bancadas de quartzo. Quantidades na mesa do Schematicannon.",
              "Orientação: eixo norte-sul. Centros das portas em (9,7,0) e (9,7,30). A plataforma externa fica no lado leste.", CONNECT, SEAL,
              "Energia: energizer em (5,6,7). Equipamento científico: environment_detector, geo_scanner e computadores saem desligados e sem programa.",
              "A caixa de ensaio em (13,6..8,15) comunica com o vácuo: manter o vidro interno intacto.", AIRTIGHT,
              "Limitações: o braço mecânico é estrutural. Para movê-lo, trocar por mechanical_bearing do Create."], **ORBIT)
def station_lab():
    rng = random.Random(1933)
    c = canvas(28, 20, 31)
    cx, L = 9, 30
    H = Hull(c).tube("z", 4, 26, cx, 8, 5, octagon=True).tube("z", 3, 3, cx, 8, 4, octagon=True).tube("z", 27, 27, cx, 8, 4, octagon=True)
    H.tube("z", 1, L - 1, cx, PY, 2.9)
    H.tube("y", 12, 15, cx, 20, 3)

    def skin(x, y, z):
        if y >= 14 and z > 15:
            return GLASS if (x + z) % 4 else IRON
        if z in (4, 11, 19, 26):
            return STEEL
        if y in (8, 9) and abs(x - cx) == 5 and z % 7 in (0, 1, 2):
            return GLASS
        if y == 11 and abs(x - cx) >= 3:
            return "minecraft:light_blue_concrete"
        return ALU if y <= 5 else WHITE
    H.shell(skin)
    H.deck(5, PLATE, below=STEELSCAF)
    for side, z in (("north", 0), ("south", L)):
        port(c, side, cx, PY, z, deep=2)
        k.fill(c, cx - 1, 6, 3 if z == 0 else L - 5, cx + 1, 7, 5 if z == 0 else L - 3, AIR)
    # West wall: wet chemistry; east wall: electronics and glove box.
    wet = ["minecraft:brewing_stand", S("cluttered:assorted_glass_jars", facing="east", waterlogged=False), "supplementaries:jar", None, "minecraft:brewing_stand", None, "supplementaries:jar", None, None]
    for i in range(9):
        z = 9 + i
        if i in (3, 7):
            k.put(c, cx - 4, 6, z, S("refurbished_furniture:white_kitchen_sink", facing="east"))
            continue
        k.put(c, cx - 4, 6, z, QUARTZ)
        if wet[i]:
            k.put(c, cx - 4, 7, z, wet[i])
        k.put(c, cx - 4, 9, z, S("refurbished_furniture:white_kitchen_storage_cabinet", facing="east", hinge="left", open=False))
    for z in (10, 13, 16):
        k.put(c, cx - 2, 6, z, S("create:white_seat"))
    eq(c, cx - 4, 6, 7, "ad_astra:energizer", facing="east")
    eq(c, cx + 4, 6, 7, "ad_astra:oxygen_loader", facing="west")
    eq(c, cx + 4, 6, 23, "ad_astra:oxygen_distributor", face="floor", facing="west")
    for z, b_ in ((9, "advancedperipherals:environment_detector"), (11, "advancedperipherals:geo_scanner")):
        k.put(c, cx + 4, 6, z, PANEL)
        eq(c, cx + 4, 7, z, b_)
    k.put(c, cx + 4, 6, 10, PANEL)
    eq(c, cx + 4, 7, 10, "computercraft:computer_advanced", facing="west", state="off")
    k.put(c, cx + 2, 6, 10, S("create:white_seat"))
    console(c, cx + 4, 6, 18, "west", 3)
    rack(c, cx - 4, 6, 20, "east", 3)
    rack(c, cx - 4, 6, 21, "east", 3)
    # Glove box: glazed chamber that reaches the outer platform.
    for z in (14, 15, 16):
        k.fill(c, cx + 3, 6, z, cx + 5, 9, z, IRON)
        k.put(c, cx + 3, 7, z, GLASS)
        k.put(c, cx + 3, 8, z, GLASS)
    k.fill(c, cx + 4, 7, 15, cx + 5, 8, 15, AIR)
    k.put(c, cx + 4, 7, 15, S("adastraplanets:frost_crystal_cluster", facing="up", waterlogged=False))
    # Observation blister with ladder.
    ladder(c, cx, 6, 11, 22, "north")
    k.fill(c, cx, 6, 23, cx, 11, 23, STEELSCAF)
    k.fill(c, cx, 12, 21, cx, 12, 21, AIR)
    for x in (cx - 1, cx + 1):
        k.put(c, x, 12, 19, k.slab("minecraft:smooth_quartz_slab", "top"))
    disc(c, cx, 12, 20, 2, GRATE)
    k.fill(c, cx, 12, 21, cx, 12, 22, AIR)
    k.put(c, cx, 12, 22, S("minecraft:ladder", facing="north", waterlogged=False))
    k.put(c, cx, 12, 23, IRON)
    hang(c, cx, 6, cx, 26, 6)
    # External test platform on brackets, manipulator arm, radiators.
    k.fill(c, cx + 6, 5, 9, cx + 13, 5, 21, GRATE)
    for z in (9, 15, 21):
        strut(c, (cx + 5, 2, z), (cx + 8, 4, z), STEELSCAF, keep=True)
        k.put(c, cx + 5, 3, z, STEELSCAF, keep=True)
    for x in range(cx + 6, cx + 14):
        for z in (9, 21):
            k.put(c, x, 6, z, ALUFENCE)
    for z in range(9, 22):
        k.put(c, cx + 13, 6, z, ALUFENCE)
    for z, s in ((11, "minecraft:raw_iron_block"), (13, "ad_astra:moon_stone"), (18, "ad_astra:mars_stone")):
        k.put(c, cx + 11, 6, z, PANEL)
        k.put(c, cx + 11, 7, z, s)
    k.fill(c, cx + 8, 6, 19, cx + 8, 13, 19, ALUSCAF)
    strut(c, (cx + 8, 13, 19), (cx + 16, 15, 14), ALUSCAF)
    line(c, (cx + 16, 14, 14), (cx + 16, 10, 14), ALUFENCE)
    k.put(c, cx + 16, 9, 14, "factory_blocks:hazard")
    k.put(c, cx + 8, 13, 19, "minecraft:orange_concrete")
    k.put(c, cx + 16, 15, 14, "minecraft:orange_concrete")
    for z in (7, 24):
        k.fill(c, cx - 8, 8, z, cx - 6, 8, z, ALUSCAF)
        k.fill(c, cx - 9, 4, z, cx - 9, 13, z, QUARTZ)
    k.fill(c, cx - 9, 4, 8, cx - 9, 13, 13, k.slab("minecraft:smooth_quartz_slab"))
    k.fill(c, cx - 9, 4, 18, cx - 9, 13, 23, k.slab("minecraft:smooth_quartz_slab"))
    return c


@plan("p19_space_plan_station_greenhouse", title="Módulo de estufa", category="estações", function="Cultivo em dois níveis sob abóbada de vidro",
      floors=[("Bandejas", 5, 9, 7), ("Galeria", 10, 14, 12)],
      manual=["Insumos: vidro azul-claro e branco, sheetmetal_iron nas nervuras, terra arada, água em 14 fontes, sementes de trigo, cenoura, batata e tomate. Quantidades na mesa do Schematicannon.",
              "Orientação: eixo norte-sul. Centros das portas em (10,7,0) e (10,7,34). Virar a abóbada para o sol da órbita.", CONNECT, SEAL,
              "Plantio: o canhão pode recusar terra arada e culturas. Pôr terra, arar, colocar a água nas células cobertas por alçapão e plantar à mão.",
              "Vida: exige oxigênio, temperatura e gravidade ativos antes de plantar; água congela ou evapora no vácuo.",
              "Energia: energizer em (6,6,6). Luz por blocos do Simply Light já acesos, sem consumo.", AIRTIGHT,
              "Limitações: colheita manual. Há espaço para mechanical_harvester em trilho na galeria."], **ORBIT)
def station_greenhouse():
    rng = random.Random(1934)
    c = canvas(21, 20, 35)
    cx, L = 10, 34
    H = Hull(c).tube("z", 5, 29, cx, 8, 7).tube("z", 4, 3, cx, 8, 6, 4.5).tube("z", 30, 31, cx, 8, 6, 4.5)
    H.tube("z", 1, L - 1, cx, PY, 2.9)

    def skin(x, y, z):
        if not 5 <= z <= 29:
            return IRON
        if z % 6 == 5:
            return ALU
        if y <= 5:
            return STEEL if (x - cx) % 4 == 0 else WHITE
        if y == 6:
            return IRON
        if abs(x - cx) < 1 or y == 10 and abs(x - cx) > 5:
            return ALU
        return GLASS if y > 10 else "minecraft:white_stained_glass"
    H.shell(skin)
    H.deck(5, PLATE, below=STEELSCAF)
    H.deck(4, "ad_astra:iron_plating")
    for side, z in (("north", 0), ("south", L)):
        port(c, side, cx, PY, z, deep=2)
        k.fill(c, cx - 1, 6, 3 if z == 0 else L - 6, cx + 1, 8, 6 if z == 0 else L - 3, AIR)
    for (x, y, z) in H.void:  # end bulkheads frame the planted bay
        if z in (5, 29) and (abs(x - cx) > 1 or y > 8) and y > 5:
            k.put(c, x, y, z, WHITE)
    # Ground trays: outer beds and a pair of inner beds with narrow aisles.
    for x1, x2 in ((cx - 6, cx - 4), (cx + 4, cx + 6)):
        crops(c, x1, 6, 8, x2, 26, rng, kinds=("wheat", "carrots", "potatoes"))
    for x in (cx - 6, cx + 6):
        k.fill(c, x, 5, 8, x, 5, 26, "create:industrial_iron_block")
    # Gallery on both sides, reached by one ladder, hanging planters over the aisle.
    for x1, x2 in ((cx - 6, cx - 4), (cx + 4, cx + 6)):
        k.fill(c, x1, 10, 8, x2, 10, 26, GRATE)
        inner = x2 if x1 < cx else x1
        k.fill(c, inner, 11, 8, inner, 11, 26, ALUFENCE)
        outer = x1 if x1 < cx else x2
        for z in range(9, 26):
            if z % 6 != 5 and (outer, 11, z) in H.void:
                k.put(c, outer, 11, z, S("minecraft:farmland", moisture=7) if z % 6 else S("minecraft:water", level=0))
                if z % 6:
                    k.put(c, outer, 12, z, S("minecraft:beetroots", age=rng.randint(1, 3)))
                else:
                    k.put(c, outer, 12, z, S("minecraft:birch_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
        for z in range(8, 27, 3):
            k.put(c, x1 + 1, 9, z, BLUE)
    k.fill(c, cx - 3, 10, 16, cx + 3, 10, 17, GRATE)
    for z in (15, 18):
        k.fill(c, cx - 3, 11, z, cx + 3, 11, z, AIR)
    for x in range(cx - 3, cx + 4):
        k.put(c, x, 11, 15, ALUFENCE)
        k.put(c, x, 11, 18, ALUFENCE)
        k.put(c, x, 10, 15, GRATE)
        k.put(c, x, 10, 18, GRATE)
    for x in (cx - 4, cx + 4):
        k.put(c, x, 11, 16, AIR)
        k.put(c, x, 11, 17, AIR)
    k.fill(c, cx - 3, 6, 7, cx - 3, 10, 7, IRON)
    ladder(c, cx - 3, 6, 10, 8, "south")
    k.put(c, cx - 4, 11, 8, AIR)
    k.put(c, cx - 3, 11, 8, AIR)
    for z in (10, 12, 20, 22, 24):
        k.put(c, cx, 14, z, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, cx, 13, z, S("minecraft:azalea_leaves", persistent=True, distance=1, waterlogged=False))
    # Technical corner at the north end, potting bench at the south end.
    eq(c, cx - 4, 6, 6, "ad_astra:energizer", facing="south")
    eq(c, cx + 4, 6, 6, "ad_astra:oxygen_loader", facing="south")
    eq(c, cx + 3, 6, 6, "ad_astra:oxygen_distributor", face="floor", facing="south")
    eq(c, cx - 3, 6, 28, "ad_astra:water_pump", facing="north")
    for x, s in ((cx + 3, S("minecraft:composter", level=3)), (cx + 4, S("minecraft:barrel", facing="up", open=False)), (cx - 4, "minecraft:crafting_table")):
        k.put(c, x, 6, 28, s)
    # Shutters folded back along the vault, water tank under the belly.
    for z in range(6, 29):
        if z % 6 not in (4, 5, 0):
            for s in (-1, 1):
                k.put(c, cx + s * 8, 11, z, k.slab("minecraft:smooth_quartz_slab"))
                k.put(c, cx + s * 9, 12, z, k.slab("minecraft:smooth_quartz_slab"))
    k.fill(c, cx - 1, 0, 10, cx + 1, 0, 24, "minecraft:cyan_terracotta")
    return c


@plan("p19_space_plan_station_truss", title="Treliça solar da estação", category="estações", function="Energia, radiadores e passagem pressurizada",
      floors=[("Túnel de serviço", 5, 9, 7)],
      manual=["Insumos: andaimes de alumínio e aço do Immersive Engineering, slab_sheetmetal_colored_blue nos painéis cênicos, concreto branco no túnel. Quantidades na mesa do Schematicannon.",
              "Orientação: eixo norte-sul. Centros das portas em (32,7,0) e (32,7,34). Asas de leste a oeste; prever 65 blocos de largura livre.", CONNECT, SEAL,
              "Energia real: seis ad_astra:solar_panel em y=12, x=22 e 42, z=9, 15 e 27. As asas azuis são chapas; trocar por painéis do mod que preferir, uma célula de cada vez.",
              "Cabo: o conduto em y=5 sob o túnel está vazio. Passar steel_cable de uma porta à outra e subir por (32,9,17).",
              "Radiadores brancos são cênicos. A junta central gira apenas se for trocada por mechanical_bearing.", AIRTIGHT,
              "Limitações: conferir se a órbita escolhida tem ciclo de luz; Ad Astra define a potência solar por planeta."], **ORBIT)
def station_truss():
    c = canvas(65, 18, 35)
    cx, L = 32, 34
    H = Hull(c).tube("z", 1, L - 1, cx, PY, 2.9)
    H.shell(lambda x, y, z: STEEL if z % 8 == 1 else GLASS if y == 8 and abs(x - cx) == 3 and z % 8 in (4, 5, 6) else ALU if y < 6 else WHITE)
    H.deck(5, PLATE)
    for side, z in (("north", 0), ("south", L)):
        port(c, side, cx, PY, z, deep=2)
    hang(c, cx, 6, cx, L - 6, 6)
    rack(c, cx - 2, 6, 14, "east", 2)
    k.put(c, cx + 2, 6, 14, S("minecraft:barrel", facing="up", open=False))
    eq(c, cx + 2, 6, 20, "ad_astra:energizer", facing="west")
    eq(c, cx - 2, 6, 20, "ad_astra:oxygen_distributor", face="floor", facing="east")
    # Transverse truss boom with a rotary joint, carried over the tunnel.
    box_truss(c, "x", 4, 60, 10, 17, 3, every=6)
    for s in (-1, 1):
        J = Hull(c).tube("x", cx + s * 5, cx + s * 7, 11.5, 18.5, 2.8)
        J.shell(lambda x, y, z: "minecraft:orange_concrete" if abs(x - cx) == 6 else STEEL, STEELSCAF)
    k.fill(c, cx - 1, 10, 17, cx + 1, 10, 20, IRON)
    k.fill(c, cx, 9, 17, cx, 9, 17, "ad_astra:cable_duct")
    for s in (-1, 1):
        for z in (17, 20):
            for w in range(4):  # knee braces from tunnel to boom
                k.put(c, cx + s * (3 + w), 8 + w // 2, z, STEELSCAF, keep=True)
        # Two pairs of blankets per side, split by the mast.
        for a in (12, 24):
            x0 = cx + s * a
            for q, z1, z2 in (("n", 0, 15), ("s", 22, 34)):
                for x in range(x0 - 4, x0 + 5):
                    for z in range(z1, z2 + 1):
                        i = x - x0
                        if i == 0:
                            k.put(c, x, 11, z, ALUSCAF)
                        else:
                            rim = abs(i) == 4 or z % 5 == 0 or z in (z1, z2)
                            k.put(c, x, 11, z, k.slab(RIM if rim else CELL))
                k.put(c, x0, 11, 16, ALUSCAF)
                k.put(c, x0, 11, 21, ALUSCAF)
        for z in (9, 15, 27):
            x = cx + s * 10
            k.put(c, x, 11, z, ALUSCAF, keep=True)
            eq(c, x, 12, z, "ad_astra:solar_panel", facing="south")
        # Vertical radiators under the boom.
        for x in (cx + s * 9, cx + s * 15):
            k.fill(c, x, 1, 17, x, 9, 20, QUARTZ)
            k.fill(c, x, 1, 18, x, 9, 19, k.slab("minecraft:smooth_quartz_slab"))
            k.fill(c, x, 5, 17, x, 5, 20, IRON)
        k.put(c, cx + s * 28, 14, 18, "minecraft:red_stained_glass" if s < 0 else "minecraft:lime_stained_glass")
    return c
