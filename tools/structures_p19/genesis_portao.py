"""Portão de safári Genesis: dois portais com pátio-eclusa, sala de controle sobre a pista e garagem."""
from structures_p19.genesis_comum import *

ROCK = ("minecraft:cobblestone", "minecraft:andesite", "minecraft:cobblestone", "minecraft:mossy_cobblestone")


def pylon(c, x1, z1, x2, z2, y1, y2, taper=5, core=RBRICK, seed=2):
    """Pilone de base larga que recua a cada taper camadas, com sapata de pedra e faixas petróleo."""
    for y in range(y1, y2 + 1):
        n = (y - y1) // taper
        a1, b1, a2, b2 = x1 + n, z1 + n, x2 - n, z2 - n
        if a1 > a2 or b1 > b2:
            break
        last = (y - y1) % taper == taper - 1
        for x in range(a1, a2 + 1):
            for z in range(b1, b2 + 1):
                corner = x in (a1, a2) and z in (b1, b2)
                k.put(c, x, y, z, ROCK[int(noise(seed, x + y, z - y, 1.6) * 3.99)] if y < y1 + 3 else RTILES if corner else TEAL if last else core)
        if last and y < y2:
            for x in range(a1, a2 + 1):
                for z in range(b1, b2 + 1):
                    if x in (a1, a2) or z in (b1, b2):
                        k.put(c, x, y + 1, z, flat(RSTONE_SLAB))
    return a1, b1, a2, b2


def leaf_gate(c, x1, x2, z, y, h, open_=False):
    """Folhas do portão em portões de aço corrugado empilhados. Abrem na mão, um a um, ou por redstone."""
    for x in range(x1, x2 + 1):
        for v in range(y, y + h):
            k.put(c, x, v, z, st(JR + "corrugated_steel_fence_gate", facing="north", open=open_, in_wall=False, powered=False))


def wall_line(c, x1, z1, x2, z2, g, h=5):
    """Muro de contenção: sapata, chapa corrugada, montantes e cabos no topo."""
    along = z1 == z2
    n = x2 - x1 if along else z2 - z1
    for i in range(n + 1):
        x, z = (x1 + i, z1) if along else (x1, z1 + i)
        k.fill(c, x, g, z, x, g + 1, z, RSTONE)
        if i % 4 == 0 or i == n:
            k.fill(c, x, g + 2, z, x, g + h + 1, z, STEEL_BLOCK)
            k.put(c, x, g + h + 2, z, gn.WARN_LAMP)
        else:
            k.fill(c, x, g + 2, z, x, g + h - 1, z, CORR)
            k.put(c, x, g + h, z, S(STEEL_BARS))
            k.put(c, x, g + h + 1, z, S("minecraft:chain", axis="x" if along else "z", waterlogged=False))


@plan("p19_genesis_plan_safari_gate", title="Portão de safári com eclusa Genesis", category="Genesis", function="acesso controlado de veículos e garagem",
      era=5, organization="Genesis Corporation",
      manual=["Atravesse a cerca do parque com o muro lateral. A pista tem 7 blocos livres e passa de norte a sul.",
              "Nunca abra os dois portais juntos. Entre pelo externo, feche, confira o pátio e só então abra o interno.",
              "As folhas são portões de aço corrugado empilhados. Abra com a mão, um a um, ou ligue você mesmo um sinal de redstone a cada folha.",
              "Para usar o portão grande do Jurassic Reborn, retire as folhas, siga a lã magenta no centro da soleira e coloque jurassicreborn:park_gate_1 olhando para o norte.",
              "Suba pela guarita oeste até a sala de controle. Os dois links de redstone do console estão sem frequência: monte os receptores nos portais se quiser comando à distância.",
              "A garagem leste tem fosso, carregador, tanque e bancada. O capacitor da parede está vazio e sem cabo: ligue-o você mesmo a uma rede LV.",
              "Troque a lã amarela pelas saídas da cerca elétrica do recinto ao lado."],
      recovery="Todos os equipamentos podem ser retirados com a mão ou picareta. Câmeras e capacitor guardam a configuração vazia.",
      floors=[("Pátio e garagem", 2, 7, 5), ("Sala de controle", 9, 14, 12)], loot={}, validation="visual")
