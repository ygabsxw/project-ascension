"""Posto de campo Genesis pequeno: esconderijo, torre de câmeras e posto de amostras no mesmo pool."""
from structures_p19.mar_pequenas import *

HIDE = "p19_small_genesis_hide"
JUNGLE = ["minecraft:jungle", "minecraft:sparse_jungle", "minecraft:bamboo_jungle", "biomesoplenty:rocky_rainforest", "biomesoplenty:rainforest"]
GH = 3
MOSS, JFEN = "minecraft:moss_block", S("minecraft:jungle_fence")
hide_a, hide_b, hide_c = trio(
    HIDE, title="Esconderijo de observação", category="Genesis", function="abrigo camuflado para observar animais", era=4, organization="Genesis Corporation",
    biomes=JUNGLE, placement=place("land", GH, 40, 1, 20),
    loot={HIDE: table((3, [("bread", 3), ("glass_bottle", 3), ("paper", 3), ("jungle_planks", 3), ("string", 2)]), (1, [("spyglass", 1), ("jurassicreborn:empty_vial", 4), ("compass", 2), ("lead", 2)]))},
    manual=["Entre pela vala ao sul. A fresta norte dá para o bebedouro.", "A câmera e o computador saem sem ligação."],
    recovery="Leve câmera, computador e mesa de cartografia.", floors=[("Abrigo", GH, GH + 4, GH + 2)],
    second=dict(title="Torre de armadilha fotográfica", function="torre com câmeras e ceva", recovery="Leve as três câmeras e o computador.",
                manual=["Suba pela escada do esteio central.", "As câmeras cobrem a ceva de feno, mas saem sem ligação."], floors=[("Clareira", GH, GH + 7, GH + 3), ("Plataforma", GH + 8, GH + 12, GH + 10)]),
    third=dict(title="Posto de amostras", function="triagem de plantas e fósseis", recovery="Leve moedor de fóssil, suporte de poções, caixa térmica e caldeirão.",
               manual=["A bancada fica sob a lona. A barraca ao lado é o dormitório.", "O canteiro demarcado por estacas é a parcela de coleta."], floors=[("Acampamento", GH, GH + 6, GH + 2)]))


def glade(c, g, seed, rng, trees=()):
    ground(c, g, "minecraft:grass_block", seed=seed, margin=4, patch=("minecraft:podzol", .62))
    for x, z, kd in trees:
        k.tree(c, x, g + 1, z, kd, rng)


def wild(c, g, rng, density=.4):
    gn.flora(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, density, .3)
    return end(c)


def keep_free(c, x1, z1, x2, z2, y):
    k.protect(c, *[(x, v, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) for v in (y, y + 1)])


@hide_a
def moss_hide():
    """Abrigo redondo meio enterrado sob calota de musgo, com fresta contínua ao norte e bebedouro na frente."""
    rng, g, m = random.Random(5301), GH, 10
    c = canvas(21, 13, 21)
    y, cz = g + 1, 12
    glade(c, g, 71, rng, ((3, 16, "palm"), (18, 15, "palm")))
    disc(c, m, g, cz, 4, PLANK)
    for v in range(3):
        disc(c, m, y + v, cz, 4, POST, 3.35)
        disc(c, m, y + v, cz, 3, AIR)
    for x in range(m - 3, m + 4):  # fresta
        for z in range(cz - 5, cz - 1):
            if 3.35 < math.hypot(x - m, z - cz) <= 4.35:
                k.put(c, x, y + 1, z, AIR)
    k.put(c, m, y + 1, cz - 4, JFEN)
    for v, r, inn in ((y + 3, 5, -1), (y + 4, 4, -1), (y + 5, 2, -1)):
        disc(c, m, v, cz, r, MOSS if v > y + 3 else "minecraft:rooted_dirt", inn)
    disc(c, m, y + 3, cz, 5, "minecraft:moss_block", 3.35)
    # Taludes nas costas e nos lados
    for x in range(m - 6, m + 7):
        for z in range(cz - 1, cz + 7):
            d = math.hypot(x - m, z - cz)
            if 4.35 < d <= 6.2 and abs(x - m) > 1:
                for v in range(3 if d < 5.35 else 1 + (noise(6, x, z, 3) > .5)):
                    k.put(c, x, y + v, z, MOSS if noise(8, x, z, 3) > .5 else "minecraft:grass_block")
    for z in range(cz + 4, cz + 8):  # vala de entrada
        for x in (m - 1, m, m + 1):
            k.put(c, x, g, z, gn.GPATH)
            k.fill(c, x, y, z, x, y + 2, z, AIR if x == m or z > cz + 5 else POST)
        if z == cz + 5:
            k.fill(c, m - 1, y + 2, z, m + 1, y + 2, z, S(LOG, axis="x"))
    k.fill(c, m - 1, y, cz + 4, m + 1, y + 2, cz + 4, POST)
    k.door(c, m, y, cz + 4, "mcwdoors:jungle_tropical_door", "north")
    keep_free(c, m - 1, cz + 5, m + 1, 20, y)
    # Bancada sob a fresta
    for x in range(m - 2, m + 3):
        k.put(c, x, y, cz - 3 if abs(x - m) < 2 else cz - 2, S(PLANK_SLAB, type="top", waterlogged=False))
    eq(c, m + 2, y + 1, cz - 2, RF + "computer", facing="south")
    eq(c, m - 2, y + 1, cz - 2, JR + "security_camera", facing="north")
    eq(c, m - 3, y, cz, "minecraft:cartography_table")
    chest(c, m + 3, y, cz, HIDE, "west")
    k.put(c, m - 2, y, cz + 2, BARREL)
    for x in (m - 1, m + 1):
        k.put(c, x, y, cz - 1, S(RF + "jungle_stool" if RF + "jungle_stool" in states() else "minecraft:jungle_stairs", **({} if RF + "jungle_stool" in states() else dict(facing="south", half="bottom", shape="straight", waterlogged=False))))
    k.put(c, m, y, cz + 1, "minecraft:green_carpet")
    k.put(c, m, y + 2, cz + 1, k.lantern(True))
    # Bebedouro
    for x in range(m - 4, m + 5):
        for z in range(1, 6):
            q = math.hypot((x - m) / 4, (z - 3) / 2)
            if q <= 1.1:
                k.put(c, x, g, z, WATER if q <= .8 else "minecraft:mud")
                k.put(c, x, g - 1, z, "minecraft:clay")
                k.fill(c, x, y, z, x, y + 2, z, AIR)
    keep_free(c, m - 3, 1, m + 3, 7, y)
    k.put(c, m - 1, y, 3, "minecraft:lily_pad")
    return wild(c, g, rng)


