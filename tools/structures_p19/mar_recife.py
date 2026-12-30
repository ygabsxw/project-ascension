"""Posto de recife: plataforma sobre pilares, laboratório raso meio submerso e viveiros de coral."""
from structures_p19.mar_comum import *

SLUG = "p19_sea_reef_station"
WALL, BAND = "minecraft:white_concrete", "minecraft:cyan_terracotta"
PLK, POST = "minecraft:stripped_jungle_wood", S("minecraft:stripped_jungle_log", axis="y")
ROOF, RSLAB = "minecraft:prismarine_brick_stairs", "minecraft:prismarine_brick_slab"
G = 13  # nível do mar; o leito fica perto da camada 3
LOOT = {
    SLUG: table((3, [("kelp", 4), ("prismarine_shard", 3), ("tropical_fish", 3), ("glass_bottle", 3), ("bread", 3)]),
                (1, [("spyglass", 1), ("brush", 2), ("sea_pickle", 3), ("book", 3)])),
    SLUG + "_lab": table((2, [("glass_bottle", 4), ("prismarine_crystals", 3), ("copper_ingot", 3), ("ink_sac", 3)]),
                         (1, [("nautilus_shell", 1), ("create:copper_diving_helmet", 1), ("create:copper_diving_boots", 1), ("bucket", 3)]))}


@natural(SLUG, title="Posto do recife", category="Costa", function="observação de coral com sala submersa", era=3,
         organization="Aether Institute", biomes=["minecraft:warm_ocean", "hybrid_aquatic:coral_reef", "hybrid_aquatic:tropical_deep_coral_reef"],
         manual=["Atraque na plataforma baixa e suba pela escada de madeira.",
                 "O tubo central desce por escada de mão até a sala de observação, que está seca.",
                 "Não quebre os vidros da sala: não há bomba de esgoto ligada.",
                 "Os viveiros do lado oeste ficam na linha d'água, já com corais presos nas balsas."],
         recovery="Leve a bomba mecânica, os dois tanques e o computador. Os corais cultivados podem ser colhidos com toque suave.",
         floors=[("Sala submersa", 4, 9, 7), ("Deque e laboratório", 15, 20, 18)], placement=place("coast", G, 48, 6, 30), loot=LOOT, validation="visual")
def reef_station():
    """Cabana octogonal sobre pilares, tubo de descida, sala redonda de vidro no fundo e jardins de coral em volta."""
    rng, g = random.Random(808), G
    c = canvas(46, 36, 46)
    cx, cz, y = 22, 22, g + 3
    seabed(c, cx, cz, rng)
    room(c, cx, cz, rng)
    deck(c, cx, cz, y, rng)
    cabin(c, cx, cz, y, rng)
    nursery(c, g, y, rng)
    # Barco de fundo de vidro na plataforma de atracação
    for i in range(9):
        w = (0, 1, 2, 2, 2, 2, 2, 2, 2)[i]
        for a in range(-w, w + 1):
            rim = abs(a) == w or i in (0, 8)
            k.put(c, 39 + a, g, 24 + i, "minecraft:orange_concrete" if rim else "minecraft:light_blue_stained_glass")
            if rim:
                k.put(c, 39 + a, g + 1, 24 + i, WALL)
    for z in (28, 31):
        for a in (-2, 2):
            k.fill(c, 39 + a, g + 2, z, 39 + a, g + 3, z, S("minecraft:jungle_fence"))
    for a in range(-2, 3):
        for z in range(28, 32):
            k.put(c, 39 + a, g + 4, z, "minecraft:white_wool" if (a + z) % 2 else "minecraft:cyan_wool")
    k.weather(c, rng, .25, box=(0, g + 1, 0, 45, 35, 45), vegetation=False, roof_holes=False, glass_loss=0, debris=False, lights_off=0)
    rehang(c)
    k.finish(c)
    reef(c, rng, (0, 0, 0, 45, 8, 45), .95, CORALS_WARM, kelp_p=0, pickle_p=.05, fan_p=.08, grass_p=.12, coralize_p=0, sea=g, lichen_p=0)
    soak(c, g)
    seal_report(c, SLUG, g)
    c.finished = True
    return c


