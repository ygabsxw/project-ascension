"""Safári Genesis: hospedagem na savana (natural) e portão duplo com garagem (planta)."""
from structures_p19.genesis_comum import *

ADOBE = "minecraft:smooth_sandstone"
MUDB = "minecraft:mud_bricks"
STONE = "minecraft:granite"
BED = "minecraft:cut_sandstone"
LOOT = {
    "p19_genesis_safari_lodge": table((3, [("bread", 3), ("cooked_mutton", 2), ("honey_bottle", 1), ("leather", 3), ("acacia_planks", 3)]),
                                      (1, [("spyglass", 1), ("map", 2), ("compass", 2), ("lead", 3)])),
    "p19_genesis_safari_lodge_tech": table((2, [("iron_ingot", 4), ("copper_ingot", 3), ("create:andesite_alloy", 3), ("redstone", 3)]),
                                           (1, [("create:brass_ingot", 2), ("jurassicreborn:amber_mosquito", 1), ("jurassicreborn:empty_vial", 3)]))}


def lodge_wall(c, x1, z1, x2, z2, y, tops, windows=True, skip=()):
    """Parede de adobe sobre tijolo de barro, com pilares de tronco salientes e vigas nas lajes."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x not in (x1, x2) and z not in (z1, z2):
                continue
            along = z in (z1, z2)
            i = x - x1 if along else z - z1
            n = x2 - x1 if along else z2 - z1
            post = i % 4 == 0 or i == n
            for v in range(y, tops[-1] + 1):
                k.put(c, x, v, z, POST if post else MUDB if v < y + 1 else ADOBE)
            for t in tops:
                k.put(c, x, t, z, S(LOG, axis="x" if along else "z"))
            if post:
                ox, oz = (0, -1 if z == z1 else 1) if along else (-1 if x == x1 else 1, 0)
                k.fill(c, x + ox, y - 1, z + oz, x + ox, tops[-1], z + oz, POST)
            elif windows and i % 4 == 2 and (x, z) not in skip:
                for b_ in [y] + [t + 1 for t in tops[:-1]]:
                    for s in (-1, 0):
                        wx, wz = (x + s, z) if along else (x, z + s)
                        if (wx, wz) not in skip:
                            k.window_column(c, wx, b_ + 1, wz, 2, gn.PAVILION.with_(window="mcwwindows:jungle_window"), "x" if along else "z")


def suite(c, x, z, y, rng, color):
    """Suíte de lona sobre deque: 8 x 7, porta a oeste, varanda própria e banheiro atrás."""
    k.fill(c, x - 2, y - 1, z - 1, x + 9, y - 1, z + 7, PLANK)
    for a in range(x - 2, x + 10, 3):
        for b_ in (z - 1, z + 7):
            k.fill(c, a, 2, b_, a, y - 2, b_, POST)
    k.fill(c, x, y, z, x + 8, y + 3, z + 6, AIR)
    for a in range(x, x + 9):
        for b_ in (z, z + 6):
            k.fill(c, a, y, b_, a, y + 2, b_, "minecraft:white_wool" if (a - x) % 4 else POST)
        if (a - x) % 4 == 2:
            for b_ in (z, z + 6):
                k.put(c, a, y + 1, b_, S("minecraft:brown_stained_glass_pane"))
    for b_ in range(z + 1, z + 6):
        h = 3 + min(b_ - z, z + 6 - b_)
        k.fill(c, x + 8, y, b_, x + 8, y + h - 1, b_, "minecraft:white_wool")
        k.fill(c, x + 1, y, b_, x + 1, y + h - 1, b_, "minecraft:white_wool")
        k.fill(c, x + 6, y, b_, x + 6, y + h - 1, b_, "minecraft:light_gray_wool")
    for b_ in range(z + 2, z + 5):  # entrada de lona aberta
        k.fill(c, x + 1, y, b_, x + 1, y + 2, b_, AIR)
        k.protect(c, (x + 1, y, b_), (x + 2, y, b_))
    k.fill(c, x + 6, y, z + 4, x + 6, y + 1, z + 4, AIR)
    for i in range(5):  # lona em duas águas com beiral
        for a in range(x - 2, x + 10):
            st_ = "minecraft:smooth_sandstone_stairs"
            if i < 4:
                k.put(c, a, y + 2 + i, z - 1 + i, k.stair(st_, "south"))
                k.put(c, a, y + 2 + i, z + 7 - i, k.stair(st_, "north"))
            else:
                k.put(c, a, y + 5, z + 3, S(LOG, axis="x"))
                k.put(c, a, y + 6, z + 3, flat("minecraft:smooth_sandstone_slab"))
    for b_ in (z - 1, z + 7):
        k.fill(c, x - 2, y, b_, x - 2, y + 1, b_, S("minecraft:jungle_fence"))
    rm = Room(c, x + 2, z + 1, x + 5, z + 5, y, 3, [(x + 1, z + 3)], rng=rng, wood="acacia", color=color)
    bed(rm, x + 5, z + 2, "east", color)
    k.put(c, x + 5, y, z + 1, S("handcrafted:acacia_nightstand", facing="west", color="none", waterlogged=False))
    k.put(c, x + 5, y + 1, z + 1, k.lantern())
    k.put(c, x + 3, y, z + 1, S("mcwfurnitures:acacia_wardrobe", facing="south", hinge="left", connection="bottom"))
    k.put(c, x + 3, y + 1, z + 1, S("mcwfurnitures:acacia_wardrobe", facing="south", hinge="left", connection="top"))
    k.put(c, x + 3, y, z + 5, S("minecraft:acacia_slab", type="top", waterlogged=False))
    k.put(c, x + 3, y + 1, z + 5, S("cluttered:book_open", facing="north", waterlogged=False))
    for a in (x + 2, x + 3):
        k.put(c, a, y, z + 3, f"minecraft:{color}_carpet")
    k.put(c, x + 7, y, z + 1, S("refurbished_furniture:white_bath", facing="south", type="bottom"))
    k.put(c, x + 7, y, z + 2, S("refurbished_furniture:white_bath", facing="south", type="head"))
    k.put(c, x + 7, y, z + 5, S("refurbished_furniture:white_basin", facing="north"))
    k.put(c, x - 1, y, z + 1, S("refurbished_furniture:jungle_chair", facing="west", tucked=False))
    k.put(c, x - 1, y, z + 5, "minecraft:potted_acacia_sapling")


@natural("p19_genesis_safari_lodge", title="Hospedaria Safári Genesis", category="Genesis", function="hospedagem, observação e garagem de safári",
         era=5, organization="Genesis Corporation", biomes=SAVANNA,
         manual=["Entre pela varanda norte. O salão tem recepção, lareira e a escada da galeria dos quartos.",
                 "A oficina da garagem guarda bancada, tanque e gerador. A cozinha tem fogões elétricos sem ligação.",
                 "Suba a torre de escada em caracol para ver o bebedouro, as suítes de lona e a pista."],
         recovery="Leve o comedouro automático, as câmeras, o computador do guarda, o tanque e o gerador da garagem.",
         floors=[("Térreo", 5, 9, 8), ("Galeria e quartos", 10, 14, 13), ("Mirante da torre", 19, 24, 22)],
         placement=place("land", 3, 56, 1, 46), loot=LOOT, validation="visual")
def lodge(slug="p19_genesis_safari_lodge"):
    """Casa grande de adobe e sapê, rotunda de jantar, suítes de lona, torre e garagem em volta de um bebedouro."""
    rng, g = random.Random(1901), 3
    c = canvas(70, 32, 64)
    ground(c, g, "minecraft:grass_block", seed=11, margin=8, patch=("minecraft:coarse_dirt", .68))
    water = pond(c, 37, 46, 9, 7, g, 5)
    track(c, [(69, 18), (58, 18), (47, 19), (40, 10), (28, 7), (23, 9)], g, 2)
    track(c, [(40, 22), (43, 26), (44, 38), (46, 52), (45, 55)], g, 1)
    y = g + 2
    # Casa grande: embasamento, deques e paredes
    k.fill(c, 8, g, 13, 38, y - 1, 27, MUDB)
    k.fill(c, 9, y - 1, 14, 37, y - 1, 26, PLANK)
    k.fill(c, 5, y - 1, 28, 41, y - 1, 33, PLANK)
    k.fill(c, 18, y - 1, 9, 28, y - 1, 12, PLANK)
    k.fill(c, 9, y, 14, 37, 13, 26, AIR)
    k.fill(c, 9, 14, 14, 37, 21, 26, AIR)
    lodge_wall(c, 8, 13, 38, 27, y, (9, 13), skip={(x, 13) for x in range(21, 26)} | {(x, 27) for x in range(18, 30)})
    # Beirais e sapê; o salão central fica aberto até a cumeeira
    hip(c, 8, 13, 38, 27, 13, 2)
    for x in (12, 16, 20, 24, 28, 32):
        k.fill(c, x, 14, 14, x, 14, 26, S(LOG, axis="z"))
    k.fill(c, 9, 13, 14, 16, 13, 26, PLANK)
    k.fill(c, 30, 13, 14, 37, 13, 26, PLANK)
    ridge = 21
    for x in range(15, 32):  # lanternim de ventilação na cumeeira
        k.put(c, x, ridge, 20, S(LOG, axis="x"))
        for z, f in ((19, "south"), (21, "north")):
            k.put(c, x, ridge + 1, z, k.stair(THATCH, f))
        k.put(c, x, ridge + 1, 20, THATCH_BLOCK)
        k.put(c, x, ridge + 2, 20, flat(THATCH_CAP))
    # Divisórias das alas e galeria
    for x in (17, 29):
        k.fill(c, x, y, 14, x, 13, 26, ADOBE)
        for z in (14, 18, 22, 26):
            k.fill(c, x, y, z, x, 13, z, POST)
        k.fill(c, x, 9, 14, x, 9, 26, S(LOG, axis="z"))
        for v, z in ((y, 16), (y, 24), (10, 15)):
            k.door(c, x, v, z, "mcwdoors:jungle_tropical_door", "west" if x == 17 else "east")
    k.fill(c, 9, 9, 14, 16, 9, 26, PLANK)
    k.fill(c, 30, 9, 14, 37, 9, 26, PLANK)
    k.fill(c, 18, 9, 14, 28, 9, 17, PLANK)
    for x in range(19, 29):
        k.put(c, x, 10, 17, S("minecraft:jungle_fence"))
    for x in (22, 24):
        k.fill(c, x, y, 17, x, 8, 17, POST)
    flight(c, 18, y, 22, "north", 5, PLANK_STAIRS, support=PLANK)
    for z in range(19, 22):
        k.put(c, 19, y + 22 - z + 1, z, S("minecraft:jungle_fence"))
    for x1, x2 in ((9, 16), (30, 37)):  # quarto da frente e quarto dos fundos em cada pavimento
        for v, t in ((y, 8), (10, 12)):
            k.fill(c, x1, v, 20, x2, t, 20, ADOBE)
            k.door(c, x1 + 5 if x1 == 9 else x1 + 2, v, 20, "mcwdoors:jungle_tropical_door", "north")
    # Portas do salão e lareira de pedra que atravessa o telhado
    for x in (22, 23, 24):
        k.fill(c, x, y, 13, x, y + 2, 13, AIR)
    for x, h in ((22, "left"), (24, "right")):
        k.door(c, x, y, 13, "mcwdoors:jungle_tropical_door", "south", h)
    for x in (19, 20, 26, 27):
        k.fill(c, x, y, 27, x, y + 2, 27, AIR)
        k.door(c, x, y, 27, "mcwdoors:jungle_glass_door" if "mcwdoors:jungle_glass_door" in states() else "mcwdoors:jungle_tropical_door", "north", "left" if x in (19, 26) else "right")
    mix = ("minecraft:cobblestone", "minecraft:andesite", STONE, "minecraft:cobblestone")
    for v in range(y - 1, 26):
        w = 2 if v < y + 5 else 1
        for x in range(23 - w, 24 + w):
            for z in (26, 27, 28):
                k.put(c, x, v, z, mix[int(noise(3, x + v, z + v * 2, 1.7) * 3.99)])
    for x in (22, 23, 24):
        k.fill(c, x, y, 26, x, y + 1, 26, AIR)
        k.put(c, x, y, 26, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
        k.put(c, x, y + 2, 25, flat("minecraft:cut_sandstone_slab", "top"))
    k.fill(c, 22, y - 1, 24, 24, y - 1, 25, STONE)
    k.fill(c, 23, 26, 26, 23, 26, 28, "minecraft:cobblestone_wall")
    # Pórtico norte com empena de sapê
    for x in (18, 22, 24, 28):
        k.fill(c, x, g + 1, 9, x, 9, 9, POST)
    for i in range(6):
        for z in range(7, 13):
            if i < 5:
                k.put(c, 17 + i, 9 + i, z, k.stair(THATCH, "east"))
                k.put(c, 29 - i, 9 + i, z, k.stair(THATCH, "west"))
        if i < 5:
            for x in range(18 + i, 29 - i):
                k.put(c, x, 9 + i, 9, PLANK if (x - 23) % 2 else POST)
    k.fill(c, 22, 14, 7, 24, 14, 12, THATCH_BLOCK)
    k.fill(c, 23, 15, 7, 23, 15, 12, flat(THATCH_CAP))
    gn.emblem(c, 20, 6 + 3, 8, "x")
    for x in range(21, 26):
        k.put(c, x, g + 1, 8, k.stair(PLANK_STAIRS, "south"))
    for x in list(range(18, 21)) + list(range(26, 29)):
        k.put(c, x, y, 9, S("minecraft:jungle_fence"), keep=True)
    # Varanda sul: água rasa de sapê, mesas e espreguiçadeiras
    for z in range(28, 35):
        v, kind = 12 - (z - 28) // 2, "top" if (z - 28) % 2 == 0 else "bottom"
        for x in range(4, 43):
            if not (22 <= x <= 24 and z == 28):
                k.put(c, x, v, z, flat(THATCH_CAP, kind))
    for x in range(5, 42, 4):
        k.fill(c, x, g - 1, 33, x, 9, 33, POST)
        k.put(c, x, g + 1, 28, POST, keep=True)
    for x in range(5, 42):
        if x not in (15, 16, 17, 28, 29, 30) and k.is_air(c, x, y, 33):
            k.put(c, x, y, 33, S("minecraft:jungle_fence"))
    for z in range(28, 33):
        for x in (5,):
            k.put(c, x, y, z, S("minecraft:jungle_fence"), keep=True)
    for x in (9, 12, 33, 36):
        k.put(c, x, y, 31, S("refurbished_furniture:jungle_chair", facing="south", tucked=False))
    for x in (10, 34):
        k.put(c, x, y, 31, S("minecraft:jungle_slab", type="top", waterlogged=False))
        k.put(c, x, y + 1, 31, k.lantern())
    # Mirante avançado sobre o bebedouro
    k.fill(c, 27, y - 1, 34, 31, y - 1, 40, PLANK)
    for z in range(34, 41):
        for x in range(27, 32):
            if (x in (27, 31) or z == 40) and k.is_air(c, x, y, z):
                k.put(c, x, y, z, S("minecraft:jungle_fence"))
    for x in (27, 31):
        for z in (36, 40):
            k.fill(c, x, 0, z, x, y - 2, z, POST)
    k.fill(c, 28, y, 34, 30, y + 2, 34, AIR)
    k.put(c, 29, y, 39, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.put(c, 29, y + 1, 39, S("minecraft:lightning_rod", facing="south", powered=False, waterlogged=False))
    hall(c, y, rng)
    dining(c, 14, 45, y, rng)
    # Passadiço coberto até a rotunda
    k.fill(c, 14, y - 1, 34, 18, y - 1, 38, PLANK)
    for z in (35, 38):
        for x in (14, 18):
            k.fill(c, x, g - 1, z, x, y + 3, z, POST)
    for z in range(34, 40):
        for x, kd in ((13, "bottom"), (14, "top"), (15, "bottom"), (16, "top"), (17, "bottom"), (18, "top"), (19, "bottom")):
            v = y + 4 + (3 - abs(x - 16)) // 2
            k.put(c, x, v, z, flat(THATCH_CAP, "top" if abs(x - 16) % 2 == 0 else "bottom"))
    # Deque das suítes
    k.fill(c, 42, y - 1, 29, 53, y - 1, 31, PLANK)
    k.fill(c, 52, y - 1, 29, 54, y - 1, 56, PLANK)
    for x in range(42, 52):
        for z in (29, 31):
            k.put(c, x, y, z, S("minecraft:jungle_fence"), keep=True)
    for z in range(32, 57):
        k.put(c, 52, y, z, S("minecraft:jungle_fence"))
        if z % 6 == 0:
            k.fill(c, 52, 2, z, 52, y - 2, z, POST)
    k.put(c, 53, y, 56, k.stair(PLANK_STAIRS, "north"), keep=True)
    k.fill(c, 53, y, 56, 54, y, 56, AIR)
    for x in (53, 54):
        k.put(c, x, g + 1, 57, k.stair(PLANK_STAIRS, "north"))
    for z, col in ((31, "green"), (40, "orange"), (49, "cyan")):
        suite(c, 57, z, y, rng, col)
    chest(c, 59, y, 41, slug, "south")
    tower(c, 45, 56, g, rng)
    garage(c, g, rng, slug)
    # Comedouro e câmeras à beira da água
    eqf(c, 50, g + 1, 41, JR + "feeder", "west")
    k.fill(c, 48, g + 1, 44, 48, g + 2, 44, POST)
    eqf(c, 48, g + 3, 44, JR + "white_security_camera", "west")
    for x, z, r in ((26, 52, 2), (24, 54, 1), (60, 26, 2), (49, 37, 1), (5, 24, 2), (31, 56, 2)):
        boulder(c, x, g, z, r, rng)
    for x, z in ((4, 11), (62, 24), (22, 60), (4, 57), (34, 59), (47, 34), (36, 4)):
        if k.get(c, x, g, z) in gn.SOILS:
            acacia(c, x, g + 1, z, rng)
    grasses(c, g, rng, .45)
    k.weather(c, rng, .32, vegetation=False, roof_holes=False, glass_loss=.03, debris=False, lights_off=1)
    return done(c)


def hall(c, y, rng):
    """Interiores: salão, cozinha, posto do guarda, oficina de mapas e quartos."""
    slug = "p19_genesis_safari_lodge"
    for x in range(20, 27):
        for z in range(20, 24):
            if (x + z) % 2 and 20 < x < 26:
                k.put(c, x, y, z, "minecraft:orange_carpet")
    for x, f in ((20, "east"), (26, "west")):
        for z, s in ((21, "left"), (22, "middle"), (23, "right")):
            k.put(c, x, y, z, S("another_furniture:brown_sofa", facing=f, type=s))
    k.put(c, 23, y, 22, S("minecraft:jungle_slab", type="top", waterlogged=False))
    k.put(c, 23, y + 1, 22, S("supplementaries:globe_sepia", facing="north"))
    for x in (26, 27, 28):  # recepção sob a galeria
        k.put(c, x, y, 16, S("mcwfurnitures:jungle_counter", facing="north"))
    eqf(c, 28, y + 1, 16, "computercraft:computer_normal", "south")
    k.put(c, 26, y + 1, 16, "another_furniture:service_bell")
    gn.wall_map(c, 29, y + 1, 18, 21, rng, "z", 3)
    for x in (19, 27):
        k.put(c, x, y, 25, "minecraft:potted_acacia_sapling")
    for x in (20, 24):
        k.fill(c, x, 12, 22, x, 13, 22, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, x, 11, 22, "mcwlights:iron_chandelier")
    for z in (17, 21, 25):
        k.put(c, 28, 12, z, k.lantern(True), keep=True)
    # Ala oeste: cozinha, despensa; em cima, escritório e rádio
    lights = k.lantern(True)
    kit = Room(c, 9, 14, 16, 19, y, 4, [(17, 16), (14, 20)], "kitchen", rng, "jungle")
    for x, b_ in ((9, "refurbished_furniture:light_fridge"), (10, "refurbished_furniture:light_freezer"), (12, "refurbished_furniture:light_stove"), (13, "refurbished_furniture:light_stove")):
        eqf(c, x, y, 14, b_, "south")
        if b_.endswith("stove"):
            k.put(c, x, y + 2, 14, S("refurbished_furniture:light_range_hood", facing="south", powered=False))
    k.put(c, 11, y, 14, S("refurbished_furniture:jungle_kitchen_sink", facing="south"))
    for x in (14, 15):
        k.put(c, x, y, 14, S("refurbished_furniture:jungle_kitchen_drawer", facing="south", open=False))
    for x in (11, 12, 13):
        k.put(c, x, y, 17, S("mcwfurnitures:jungle_counter", facing="south"))
        k.put(c, x, y + 1, 17, rng.choice([S("refurbished_furniture:jungle_cutting_board", facing="south"), "supplementaries:jar", AIR]))
    k.put(c, 12, y + 3, 17, lights)
    chest(c, 16, y, 26, slug, "west", barrel=True)
    furnish(Room(c, 9, 21, 16, 26, y, 4, [(17, 24), (14, 20)], "storage", rng, "jungle"), lights)
    furnish(Room(c, 9, 14, 16, 19, 10, 3, [(17, 15), (14, 20)], "office", rng, "jungle", "green"), lights)
    furnish(Room(c, 9, 21, 16, 26, 10, 3, [(14, 20)], "archive", rng, "jungle", "green"), lights)
    # Ala leste: posto do guarda e enfermaria; em cima, dois quartos
    r = Room(c, 30, 14, 37, 19, y, 4, [(29, 16), (32, 20)], "control", rng, "jungle", "orange")
    for x in (33, 34):
        k.put(c, x, y, 14, S("mcwfurnitures:jungle_modern_desk", facing="north", connection="single"))
    eqf(c, 33, y + 1, 14, "computercraft:monitor_normal", "south")
    k.put(c, 34, y + 1, 14, S("cluttered:traditional_radio", facing="south", has_record=False))
    k.put(c, 33, y, 16, S("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    for z in (15, 17, 18):
        k.put(c, 37, y, z, S("mcwfurnitures:jungle_wardrobe", facing="west", hinge="left", connection="bottom"))
        k.put(c, 37, y + 1, z, S("mcwfurnitures:jungle_wardrobe", facing="west", hinge="left", connection="top"))
    k.put(c, 36, y, 14, "minecraft:cartography_table")
    k.put(c, 33, y + 3, 17, lights)
    furnish(Room(c, 30, 21, 37, 26, y, 4, [(29, 24), (32, 20)], "clinic", rng, "jungle"), lights)
    furnish(Room(c, 30, 14, 37, 19, 10, 3, [(29, 15), (32, 20)], "bedroom", rng, "jungle", "orange"), lights)
    chest(c, 37, 10, 26, slug, "west")
    furnish(Room(c, 30, 21, 37, 26, 10, 3, [(32, 20)], "bedroom", rng, "jungle", "cyan"), lights)
    for x in (20, 24, 27):
        k.put(c, x, 10, 14, "minecraft:bookshelf")
        k.put(c, x, 11, 14, "minecraft:bookshelf" if x != 24 else S("supplementaries:globe", facing="south"))


def dining(c, cx, cz, y, rng):
    """Rotunda de jantar aberta, com cobertura cônica de sapê e fogueira central."""
    disc(c, cx, y - 1, cz, 7, PLANK)
    disc(c, cx, y - 2, cz, 7, MUDB)
    disc(c, cx, y - 1, cz, 7, S(LOG, axis="y"), 6.3)
    for i in range(12):
        a = i / 12 * math.tau + .26
        x, z = cx + round(6.7 * math.cos(a)), cz + round(6.7 * math.sin(a))
        k.fill(c, x, y, z, x, y + 3, z, POST)
    for v in (y + 4,):
        disc(c, cx, v, cz, 7, S(LOG, axis="x"), 6.2)
    cone(c, cx, y + 4, cz, 9, step=.95)
    disc(c, cx, y, cz, 7, S("minecraft:jungle_fence"), 6.3, keep=True)
    k.fill(c, cx, y, cz - 8, cx + 3, y + 2, cz - 6, AIR)
    k.fill(c, cx, y - 1, cz - 8, cx + 3, y - 1, cz - 6, PLANK)
    disc(c, cx, y - 1, cz, 1, "minecraft:cobblestone")
    k.put(c, cx, y, cz, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
    for dx, dz in ((-4, -2), (-4, 2), (0, 4), (4, 2), (4, -2)):
        x, z = cx + dx, cz + dz
        k.put(c, x, y, z, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
        k.put(c, x, y + 1, z, rng.choice([k.lantern(), "minecraft:potted_fern", S("minecraft:candle", candles=2, lit=False, waterlogged=False)]))
        for d in ("north", "south"):
            k.put(c, x, y, z + VEC[d][1], S("refurbished_furniture:jungle_chair", facing=OPP[d], tucked=rng.random() < .5), keep=True)


def tower(c, x, z, g, rng):
    """Torre de observação em caracol com cabine de sapê e treliça."""
    top = 18
    spiral(c, x, z, g + 1, top, rng)
    for a in range(-4, 5):
        for b_ in range(-4, 5):
            if max(abs(a), abs(b_)) >= 2:
                k.put(c, x + a, top, z + b_, PLANK)
            if max(abs(a), abs(b_)) == 4:
                k.put(c, x + a, top + 1, z + b_, S("minecraft:jungle_fence"))
    for a in (-4, 4):
        for b_ in (-4, 4):
            k.fill(c, x + a, top + 1, z + b_, x + a, top + 4, z + b_, POST)
            line(c, (x + a // 2, top - 4, z + b_ // 2), (x + a, top - 1, z + b_), POST)
    k.fill(c, x, top + 1, z, x, top + 4, z, POST)
    hip(c, x - 4, z - 4, x + 4, z + 4, top + 4, 2)
    eq(c, x + 3, top + 1, z - 2, "immersiveengineering:floodlight", facing="up")
    k.put(c, x + 2, top + 1, z + 3, "minecraft:cartography_table")
    k.put(c, x - 3, top + 1, z - 3, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.put(c, x - 3, top + 2, z - 3, S("minecraft:lightning_rod", facing="north", powered=False, waterlogged=False))
    chest(c, x + 3, top + 1, z + 3, "p19_genesis_safari_lodge", "west", barrel=True)


def garage(c, g, rng, slug):
    """Garagem de três vãos com telhado de aço, tanque e bancada, aberta para a pista."""
    x1, z1, x2, z2 = 46, 5, 63, 13
    k.fill(c, x1, g, z1, x2, g, z2 + 1, "immersiveengineering:concrete")
    for x in range(x1, x2 + 1):
        post = (x - x1) % 5 == 0 or x == x2
        for z in (z1, z2):
            if post:
                k.fill(c, x, g + 1, z, x, g + 5, z, POST)
            elif z == z1:
                k.fill(c, x, g + 1, z, x, g + 5, z, MUDB)
                k.fill(c, x, g + 2, z, x, g + 5, z, CORR)
                if (x - x1) % 5 in (2, 3):
                    k.put(c, x, g + 4, z, GLASS)
            else:
                k.put(c, x, g + 5, z, S(LOG, axis="x"))
    for x in (x1, x2):
        for z in range(z1 + 1, z2):
            k.put(c, x, g + 1, z, MUDB)
            k.fill(c, x, g + 2, z, x, g + 5, z, CORR)
    gable_low(c, x1 - 1, z1 - 2, x2 + 1, z2 + 2, g + 5, "x", ends=(x1, x2), end_block=CORR)
    k.fill(c, 61, g + 1, z1 + 1, 61, g + 4, z2 - 1, AIR)
    for x, col, st_ in ((49, "cyan", "orange"), (54, "green", "white")):
        jeep(c, x, g, 9, "south", rng, color=col, stripe=st_)
    k.fill(c, 57, g + 1, z1 + 1, 57, g + 4, z1 + 4, CORR)
    k.put(c, 59, g + 1, 6, S("refurbished_furniture:workbench", facing="south", powered=False))
    k.put(c, 60, g + 1, 6, "minecraft:smithing_table")
    eqf(c, 62, g + 1, 6, "immersiveengineering:charging_station", "south")
    eq(c, 62, g + 1, 8, "mekanism:basic_fluid_tank")
    eq(c, 62, g + 2, 8, "mekanism:basic_fluid_tank")
    eqf(c, 62, g + 1, 10, "immersiveengineering:capacitor_lv")
    eqf(c, 62, g + 1, 11, "powah:energy_cell_basic")
    chest(c, 58, g + 1, 6, slug + "_tech", "south")
    for x in (51, 56, 61):
        k.put(c, x, g + 5, 12, gn.HEAT_LAMP, keep=True)
    for x, z in ((47, 6), (52, 6), (47, 7)):
        k.put(c, x, g + 1, z, "minecraft:black_concrete" if z == 6 else S("immersiveengineering:wooden_barrel"))
    k.fill(c, 65, g + 1, 8, 65, g + 11, 8, S("immersiveengineering:steel_post"))
    k.put(c, 65, g + 12, 8, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for d in ("east", "west"):
        k.put(c, 65 + VEC[d][0], g + 10, 8, S("minecraft:iron_bars"))