@hide_b
def camera_tower():
    """Torre esbelta de toras com telhado de sapê em quatro águas, ceva cercada e dois postes de câmera."""
    rng, g = random.Random(5302), GH
    c = canvas(21, 19, 21)
    y, cx, cz, t = g + 1, 6, 13, g + 8
    glade(c, g, 72, rng, ((17, 17, "palm"), (3, 4, "palm")))
    for sx in (-2, 2):
        for sz in (-2, 2):
            k.fill(c, cx + sx, g, cz + sz, cx + sx, t + 3, cz + sz, POST)
    k.fill(c, cx, g, cz, cx, t - 1, cz, POST)
    for v in (y + 3,):
        for i in (-1, 0, 1):
            for e in (-2, 2):
                k.put(c, cx + i, v, cz + e, S(LOG, axis="x"))
                k.put(c, cx + e, v, cz + i, S(LOG, axis="z"))
    for e in (-2, 2):  # escoras em X
        for i in (-1, 0, 1):
            k.put(c, cx + i, y + 1 + i, cz + e, JFEN) if e < 0 else None
            k.put(c, cx + e, y + 5 + i, cz + i, JFEN)
    k.fill(c, cx - 3, t, cz - 3, cx + 3, t, cz + 3, PLANK)
    for i in range(-3, 4):
        for p in ((cx + i, cz - 3), (cx + i, cz + 3), (cx - 3, cz + i), (cx + 3, cz + i)):
            k.put(c, p[0], t + 1, p[1], JFEN)
    ladder(c, cx, y, t, cz + 1, "south")
    hip(c, cx - 2, cz - 2, cx + 2, cz + 2, t + 3, over=2)
    # Posto de vigia
    eq(c, cx + 1, t + 1, cz - 1, RF + "computer", facing="south")
    eq(c, cx - 1, t + 1, cz - 2, JR + "security_camera", facing="north")
    chest(c, cx - 1, t + 1, cz, HIDE, "east")
    k.put(c, cx + 1, t + 1, cz + 1, BARREL)
    k.put(c, cx, t + 3, cz - 1, k.lantern(True))
    # Ceva: anel de estacas, feno e dois postes de câmera
    bx, bz = 14, 7
    for x in range(bx - 4, bx + 5):
        for z in range(bz - 4, bz + 5):
            d = math.hypot(x - bx, z - bz)
            if d <= 4.3:
                k.put(c, x, g, z, "minecraft:coarse_dirt" if d < 3.3 else gn.GPATH)
                k.fill(c, x, y, z, x, y + 4, z, AIR)
                if d > 3.3 and (x + z) % 2 and not (x < bx - 1 and z > bz):
                    k.put(c, x, y, z, JFEN)
    keep_free(c, bx - 4, bz - 4, bx + 4, bz + 4, y)
    k.put(c, bx, y, bz, S("minecraft:hay_block", axis="y"))
    k.put(c, bx + 1, y, bz, S("minecraft:hay_block", axis="x"))
    k.put(c, bx, y, bz + 1, S("minecraft:composter", level=3))
    for x, z, f in ((bx + 4, bz - 3, "west"), (bx - 3, bz - 4, "south")):
        k.put(c, x, g, z, RSTONE)
        k.fill(c, x, y, z, x, y + 2, z, POST)
        eq(c, x, y + 3, z, JR + "security_camera", facing=f)
        k.put(c, x, y + 4, z, flat(PLANK_SLAB))
    for i in range(6):  # trilha da torre à ceva
        k.put(c, cx + 2 + i, g, cz + 2 - i, gn.GPATH)
        k.put(c, cx + 2 + i, g, cz + 1 - i, gn.GPATH)
    return wild(c, g, rng)


