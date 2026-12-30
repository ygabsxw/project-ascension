"""Marina de veleiros: clube com torre de farol, píeres flutuantes, posto de combustível e oficina com rampa."""
from structures_p19.mar_comum import *

SLUG = "p19_sea_marina"
WALL = "minecraft:white_concrete"
TRIM = S("minecraft:stripped_spruce_log", axis="y")
ROOF, RSLAB = "minecraft:dark_prismarine_stairs", "minecraft:dark_prismarine_slab"
PLK = "minecraft:spruce_planks"
CORR = "jurassicreborn:corrugated_steel"
G = 7
LOOT = {
    SLUG: table((3, [("bread", 3), ("cooked_salmon", 3), ("string", 4), ("glass_bottle", 2), ("white_wool", 2)]),
                (1, [("fishing_rod", 3), ("compass", 2), ("map", 2), ("spyglass", 1)])),
    SLUG + "_tech": table((2, [("create:andesite_alloy", 3), ("copper_ingot", 4), ("iron_ingot", 3), ("dried_kelp", 3)]),
                          (1, [("create:copper_valve_handle", 2), ("create:brass_ingot", 1), ("bucket", 3)]))}


@natural(SLUG, title="Marina do Clube Náutico", category="Costa", function="clube, píeres, posto e oficina de barcos", era=3,
         biomes=["minecraft:beach", "regions_unexplored:grassy_beach", "biomesoplenty:dune_beach", "minecraft:stony_shore", "biomesoplenty:gravel_beach", "regions_unexplored:gravel_beach"],
         manual=["Chegue por terra pelo jardim ao sul ou atraque nos dedos do píer central.",
                 "A torre do farol sai do salão do clube e tem escada até a lanterna.",
                 "O posto fica no flutuante do norte. A tubulação sob o píer é cenário: para usar as bombas, ligue-as você mesmo ao tanque em terra.",
                 "Na oficina há um veleiro sem mastro no berço, na cabeceira da rampa."],
         recovery="Leve tanques, bombas mecânicas, polia de mangueira, fogão, geladeira e computador do clube.",
         floors=[("Clube e píeres", 8, 13, 11)], placement=place("coast", G, 56, 3, 44), loot=LOOT, validation="visual")
def marina():
    """Clube em L com torre listrada em terra; espinha de píer com dedos e barcos sobre a água."""
    rng, g = random.Random(301), G
    c = canvas(74, 34, 66)
    land = bank(c, g, lambda x, z: (62 - z) / 21 + max(0, abs(x - 37) - 30) / 20 + (.12 if 30 < x < 44 else 0), 51)
    y = g + 2
    club(c, y, rng)
    lighthouse(c, 53, 45, y, rng)
    piers(c, g, y, rng)
    workshop(c, g, rng)
    # Jardim, caminho e estacionamento de bicicletas
    for z in range(56, 66):
        for x in range(33, 38):
            if (x, z) in land:
                h = land[(x, z)]
                k.put(c, x, h, z, "minecraft:gravel" if noise(2, x, z, 2) > .4 else "minecraft:dirt_path")
                k.protect(c, (x, h + 1, z))
    for x, z, kd in ((9, 60, "oak"), (18, 61, "birch"), (45, 61, "birch"), (27, 62, "oak"), (54, 60, "birch")):
        if (x, z) in land and k.is_air(c, x, land[(x, z)] + 1, z):
            k.put(c, x, land[(x, z)], z, "minecraft:grass_block")
            k.tree(c, x, land[(x, z)] + 1, z, kd, rng)
    for (x, z), h in land.items():
        if k.get(c, x, h, z) == "minecraft:grass_block" and k.is_air(c, x, h + 1, z) and (x, h + 1, z) not in k.protected(c) and rng.random() < .35:
            k.put(c, x, h + 1, z, rng.choice(["minecraft:short_grass", "minecraft:short_grass", "minecraft:short_grass", "minecraft:oxeye_daisy", "minecraft:fern"]))
    ragged(c, g + 1, 77, "sew", 5)
    k.weather(c, rng, .28, box=(0, g + 1, 0, 73, 33, 65), vegetation=False, roof_holes=False, glass_loss=.03, debris=False, lights_off=1)
    rehang(c)
    k.finish(c)
    soak(c, g)
    c.finished = True
    return c


