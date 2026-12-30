"""Laboratórios costeiros Genesis: prédio curvo sobre estacas, laguna de contenção, tanques e incubação."""
from structures_p19.genesis_comum import *

WHITE = "minecraft:white_concrete"
QUARTZ = "minecraft:smooth_quartz"
CONC = "immersiveengineering:concrete"
TROPIC = ["minecraft:beach", "regions_unexplored:grassy_beach", "biomesoplenty:dune_beach", "minecraft:mangrove_swamp", "regions_unexplored:rocky_reef"]
SLUG = "p19_genesis_coast_labs"
G = 7
LOOT = {
    SLUG: table((3, [("kelp", 4), ("prismarine_shard", 3), ("glass_bottle", 3), ("sand", 3), ("cooked_cod", 3)]),
                (1, [("nautilus_shell", 1), ("sea_pickle", 3), ("spyglass", 1), ("name_tag", 1)])),
    SLUG + "_bio": table((2, [("jurassicreborn:empty_vial", 4), ("jurassicreborn:empty_syringe", 3), ("jurassicreborn:amber_mosquito", 2), ("prismarine_crystals", 3)]),
                         (1, [("create:brass_ingot", 3), ("iron_ingot", 4), ("jurassicreborn:enzyme", 2)]))}


@natural(SLUG, title="Laboratórios costeiros Genesis", category="Genesis", function="biologia marinha, laguna de contenção e incubação",
         era=6, organization="Genesis Corporation", biomes=TROPIC,
         manual=["Desembarque no píer norte ou suba pela escada da praia, a leste.",
                 "O anel de concreto dá a volta na laguna. A comporta norte está travada fechada.",
                 "O térreo tem três tanques, bancada úmida e casa de bombas. A incubação e o controle ficam no andar de cima.",
                 "O pavilhão de sapê guarda os ninhos de areia e duas incubadoras."],
         recovery="Leve incubadoras, processador de ovos, arquivo de frascos, bomba, tanques e capacitor. As máquinas biológicas não usam energia.",
         floors=[("Laguna e térreo", 10, 14, 13), ("Incubação e controle", 15, 19, 18)],
         placement=place("coast", G, 64, 3, 40), loot=LOOT, validation="visual")
def coast():
    """Prédio branco de cantos curvos com faixas de vidro, voltado para uma laguna circular murada."""
    rng, g = random.Random(1910), G
    c = canvas(66, 31, 56)
    y = g + 3
    lx, lz, lr = 17, 26, 11
    f = roundrect(47, 23, 13, 11, 7)
    cells, edge, _ = outline(c, f)
    shore(c, g, f, lx, lz, lr)
    lagoon(c, lx, lz, lr, g, y, rng)
    pavilion(c, 28, 47, y, rng)
    building(c, f, cells, edge, y, rng)
    # Píer norte e lancha amarrada, com captação de água
    pier(c, 15, 2, 19, 12, y - 1, 0, PLANK, TIMBER, 4)
    for z in range(2, 12):
        if z % 4 == 2:
            for x in (15, 19):
                k.put(c, x, y, z, POST)
                k.put(c, x, y + 1, z, k.lantern())
    boat(c, 10, g, 3, rng)
    k.fill(c, 20, 1, 6, 20, y, 6, "factory_blocks:large_pipes")
    k.fill(c, 20, y, 7, 20, y, 12, "factory_blocks:large_pipes")
    eqf(c, 20, y + 1, 6, "mekanism:electric_pump", "south")
    for x, z, kd in ((40, 45, "palm"), (56, 42, "palm"), (62, 33, "palm"), (61, 12, "palm"), (48, 5, "palm"), (36, 6, "palm"), (45, 49, "palm")):
        for v in (g, g + 1, g + 2):
            if k.get(c, x, v, z) in ("minecraft:sand", "minecraft:grass_block") and k.is_air(c, x, v + 1, z):
                k.put(c, x, v, z, "minecraft:grass_block")
                k.tree(c, x, v + 1, z, kd, rng)
                break
    for v in (g, g + 1):
        gn.flora(c, 32, 0, 65, 55, v, rng, .3, .2)
    k.weather(c, rng, .3, box=(0, g + 1, 0, 65, 30, 55), vegetation=False, roof_holes=False, glass_loss=0, debris=False, lights_off=1)
    k.finish(c)
    connect_extra(c)
    soak(c, g)
    c.finished = True
    return c