@hide_c
def sample_post():
    """Lona inclinada sobre bancada em L, barraca de duas águas e parcela de coleta em grade."""
    rng, g = random.Random(5303), GH
    c = canvas(21, 13, 21)
    y = g + 1
    glade(c, g, 73, rng, ((18, 3, "palm"), (3, 17, "palm")))
    # Tablado e lona de uma água
    k.fill(c, 3, g, 5, 11, g, 11, PLANK)
    k.fill(c, 3, y, 5, 11, y + 6, 11, AIR)
    for x in (3, 7, 11):
        k.fill(c, x, y, 5, x, y + 4, 5, POST)
        k.fill(c, x, y, 11, x, y + 2, 11, POST)
    for x in range(2, 13):
        for z in range(4, 13):
            v = y + 5 - (z - 4) // 3
            k.put(c, x, v, z, "minecraft:white_wool" if x in (4, 5, 9, 10) else "minecraft:orange_wool")
    for x in range(4, 11):  # bancada dos fundos e armário
        k.put(c, x, y, 6, S("mcwfurnitures:jungle_counter", facing="south"))
    eq(c, 4, y + 1, 6, "minecraft:brewing_stand", has_bottle_0=True, has_bottle_1=False, has_bottle_2=True)
    for x, b_ in ((5, "supplementaries:jar"), (6, "minecraft:potted_fern"), (8, "minecraft:potted_bamboo"), (9, "supplementaries:jar")):
        k.put(c, x, y + 1, 6, b_)
    eq(c, 10, y + 1, 6, RF + "computer", facing="south")
    eq(c, 4, y, 9, JR + "fossil_grinder", facing="east")
    eq(c, 4, y, 10, "minecraft:cauldron")
    eq(c, 4, y, 8, RF + "blue_cooler", facing="east")
    chest(c, 10, y, 9, HIDE, "west")
    k.put(c, 10, y, 10, BARREL)
    k.put(c, 7, y, 9, S(RF + "jungle_table", north=False, south=False, east=False, west=False))
    k.put(c, 7, y + 1, 9, S("cluttered:book_open", facing="south", waterlogged=False))
    k.put(c, 7, y, 10, S(RF + "jungle_chair", facing="north", tucked=False))
    k.put(c, 7, y + 3, 8, k.lantern(True))
    # Barraca de duas águas
    for z in range(13, 19):
        for i in range(4):
            for x in (10 + i, 16 - i):
                k.put(c, x, y + i, z, "minecraft:brown_wool" if i == 3 or z in (13, 18) else "minecraft:green_wool")
        for x in range(11, 16):
            k.put(c, x, g, z, "minecraft:jungle_planks")
            for v in range(3):
                if 10 + v < x < 16 - v:
                    k.put(c, x, y + v, z, AIR)
    for v in range(3):
        for x in range(11 + v, 16 - v):
            k.put(c, x, y + v, 18, "minecraft:green_wool")
    for part, z in (("foot", 15), ("head", 16)):
        k.put(c, 12, y, z, S("minecraft:orange_bed", facing="south", part=part, occupied=False))
    k.put(c, 14, y, 16, BARREL)
    k.put(c, 14, y + 1, 16, k.lantern())
    keep_free(c, 11, 11, 15, 14, y)
    # Parcela demarcada: quatro quadrantes com estacas
    for x in range(13, 20):
        for z in range(5, 12):
            edge = x in (13, 16, 19) or z in (5, 8, 11)
            k.put(c, x, g, z, gn.GPATH if edge else MOSS)
            k.fill(c, x, y, z, x, y + 3, z, AIR)
            if x in (13, 16, 19) and z in (5, 8, 11):
                k.put(c, x, y, z, JFEN)
            elif not edge:
                k.put(c, x, y, z, rng.choice(gn.PREHISTORIC))
    return wild(c, g, rng)