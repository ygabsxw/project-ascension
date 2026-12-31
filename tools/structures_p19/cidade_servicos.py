"""Serviços públicos: posto de saúde no mangue e quartel de resgate."""
from structures_p19.cidade_kit import *

OFF = k.CEILING_LIGHT_OFF


def openings(c, y, *doors):
    """Portas em paredes prontas: (x, z, facing, bloco)."""
    for x, z, f, b in doors:
        k.fill(c, x, y, z, x, y + 1, z, AIR)
        k.door(c, x, y, z, b, f)
        dx, dz = VEC[f]
        for s in (-1, 1):
            for v in (y, y + 1):
                k.put(c, x + s * dx, v, z + s * dz, AIR)
                k.protect(c, (x + s * dx, v, z + s * dz))


def trail(x1, z1, x2, z2, r):
    """Faixa inclinada de raio r entre dois pontos."""
    n = 2 * max(abs(x2 - x1), abs(z2 - z1)) or 1
    out = set()
    for i in range(n + 1):
        out |= round_(round(x1 + (x2 - x1) * i / n), round(z1 + (z2 - z1) * i / n), r)
    return out


CLI, SCH = "p19_city_mangrove_clinic", "p19_city_mangrove_school"
GM = 10          # lâmina d'água ou lama no modelo


@natural("p19_city_mangrove_clinic", title="Posto do Mangue", category="serviços", function="Saúde, escola e apoio a comunidades ribeirinhas", era=3, organization="",
         biomes=["minecraft:mangrove_swamp", "minecraft:swamp", "biomesoplenty:bog", "bloomingnature:marshland", "regions_unexplored:fen", "regions_unexplored:old_growth_bayou"],
         placement=place("land", GM, 48, 1, 40), floors=[("Posto, escola e alojamento", GM + 4, GM + 9, GM + 7)],
         loot={CLI: table((3, [("paper", 5), ("glass_bottle", 5), ("honey_bottle", 2), ("string", 4), ("white_wool", 3)]), (1, [("golden_apple", 1), ("bread", 5), ("bucket", 2)])),
               SCH: table((3, [("book", 5), ("paper", 6), ("feather", 4), ("ink_sac", 3), "map"]), (1, ["compass", ("lantern", 2), ("cookie", 5)]))},
         manual=["Tudo fica sobre estacas: o piso está 4 blocos acima da água e as estacas descem 10 blocos.", "Subida pelo cais ao sul, ao lado da lancha."],
         recovery="Remédios e móveis à mão. Painéis solares saem com picareta e vêm sem ligação.", compatibility="Powah + Create + Refurbished Furniture", validation="visual")