def shore(c, g, f, lx, lz, lr):
    """Restinga: banco de areia baixo sob o prédio, desmanchando na água."""
    for x in range(30, 66):
        for z in range(56):
            q = math.hypot((x - 50) / 17, (z - 25) / 25) + (noise(41, x, z, 7) - .5) * .5
            if q > 1 or math.hypot(x - lx, z - lz) < lr + 2:
                continue
            h = g + (q < .9) + (q < .62 and noise(5, x, z, 6) > .3)
            top = "minecraft:grass_block" if q < .8 and noise(8, x, z, 4) > .55 else "minecraft:sand"
            for v in range(max(0, g - 4 - int((1 - q) * 6)), h):
                k.put(c, x, v, z, "minecraft:sandstone")
            k.put(c, x, h, z, top)
            for v in range(h + 1, c.sy):
                k.put(c, x, v, z, AIR)


def lagoon(c, cx, cz, r, g, y, rng):
    """Laguna circular: parede de concreto, passarela em anel, comporta, praia submersa e plataforma de trato."""
    n = r + 4
    for dx in range(-n, n + 1):
        for dz in range(-n, n + 1):
            d, x, z = math.hypot(dx, dz), cx + dx, cz + dz
            if not k.inb(c, x, 0, z):
                continue
            if d <= r + .35:
                bed = 1 + round(max(0, (d - r + 6) * .5) * (.6 + noise(4, x, z, 4)) * (dx < 2))
                k.fill(c, x, 0, z, x, bed, z, "minecraft:sandstone")
                k.put(c, x, bed, z, "minecraft:sand" if noise(6, x, z, 3) > .35 else "minecraft:gravel")
                k.fill(c, x, bed + 1, z, x, g, z, WATER)
                k.fill(c, x, g + 1, z, x, y + 4, z, AIR)
                if rng.random() < .16 and bed < g - 2:
                    k.put(c, x, bed + 1, z, rng.choice(["minecraft:seagrass", "minecraft:brain_coral_block", "minecraft:tube_coral_block", "minecraft:seagrass"]))
            elif d <= r + 1.35:
                k.fill(c, x, 0, z, x, y - 2, z, CONC if (dx + dz) % 5 else RSTONE)
                k.put(c, x, g + 1, z, TEAL)
                k.put(c, x, y - 1, z, RTILES)
                k.put(c, x, y, z, S(STEEL_BARS))
            elif d <= r + 3.4:
                k.put(c, x, y - 1, z, GTILES if d < r + 2.6 else RSTONE)
                k.fill(c, x, y, z, x, y + 3, z, AIR)
                if d > r + 2.6:
                    ang = round(math.degrees(math.atan2(dz, dx))) % 30
                    if ang < 5:
                        k.fill(c, x, 0, z, x, y - 2, z, STEEL_BLOCK)
                    k.put(c, x, y, z, S("minecraft:jungle_fence"))
    # Aberturas do guarda-corpo: prédio, pavilhão e píer; plataforma avançada para trato
    for x1, z1, x2, z2 in ((cx + r + 2, cz - 4, cx + r + 5, cz - 2), (cx + 3, cz + r, cx + 9, cz + r + 5), (cx - 1, cz - r - 4, cx + 1, cz - r - 2)):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if k.inb(c, x, y, z) and k.get(c, x, y, z) == "minecraft:jungle_fence":
                    k.put(c, x, y, z, AIR)
    for x in range(cx - 1, cx + 2):
        for z in range(cz + r - 4, cz + r + 1):
            k.put(c, x, y - 1, z, "createdeco:industrial_iron_catwalk" if "createdeco:industrial_iron_catwalk" in states() else GRATE)
            k.put(c, x, y, z, AIR if x == cx or z == cz + r else RAIL)
    k.put(c, cx, y, cz + r - 4, AIR)
    k.put(c, cx, y, cz + r + 1, AIR)
    eqf(c, cx + 4, y, cz + r + 3, JR + "feeder", "north")
    # Comporta de aço ao norte com pórtico de içamento
    for x in range(cx - 7, cx - 3):
        z = cz - round(math.sqrt((r + 1) ** 2 - (x - cx) ** 2))
        k.fill(c, x, 1, z, x, g + 1, z, YELLOW if x in (cx - 7, cx - 4) else CORR)
        k.fill(c, x, y + 4, z, x, y + 4, z, YELLOW)
    for x in (cx - 8, cx - 3):
        z = cz - round(math.sqrt((r + 1) ** 2 - (x - cx) ** 2))
        k.fill(c, x, y, z, x, y + 4, z, YELLOW)
    k.fill(c, cx - 8, y + 4, cz - 11, cx - 3, y + 4, cz - 11, YELLOW)
    k.fill(c, cx - 5, y, cz - 11, cx - 5, y + 3, cz - 11, S("minecraft:chain", axis="y", waterlogged=False))
    for a in (40, 160, 250):  # postes com câmera
        x, z = cx + round((r + 3) * math.cos(math.radians(a))), cz + round((r + 3) * math.sin(math.radians(a)))
        k.fill(c, x, y, z, x, y + 3, z, POST)
        eqf(c, x, y + 4, z, JR + "white_security_camera", "west" if x > cx else "east")
    ladder(c, cx - r, 5, y - 1, cz, "east")
    k.put(c, cx - r, y, cz, AIR)
    for v in range(5, y):
        k.put(c, cx - r - 1, v, cz, CONC)
    k.put(c, cx - r - 1, y, cz, AIR)