def safari_gate():
    """Pórtico externo monumental, eclusa, ponte de controle sobre a pista e apoio dos dois lados."""
    rng, g = random.Random(1916), 2
    c = canvas(45, 26, 41)
    X = 22
    ground(c, g, "minecraft:grass_block", seed=23, margin=4, patch=("minecraft:coarse_dirt", .66))
    # Pista e pátio
    for z in range(41):
        for x in range(X - 5, X + 6):
            if abs(x - X) <= 3 + (noise(3, x, z, 3) > .3):
                rut = abs(x - X) in (1, 2)
                k.put(c, x, g, z, "minecraft:packed_mud" if rut else rng.choice(["minecraft:gravel", "minecraft:coarse_dirt", "minecraft:packed_mud"]))
                k.fill(c, x, g + 1, z, x, g + 4, z, AIR)
                k.fill(c, x, 0, z, x, g - 1, z, "minecraft:dirt")
                k.protect(c, (x, g + 1, z))
    for x in range(12, 33):
        for z in range(10, 29):
            if abs(x - X) > 3:
                k.put(c, x, g, z, GTILES if (x + z) % 7 else RTILES)
            k.put(c, x, g - 1, z, "minecraft:dirt")
    # Portal externo
    for x1, x2, sx in ((X - 10, X - 4, -1), (X + 4, X + 10, 1)):
        a = pylon(c, x1, 4, x2, 10, g + 1, g + 15, 5)
        k.fill(c, a[0], g + 16, a[1], a[2], g + 16, a[3], flat(RSTONE_SLAB))
        k.put(c, (x1 + x2) // 2, g + 16, 7, "minecraft:magma_block")
        for z in (4, 10):  # tochas altas e contrafortes de tronco
            line(c, (x1 if sx < 0 else x2, g + 3, z), (X + sx * 6, g + 12, z), POST)
    for z in (6, 8):
        for v in (10, 13):
            k.fill(c, X - 7, g + v, z, X + 7, g + v, z, S(LOG, axis="x"))
        for x in range(X - 6, X + 7, 2):
            k.fill(c, x, g + 11, z, x, g + 12, z, POST)
    k.fill(c, X - 6, g + 10, 7, X + 6, g + 10, 7, PLANK)
    for x in range(X - 5, X + 6):
        for v in range(8):
            if abs(x - X) + max(0, v - 5) <= 5:
                k.put(c, x, g + 9 + v, 5, PLANK if abs(x - X) + max(0, v - 5) < 5 else S(TIMBER, axis="y"))
    gn.emblem(c, X - 3, g + 9, 4, "x")
    for x in range(X - 8, X + 9):  # telhadinho de sapê do letreiro
        for z, f in ((4, "south"), (5, "south"), (8, "north"), (9, "north")):
            k.put(c, x, g + 17 + (z in (5, 8)), z, k.stair(THATCH, f))
        for z in (6, 7):
            k.put(c, x, g + 19 - 1, z, THATCH_BLOCK)
            k.put(c, x, g + 19, z, flat(THATCH_CAP))
    for x in (X - 7, X + 7):
        k.fill(c, x, g + 14, 6, x, g + 17, 8, POST)
    for x in (X - 5, X, X + 5):
        k.fill(c, x, g + 14, 7, x, g + 17, 7, POST)
    for x in (X - 3, X + 3):
        k.put(c, x, g + 9, 7, S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=True, waterlogged=False))
    leaf_gate(c, X - 3, X + 3, 7, g + 1, 6)
    k.fill(c, X - 3, g + 7, 7, X + 3, g + 9, 7, S(STEEL_BARS))
    marker(c, X, g, 7)
    # Portal interno com sala de controle em ponte
    for x1, x2 in ((X - 11, X - 4), (X + 4, X + 11)):
        k.fill(c, x1, g + 1, 27, x2, g + 7, 34, RBRICK)
        k.fill(c, x1, g + 1, 27, x2, g + 2, 34, RSTONE)
        for x in (x1, x2):
            for z in (27, 34):
                k.fill(c, x, g + 1, z, x, g + 7, z, RTILES)
        for v in (4,):
            k.fill(c, x1, g + v, 27, x2, g + v, 27, TEAL)
            k.fill(c, x1, g + v, 34, x2, g + v, 34, TEAL)
    k.fill(c, X - 10, g + 1, 28, X - 5, g + 6, 33, AIR)
    k.fill(c, X + 5, g + 1, 28, X + 10, g + 6, 33, AIR)
    k.fill(c, X - 10, g, 28, X - 5, g, 33, GTILES)
    k.fill(c, X + 5, g, 28, X + 10, g, 33, GTILES)
    leaf_gate(c, X - 3, X + 3, 31, g + 1, 6)
    k.put(c, X, g, 31, "minecraft:magenta_wool")
    bridge(c, X, g, rng)
    # Guaritas térreas
    k.door(c, X - 8, g + 1, 27, "mcwdoors:metal_windowed_door", "south")
    k.door(c, X + 8, g + 1, 27, "mcwdoors:metal_windowed_door", "south")
    for x in (X - 11, X + 11):
        for z in (30, 31):
            k.put(c, x, g + 3, z, GLASS)
            k.put(c, x, g + 2 + 2, z, GLASS)
    flight(c, X - 10, g + 1, 29, "south", 4, "minecraft:polished_deepslate_stairs", support=RTILES)
    k.fill(c, X - 10, g + 1, 33, X - 10, g + 4, 33, RTILES)
    flight(c, X - 9, g + 5, 33, "east", 3, "minecraft:polished_deepslate_stairs")
    for x in (X - 9, X - 8, X - 7):
        k.fill(c, x, g + 4, 33, x, g + 4 + x - (X - 9), 33, RTILES, keep=True)
    k.fill(c, X - 9, g + 7, 33, X - 7, g + 10, 33, AIR)
    k.fill(c, X - 10, g + 7, 31, X - 10, g + 9, 33, AIR)
    k.fill(c, X - 8, g + 7, 32, X - 8, g + 7, 32, GTILES)
    k.put(c, X - 7, g + 1, 29, S("mcwfurnitures:jungle_modern_desk", facing="north", connection="single"))
    eqf(c, X - 7, g + 2, 29, "computercraft:computer_normal", "west")
    k.put(c, X - 6, g + 1, 32, S("refurbished_furniture:jungle_chair", facing="west", tucked=False))
    for z in (29, 30, 31):
        k.put(c, X + 10, g + 1, z, S("mcwfurnitures:jungle_wardrobe", facing="west", hinge="left", connection="bottom"))
        k.put(c, X + 10, g + 2, z, S("mcwfurnitures:jungle_wardrobe", facing="west", hinge="left", connection="top"))
    k.put(c, X + 5, g + 1, 32, S("refurbished_furniture:white_basin", facing="east"))
    k.put(c, X + 5, g + 1, 30, S("minecraft:cauldron"))
    for x in (X - 7, X + 7):
        k.put(c, x, g + 6, 30, CEIL)
    # Muros do pátio, oeste com portinhola de serviço e baia de inspeção
    wall_line(c, X - 11, 11, X - 11, 26, g)
    for z in (17, 18):
        k.fill(c, X - 11, g + 1, z, X - 11, g + 2, z, AIR)
    k.door(c, X - 11, g + 1, 17, "mcwdoors:metal_warning_door", "west")
    k.fill(c, X - 11, g + 1, 18, X - 11, g + 2, 18, CORR)
    for x, z in ((X - 9, 13), (X - 9, 23), (X + 7, 23)):
        k.fill(c, x, g + 1, z, x, g + 5, z, POST)
        eqf(c, x, g + 6, z, JR + "security_camera", "east" if x < X else "west")
    for z in range(20, 25):
        k.put(c, X - 8, g + 1, z, S("mcwfurnitures:jungle_counter", facing="east") if z % 4 else "minecraft:potted_fern")
    k.put(c, X - 8, g + 2, 21, S("supplementaries:sack", open=False))
    for z in (12, 13, 14):
        k.put(c, X - 7, g + 1, z, "minecraft:orange_concrete" if z % 2 else "minecraft:white_concrete")
        k.put(c, X - 7, g + 2, z, flat("minecraft:smooth_stone_slab"))
    garage(c, X, g, rng)
    # Encontros da cerca: continuam para fora do modelo
    wall_line(c, 2, 31, X - 12, 31, g)
    wall_line(c, X + 12, 31, 42, 31, g)
    k.put(c, 2, g + 3, 31, "minecraft:yellow_wool")
    k.put(c, 42, g + 3, 31, "minecraft:yellow_wool")
    for x, z, kd in ((5, 7, "palm"), (39, 5, "palm"), (6, 36, "araucaria"), (37, 36, "palm"), (6, 22, "palm"), (12, 37, "palm")):
        k.tree(c, x, g + 1, z, kd, rng)
    gn.flora(c, 0, 0, 44, 40, g, rng, .42, .3)
    for z in (1, 39):
        for x in (X - 6, X + 6):
            gn.tiki(c, x, g, z, True)
    return done(c)