def mangrove_clinic():
    rng = random.Random(8101)
    c = canvas(55, 34, 50)
    Y = GM + 4
    LG, PL, WH = S("minecraft:stripped_mangrove_log", axis="y"), "minecraft:mangrove_planks", "minecraft:calcite"
    RS, RC = "create:weathered_copper_shingle_stairs", "create:weathered_copper_shingle_slab"
    P1, P2, P3 = rect(5, 18, 24, 28) | rect(5, 8, 14, 18), round_(38, 13, 7.4), rect(31, 30, 45, 39)
    solid = P1 | P2 | P3
    walk = trail(26, 15, 31, 14, 1.5) | trail(25, 25, 32, 33, 1.5) | trail(39, 21, 40, 29, 1.5) | rect(13, 29, 16, 40)
    deck = grow(P1, 2) - {(3, 6), (16, 6), (26, 16), (3, 30), (26, 30)} | grow(P2, 2) | grow(P3, 2) - {(29, 28), (47, 28), (29, 41), (47, 41)} | walk
    # Piles with knee braces; the deck never becomes a slab on the ground.
    for x, z in deck:
        k.put(c, x, Y, z, "minecraft:spruce_planks" if (x * 3 + z) % 7 else "minecraft:stripped_spruce_wood")
        if x % 4 == 1 and z % 4 == 2 or (x, z) in ((13, 40), (16, 40)):
            k.fill(c, x, 0, z, x, Y - 1, z, "minecraft:mangrove_log")
            for a, b, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
                if (x + a, z + b) in deck:
                    k.put(c, x + a, Y - 1, z + b, k.stair("minecraft:mangrove_stairs", f, "top"), keep=True)
    wood = lambda x, y, z: PL if y <= Y + 1 else WH  # noqa: E731
    D = "mcwdoors:mangrove_glass_door"
    # Health post.
    A = Vol(c, P1, Y, [5], wood, "minecraft:birch_planks", PL, corner=LG, band=PL)
    A.windows(0, H4, 2, 5, 1, 2, 2, "minecraft:glass_pane", "minecraft:mangrove_stairs", shutter="minecraft:mangrove_trapdoor", skip=lambda x, z: z == 28 and 12 <= x <= 16)
    A.hip(RS, RC, 2, Y + 5)
    A.door(14, 28, "south", D, double=(1, 0))
    for x, z, s in ((14, 28, "south"),):  # red cross panel over the entrance
        k.fill(c, 13, Y + 5, 31, 16, Y + 5, 31, k.slab("minecraft:mangrove_slab", "top"))
        for a in (13, 16):
            k.fill(c, a, Y + 1, 31, a, Y + 4, 31, "minecraft:mangrove_fence")
    k.fill(c, 13, Y + 6, 31, 16, Y + 8, 31, WH), k.fill(c, 14, Y + 6, 31, 15, Y + 8, 31, "minecraft:red_concrete"), k.fill(c, 13, Y + 7, 31, 16, Y + 7, 31, "minecraft:red_concrete")
    IW = "minecraft:white_terracotta"
    wall(c, 6, 18, 13, 18, Y + 1, Y + 4, IW)
    wall(c, 11, 19, 11, 27, Y + 1, Y + 4, IW), wall(c, 18, 19, 18, 27, Y + 1, Y + 4, IW)
    openings(c, Y + 1, (13, 18, "south", D), (11, 24, "west", D), (18, 23, "east", D))
    room(c, 6, 9, 13, 17, Y + 1, 4, "clinic", [(13, 18)], "birch", "cyan", seed=2, light=OFF)
    room(c, 6, 19, 10, 27, Y + 1, 4, "pharmacy", [(11, 24)], "birch", seed=3, light=OFF, loot=CLI)
    room(c, 19, 19, 23, 27, Y + 1, 4, "ward", [(18, 23)], "birch", "light_blue", seed=4, light=OFF)
    for x in (13, 14, 15):
        k.put(c, x, Y + 1, 21, S("mcwfurnitures:birch_counter", facing="south"))
    k.put(c, 14, Y + 2, 21, "another_furniture:service_bell")
    for z in (24, 26):
        k.bench(c, 17, Y + 1, z, "west", 1, "birch") if z == 26 else k.put(c, 17, Y + 1, z, k.stair("minecraft:birch_stairs", "east"))
    k.put(c, 17, Y + 1, 25, k.stair("minecraft:birch_stairs", "east")), k.put(c, 12, Y + 1, 27, "minecraft:potted_fern")
    k.put(c, 14, Y + 4, 23, OFF)
    # Round school with bell cupola.
    B = Vol(c, P2, Y, [5], wood, "minecraft:birch_planks", PL, corner=LG, band=PL)
    for x, z in B.edge:
        if (x, z) not in B.corners() and (x + z) % 4 and x > 32:
            k.fill(c, x, Y + 2, z, x, Y + 3, z, "minecraft:glass_pane")
    B.hip(RS, RC, 2, Y + 5, 7)
    for a in (-1, 1):
        for b in (-1, 1):
            k.fill(c, 38 + a, Y + 9, 13 + b, 38 + a, Y + 14, 13 + b, LG)
    for x in range(36, 41):
        for z in range(11, 16):
            m = max(abs(x - 38), abs(z - 13))
            k.put(c, x, Y + 11, z, k.slab(RC, "top") if m == 2 else PL)
            k.put(c, x, Y + 15, z, k.slab(RC) if m == 2 else "create:weathered_copper_shingles")
    k.fill(c, 38, Y + 16, 13, 38, Y + 17, 13, "minecraft:mangrove_fence")
    k.put(c, 38, Y + 14, 13, S("minecraft:bell", attachment="ceiling", facing="north", powered=False))
    B.door(31, 14, "west", D)
    k.protect(c, *[(x, y, 14) for x in (32, 33) for y in (Y + 1, Y + 2)])
    for x in (36, 37, 38, 39, 40):
        k.put(c, x, Y + 1, 7, "minecraft:bookshelf") if x in (36, 40) else k.put(c, x, Y + 2, 7, S("supplementaries:blackboard", facing="south"))
        k.put(c, x, Y + 1, 7, PL) if x not in (36, 40) else None
    k.put(c, 38, Y + 1, 9, S("mcwfurnitures:birch_desk", facing="north", connection="single")), k.put(c, 39, Y + 1, 9, S("minecraft:lectern", facing="south", has_book=False, powered=False))
    for z in (12, 14, 16):
        for x in (35, 37, 39, 41):
            if (x, z) != (35, 14):
                k.put(c, x, Y + 1, z, S("refurbished_furniture:birch_desk", facing="north") if "facing" in states()["refurbished_furniture:birch_desk"] else "refurbished_furniture:birch_desk")
                k.put(c, x, Y + 1, z + 1, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    for z in (11, 12):
        k.put(c, 44, Y + 1, z, "minecraft:bookshelf")
    chest(c, 44, Y + 1, 14, SCH, "west")
    for x, z in ((36, 11), (40, 11), (36, 16), (40, 16)):
        k.put(c, x, Y + 4, z, OFF)
    # Staff house: dormitory and shared kitchen.
    E = Vol(c, P3, Y, [5], wood, "minecraft:birch_planks", PL, corner=LG, band=PL)
    E.windows(0, H4, 2, 4, 1, 2, 2, "minecraft:glass_pane", "minecraft:mangrove_stairs", shutter="minecraft:mangrove_trapdoor", skip=lambda x, z: x == 31 and 33 <= z <= 36 or z == 30 and 39 <= x <= 43)
    gable(c, 31, 30, 45, 39, Y + 5, "x", RS, RC, PL, 2, 2)
    E.door(31, 35, "west", D), E.door(41, 30, "north", D)
    wall(c, 38, 31, 38, 38, Y + 1, Y + 4, IW, [(38, 34)], D, "east")
    room(c, 32, 31, 37, 38, Y + 1, 4, "kitchen", [(31, 35), (38, 34)], "birch", seed=5, light=LAMP)
    room(c, 39, 31, 44, 38, Y + 1, 4, "bedroom", [(41, 30), (38, 34)], "birch", "green", seed=6, light=LAMP)
    # Rainwater tower beside the clinic, with the solar rack under it.
    for x in (18, 22):
        for z in (9, 13):
            k.fill(c, x, 0, z, x, Y + 7, z, LG)
    for x, z in rect(17, 8, 23, 14, 1):
        k.put(c, x, Y + 7, z, k.slab("minecraft:mangrove_slab", "top"))
        k.put(c, x, Y, z, "minecraft:spruce_planks", keep=True)
    for x, z in rect(15, 10, 17, 12):
        k.put(c, x, Y, z, "minecraft:spruce_planks", keep=True)
    stack(c, 20, 11, Y + 8, Y + 11, 2.4, 2.4, "minecraft:waxed_weathered_copper", "minecraft:waxed_cut_copper", 3)
    for i, r in enumerate((2.4, 1.2)):
        disc(c, 20, Y + 12 + i, 11, r, "create:weathered_copper_shingles")
    k.fill(c, 20, Y + 1, 11, 20, Y + 7, 11, "minecraft:waxed_copper_block")
    k.put(c, 20, Y + 1, 12, S("minecraft:cauldron"))
    for x in (18, 22):
        strut(c, (x, Y + 1, 9), (x, Y + 6, 13), "minecraft:mangrove_fence")
    for x in (19, 21):
        for z in (9, 13):
            k.put(c, x, Y + 1, z, "minecraft:barrel" if z == 9 else BARREL)
    # Landing: stairs to the water, jetty and ambulance launch.
    for i in range(4):
        for x in (14, 15):
            k.put(c, x, Y - i, 41 + i, k.stair("minecraft:spruce_stairs", "north"))
            k.put(c, x, Y - i - 1, 41 + i, k.stair("minecraft:spruce_stairs", "south", "top"), keep=True)
    for x, z in rect(11, 45, 22, 47):
        k.put(c, x, GM, z, "minecraft:spruce_planks")
        if x in (11, 16, 22) and z in (45, 47):
            k.fill(c, x, 0, z, x, GM + (x != 16), z, "minecraft:mangrove_log")
    ladder(c, 16, 1, GM, 48, "south")
    for z in range(35, 45):
        w = 0 if z == 35 else 1
        for x in range(20 - w, 21 + w):
            k.put(c, x, GM, z, "minecraft:white_concrete" if abs(x - 20) == w and w or z == 35 else "minecraft:spruce_planks")
            if w and abs(x - 20) == 1 and z < 44:
                k.put(c, x, GM + 1, z, k.slab("minecraft:smooth_quartz_slab") if z % 3 else "minecraft:red_concrete")
    k.fill(c, 19, GM + 1, 38, 21, GM + 1, 38, "minecraft:white_concrete"), k.fill(c, 19, GM + 2, 38, 21, GM + 2, 38, "minecraft:glass_pane")
    for x in (19, 21):
        k.fill(c, x, GM + 1, 41, x, GM + 2, 41, "minecraft:mangrove_fence")
    k.fill(c, 19, GM + 3, 38, 21, GM + 3, 41, k.slab("minecraft:smooth_quartz_slab")), k.put(c, 20, GM + 3, 39, "minecraft:red_concrete")
    k.put(c, 20, GM + 1, 39, "minecraft:lectern"), k.put(c, 20, GM + 1, 43, BARREL)
    # Railings, lanterns and hanging nets.
    for x, z in deck - solid:
        if any((x + a, z + b) not in deck for a, b in VEC.values()) and k.is_air(c, x, Y + 1, z) and (x, z) not in ((14, 40), (15, 40)) and not (15 <= x <= 17 and 10 <= z <= 12):
            k.put(c, x, Y + 1, z, "minecraft:mangrove_fence")
            if (x * 5 + z * 3) % 13 == 0:
                k.put(c, x, Y + 2, z, k.lantern(False))
    for x, z in ((27, 26), (30, 16), (43, 27)):
        k.put(c, x, Y + 1, z, "handcrafted:terracotta_wide_pot") if (x, z) in deck and k.is_air(c, x, Y + 1, z) else None
    # Mangroves between the pavilions, on arching roots.
    ML = S("minecraft:mangrove_leaves", persistent=True, distance=1, waterlogged=False)
    for x, z, h, r in ((5, 40, 9, 3.6), (28, 44, 8, 3.2), (50, 23, 10, 3.6), (27, 5, 9, 3.3), (50, 45, 7, 2.9)):
        for a in range(-2, 3):
            for b in range(-2, 3):
                m = abs(a) + abs(b)
                if m in (1, 2) and (a == 0 or b == 0) and (x + a, z + b) not in deck:
                    k.fill(c, x + a, 0, z + b, x + a, GM + 3 - m, z + b, "minecraft:mangrove_roots")
        k.fill(c, x, 0, z, x, GM + h, z, "minecraft:mangrove_log")
        for a in range(-5, 6):
            for b in range(-5, 6):
                for y in range(-2, 4):
                    q = math.hypot(a, b, y * 1.6) + rng.random() * .7
                    if q < r and 0 <= x + a < 55 and 0 <= z + b < 50:
                        k.put(c, x + a, GM + h + y, z + b, ML, keep=True)
        for a, b in ((2, 1), (-1, 2), (-2, -1)):
            if k.is_air(c, x + a, GM + h - 2, z + b) and not k.is_air(c, x + a, GM + h - 1, z + b):
                k.put(c, x + a, GM + h - 2, z + b, S("minecraft:mangrove_propagule", age=4, hanging=True, stage=0, waterlogged=False))
    return c


HQ, HQ2 = "p19_city_rescue_gear", "p19_city_rescue_office"
G = 4


def truck(c, x, z, n, body, stripe, box=False):
    """Viatura cenográfica de 3 de largura, frente para o sul em z+n-1."""
    y = G + 1
    for i in range(n):
        for a in (-1, 0, 1):
            k.put(c, x + a, y, z + i, "minecraft:gray_concrete" if a == 0 else "minecraft:black_concrete" if i in (1, n - 3) or n > 8 and i == 2 else k.slab("minecraft:polished_deepslate_slab", "top"))
            k.put(c, x + a, y + 1, z + i, body if a or i in (0, n - 1) else stripe)
            if i < n - 3:
                k.put(c, x + a, y + 2, z + i, stripe if a and i % 2 == 0 else body)
                if box:
                    k.put(c, x + a, y + 3, z + i, body)
            elif i < n - 1:
                k.put(c, x + a, y + 2, z + i, "minecraft:light_gray_stained_glass" if a or i == n - 2 else body)
                k.put(c, x + a, y + 3, z + i, body if i == n - 3 else k.slab("minecraft:smooth_quartz_slab"))
        if not box and i < n - 3:
            k.put(c, x, y + 3, z + i, S("minecraft:iron_bars") if i % 2 else GRATE)
    for a, col in ((-1, "red"), (1, "blue")):
        k.put(c, x + a, y + 4, z + n - 3, f"minecraft:{col}_stained_glass")


@natural("p19_city_rescue_hq", title="Quartel Alvorada", category="serviços", function="Bombeiros, resgate aéreo e treinamento", era=4, organization="",
         biomes=["minecraft:forest", "minecraft:birch_forest", "minecraft:dark_forest", "minecraft:flower_forest", "biomesoplenty:woodland", "regions_unexplored:deciduous_forest", "bloomingnature:aspen_forest"],
         placement=place("land", G, 64, 1, 52), floors=[("Garagem, vestiário e pronto-socorro", G, G + 5, G + 3), ("Comando e alojamento", G + 5, G + 10, G + 8)],
         loot={HQ: table((3, [("iron_ingot", 4), ("leather", 4), ("string", 4), ("bucket", 3), "iron_helmet"]), (1, ["shears", ("ladder", 5), ("lantern", 3), ("create:iron_sheet", 3)])),
               HQ2: table((3, [("paper", 5), ("bread", 4), ("glass_bottle", 3), ("cooked_beef", 3)]), (1, [("compass", 2), "spyglass", "clock", ("golden_apple", 1)]))},
         manual=["As viaturas são cenário e não andam.", "A torre de treino tem escada até o topo e vista do heliponto."],
         recovery="Sirene, painéis e bancadas com picareta. As viaturas são da estrutura.", compatibility="Immersive Engineering + Powah + Refurbished Furniture", validation="visual")
def rescue_hq():
    rng = random.Random(8202)
    c = canvas(68, 42, 58)
    RB, WH, GY, AND = "createdeco:scarlet_bricks", "minecraft:white_concrete", "minecraft:gray_concrete", "minecraft:polished_andesite"
    land = Land(c, G, 82, [(3, 8, 52, 54, 13), (28, 3, 65, 32, 12), (30, 20, 60, 50, 14)], lambda x, z: 3 * noise(5, x, z, 10) - 1,
                [(7, 9, 50, 44, G, 5), (47, 6, 60, 19, G, 4)], mix(8, ("minecraft:coarse_dirt", .8), "minecraft:grass_block"), amp=7)
    asp = lambda x, z: "tfmg:asphalt" if noise(3, x, z, 3) < .8 else GY  # noqa: E731
    land.paint(rect(8, 35, 32, 42, 2) | rect(9, 13, 31, 16, 1), asp)
    land.path([(20, 42), (20, 56)], asp, 3), land.path([(30, 38), (41, 38), (52, 30), (53, 20)], lambda x, z: "minecraft:gravel" if (x + z) % 5 else "minecraft:cobblestone", 1)
    land.path([(36, 38), (36, 35)], AND, 1), land.path([(30, 14), (36, 19)], "minecraft:gravel", 1)
    # Engine hall: three vaulted bays with a scalloped front.
    hall = rect(8, 17, 32, 34)
    H = Vol(c, hall, G, [8], lambda x, y, z: RB if y < G + 3 else WH, "minecraft:smooth_stone", AIR, corner=RB)
    for x, z in H.edge:
        k.put(c, x, G + 8, z, RB)
    rise = [0, 1, 2, 3, 3, 3, 2, 1]
    for x in range(8, 33):
        h = 0 if x == 32 else rise[(x - 8) % 8]
        for z in range(15, 37):
            k.put(c, x, G + 9 + h, z, "minecraft:light_gray_stained_glass" if h == 3 and (x - 8) % 8 == 4 and z % 5 in (1, 2) and 17 < z < 34 else k.slab("immersiveengineering:slab_sheetmetal_aluminum", "top") if z in (15, 36) else "immersiveengineering:sheetmetal_aluminum")
            if z in (17, 34):
                k.fill(c, x, G + 8, z, x, G + 8 + h, z, WH if h else RB)
        for z in (15, 36):
            k.put(c, x, G + 9 + h, z, "minecraft:red_concrete" if z == 36 else k.slab("immersiveengineering:slab_sheetmetal_aluminum", "top"))
    for x in (8, 16, 24, 32):
        for z in (16, 35):
            k.fill(c, x, G, z, x, G + 8, z, RB), k.put(c, x, G + 9, z, RB)
        if 8 < x < 32:
            for z in (22, 28):
                k.fill(c, x, G + 1, z, x, G + 8, z, STEEL)
            k.fill(c, x, G + 8, 18, x, G + 8, 33, STEEL)
    for i, b in enumerate((9, 17, 25)):
        k.fill(c, b, G + 1, 34, b + 6, G + 6, 34, AIR)
        k.fill(c, b, G, 34, b + 6, G, 34, "immersiveengineering:sheetmetal_colored_yellow")
        k.fill(c, b, G + 7, 34, b + 6, G + 7, 34, RB)
        for y in range(G + (6 if i == 0 else 4 if i == 1 else 1), G + 7):
            k.fill(c, b, y, 34, b + 6, y, 34, "minecraft:light_gray_stained_glass" if y == G + 4 else "minecraft:red_concrete")
        k.put(c, b + 3, G + 8, 35, S("createdeco:yellow_industrial_iron_lamp", facing="south", inverted=False, lit=False, waterlogged=False))
        for z in range(20, 34):  # bay lines
            k.put(c, b, G, z, "minecraft:yellow_concrete"), k.put(c, b + 6, G, z, "minecraft:yellow_concrete")
    H.windows(0, ("west", "north"), 3, 5, 3, 2, 2, "minecraft:glass_pane", lintel="minecraft:smooth_quartz_slab")
    truck(c, 12, 21, 11, "minecraft:red_concrete", WH)
    truck(c, 20, 22, 8, WH, "minecraft:red_concrete", True)
    H.door(28, 17, "north", "mcwdoors:metal_warning_door")
    for x in (26, 29, 30):  # hose racks and air bottles in the empty bay
        k.put(c, x, G + 1, 18, BARREL), k.put(c, x, G + 2, 18, BARREL if x != 29 else S("supplementaries:sack", open=False))
    k.put(c, 25, G + 1, 25, "minecraft:smithing_table"), k.put(c, 25, G + 1, 26, "minecraft:crafting_table"), k.put(c, 25, G + 1, 27, "minecraft:anvil")
    for z in (30, 31, 32):
        k.fill(c, 25, G + 1, z, 25, G + 2, z, "minecraft:brown_wool")
    for z in (19, 20):
        k.put(c, 9, G + 1, z, "minecraft:cauldron")
    # Two-storey wing: gear, first aid, mess below; command, dormitory, day room above.
    wing = rect(32, 20, 50, 34) - rect(48, 32, 50, 34)
    O = Vol(c, wing, G, [5, 5], lambda x, y, z: RB if y < G + 5 else WH, [AND, "minecraft:birch_planks"], WH, corner=RB, band=GY)
    k.fill(c, 32, G + 1, 21, 32, G + 4, 33, RB)
    O.windows(0, ("south", "east", "north"), 3, 5, 1, 2, 2, "minecraft:glass_pane", lintel="minecraft:smooth_quartz_slab", skip=lambda x, z: z == 34 and 34 <= x <= 38)
    for x, z in O.edge:  # upper ribbon window
        if (x, z) not in O.corners() and x > 33 and (x + z) % 6:
            k.fill(c, x, G + 7, z, x, G + 8, z, "minecraft:glass_pane")
    O.outline(G + 9, k.slab("minecraft:red_nether_brick_slab", "top"), ("south", "east", "north"))
    O.flat(GY, "minecraft:smooth_stone_slab")
    O.door(36, 34, "south", "mcwdoors:metal_windowed_door", double=(1, 0))
    k.fill(c, 34, G + 4, 35, 39, G + 4, 37, k.slab("minecraft:smooth_quartz_slab", "top"))
    for x in (34, 39):
        k.fill(c, x, G + 1, 37, x, G + 3, 37, STEEL)
    IW, MD = "minecraft:light_gray_concrete", "mcwdoors:metal_door"
    wall(c, 33, 27, 49, 27, G + 1, G + 4, IW), wall(c, 41, 21, 41, 33, G + 1, G + 4, IW)
    wall(c, 41, 21, 41, 33, G + 6, G + 9, IW), wall(c, 42, 27, 49, 27, G + 6, G + 9, IW)
    openings(c, G + 1, (32, 24, "east", MD), (38, 27, "south", MD), (41, 31, "east", "mcwdoors:metal_hospital_door"), (41, 24, "east", MD))
    openings(c, G + 6, (41, 23, "east", MD), (41, 31, "east", MD))
    steps(c, 33, G + 1, 32, "north", 5, "minecraft:polished_andesite_stairs")
    for z in range(28, 33):
        k.put(c, 34, G + 6, z, "minecraft:glass_pane")
    k.put(c, 33, G + 6, 33, "minecraft:glass_pane") if k.is_air(c, 33, G + 6, 33) else None
    room(c, 33, 21, 40, 26, G + 1, 4, "locker", [(32, 24), (38, 27), (41, 24)], "birch", "red", seed=2, light=OFF, loot=HQ)
    room(c, 42, 28, 49, 31, G + 1, 4, "clinic", [(41, 31)], "birch", "cyan", seed=3, light=OFF)
    room(c, 42, 21, 49, 26, G + 1, 4, "kitchen", [(41, 24)], "birch", seed=4, light=OFF)
    room(c, 42, 21, 49, 26, G + 6, 4, "control", [(41, 23)], "birch", seed=5, light=OFF)
    room(c, 42, 28, 49, 31, G + 6, 4, "dorm", [(41, 31)], "birch", "red", seed=6, light=OFF, loot=HQ2)
    room(c, 35, 21, 40, 26, G + 6, 4, "living", [(41, 23), (37, 27)], "birch", "gray", seed=7, light=OFF)
    for z in (30, 31):
        k.put(c, 39, G + 1, z, S("mcwfurnitures:birch_counter", facing="west"))
    k.put(c, 39, G + 2, 30, "another_furniture:service_bell"), k.put(c, 37, G + 4, 30, OFF), k.put(c, 38, G + 9, 30, OFF)
    # Radio mast and solar on the wing roof.
    frame_tower(c, 45, 22, 47, 24, G + 11, G + 25, 5, STEEL, GRATE, GUARD)
    k.fill(c, 46, G + 26, 23, 46, G + 30, 23, "minecraft:iron_bars"), k.put(c, 46, G + 31, 23, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.put(c, 46, G + 25, 23, STEEL)
    for y in (13, 18):
        strut(c, (45, G + y - 1, 22), (47, G + y + 3, 22), STEEL), strut(c, (45, G + y - 1, 24), (47, G + y + 3, 24), STEEL)
    for x in (35, 37, 39):
        for z in (24, 27, 30):
            eq(c, x, G + 11, z, "powah:solar_panel_basic") if z != 27 else None
    # Training tower: raw concrete, sooty openings, two stair flights zigzag to the roof.
    T = Vol(c, rect(34, 9, 41, 16), G, [5] * 5, lambda x, y, z: "minecraft:light_gray_concrete" if noise(9, x + z, y, 3) > .3 else "tfmg:gray_concrete" if "tfmg:gray_concrete" in states() else IW, "minecraft:smooth_stone", "minecraft:smooth_stone", corner=RB, band=GY)
    for i in range(5):
        y = G + 5 * i + 2
        for x in (37, 38):
            for z in (9, 16):
                if i or z == 9:
                    k.fill(c, x, y, z, x, y + 1, z, AIR)
                    k.put(c, x, y + 2, z, "minecraft:black_concrete" if (i + z) % 2 else "minecraft:gray_concrete")
                    k.put(c, x, y - 1, z + (1 if z == 16 else -1), k.slab("minecraft:smooth_stone_slab", "top"))
        if i in (1, 3):
            k.fill(c, 41, y, 12, 41, y + 1, 13, AIR), k.fill(c, 34, y, 12, 34, y + 1, 13, "minecraft:iron_bars")
        if i % 2 == 0:
            steps(c, 35, G + 5 * i + 1, 15, "north", 5, "minecraft:stone_brick_stairs")
        else:
            steps(c, 40, G + 5 * i + 1, 10, "south", 5, "minecraft:stone_brick_stairs")
    T.door(37, 16, "south", "mcwdoors:metal_warning_door")
    for x, z in T.edge:
        k.put(c, x, T.top + 1, z, GUARD)
    for x in (34, 41):
        for z in (9, 16):
            k.fill(c, x, T.top + 1, z, x, T.top + 4, z, STEEL)
    for x in range(33, 43):
        for z in range(8, 18):
            k.put(c, x, T.top + 5, z, "immersiveengineering:sheetmetal_colored_red" if x in (33, 42) or z in (8, 17) else "immersiveengineering:sheetmetal_aluminum")
    for x in (36, 38):  # hoses hung to dry on the north face
        k.fill(c, x, T.top - 9, 8, x, T.top + 4, 8, S("minecraft:chain", axis="y", waterlogged=False))
    eq(c, 38, T.top + 6, 12, "immersiveengineering:siren", facing="up") if "up" in states()["immersiveengineering:siren"].get("facing", ()) else eq(c, 38, T.top + 6, 12, "immersiveengineering:siren", facing="south")
    # Raised helipad.
    hx, hz, hy = 54, 12, G + 4
    for x, z in round_(hx, hz, 7.4):
        d = math.hypot(x - hx, z - hz)
        k.put(c, x, hy, z, "minecraft:white_concrete" if abs(x - hx) == 2 and abs(z - hz) <= 3 or z == hz and abs(x - hx) < 2 else "minecraft:yellow_concrete" if 5.2 < d <= 6.2 else GY)
        if d > 6.7:
            k.put(c, x, hy - 1, z, STEEL)
    for a in range(8):
        t = a * math.tau / 8 + .39
        x, z = round(hx + 5 * math.cos(t)), round(hz + 5 * math.sin(t))
        k.fill(c, x, 1, z, x, hy - 1, z, "immersiveengineering:concrete")
        x, z = round(hx + 7.4 * math.cos(t)), round(hz + 7.4 * math.sin(t))
        k.put(c, x, hy + 1, z, k.lantern(False)) if not k.is_air(c, x, hy, z) else None
    k.fill(c, hx - 1, 2, hz - 1, hx + 1, hy - 1, hz + 1, "immersiveengineering:concrete")
    for i in range(4):
        for x in (53, 54):
            for v in range(1, G + 1 + i):
                k.put(c, x, v, 23 - i, "minecraft:stone_bricks")
            k.put(c, x, G + 1 + i, 23 - i, k.stair("minecraft:stone_brick_stairs", "north"))
            k.fill(c, x, G + 2 + i, 23 - i, x, G + 4 + i, 23 - i, AIR)
    k.fill(c, 61, G - 1, 17, 61, G + 8, 17, STEEL), k.fill(c, 62, G + 8, 17, 64, G + 8, 17, "minecraft:orange_wool"), k.put(c, 64, G + 7, 17, "minecraft:white_wool")
    # Drill yard behind the hall: burnt containers, wreck, climbing wall.
    for x1, y1, z1, x2, z2 in ((10, G + 1, 10, 16, 12), (12, G + 4, 10, 18, 12)):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(y1, y1 + 3):
                    shell = z in (z1, z2) or y in (y1, y1 + 2) or x == x1
                    k.put(c, x, y, z, ("immersiveengineering:sheetmetal_colored_orange" if rng.random() < .75 else "minecraft:black_concrete" if y > y1 else "factory_blocks:rust_plates") if shell else AIR)
    for x in (17, 18):
        for z in (10, 12):
            k.fill(c, x, G + 1, z, x, G + 3, z, STEEL)
    k.fill(c, 24, G + 1, 10, 28, G + 6, 10, "minecraft:stripped_spruce_wood")
    for x in (24, 26, 28):
        k.fill(c, x, G + 1, 11, x, G + 6, 11, S("minecraft:ladder", facing="south", waterlogged=False)) if x == 26 else k.fill(c, x, G + 1, 9, x, G + 5, 9, STEEL)
    k.fill(c, 20, G + 1, 13, 22, G + 1, 15, "factory_blocks:rust"), k.fill(c, 20, G + 2, 14, 22, G + 2, 14, "minecraft:gray_stained_glass_pane"), k.fill(c, 20, G + 3, 14, 22, G + 3, 14, k.slab("minecraft:polished_deepslate_slab"))
    # Flagpoles, hydrants, planting.
    for x in (43, 45):
        k.fill(c, x, G + 1, 38, x, G + 9, 38, "minecraft:iron_bars"), k.fill(c, x + 1, G + 8, 38, x + 1, G + 9, 38, "minecraft:red_wool" if x == 43 else "minecraft:white_wool")
        k.put(c, x, G, 38, AND)
    for x, z in ((31, 39), (10, 43)):
        k.fill(c, x, G + 1, z, x, G + 1, z, "minecraft:red_concrete"), k.put(c, x, G + 2, z, k.slab("minecraft:red_nether_brick_slab"))
    for x, z in ((14, 45), (28, 45), (50, 37)):
        lamp_post(c, x, land.top(x, z) + 1, z)
    land.plants(rng, .22, None, [(6, 48, "oak", 6), (36, 47, "birch", 7), (45, 45, "oak", 6), (56, 38, "birch", 8), (58, 27, "oak", 6), (28, 51, "birch", 6)], skip=rect(17, 40, 23, 57))
    return c

from .vilas import registrar

registrar("p19_city_rescue_hq", rescue_hq)
registrar("p19_city_mangrove_clinic", mangrove_clinic)