def building(c, f, cells, edge, y, rng):
    """Dois pavimentos em curva: rodapé de pedra, faixas brancas, vidro corrido, brises de madeira e lanternim."""
    inner = [p for p in cells if p not in set(edge)]
    for x, z in cells:
        k.fill(c, x, y - 3, z, x, y - 2, z, CONC)
        k.fill(c, x, y, z, x, y + 9, z, AIR)
        k.put(c, x, y - 1, z, QUARTZ if (x + z) % 2 else "minecraft:light_gray_concrete")
        k.put(c, x, y + 4, z, "jurassicreborn:araucaria_planks")
        k.put(c, x, y + 9, z, WHITE)
    for i, (x, z) in enumerate(edge):
        rib = i % 5 == 0
        for v in range(y - 1, y + 10):
            r = v - y
            k.put(c, x, v, z, RSTONE if r <= 0 else TEAL if r == 4 else WHITE if r in (3, 5, 9) else (WHITE if r == 8 else GLASS_BLOCK) if not rib else WHITE)
    big = roundrect(47, 23, 14, 12, 8)
    _, rim, _ = outline(c, big)
    for i, (x, z) in enumerate(rim):  # brises e cornija contínua
        k.put(c, x, y + 4, z, k.slab(PLANK_SLAB, "top"))
        k.put(c, x, y + 9, z, k.slab("minecraft:smooth_quartz_slab", "top"))
        if i % 4 == 0:
            k.fill(c, x, y - 1, z, x, y + 9, z, POST)
    for x, z in ((x, z) for x in range(30, 66) for z in range(8, 40) if roundrect(47, 23, 13, 11, 7)(x, z)):
        a, b_ = abs(x - 47), abs(z - 23)
        if b_ < 10 and 7 < b_ and a < 9 and z < 23:  # cobertura verde ao norte
            k.put(c, x, y + 10, z, "minecraft:moss_block" if noise(6, x, z, 3) < .6 else "minecraft:grass_block")
            if noise(9, x, z, 1.3) > .55:
                k.put(c, x, y + 11, z, "minecraft:fern")
        elif b_ < 10 and 7 < b_ and a < 9 and x % 4:  # placas ao sul
            k.put(c, x, y + 10, z, S("minecraft:daylight_detector", inverted=False, power=0))
        else:
            rib = x % 4 == 3 if b_ > 6 else z % 4 == 3 and a > 8
            k.put(c, x, y + 10, z, flat(PLANK_SLAB if rib else "minecraft:smooth_quartz_slab"))
    lant = roundrect(47, 23, 7, 5, 3)
    lc, le, _ = outline(c, lant)
    for x, z in lc:
        k.fill(c, x, y + 9, z, x, y + 11, z, AIR)
        k.put(c, x, y + 12, z, PLANK)
    for i, (x, z) in enumerate(le):
        k.put(c, x, y + 9, z, WHITE)
        k.fill(c, x, y + 10, z, x, y + 11, z, POST if i % 4 == 0 else GLASS_BLOCK)
    _, le2, _ = outline(c, roundrect(47, 23, 8, 6, 4))
    for x, z in le2:
        k.put(c, x, y + 12, z, k.slab(PLANK_SLAB, "top"))
    # Escada, vãos e portas
    flight(c, 43, y, 14, "east", 5, "minecraft:smooth_quartz_stairs", 2, support=QUARTZ)
    for x in range(42, 48):
        k.put(c, x, y + 5, 16, S("minecraft:jungle_fence"))
    for z in (14, 15):
        k.put(c, 42, y + 5, z, S("minecraft:jungle_fence"))
    for x, zs, fc in ((34, (23, 24), "east"), (60, (22, 23), "west")):
        for z in zs:
            k.door(c, x, y, z, "mcwdoors:metal_windowed_door", fc, "left" if z == zs[0] else "right")
            k.put(c, x, y + 2, z, TEAL)
            out = -1 if x == 34 else 1
            for q in (1, 2, 3):
                k.fill(c, x + out * q, y, z, x + out * q, y + 2, z, AIR)
                k.put(c, x + out * q, y - 1, z, GTILES)
    for z in range(20, 27):
        for x in (31, 32, 33):
            k.put(c, x, y - 1, z, GTILES, keep=True)
            if z in (20, 26):
                k.put(c, x, y, z, S("minecraft:jungle_fence"), keep=True)
    for x in (31, 32):
        k.fill(c, x, 1, 20, x, y - 2, 20, STEEL_BLOCK)
        k.fill(c, x, 1, 26, x, y - 2, 26, STEEL_BLOCK)
    for i, x in enumerate((63, 64)):  # escada da praia
        for z in (22, 23):
            k.put(c, x, y - 1 - i, z, k.stair("minecraft:smooth_quartz_stairs", "west"))
            k.fill(c, x, G - 1, z, x, y - 2 - i, z, CONC)
            k.fill(c, x, y - i, z, x, y + 3, z, AIR)
    interior(c, y, rng)