def club(c, y, rng):
    """Clube em L: salão e bar, cozinha, secretaria e vestiário, com varanda voltada para a água."""
    rects = [(20, 43, 49, 54, "x"), (12, 40, 23, 56, "z")]
    inside = lambda x, z: any(a <= x <= b2 and z1 <= z <= z2 for a, z1, b2, z2, _ in rects)
    for x in range(8, 54):
        for z in range(36, 58):
            if not inside(x, z):
                continue
            k.fill(c, x, y - 4, z, x, y - 2, z, "minecraft:stone_bricks")
            k.put(c, x, y - 1, z, PLK)
            edge = not all(inside(x + a, z + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            corner = edge and (not (inside(x + 1, z) or inside(x - 1, z)) or sum(inside(x + a, z + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 2)
            if not edge:
                k.fill(c, x, y, z, x, y + 12, z, AIR)
                continue
            along = inside(x + 1, z) and inside(x - 1, z)
            i = x if along else z
            for v in range(5):
                glass = v in (1, 2) and i % 4 in (1, 2) and not corner
                k.put(c, x, y + v, z, TRIM if corner or i % 4 == 0 and v < 4 else "minecraft:stone_bricks" if v == 0 else
                      S("minecraft:stripped_spruce_log", axis="x" if along else "z") if v == 4 else S("minecraft:light_blue_stained_glass_pane") if glass else WALL)
    top = roofs(c, rects, y + 4, ROOF, RSLAB, lambda x, v, z: TRIM if (x + z) % 4 == 0 else WALL, over=2)
    for x in range(24, 49, 6):
        k.fill(c, x, y + 4, 44, x, y + 4, 53, S("minecraft:stripped_spruce_log", axis="z"))
    k.fill(c, 24, y, 44, 24, y + 4, 53, WALL)
    k.door(c, 24, y, 50, "mcwdoors:spruce_classic_door", "west")
    for z in (46,):
        k.fill(c, 13, y, z, 22, y + 4, z, WALL)
        k.door(c, 20, y, z, "mcwdoors:spruce_classic_door", "north")
    k.fill(c, 13, y, 51, 22, y + 4, 51, WALL)
    k.fill(c, 20, y, 51, 20, y + 1, 51, AIR)
    k.door(c, 20, y, 51, "mcwdoors:spruce_classic_door", "south")
    # Portas do jardim e da varanda
    for xx, z, f in (((34, 35), 54, "north"), ((30, 31), 43, "south"), ((40, 41), 43, "south")):
        for i, x in enumerate(xx):
            k.fill(c, x, y, z, x, y + 2, z, AIR)
            k.door(c, x, y, z, "mcwdoors:spruce_glass_door", f, "left" if i == 0 else "right")
            k.put(c, x, y + 2, z, S("minecraft:light_blue_stained_glass_pane"))
    for z in (55, 56):
        for x in range(32, 38):
            k.put(c, x, y - 1, z, PLK if z == 55 else k.stair("minecraft:spruce_stairs", "north"))
            k.fill(c, x, y, z, x, y + 3, z, AIR)
    for x in (32, 37):
        k.fill(c, x, y, 55, x, y + 3, 55, S("minecraft:spruce_fence"))
    # Varanda com telhado de meia água
    k.fill(c, 24, y - 1, 37, 50, y - 1, 42, PLK)
    for x in range(24, 51):
        for i, z in enumerate(range(37, 42)):
            k.put(c, x, y + 3 + i // 2, z, k.slab(RSLAB, "bottom" if i % 2 == 0 else "top"))
    for x in range(24, 51, 4):
        k.fill(c, x, 0, 38, x, y + 2, 38, TRIM)
        k.put(c, x, y + 2, 38, S("minecraft:spruce_fence"))
    for x in range(24, 51):
        if x not in range(34, 40) and k.is_air(c, x, y, 38):
            k.put(c, x, y, 38, S("minecraft:spruce_fence"))
    for x in (27, 45):
        k.put(c, x, y, 40, S("refurbished_furniture:spruce_table", north=False, south=False, east=False, west=False))
        for d in ("east", "west"):
            k.put(c, x + VEC[d][0], y, 40, S("refurbished_furniture:spruce_chair", facing=OPP[d], tucked=False))
    # Salão: bar em ilha, lareira, sofás, modelos e carta náutica
    for x in range(41, 47):
        k.put(c, x, y, 49, S("mcwfurnitures:spruce_counter", facing="north"))
    k.put(c, 41, y, 50, S("mcwfurnitures:spruce_counter", facing="west"))
    for x in (42, 44, 46):
        k.put(c, x, y, 47, "another_furniture:brown_tall_stool")
        k.put(c, x, y + 1, 49, rng.choice(["supplementaries:jar", S("minecraft:candle", candles=2, lit=False, waterlogged=False)]))
    for x in range(42, 48):
        k.put(c, x, y, 53, "minecraft:bookshelf" if x % 2 else BARRELS)
        k.put(c, x, y + 1, 53, S("cluttered:assorted_glass_jars", facing="north", waterlogged=False) if x % 2 else "supplementaries:jar")
    k.fill(c, 28, y, 53, 30, y + 10, 55, "minecraft:stone_bricks")
    k.fill(c, 29, y, 53, 29, y + 1, 53, AIR)
    k.put(c, 29, y, 53, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
    for x, t in ((28, "right"), (29, "middle"), (30, "left")):
        k.put(c, x, y, 50, S("another_furniture:blue_sofa", facing="south", type=t))
        k.put(c, x, y, 51, "minecraft:light_blue_carpet")
    k.put(c, 34, y, 47, "minecraft:cartography_table")
    k.put(c, 35, y, 47, S("minecraft:spruce_slab", type="top", waterlogged=False))
    k.put(c, 35, y + 1, 47, S("supplementaries:globe", facing="north"))
    for x, z in ((27, 47), (38, 46), (37, 51)):  # mesas do salão
        k.put(c, x, y, z, S("refurbished_furniture:spruce_table", north=False, south=False, east=False, west=False))
        k.put(c, x, y + 1, z, S("minecraft:candle", candles=2, lit=False, waterlogged=False))
        for d in ("east", "west", "north"):
            k.put(c, x + VEC[d][0], y, z + VEC[d][-1], S("refurbished_furniture:spruce_chair", facing=OPP[d], tucked=False))
    for x in range(30, 34):  # tapete do estar
        for z in (48, 49):
            k.put(c, x - 2, y, z, "minecraft:white_carpet" if (x + z) % 2 else "minecraft:light_blue_carpet", keep=True)
    for x in (30, 36, 42):
        k.put(c, x, y + 3, 48, k.lantern(True))
    eq(c, 25, y, 45, "computercraft:computer_normal", facing="east")
    chest(c, 48, y, 45, SLUG, "west")
    # Ala oeste: secretaria, cozinha e vestiário
    furnish(Room(c, 13, 41, 22, 45, y, 4, [(20, 46)], "office", rng, "spruce", "blue"), k.lantern(True))
    for z, b_ in ((47, "refurbished_furniture:light_fridge"), (48, "refurbished_furniture:light_stove")):
        eq(c, 13, y, z, b_, facing="east")
    k.put(c, 13, y, 49, S("refurbished_furniture:oak_kitchen_sink", facing="east"))
    k.put(c, 13, y, 50, S("refurbished_furniture:oak_kitchen_drawer", facing="east", open=False))
    k.put(c, 17, y, 48, S("refurbished_furniture:spruce_table", north=False, south=False, east=False, west=False))
    k.put(c, 17, y + 1, 48, S("refurbished_furniture:spruce_cutting_board", facing="east"))
    furnish(Room(c, 13, 52, 22, 55, y, 4, [(20, 51)], "locker", rng, "spruce", "blue"), k.lantern(True))


BARRELS = S("minecraft:barrel", facing="north", open=False)


def lighthouse(c, cx, cz, y, rng):
    """Farol cônico listrado com escada em caracol, varanda e lanterna."""
    k.fill(c, 49, y, 44, 50, y + 2, 46, AIR)
    for h in range(-4, 19):
        r = 3.6 - max(0, h) * .05
        v = y + h
        disc(c, cx, v, cz, r, "minecraft:stone_bricks" if h < 1 else "minecraft:red_concrete" if (h // 4) % 2 else WALL, r - .75)
        disc(c, cx, v, cz, r - .8, AIR if h >= 0 else "minecraft:stone_bricks")
    disc(c, cx, y - 1, cz, 3, PLK)
    ring_ = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
    k.fill(c, cx, y, cz, cx, y + 17, cz, TRIM)
    for i in range(18):
        a, b_ = ring_[(i + 6) % 8]
        f = ("east", "south", "south", "west", "west", "north", "north", "east")[(i + 6) % 8]
        k.put(c, cx + a, y + i, cz + b_, k.stair("minecraft:spruce_stairs", f))
        for u in range(1, 4):
            k.put(c, cx + a, y + i + u, cz + b_, AIR)
    t = y + 18
    disc(c, cx, t, cz, 4.6, "minecraft:polished_deepslate", 1.45)
    disc(c, cx, t + 1, cz, 4.6, S("minecraft:iron_bars"), 3.8)
    for v in range(1, 4):
        disc(c, cx, t + v, cz, 2.6, "minecraft:glass" if v < 3 else "minecraft:red_concrete", 1.7)
    k.fill(c, cx, t + 1, cz + 2, cx, t + 2, cz + 3, AIR)
    k.fill(c, cx, t, cz, cx, t + 1, cz, "minecraft:polished_deepslate")
    k.put(c, cx, t + 2, cz, S("minecraft:redstone_lamp", lit=False))
    disc(c, cx, t + 4, cz, 3, "minecraft:red_concrete")
    disc(c, cx, t + 5, cz, 1.6, "minecraft:red_concrete")
    k.put(c, cx, t + 6, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for h in (6, 13):
        k.put(c, cx + 3, y + h, cz, S("minecraft:light_blue_stained_glass_pane"))
    for z in (44, 45, 46):  # passagem do salão para a torre
        for x in (49, 50, 51):
            k.put(c, x, y - 1, z, PLK)
    k.fill(c, 49, y, 45, 51, y + 2, 45, AIR)
    for x in (50,):
        for z in (44, 46):
            k.fill(c, x, y, z, x, y + 3, z, WALL)
        k.put(c, x, y + 3, 45, WALL)
    k.put(c, cx, t + 3, cz, "minecraft:red_concrete")


def piers(c, g, y, rng):
    """Espinha de píer, dedos com barcos, posto na ponta e balizas."""
    d = y - 1
    pier(c, 34, 2, 39, 36, d, 0, lambda x, z: PLK if (z % 7) else "minecraft:stripped_spruce_wood", "minecraft:stripped_spruce_log", 5)
    for z, xa, xb in ((26, 19, 33), (26, 40, 55), (13, 19, 33), (13, 40, 55)):
        pier(c, xa, z, xb, z + 1, d, 0, PLK, "minecraft:stripped_spruce_log", 5)
    for z in (4, 10, 17, 23, 30):
        for x in (34, 39):
            k.put(c, x, y, z, S("minecraft:spruce_fence"))
            k.put(c, x, y + 1, z, k.lantern())
    boats = [(yacht(15, 5, "blue", "up"), 20, 15, 0), (yacht(14, 5, "red", "furled"), 28, 15, 2), (yacht(15, 5, "green", "furled"), 42, 15, 0),
             (yacht(17, 5, "white", "up"), 49, 14, 2), (yacht(13, 5, "orange", "furled"), 21, 0, 0), (yacht(14, 5, "cyan", "none"), 44, 0, 2)]
    for s, dx, dz, turn in boats:
        paste(s, c, dx, g - 2, dz, turn)
    for x, z in ((26, 25), (32, 25), (42, 25), (53, 25), (26, 12), (44, 12)):
        k.put(c, x, y, z + (1 if z == 12 else 1), "minecraft:polished_blackstone_wall")
    # Posto: flutuante com cobertura em asa, duas bombas e cabine
    k.fill(c, 30, d, 2, 43, d, 7, PLK)
    for x in range(30, 44):
        for z in (2, 7):
            if x not in range(34, 40) and x % 3 == 0:
                k.fill(c, x, 0, z, x, d - 1, z, TRIM)
    for x in range(29, 45):
        for z in range(1, 9):
            k.put(c, x, y + 4 + (abs(z - 4) > 2), z, k.slab("minecraft:smooth_quartz_slab", "bottom"))
        k.put(c, x, y + 5, 1, "minecraft:red_concrete")
        k.put(c, x, y + 5, 8, "minecraft:red_concrete")
    for x in (31, 42):
        k.fill(c, x, y, 4, x, y + 3, 4, "minecraft:white_concrete")
        k.fill(c, x, y, 5, x, y + 3, 5, "minecraft:white_concrete")
    for x in (33, 40):
        k.put(c, x, y, 3, "minecraft:red_concrete")
        eq(c, x, y + 1, 3, "create:fluid_tank", shape="plain", top=True, bottom=True)
        k.put(c, x, y + 2, 3, S("create:copper_valve_handle", facing="up", waterlogged=False))
        eq(c, x, y, 6, "create:hose_pulley", facing="north")
    k.fill(c, 36, d - 1, 8, 36, d - 1, 40, "factory_blocks:large_pipes")
    chest(c, 43, y, 6, SLUG + "_tech", "west", barrel=True)
    for x, z in ((6, 10), (68, 12), (8, 30), (66, 28)):
        k.put(c, x, g, z, "hybrid_aquatic:buoy")
    # Tanque em terra
    for x in (5, 6, 7):
        for z in (46, 47, 48):
            for v in range(3):
                eq(c, x, g + 2 + v, z, "create:fluid_tank", shape="plain", top=v == 2, bottom=v == 0) if v == 0 and x == 6 else k.put(c, x, g + 2 + v, z, "minecraft:white_concrete" if v != 1 else "minecraft:red_concrete")
    k.fill(c, 4, g - 1, 45, 8, g + 1, 49, "minecraft:stone_bricks")
    eq(c, 6, g + 2, 50, "create:mechanical_pump", facing="south")
    k.put(c, 6, g + 1, 50, "minecraft:stone_bricks")


def workshop(c, g, rng):
    """Oficina de madeira com rampa e veleiro no berço."""
    x1, z1, x2, z2, y = 59, 40, 71, 56, g + 2
    k.fill(c, x1, g - 3, z1, x2, g + 1, z2, "minecraft:stone_bricks")
    k.fill(c, x1 + 1, y, z1, x2 - 1, y + 9, z2 - 1, AIR)
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            for v in range(7):
                k.put(c, x, y + v, z, TRIM if (z - z1) % 4 == 0 else "minecraft:stone_bricks" if v == 0 else S("minecraft:light_blue_stained_glass_pane") if v in (3, 4) and (z - z1) % 4 == 2 else "minecraft:spruce_planks")
    for x in range(x1, x2 + 1):
        for v in range(7):
            k.put(c, x, y + v, z2, TRIM if (x - x1) % 4 == 0 else "minecraft:stone_bricks" if v == 0 else PLK)
    roofs(c, [(x1, z1, x2, z2, "z")], y + 6, "jurassicreborn:corrugated_steel_stairs", "jurassicreborn:corrugated_steel_slab", PLK, over=1)
    for x in range(x1 + 1, x2):  # frente aberta: só a empena fica fechada
        k.put(c, x, y + 6, z1, S("minecraft:stripped_spruce_log", axis="x"))
    k.fill(c, x1 + 3, y, z2, x1 + 3, y + 1, z2, AIR)
    k.door(c, x1 + 3, y, z2, "mcwdoors:spruce_classic_door", "north")
    for i, z in enumerate(range(z1 - 1, 22, -1)):  # rampa para dentro da água com trilhos
        v = g + 1 - i // 3
        for x in range(62, 69):
            k.fill(c, x, 0 if v < 1 else max(0, v - 2), z, x, v, z, "minecraft:stone_bricks")
            for u in range(v + 1, y + 5):
                if u > g:
                    k.put(c, x, u, z, AIR)
        for x in (63, 67):
            k.put(c, x, v + 1, z, "create:industrial_iron_block")
    s = yacht(15, 5, "white", "none")
    for p in [p for p in s.blocks if p[1] > 6]:
        del s.blocks[p]
    paste(s, c, 60, g + 3, 40, 0)
    for z in (44, 50):
        for x in (63, 64, 66, 67):
            k.fill(c, x, y, z, x, y + 1, z, S("minecraft:stripped_spruce_log", axis="x"), keep=True)
    k.put(c, 65, y, 53, "create:industrial_iron_block")
    k.put(c, 65, y + 1, 53, "create:industrial_iron_block")
    for z, b_ in ((44, "minecraft:smithing_table"), (45, "minecraft:crafting_table"), (47, "minecraft:cartography_table")):
        k.put(c, 60, y, z, b_)
    k.put(c, 60, y, 46, S("refurbished_furniture:workbench", facing="east", powered=False))
    eq(c, 70, y, 52, "create:mechanical_saw", facing="up")
    for z in (44, 45, 46):
        k.put(c, 70, y, z, S("minecraft:stripped_oak_log", axis="z"))
    k.put(c, 70, y + 1, 45, S("minecraft:stripped_oak_log", axis="z"))
    chest(c, 60, y, 50, SLUG + "_tech", "east")