def seabed(c, cx, cz, rng):
    """Leito raso com bancos, cabeços de coral e canais de areia."""
    for x in range(46):
        for z in range(46):
            d = math.hypot(x - cx, z - cz)
            e = min(x, z, 45 - x, 45 - z)
            if d > 19 + 5 * noise(3, x, z, 6) or e < 1:
                continue
            h = 2 + round(2.4 * noise(5, x, z, 7) * min(1, (24 - d) / 9))
            k.fill(c, x, max(0, h - 3), z, x, h, z, "minecraft:sandstone")
            k.put(c, x, h, z, "minecraft:sand")
    for px, pz, r, h in ((8, 9, 4, 6), (36, 9, 5, 7), (9, 36, 5, 5), (34, 37, 4, 6), (22, 5, 3, 4), (5, 23, 3, 4)):
        hue = rng.sample(["minecraft:tube_coral_block", "minecraft:brain_coral_block", "minecraft:bubble_coral_block", "minecraft:fire_coral_block", "minecraft:horn_coral_block"], 3)
        for x in range(px - r - 1, px + r + 2):
            for z in range(pz - r - 1, pz + r + 2):
                q = math.hypot(x - px, z - pz) / r + (noise(9, x, z, 2.5) - .5) * .5
                if q <= 1 and k.inb(c, x, 0, z):
                    top = 2 + round(h * (1 - q * q) ** .6)
                    for v in range(2, top + 1):
                        n = noise(px, x + v, z, 2.6)
                        k.put(c, x, v, z, (hue[0] if n < .42 else hue[1] if n < .58 else hue[2] if n < .7 else "minecraft:calcite") if v > top - 2 else "minecraft:calcite" if n < .75 else "minecraft:dead_brain_coral_block")