def interior(c, y, rng):
    """Térreo úmido com tanques e bombas; andar de incubação e controle."""
    aquarium(c, 47, 23, 3, y - 1, y + 7, rng)
    aquarium(c, 41, 29, 2, y - 1, y + 2, rng)
    aquarium(c, 47, 30, 2, y - 1, y + 2, rng, live=False)
    disc(c, 47, y + 4, 23, 4, RTILES, 3.4)
    for dx in range(-4, 5):  # guarda-corpo no vazio do tanque
        for dz in range(-4, 5):
            d = math.hypot(dx, dz)
            if 3.5 < d <= 4.35:
                k.put(c, 47 + dx, y + 5, 23 + dz, AIR)
    k.fill(c, 54, y, 13, 54, y + 3, 33, WHITE)
    k.door(c, 54, y, 26, "mcwdoors:metal_warning_door", "east")
    for z in (22, 23):
        k.fill(c, 54, y, z, 54, y + 2, z, AIR)
    k.fill(c, 55, y, 24, 59, y + 3, 24, WHITE)
    # Casa de bombas
    for z in (26, 28, 30):
        eq(c, 58, y, z, "mekanism:basic_fluid_tank")
        eq(c, 58, y + 1, z, "mekanism:basic_fluid_tank")
        k.put(c, 58, y + 2, z, "factory_blocks:small_pipes")
    eqf(c, 55, y, 31, "immersiveengineering:capacitor_lv")
    eqf(c, 55, y, 29, "mekanism:electric_pump", "east")
    k.fill(c, 58, y + 3, 26, 58, y + 3, 30, "factory_blocks:large_pipes")
    k.put(c, 56, y, 25, "factory_blocks:metalbox")
    k.put(c, 56, y + 1, 25, "factory_blocks:circuit")
    chest(c, 55, y, 32, SLUG, "north") if k.is_air(c, 55, y, 32) else None
    # Recepção leste
    for x in (56, 57):
        k.put(c, x, y, 19, S("mcwfurnitures:birch_counter", facing="south"))
    k.put(c, 56, y + 1, 19, S("refurbished_furniture:computer", facing="north", powered=False))
    k.put(c, 58, y, 20, "minecraft:potted_fern")
    # Bancada úmida ao longo da fachada sul e mesa de triagem
    r = Room(c, 40, 30, 52, 32, y, 4, rng=rng)
    for x in range(43, 52):
        if k.is_air(c, x, y, 33):
            k.put(c, x, y, 33, QUARTZ)
            t = [S("cluttered:assorted_glass_jars", facing="north", waterlogged=False), "supplementaries:jar", None, "minecraft:brewing_stand", S("refurbished_furniture:computer", facing="north", powered=False)][x % 5]
            if t:
                k.put(c, x, y + 1, 33, t)
    eqf(c, 50, y, 30, JR + "fossil_cleaner")
    for x in (51, 52):
        k.put(c, x, y, 30, QUARTZ)
    eqf(c, 53, y, 28, "computercraft:computer_normal", "west")
    for z in (17, 18):
        k.put(c, 38, y, z, S("minecraft:cauldron"))
    for z in (19, 20):
        k.put(c, 36, y, z, BARREL)
    k.put(c, 36, y + 1, 19, S("supplementaries:sack", open=False))
    chest(c, 37, y, 17, SLUG, "east", barrel=True)
    # Andar superior: incubação a oeste, controle ao sul, arquivo a leste
    u = y + 5
    k.fill(c, 54, u, 13, 54, u + 3, 33, WHITE)
    k.door(c, 54, u, 23, "mcwdoors:metal_windowed_door", "east")
    for z in (18, 20, 26, 28):
        eqf(c, 37, u, z, JR + "incubator", "east")
        k.put(c, 37, u, z + 1, k.slab("minecraft:smooth_quartz_slab", "top")) if z not in (20, 28) else None
    eqf(c, 40, u, 31, JR + "egg_processor", "north")
    eqf(c, 42, u, 32, JR + "dna_storage", "north")
    k.put(c, 41, u, 32, QUARTZ)
    k.put(c, 41, u + 1, 32, S("cluttered:assorted_glass_jars", facing="north", waterlogged=False))
    for x in range(45, 52):
        k.put(c, x, u, 31, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:wireframe")
        if x % 2:
            eqf(c, x, u + 1, 31, "computercraft:monitor_normal", "north")
            k.put(c, x, u, 29, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    furnish(Room(c, 55, 17, 58, 22, u, 4, [(54, 23)], "archive", rng, "birch", "cyan"), None)
    k.fill(c, 55, u, 24, 59, u + 3, 24, WHITE)
    k.door(c, 57, u, 24, "mcwdoors:metal_windowed_door", "south")
    furnish(Room(c, 55, 25, 58, 29, u, 4, [(57, 24)], "office", rng, "birch", "cyan"), None)
    chest(c, 50, u, 14, SLUG + "_bio", "south")
    k.put(c, 51, u, 14, S("mcwfurnitures:birch_bookshelf", facing="south") if "mcwfurnitures:birch_bookshelf" in states() and "facing" in states()["mcwfurnitures:birch_bookshelf"] else "minecraft:bookshelf")
    for x, z in ((40, 23), (45, 18), (51, 27), (57, 27), (57, 20)):
        hang(c, x, y + 3, z, CEIL, chain=False)
        hang(c, x, u + 3, z, CEIL, chain=False)
    # Ilha de biometria, carrinhos e estar da equipe no andar de cima
    for z in range(21, 26):
        k.put(c, 40, u, z, "factory_blocks:metalbox" if z in (21, 25) else QUARTZ)
    for z, q in ((21, "minecraft:brewing_stand"), (23, S("refurbished_furniture:computer", facing="west", powered=False)), (24, S("cluttered:assorted_glass_jars", facing="west", waterlogged=False))):
        k.put(c, 40, u + 1, z, q)
    k.put(c, 39, u, 23, S("refurbished_furniture:birch_chair", facing="east", tucked=False))
    for x in (39, 40, 41):
        k.put(c, x, u, 15, "minecraft:bookshelf" if x != 40 else "minecraft:chiseled_bookshelf")
    k.put(c, 40, u + 1, 15, "minecraft:potted_fern")
    for x in range(48, 52):
        for z in range(16, 19):
            k.put(c, x, u, z, "minecraft:cyan_carpet" if x in (48, 51) or z in (16, 18) else "minecraft:white_carpet", keep=True)
    k.put(c, 53, u, 16, S("refurbished_furniture:birch_chair", facing="west", tucked=False), keep=True)
    k.put(c, 53, u, 18, S("refurbished_furniture:birch_chair", facing="west", tucked=False), keep=True)
    k.put(c, 53, u, 17, QUARTZ, keep=True)
    for z in (21, 25):
        k.put(c, 36, y, z, "minecraft:potted_fern")


def pavilion(c, cx, cz, y, rng):
    """Pavilhão de ninhos: guarda-sol de sapê sobre deque, berço de areia e incubadoras."""
    disc(c, cx, y - 1, cz, 6, PLANK)
    disc(c, cx, y - 1, cz, 6, S(LOG, axis="y"), 5.3)
    k.fill(c, 21, y - 1, 39, 26, y - 1, 44, PLANK)
    for i in range(8):
        a = i / 8 * math.tau + .39
        x, z = cx + round(5.6 * math.cos(a)), cz + round(5.6 * math.sin(a))
        k.fill(c, x, 0, z, x, y + 3, z, POST)
    disc(c, cx, y + 4, cz, 6, S(LOG, axis="x"), 5.2)
    disc(c, cx, y, cz, 6, S("minecraft:jungle_fence"), 5.3, keep=True)
    k.fill(c, 22, y, 40, 26, y + 2, 44, AIR)
    cone(c, cx, y + 4, cz, 8, step=1.0)
    for x, z in ((21, 39), (21, 44), (26, 39)):
        k.fill(c, x, 0, z, x, y - 2, z, POST)
    disc(c, cx, y, cz, 2, "minecraft:smooth_sandstone", 1.4)
    disc(c, cx, y, cz, 1, "minecraft:sand")
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1)):
        k.put(c, cx + dx, y + 1, cz + dz, S("minecraft:white_candle", candles=str(rng.randint(1, 4)), lit=False, waterlogged=False))
    hang(c, cx, y + 4, cz, gn.HEAT_LAMP)
    for dx, f in ((-2, "north"), (2, "north")):
        eqf(c, cx + dx, y, cz + 4, JR + "incubator", f)
    chest(c, cx, y, cz + 4, SLUG + "_bio", "north")
    k.put(c, cx + 4, y, cz + 1, BARREL)
    k.put(c, cx + 4, y, cz, S("supplementaries:sack", open=False))


def boat(c, x, g, z, rng):
    """Lancha de coleta ancorada: casco branco com faixa laranja, console e motores."""
    for i in range(8):
        w = (0, 1, 1, 2, 2, 2, 2, 2)[i]
        for dx in range(-w, w + 1):
            edge = abs(dx) == w or i in (0, 7)
            k.put(c, x + dx, g, z + i, WHITE if edge else PLANK)
            if edge:
                k.put(c, x + dx, g + 1, z + i, ORANGE if i % 7 else WHITE)
    for dx in (-1, 0, 1):
        k.put(c, x + dx, g + 1, z + 4, WHITE)
        k.put(c, x + dx, g + 2, z + 4, GLASS)
    k.put(c, x, g + 1, z + 5, S("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    for dx in (-1, 1):
        k.put(c, x + dx, g, z + 8, "minecraft:black_concrete")
        k.put(c, x + dx, g + 1, z + 8, flat("minecraft:polished_blackstone_slab"))
    line(c, (x + 3, g + 1, z + 6), (14, g + 1, z + 6), S("minecraft:chain", axis="x", waterlogged=False), keep=True)