def bridge(c, X, g, rng):
    """Ponte de controle: sala envidraçada, telhado de sapê e passarela externa."""
    y = g + 8
    k.fill(c, X - 11, y - 1, 26, X + 11, y - 1, 35, RTILES)
    k.fill(c, X - 10, y - 1, 27, X + 10, y - 1, 34, PLANK)
    for x in range(X - 11, X + 12):
        for z in range(26, 36):
            if x in (X - 11, X + 11) or z in (26, 35):
                k.put(c, x, y, z, S("minecraft:jungle_fence"))
    x1, x2, z1, z2 = X - 9, X + 9, 28, 34
    k.fill(c, x1, y, z1, x2, y + 3, z2, AIR)
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            post = (x - X) % 3 == 0
            k.put(c, x, y, z, STEEL_BLOCK if post else CORR)
            k.fill(c, x, y + 1, z, x, y + 2, z, POST if post else GLASS)
            k.put(c, x, y + 3, z, S(LOG, axis="x"))
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            post = z in (z1, z2, 31)
            k.fill(c, x, y, z, x, y + 3, z, POST if post else CORR)
            if not post:
                k.put(c, x, y + 1, z, GLASS)
                k.put(c, x, y + 2, z, GLASS)
    for x, f in ((x1, "west"), (x2, "east")):
        k.door(c, x, y, 30, "mcwdoors:metal_windowed_door", f)
    hip(c, x1, z1, x2, z2, y + 3, 3)
    for x in range(X - 4, X + 5):
        k.put(c, x, y, 29, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:wireframe")
    for x in range(X - 3, X + 4, 2):
        eqf(c, x, y + 1, 29, "computercraft:monitor_normal", "south")
        k.put(c, x, y, 31, S("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    eqf(c, X, y + 1, 29, "computercraft:computer_normal", "south")
    for x in (X - 2, X + 2):
        eq(c, x, y + 1, 29, "create:redstone_link", facing="up", receiver=False)
    for x in (X - 6, X + 6):
        k.put(c, x, y, 33, "minecraft:cartography_table" if x < X else "minecraft:potted_fern")
        hang(c, x, y + 3, 31, k.lantern(True))
    for x in (X + 3, X + 4):
        k.put(c, x, y, 33, S("another_furniture:brown_sofa", facing="north", type="right" if x == X + 3 else "left"))
    for x, f in ((X - 11, "north"), (X + 11, "north")):
        eq(c, x, y + 1, 26, "immersiveengineering:floodlight", facing=f)
    eqf(c, X, y - 2, 26, JR + "security_camera", "north")


def garage(c, X, g, rng):
    """Garagem de dois vãos com fosso, abertura para o pátio."""
    x1, x2, z1, z2 = X + 10, X + 20, 11, 25
    k.fill(c, x1, g, z1, x2, g, z2, "immersiveengineering:concrete")
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x not in (x1, x2) and z not in (z1, z2):
                continue
            side = z in (z1, z2)
            i = x - x1 if side else z - z1
            post = i % (5 if side else 7) == 0
            if x == x1 and not post:
                k.fill(c, x, g + 1, z, x, g + 5, z, AIR)
                k.put(c, x, g + 6, z, S(LOG, axis="z"))
                continue
            k.fill(c, x, g + 1, z, x, g + 6, z, POST if post else CORR)
            if not post:
                k.put(c, x, g + 1, z, RSTONE)
                if i % 5 in (2, 3) if side else i % 7 in (3, 4):
                    k.fill(c, x, g + 3, z, x, g + 4, z, GLASS)
    gable_low(c, x1 - 2, z1 - 1, x2 + 2, z2 + 1, g + 6, "z", ends=(z1, z2), end_block=CORR)
    for x in range(x1 + 2, x1 + 7):  # fosso de inspeção com escada
        k.put(c, x, g - 1, 15, "minecraft:smooth_stone")
        k.put(c, x, g, 15, AIR)
        k.put(c, x, g, 14, YELLOW)
        k.put(c, x, g, 16, YELLOW)
    k.put(c, x1 + 7, g, 15, k.stair("minecraft:polished_deepslate_stairs", "east"))
    jeep(c, x1 + 5, g, 21, "west", rng, color="green", stripe="orange")
    k.fill(c, x1 + 4, g + 1, 18, x1 + 9, g + 1, 18, AIR)
    for z, b_ in ((12, "refurbished_furniture:workbench"), (13, "minecraft:smithing_table"), (16, "minecraft:barrel")):
        k.put(c, x2 - 1, g + 1, z, S(b_, facing="west", powered=False) if "workbench" in b_ else BARREL if "barrel" in b_ else b_)
    eqf(c, x2 - 1, g + 1, 14, "immersiveengineering:charging_station", "west")
    eq(c, x2 - 1, g + 1, 18, "mekanism:basic_fluid_tank")
    eq(c, x2 - 1, g + 2, 18, "mekanism:basic_fluid_tank")
    eqf(c, x2 - 1, g + 1, 24, "immersiveengineering:capacitor_lv")
    eq(c, x2 - 1, g + 2, 24, "immersiveengineering:connector_lv", facing="down")
    for z in (15, 21):
        hang(c, x1 + 5, g + 7, z, gn.HEAT_LAMP)
    for x, z in ((x1 + 2, 24), (x1 + 3, 24)):
        k.put(c, x, g + 1, z, "minecraft:black_concrete")
    k.put(c, x1 + 2, g + 2, 24, flat("minecraft:polished_blackstone_slab"))