def room(c, cx, cz, rng):
    """Sala de observação: cilindro de vidro com costelas, cúpula baixa e tubo de descida até o deque."""
    y = 5
    for v in range(0, y):
        disc(c, cx, v, cz, 6 if v < y - 1 else 7, "minecraft:polished_deepslate" if v == y - 1 else "minecraft:stone_bricks")
    for v in range(y, y + 4):
        disc(c, cx, v, cz, 6, AIR)
        for dx in range(-8, 9):
            for dz in range(-8, 9):
                d = math.hypot(dx, dz)
                if 6.35 < d <= 7.35:
                    a = math.degrees(math.atan2(dz, dx)) % 45
                    k.put(c, cx + dx, v, cz + dz, "minecraft:waxed_copper_block" if a < 9 or v == y + 3 else "minecraft:light_blue_stained_glass")
    for v, r in ((y + 4, 6), (y + 5, 4)):
        disc(c, cx, v, cz, r + 1, "minecraft:waxed_cut_copper")
        disc(c, cx, v, cz, r - 1, AIR if v == y + 4 else "minecraft:waxed_cut_copper")
    for v in range(y + 5, G + 3):
        for a in range(-2, 3):
            for b_ in range(-2, 3):
                m = max(abs(a), abs(b_))
                if abs(a) + abs(b_) == 4:
                    continue
                k.put(c, cx + a, v, cz + b_, AIR if m < 2 else "minecraft:waxed_copper_block" if v % 4 == 0 or 0 not in (a, b_) else "minecraft:light_blue_stained_glass")
    k.fill(c, cx, y, cz - 1, cx, G + 2, cz - 1, "minecraft:waxed_copper_block")
    ladder(c, cx, y, G + 2, cz, "south")
    for a in (-1, 1):
        k.fill(c, cx + a, y + 4, cz - 1, cx + a, y + 4, cz + 1, AIR)
    # Bancada em arco, luneta de vidro, beliche de descanso e tanque de lastro
    for deg in (200, 220, 240, 300, 320, 340):
        x, z = cx + round(5.3 * math.cos(math.radians(deg))), cz + round(5.3 * math.sin(math.radians(deg)))
        k.put(c, x, y, z, S("minecraft:jungle_slab", type="top", waterlogged=False))
        k.put(c, x, y + 1, z, [S("cluttered:book_open", facing="south", waterlogged=False), "supplementaries:jar", S("cluttered:assorted_glass_jars", facing="south", waterlogged=False)][deg // 20 % 3])
    for dx, dz, f in ((-4, 2, "east"), (4, 2, "west")):
        k.put(c, cx + dx, y, cz + dz, S("another_furniture:blue_sofa", facing=f, type="single"))
        k.put(c, cx + dx + (1 if dx < 0 else -1), y, cz + dz, "minecraft:cyan_carpet")
    k.put(c, cx, y, cz + 5, "minecraft:cartography_table")
    chest(c, cx + 2, y, cz + 5, SLUG + "_lab", "north")
    # Mesa de identificação ao norte e tapete redondo em volta da escada
    k.put(c, cx, y, cz - 3, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
    k.put(c, cx, y + 1, cz - 3, S("supplementaries:globe", facing="north"))
    for dx, f in ((-1, "east"), (1, "west")):
        k.put(c, cx + dx, y, cz - 3, S("refurbished_furniture:jungle_chair", facing=f, tucked=False))
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            r = math.hypot(dx, dz)
            if 1.2 < r <= 3.3:
                k.put(c, cx + dx, y, cz + dz, "minecraft:white_carpet" if r > 2.5 else "minecraft:cyan_carpet", keep=True)
    for dx in (-3, 3):
        k.put(c, cx + dx, y + 4, cz, LANT)


def deck(c, cx, cz, y, rng):
    """Deque octogonal sobre pilares, com plataforma baixa de atracação a leste e escada."""
    f = lambda x, z: abs(x - cx) <= 12 and abs(z - cz) <= 12 and abs(x - cx) + abs(z - cz) <= 18
    for x in range(46):
        for z in range(46):
            if not f(x, z) or max(abs(x - cx), abs(z - cz)) < 2:
                continue
            rim = not all(f(x + a, z + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            k.put(c, x, y - 1, z, S("minecraft:stripped_jungle_log", axis="x") if rim else PLK if z % 4 else "minecraft:jungle_planks")
            if rim:
                k.put(c, x, y, z, S("minecraft:jungle_fence"))
    for a, b_ in ((-11, -5), (-11, 5), (11, -5), (11, 5), (-5, -11), (5, -11), (-5, 11), (5, 11), (-8, 0), (8, 0), (0, 9), (0, -9)):
        k.fill(c, cx + a, 1, cz + b_, cx + a, y - 2, cz + b_, POST)
        for v in range(y - 5, y - 2):
            t = (y - 2 - v)
            k.put(c, cx + a - (a > 0) * t * 0, v, cz + b_, POST)
    for x1, z1, x2, z2 in ((-11, -5, -5, -11), (11, -5, 5, -11), (-11, 5, -5, 11), (11, 5, 5, 11)):
        line(c, (cx + x1, G + 1, cz + z1), (cx + x2, G + 1, cz + z2), S("minecraft:jungle_fence"), keep=True)
    # Atracação: degraus para leste até o flutuante
    for i in range(3):
        for z in (cz + 2, cz + 3):
            k.put(c, cx + 12 + i, y - 1 - i, z, k.stair("minecraft:jungle_stairs", "west"))
            for v in range(y - i, y + 3):
                k.put(c, cx + 12 + i, v, z, AIR)
    k.fill(c, cx + 15, G, cz + 1, cx + 20, G, cz + 1, "minecraft:jungle_planks")
    k.fill(c, cx + 13, G, cz + 1, cx + 14, G, cz + 13, "minecraft:jungle_planks")
    k.fill(c, cx + 13, G, cz + 1, cx + 23, G, cz + 1, "minecraft:jungle_planks")
    k.fill(c, cx + 15, G, cz - 2, cx + 23, G, cz, "minecraft:jungle_planks")
    for x, z in ((cx + 13, cz + 13), (cx + 20, cz - 2), (cx + 15, cz - 2), (cx + 13, cz + 7), (cx + 22, cz + 1)):
        k.fill(c, x, 1, z, x, G - 1, z, POST)
        k.put(c, x, G + 1, z, S("minecraft:jungle_fence"))


def cabin(c, cx, cz, y, rng):
    """Laboratório em cruz octogonal: paredes brancas, janelas em fita, telhado de prismarinho e mirante com luneta."""
    f = lambda x, z: abs(x - cx) <= 7 and abs(z - cz) <= 7 and abs(x - cx) + abs(z - cz) <= 11
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 8, cz + 9):
            if not f(x, z):
                continue
            edge = not all(f(x + a, z + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            corner = not all(f(x + a, z + b_) for a in (-1, 0, 1) for b_ in (-1, 0, 1)) and edge and abs(x - cx) != 7 and abs(z - cz) != 7
            for v in range(4):
                if not edge:
                    k.put(c, x, y + v, z, AIR)
                else:
                    i = x if abs(z - cz) == 7 else z
                    k.put(c, x, y + v, z, POST if corner or i % 4 == 2 else BAND if v == 0 else WALL if v == 3 else S("minecraft:light_blue_stained_glass_pane"))
    for lv in range(6):  # telhado octogonal
        r = 9 - lv * 1.5
        for x in range(cx - 10, cx + 11):
            for z in range(cz - 10, cz + 11):
                m = max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) / 1.5)
                if m <= r and (m > r - 1.5 - .6 or lv == 5):
                    k.put(c, x, y + 4 + lv, z, "minecraft:prismarine_bricks" if m <= r - .9 or lv == 5 else k.slab(RSLAB))
    k.fill(c, cx - 1, y + 9, cz - 1, cx + 1, y + 9, cz + 1, "minecraft:prismarine_bricks")
    k.put(c, cx, y + 10, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for x in (cx - 1, cx, cx + 1):  # porta leste e sul
        pass
    for z in (cz + 2, cz + 3):
        k.door(c, cx + 7, y, z, "mcwdoors:jungle_glass_door", "west", "left" if z == cz + 2 else "right")
        k.put(c, cx + 7, y + 2, z, WALL)
    k.door(c, cx, y, cz + 7, "mcwdoors:jungle_glass_door", "north")
    k.put(c, cx, y + 2, cz + 7, WALL)
    # Poço do tubo com guarda-corpo aberto ao sul
    for a in (-2, -1, 0, 1, 2):
        for b_ in (-2, -1, 0, 1, 2):
            if max(abs(a), abs(b_)) == 2 and not (b_ == 2 and abs(a) < 2):
                k.put(c, cx + a, y - 1, cz + b_, "minecraft:waxed_copper_block")
                k.put(c, cx + a, y, cz + b_, S("minecraft:jungle_fence"))
            elif b_ == 2:
                k.put(c, cx + a, y - 1, cz + b_, "minecraft:waxed_copper_block")
    for a in (-1, 1):
        for b_ in (0, 1):
            k.put(c, cx + a, y - 1, cz + b_, S("minecraft:jungle_trapdoor", facing="south", half="top", open=False, powered=False, waterlogged=False))
    k.put(c, cx, y - 1, cz + 1, "minecraft:jungle_planks")
    for a in (-1, 0, 1):
        k.put(c, cx + a, y, cz - 1, "minecraft:waxed_copper_block")
        k.put(c, cx + a, y - 1, cz - 1, "minecraft:waxed_copper_block")
    # Bancadas, aquários de triagem, rede de descanso e equipamentos
    for x in range(cx - 3, cx + 4):
        k.put(c, x, y, cz - 6, S("refurbished_furniture:jungle_kitchen_drawer", facing="south", open=False) if x % 3 else "minecraft:smooth_quartz")
    k.put(c, cx - 2, y + 1, cz - 6, "minecraft:brewing_stand")
    k.put(c, cx + 1, y + 1, cz - 6, S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
    eq(c, cx + 3, y + 1, cz - 6, "computercraft:computer_normal", facing="south")
    for z in range(cz - 2, cz + 3):
        k.put(c, cx - 6, y, z, "minecraft:smooth_quartz" if z != cz else BAND)
        k.put(c, cx - 6, y + 1, z, S("minecraft:light_blue_stained_glass") if z % 2 else "supplementaries:jar")
    for v in (0, 1):
        eq(c, cx + 5, y + v, cz - 3, "create:fluid_tank", shape="plain", top=v == 1, bottom=v == 0)
    eq(c, cx + 5, y, cz - 2, "create:mechanical_pump", facing="south")
    r = Room(c, cx - 5, cz + 3, cx - 2, cz + 6, y, 4, rng=rng)
    bed(r, cx - 4, cz + 4, "west", "cyan")
    chest(c, cx - 3, y, cz + 6, SLUG, "north") if f(cx - 3, cz + 7) else None
    k.put(c, cx + 3, y, cz + 5, "minecraft:cartography_table")
    # Rede de descanso, mesa comum, copa e trajes
    for x, col in ((cx - 5, "cyan"), (cx - 3, "white")):
        if k.is_air(c, x, y, cz + 4) and k.is_air(c, x, y, cz + 5):
            k.put(c, x, y, cz + 4, S(f"minecraft:{col}_bed", facing="south", part="foot", occupied=False))
            k.put(c, x, y, cz + 5, S(f"minecraft:{col}_bed", facing="south", part="head", occupied=False))
    for x in (cx - 4, cx - 3):
        k.put(c, x, y, cz - 3, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
        k.put(c, x, y, cz - 4, S("refurbished_furniture:jungle_chair", facing="south", tucked=False))
    k.put(c, cx - 4, y + 1, cz - 3, S("handcrafted:white_cup", facing="north", pieces="2", waterlogged=False))
    k.put(c, cx + 6, y, cz, S("refurbished_furniture:jungle_kitchen_sink", facing="west"))
    k.put(c, cx + 6, y, cz + 1, S("refurbished_furniture:light_stove", facing="west", open=False))
    k.put(c, cx + 6, y, cz - 1, S("refurbished_furniture:jungle_kitchen_drawer", facing="west", open=False))
    for a in (1, 2):
        k.put(c, cx + a, y, cz + 6, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="bottom"), keep=True)
        k.put(c, cx + a, y + 1, cz + 6, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="top"), keep=True)
    for x in range(cx - 5, cx + 6):
        for z in (cz + 3, cz - 4):
            if k.is_air(c, x, y, z) and abs(x - cx) < 4:
                k.put(c, x, y, z, "minecraft:cyan_carpet" if x % 2 else "minecraft:white_carpet")
    k.put(c, cx + 4, y, cz + 4, S("refurbished_furniture:jungle_chair", facing="west", tucked=False))
    for x, z in ((cx - 4, cz - 3), (cx + 4, cz + 1)):
        k.put(c, x, y + 3, z, k.lantern(True))


def nursery(c, g, y, rng):
    """Viveiros: três balsas de bambu com mudas presas, ligadas ao deque por prancha."""
    k.fill(c, 7, G + 1, 21, 10, G + 1, 22, "minecraft:jungle_planks")
    ladder(c, 9, G + 2, y - 1, 22, "west")
    k.fill(c, 10, G + 1, 22, 10, y - 1, 22, POST)
    k.put(c, 10, y, 22, AIR)
    k.fill(c, 6, G, 12, 6, G, 32, "minecraft:stripped_bamboo_block")
    for z0 in (12, 19, 26):
        for x in range(1, 7):
            for z in range(z0, z0 + 6):
                if x in (1, 6) or z in (z0, z0 + 5):
                    k.put(c, x, G, z, S("minecraft:stripped_bamboo_block", axis="z" if x in (1, 6) else "x"))
                elif (x + z) % 2:
                    k.put(c, x, G - 1, z, rng.choice(["minecraft:tube_coral_block", "minecraft:brain_coral_block", "minecraft:fire_coral_block", "minecraft:horn_coral_block"]))
                    k.put(c, x, G, z, S(rng.choice(["minecraft:tube_coral", "minecraft:fire_coral", "minecraft:horn_coral", "minecraft:bubble_coral"]), waterlogged=True))
                    k.put(c, x, G - 2, z, S("minecraft:chain", axis="y", waterlogged=True))
        for x, z in ((1, z0), (1, z0 + 5)):
            k.fill(c, x, 0, z, x, G - 1, z, S("minecraft:chain", axis="y", waterlogged=True))
            k.put(c, x, G + 1, z, S("hybrid_aquatic:buoy")) if False else k.put(c, x, G + 1, z, "minecraft:orange_wool")
