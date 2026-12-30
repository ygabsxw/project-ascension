"""Duas paradas pequenas: posto meteorológico polar sobre pernas e parada de beira de estrada."""
from structures_p19.terra_util import *
from structures_p19.terra_frio import COLD

G = 4
STEEL, GRATE, BARS = "immersiveengineering:sheetmetal_steel", "minecraft:light_gray_concrete", "minecraft:iron_bars"
WHITE, RED, BLUE, GRAY = "minecraft:white_concrete", "minecraft:red_concrete", "minecraft:blue_concrete", "minecraft:gray_concrete"
SKY, ALU = "minecraft:light_blue_stained_glass", "immersiveengineering:sheetmetal_aluminum"
STRIP = S("simplylight:illuminant_panel", facing="down")
DOOR = "mcwdoors:metal_windowed_door"
WEATHER_LOOT = {"p19_terra_weather_station": table((3, [("paper", 5), ("map", 3), ("snowball", 4), ("glass_bottle", 3), ("string", 3)]),
                                                   (1, [("compass", 2), ("clock", 2), ("spyglass", 2), ("redstone", 4), ("copper_ingot", 4)]))}
STOP_LOOT = {"p19_terra_roadside_stop": table((3, [("bread", 5), ("baked_potato", 4), ("cookie", 4), ("iron_nugget", 4), ("coal", 3)]),
                                              (1, [("music_disc_blocks", 1), ("map", 3), ("bucket", 2), ("iron_ingot", 3), ("create:wrench", 1)]))}


# ---------------------------------------------------------------- polar weather station

def capsule(c, x1, z1, x2, z2, F, color):
    """Módulo com quinas chanfradas em planta e em corte, sobre pernas hidráulicas."""
    def cut(x, z):
        return min(x - x1, x2 - x) + min(z - z1, z2 - z)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if cut(x, z) < 2:
                continue
            e = x in (x1, x2) or z in (z1, z2) or cut(x, z) == 2 and min(x - x1, x2 - x) < 2 and min(z - z1, z2 - z) < 2
            out = "west" if x == x1 else "east" if x == x2 else "north" if z == z1 else "south"
            for v in range(0, 6):
                s = AIR
                if e:
                    s = color if v in (1, 4) else WHITE
                    if v in (2, 3):
                        a = (x - x1) if z in (z1, z2) else (z - z1)
                        s = SKY if a % 4 in (1, 2) and x1 + 1 < x < x2 - 1 or a % 4 in (1, 2) and z1 + 1 < z < z2 - 1 else WHITE
                    if v in (0, 5):
                        s = k.stair("minecraft:quartz_stairs", OPP[out], "top" if v == 0 else "bottom")
                elif v == 0:
                    s = "minecraft:birch_planks"
                elif v == 5:
                    s = WHITE
                k.put(c, x, F + v, z, s)
            if not e:
                k.put(c, x, F - 1, z, STEEL if min(x - x1, x2 - x) in (2, 3) or min(z - z1, z2 - z) == 2 else GRATE)
    for x in (x1 + 2, x2 - 2):
        for z in (z1 + 2, z2 - 2):
            k.fill(c, x, G + 1, z, x, F - 2, z, "create:metal_girder" if False else STEEL)
            disc(c, x, G + 1, z, 1, k.slab("minecraft:smooth_stone_slab"), keep=True), k.put(c, x, G + 1, z, STEEL)


@natural("p19_terra_weather_station", title="Posto meteorológico Vento Norte", category="ciência", function="Medição de vento, neve e radar meteorológico",
         era=3, biomes=COLD, placement=place("land", G, 44, 1, 48), loot=WEATHER_LOOT, validation="pendente",
         floors=[("Neve e abrigos", 4, 7, 5), ("Módulos sobre pernas", 8, 14, 9), ("Domo do radar", 17, 23, 18)],
         manual=["Os módulos ficam sobre pernas para a neve passar por baixo.", "A escada do módulo central sobe até o radar dentro do domo.",
                 "O balão está preso ao guincho e não voa. As antenas e o cata-vento são só de leitura visual."],
         recovery="Computadores, painéis solares e baterias saem com picareta. O balão rende lã branca.")
def weather_station():
    rng = random.Random(1882)
    c = canvas(51, 32, 49)
    g, F = G, G + 4
    ground(c, g, "minecraft:snow_block", seed=188, margin=6, patch=("minecraft:packed_ice", .84))
    cx, cz = 25, 17
    capsule(c, 4, 7, 12, 25, F, RED)
    capsule(c, 36, 13, 48, 21, F, BLUE)
    # --- central octagon
    def octo(x, z, r):
        return max(abs(x - cx), abs(z - cz)) <= r and abs(x - cx) + abs(z - cz) <= r * 1.43
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 8, cz + 9):
            if not octo(x, z, 7):
                continue
            e = not octo(x, z, 6)
            a = math.degrees(math.atan2(z - cz, x - cx)) % 45
            k.put(c, x, F - 1, z, STEEL if octo(x, z, 5) and not octo(x, z, 4) else GRATE) if octo(x, z, 6) else None
            for v in range(0, 7):
                k.put(c, x, F + v, z, (WHITE if v in (0, 6) else "minecraft:orange_concrete" if v in (1, 5) else SKY if 8 < a < 37 else WHITE) if e else
                      "minecraft:birch_planks" if v == 0 else WHITE if v == 6 else AIR)
    for x, z in ((21, 13), (29, 13), (21, 21), (29, 21)):
        k.fill(c, x, g + 1, z, x, F - 2, z, STEEL)
        disc(c, x, g + 1, z, 1, k.slab("minecraft:smooth_stone_slab"), keep=True), k.put(c, x, g + 1, z, STEEL)
    for a1, a2 in ((12, 18), (32, 36)):          # bellows between modules
        for x in range(a1, a2 + 1):
            inner = 12 < x < 18 or 32 < x < 36
            for b in range(-2, 3):
                for v in range(0, 5):
                    edge = abs(b) == 2 or v in (0, 4)
                    if inner:
                        k.put(c, x, F + v, cz + b, (GRAY if x % 2 else "minecraft:light_gray_concrete") if edge else AIR)
                    elif not edge:
                        k.put(c, x, F + v, cz + b, AIR)
            k.put(c, x, F, cz, "minecraft:birch_planks"), k.put(c, x, F, cz - 1, "minecraft:birch_planks"), k.put(c, x, F, cz + 1, "minecraft:birch_planks")
            k.protect(c, *[(x, F + v, cz + b) for b in (-1, 0, 1) for v in (1, 2)])
    # --- radome on a drum
    cylinder(c, cx, F + 6, F + 8, cz, 3.4, "minecraft:light_gray_concrete", AIR)
    R, ry = 5.2, F + 12
    for x in range(cx - 6, cx + 7):
        for y in range(ry - 6, ry + 7):
            for z in range(cz - 6, cz + 7):
                d = math.dist((x, y, z), (cx, ry, cz))
                if d > R + .3 or y < F + 9:
                    continue
                lon = math.degrees(math.atan2(z - cz, x - cx)) / 36 + ((y - ry + 6) // 3 % 2) * .5
                seam = (y - ry) % 3 == 0 or lon % 1 < .2
                k.put(c, x, y, z, ("minecraft:light_gray_concrete" if seam else WHITE) if d > R - .75 else "minecraft:birch_planks" if y == F + 9 else AIR)
    k.fill(c, cx - 2, F + 6, cz - 2, cx + 2, F + 6, cz + 2, WHITE)
    k.fill(c, cx, F + 1, cz - 4, cx, F + 10, cz - 4, AIR) if False else None
    k.fill(c, cx, F + 1, cz - 3, cx, F + 9, cz - 3, STEEL)
    ladder(c, cx, F + 1, F + 9, cz - 2, "south")
    k.put(c, cx + 1, F + 9, cz - 3, STEEL)
    k.fill(c, cx, F + 10, cz + 1, cx, F + 11, cz + 1, STEEL)             # radar on its pedestal
    for a in range(-2, 3):
        for b in range(-1, 3):
            if abs(a) + abs(b - .5) < 3:
                k.put(c, cx + a, F + 12 + b, cz + 1 + (0 if abs(a) < 2 else -1), "minecraft:smooth_quartz")
    k.put(c, cx, F + 12, cz, S("minecraft:lightning_rod", facing="north", powered=False, waterlogged=False))
    eq(c, cx - 3, F + 10, cz, "computercraft:computer_normal", facing="east", state="off")
    # --- living hub
    for x in range(cx - 1, cx + 2):
        k.put(c, x, F + 1, cz + 1, k.slab("minecraft:birch_slab", "top"))
    k.put(c, cx, F + 2, cz + 1, S("minecraft:candle", candles=2, lit=False, waterlogged=False)), k.put(c, cx + 1, F + 2, cz + 1, S("cluttered:book_open", facing="north", waterlogged=False))
    for x in range(cx - 1, cx + 2):
        k.put(c, x, F + 1, cz + 2, st("another_furniture:orange_sofa", facing="north", type="single"))
    for i, x in enumerate(range(cx - 4, cx + 5)):          # work bench under the north windows
        z = cz - 6
        if k.is_air(c, x, F + 1, z) and abs(x - cx) > 0:
            if i % 3 == 1:
                eq(c, x, F + 1, z, "computercraft:computer_normal", facing="south", state="off")
            else:
                k.put(c, x, F + 1, z, st("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
    for x in (cx - 3, cx + 3):
        k.put(c, x, F + 1, cz - 5, st("refurbished_furniture:birch_chair", facing="north", tucked=False))
    for x, z, f in ((cx - 5, cz + 3, "east"), (cx - 5, cz + 4, "east")):
        k.put(c, x, F + 1, z, st("candlelight:quartz_counter", facing=f)) if k.is_air(c, x, F + 1, z) else None
    k.put(c, cx + 5, F + 1, cz + 3, "minecraft:potted_spruce_sapling")
    k.put(c, cx - 5, F + 1, cz - 3, st("handcrafted:birch_shelf", facing="east")) if False else k.put(c, cx - 5, F + 1, cz - 3, "minecraft:bookshelf")
    k.put(c, cx + 5, F + 1, cz - 3, S("minecraft:cartography_table"))
    for x, z in ((cx - 4, cz - 3), (cx + 4, cz - 3), (cx - 3, cz + 4), (cx + 3, cz + 4)):
        k.put(c, x, F + 5, z, STRIP)
    # --- west module: hall, bunks, galley and bath
    for z in (14, 20):
        k.fill(c, 5, F + 1, z, 11, F + 4, z, WHITE)
        opening(c, 8, F + 1, z, "minecraft:birch_door", "north" if z == 14 else "south")
    room(c, 5, 8, 11, 13, F + 1, 4, "dorm", STRIP, [(8, 14)], 5, "birch", "red", loot="p19_terra_weather_station")
    room(c, 5, 21, 11, 24, F + 1, 4, "kitchen", STRIP, [(8, 20)], 6, "birch", "red")
    room(c, 5, 15, 11, 19, F + 1, 4, "locker", STRIP, [(8, 14), (8, 20), (12, 16), (12, 17), (12, 18)], 7, "birch", "red")
    # --- east module: forecasting and archive
    k.fill(c, 42, F + 1, 14, 42, F + 4, 20, WHITE), opening(c, 42, F + 1, 17, "minecraft:birch_door", "east")
    room(c, 37, 14, 41, 20, F + 1, 4, "lab", STRIP, [(42, 17), (36, 16), (36, 17), (36, 18)], 8, "birch", "blue")
    room(c, 43, 14, 47, 20, F + 1, 4, "office", STRIP, [(42, 17)], 9, "birch", "blue", loot="p19_terra_weather_station")
    # Front door, deck and stair.
    z = cz + 7
    k.fill(c, cx - 1, F, z + 1, cx + 2, F, z + 3, STEEL)
    for x in (cx - 1, cx + 2):
        k.fill(c, x, F + 1, z + 1, x, F + 1, z + 3, BARS), k.fill(c, x, g + 1, z + 3, x, F - 1, z + 3, STEEL)
    wide_door(c, cx, F + 1, z, DOOR, "north", 1, 0)
    k.fill(c, cx, F + 3, z, cx + 1, F + 3, z, SKY)
    flight(c, cx, g + 1, z + 7, "north", 4, "minecraft:polished_andesite_stairs", 1), flight(c, cx + 1, g + 1, z + 7, "north", 4, "minecraft:polished_andesite_stairs", 1)
    for i in range(4):
        for x in (cx - 1, cx + 2):
            k.fill(c, x, g + 1 + i, z + 7 - i, x, g + 2 + i, z + 7 - i, BARS)
    # Roof services.
    for x in (40, 43, 46):
        for zz in (15, 18):
            k.fill(c, x, F + 6, zz, x, F + 6, zz, STEEL)
            eq(c, x, F + 7, zz, "extended_industrialization:lv_solar_panel")
    for x, zz in ((8, 10), (8, 22)):
        k.fill(c, x, F + 6, zz, x, F + 7, zz, STEEL), k.put(c, x, F + 8, zz, "factory_blocks:exhaust")
    for i in range(2):
        eq(c, 38 + i * 2, g + 1, 17, "immersiveengineering:capacitor_lv"), k.fill(c, 38 + i * 2, g + 2, 17, 38 + i * 2, F - 2, 17, STEEL)
    # --- instrument mast
    mx, mz = 7, 35
    lattice(c, mx, mz, g + 1, g + 20, 3, STEEL, BARS, every=4)
    k.fill(c, mx, g + 21, mz, mx + 2, g + 21, mz + 2, STEEL), k.fill(c, mx, g, mz, mx + 2, g, mz + 2, GRAY)
    k.put(c, mx + 1, g + 22, mz + 1, STEEL), k.put(c, mx + 1, g + 23, mz + 1, st("supplementaries:wind_vane", wind_strength="0", waterlogged=False))
    for y, s in ((g + 8, 1), (g + 14, -1), (g + 20, 1)):
        for d in range(1, 5):
            k.put(c, mx + 1 + s * (d + 1), y, mz + 1, STEEL)
        tip = mx + 1 + s * 5
        k.put(c, tip, y + 1, mz + 1, BARS)
        for dx, dz in VEC.values():
            k.put(c, tip + dx, y + 1, mz + 1 + dz, k.slab("minecraft:red_nether_brick_slab") if False else S("minecraft:iron_trapdoor", facing="north", half="top", open=False, powered=False, waterlogged=False))
    for dx, dz in ((-5, -5), (7, -4), (6, 7)):
        line(c, (mx + 1 + dx, g + 1, mz + 1 + dz), (mx + 1 + (dx > 0) - (dx < 0), g + 17, mz + 1 + (dz > 0) - (dz < 0)), BARS, keep=True)
        k.put(c, mx + 1 + dx, g + 1, mz + 1 + dz, GRAY)
    # --- louvred screens on posts
    for x, z in ((17, 33), (17, 38)):
        for dx in (0, 1):
            k.put(c, x + dx, g + 1, z, "minecraft:birch_fence"), k.put(c, x + dx, g + 2, z, "minecraft:birch_fence")
            k.put(c, x + dx, g + 3, z, "minecraft:smooth_quartz")
            for f, q in (("south", 1), ("north", -1)):
                k.put(c, x + dx, g + 3, z + q, S("minecraft:birch_trapdoor", facing=f, half="bottom", open=True, powered=False, waterlogged=False))
            k.put(c, x + dx, g + 4, z, k.slab("minecraft:smooth_quartz_slab"))
        for dx, f in ((-1, "west"), (2, "east")):
            k.put(c, x + dx, g + 3, z, S("minecraft:birch_trapdoor", facing=f, half="bottom", open=True, powered=False, waterlogged=False))
        k.put(c, x, g + 1, z + 2, k.stair("minecraft:birch_stairs", "north"))
    # --- balloon house: domed drum with an open front, winch and tethered balloon
    bx, bz = 39, 34
    disc(c, bx, g, bz, 6, GRAY)
    cylinder(c, bx, g + 1, g + 5, bz, 5.4, WHITE, AIR, RED, 4)
    dome(c, bx, g + 6, bz, 5.4, 4, WHITE, RED, 8, AIR)
    k.fill(c, bx - 2, g + 1, bz + 3, bx + 2, g + 5, bz + 7, AIR)
    for s in (-1, 1):                            # sliding leaves parked on the outside
        k.fill(c, bx + s * 3, g + 1, bz + 5, bx + s * 4, g + 5, bz + 5, "minecraft:light_gray_concrete")
    k.fill(c, bx - 4, g + 6, bz + 5, bx + 4, g + 6, bz + 5, STEEL)
    for i, (x, z) in enumerate(((bx - 3, bz - 2), (bx - 2, bz - 3), (bx, bz - 4), (bx + 2, bz - 3), (bx + 3, bz - 2))):
        tube(c, (x, g + 1, z), (x, g + 3, z), .4, S("minecraft:oxidized_copper") if i % 2 else ALU)
    k.put(c, bx - 3, g + 1, bz + 1, S("minecraft:barrel", facing="up", open=False)), chest(c, bx + 3, g + 1, bz + 1, "p19_terra_weather_station", "west")
    k.put(c, bx, g + 1, bz, st("create:cogwheel", axis="y")) if False else None
    k.put(c, bx, g + 5, bz - 1, STRIP) if k.get(c, bx, g + 6, bz - 1) != AIR else None
    wx, wz = 28, 40
    disc(c, wx, g, wz, 2, GRAY), k.put(c, wx, g + 1, wz, STEEL), k.put(c, wx, g + 2, wz, st("create:shaft", axis="x"))
    for s in (-1, 1):
        k.fill(c, wx + s, g + 1, wz, wx + s, g + 2, wz, STEEL)
    k.fill(c, wx, g + 3, wz, wx, g + 13, wz, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, wx, g + 8, wz, "minecraft:orange_concrete")
    for x in range(-4, 5):
        for y in range(-4, 5):
            for z in range(-4, 5):
                if math.sqrt(x * x + (y * .85) ** 2 + z * z) <= 3.2:
                    k.put(c, wx + x, g + 17 + y, wz + z, "minecraft:white_wool" if y != -2 else "minecraft:light_gray_wool")
    # Flag line so nobody gets lost in a white-out.
    for i, (x, z) in enumerate(((25, 34), (22, 37), (31, 34), (34, 41), (13, 41), (45, 41), (44, 26), (15, 29))):
        if k.get(c, x, g, z) in ("minecraft:snow_block", "minecraft:packed_ice"):
            k.fill(c, x, g + 1, z, x, g + 2, z, "minecraft:birch_fence"), k.put(c, x, g + 3, z, RED if i % 2 else "minecraft:orange_wool")
    wash(c, rng, .06)
    tidy(c)
    k.finish(c)
    snow(c, 8, depth=3, chance=.85)
    for (x, y, z), v in list(c.blocks.items()):
        if v[0] == "minecraft:snow":
            below = k.get(c, x, y - 1, z)
            if not k.full_block(below) or abs(x - cx - .5) < 2 and cz + 7 < z < 34 or "wool" in below or y > g + 19 or below == GRAY:
                k.put(c, x, y, z, AIR)
    c.finished = True
    return c


# ---------------------------------------------------------------- roadside stop: garage, canopy, diner car and sign

@natural("p19_terra_roadside_stop", title="Parada Quilômetro Zero", category="serviços", function="Posto, lanchonete e oficina de beira de estrada", era=3,
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:sunflower_plains", "minecraft:savanna_plateau", "biomesoplenty:grassland", "biomesoplenty:lush_savanna",
                 "biomesoplenty:scrubland", "regions_unexplored:prairie", "regions_unexplored:grassland"],
         placement=place("land", G, 40, 1, 56), loot=STOP_LOOT, validation="pendente",
         floors=[("Pátio, oficina e lanchonete", 4, 9, 6), ("Coberturas e letreiro", 10, 25, 14)],
         manual=["As bombas são peças de cena e não guardam combustível.", "A oficina tem um carro no elevador e uma vaga livre. A lanchonete abre pelo degrau do meio."],
         recovery="Bancada, máquina de café e eletrodomésticos saem com picareta. Os veículos são blocos comuns.")
def roadside_stop():
    rng = random.Random(1955)
    c = canvas(63, 27, 53)
    g = G
    ground(c, g, "minecraft:grass_block", seed=55, margin=6, patch=("minecraft:coarse_dirt", .72))
    QUARTZ, BRICK = "minecraft:smooth_quartz", "minecraft:white_terracotta"
    for x in range(63):                          # road and lot
        for z in range(53):
            if (x, g, z) not in c.blocks:
                continue
            n = noise(5, x, z, 4)
            if 38 <= z <= 46:
                k.put(c, x, g, z, "minecraft:yellow_terracotta" if z == 42 and x % 6 < 3 else "minecraft:light_gray_concrete" if z in (38, 46) and n < .8 else
                      "minecraft:cyan_terracotta" if n > .66 else GRAY)
            elif 20 <= z < 38 and 9 + noise(8, 0, z, 3) * 3 < x < 57 - noise(9, 0, z, 3) * 3 or 17 <= z < 20 and 3 < x < 28 or 17 <= z < 20 and 42 < x < 49:
                k.put(c, x, g, z, "minecraft:andesite" if n > .74 else "minecraft:stone" if (x % 6 == 0 or z % 6 == 0) else "minecraft:light_gray_concrete")
    # --- garage: two barrel-roofed bays behind a stepped front, flat-roofed shop at the side
    x1, z1, z2 = 4, 6, 18
    for a, b in ((4, 12), (12, 20)):
        k.fill(c, a, g, z1, b, g, z2, "minecraft:polished_andesite")
        k.walls(c, a, g + 1, z1, b, g + 5, z2, BRICK), k.fill(c, a + 1, g + 1, z1 + 1, b - 1, g + 7, z2 - 1, AIR)
        vault(c, a, z1, b, z2, g + 6, "z", "jurassicreborn:corrugated_steel", 3, STEEL, 4, BRICK)
    k.fill(c, 12, g + 1, z1 + 1, 12, g + 5, z2 - 1, AIR)
    for z in (z1, 12, z2):
        k.fill(c, 12, g + 1, z, 12, g + 6, z, STEEL)
    for a in (4, 12):                            # front: open bays, roller boxes, stepped parapet
        k.fill(c, a + 2, g + 1, z2, a + 6, g + 4, z2, AIR), k.fill(c, a + 1, g + 5, z2, a + 7, g + 5, z2, "jurassicreborn:corrugated_steel")
        for i in range(9):
            h = g + 7 + (3 if 3 <= i <= 5 else 2 if 2 <= i <= 6 else 1 if 1 <= i <= 7 else 0)
            k.fill(c, a + i, g + 6, z2, a + i, h, z2, BRICK), k.put(c, a + i, h + 1, z2, k.slab("minecraft:smooth_quartz_slab"))
        k.fill(c, a + 2, g + 7, z2 + 1, a + 6, g + 8, z2 + 1, RED if a == 4 else "minecraft:light_blue_concrete")
        k.fill(c, a + 3, g + 3, z1, a + 5, g + 4, z1, "minecraft:light_gray_stained_glass")
    for z in (9, 14):
        k.fill(c, 4, g + 2, z, 4, g + 4, z + 1, "minecraft:light_gray_stained_glass")
    k.fill(c, 4, g + 1, z1, 4, g + 1, z2, RED), k.fill(c, 5, g + 1, z1, 19, g + 1, z1, RED)
    k.fill(c, 20, g, z1 + 2, 27, g, z2, "minecraft:polished_andesite")
    k.walls(c, 20, g + 1, z1 + 2, 27, g + 5, z2, BRICK), k.fill(c, 21, g + 1, z1 + 3, 26, g + 4, z2 - 1, AIR)
    k.fill(c, 20, g + 5, z1 + 2, 28, g + 5, z2 + 2, QUARTZ), k.ring(c, 20, g + 6, z1 + 2, 28, z2 + 2, k.slab("minecraft:smooth_quartz_slab"))
    k.fill(c, 20, g + 5, z2 + 2, 28, g + 5, z2 + 2, RED), k.fill(c, 28, g + 5, z1 + 2, 28, g + 5, z2 + 2, RED)
    k.fill(c, 21, g + 2, z2, 26, g + 4, z2, "minecraft:light_gray_stained_glass"), k.fill(c, 27, g + 2, 13, 27, g + 4, 17, "minecraft:light_gray_stained_glass")
    k.fill(c, 21, g + 1, 12, 26, g + 4, 12, BRICK)
    opening(c, 23, g + 1, z2, DOOR, "north"), opening(c, 20, g + 1, 15, "mcwdoors:metal_reinforced_door", "east"), opening(c, 25, g + 1, 12, "minecraft:oak_door", "north")
    room(c, 21, 13, 26, 17, g + 1, 4, "office", STRIP, [(23, z2), (20, 15), (25, 12)], 3, "oak", "red", loot="p19_terra_roadside_stop")
    room(c, 21, 9, 26, 11, g + 1, 4, "bathroom", STRIP, [(25, 12)], 4, "oak", "light_gray")
    k.car(c, 8, g + 1, 13, "south", "light_blue", rng, False)          # car up on the lift
    for x in (6, 10):
        k.fill(c, x, g + 1, 13, x, g + 5, 13, "minecraft:yellow_concrete"), k.put(c, x, g + 1, 12, k.slab("minecraft:smooth_stone_slab"))
        k.put(c, x + (1 if x == 6 else -1), g + 1, 13, STEEL)
    room(c, 13, z1 + 1, 19, 11, g + 1, 5, "workshop", STRIP, [(12, 9), (15, 12), (16, 12), (17, 12), (14, 12)], 5, "oak", "red")
    for x, z in ((5, 7), (6, 7), (7, 7)):
        eq(c, x, g + 1, z, "create:red_toolbox", facing="south") if x == 6 else k.put(c, x, g + 1, z, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 9, g + 1, 7, "minecraft:smithing_table"), k.put(c, 10, g + 1, 7, S("minecraft:anvil", facing="east"))
    k.put(c, 8, g + 7, 10, STRIP) if k.get(c, 8, g + 8, 10) != AIR else None
    # --- canopy: butterfly roof on raking struts, one island with two pumps
    ax, az = 25, 28
    for x in range(ax - 13, ax + 14):
        d = abs(x - ax)
        y = g + 6 + round(d * .32)
        for z in range(az - 5, az + 6):
            if d > 11 and abs(z - az) > 5 - (d - 11):
                continue
            edge = abs(z - az) == 5 or d >= 12
            k.put(c, x, y, z, RED if edge else QUARTZ)
            if edge:
                k.put(c, x, y + 1, z, k.slab("minecraft:smooth_quartz_slab"))
            elif d % 5 == 3 and abs(z - az) == 2:
                k.put(c, x, y - 1, z, STRIP)
    for x in range(ax - 8, ax + 9):
        for z in range(az - 1, az + 2):
            k.put(c, x, g + 1, z, k.slab("minecraft:smooth_stone_slab")) if abs(x - ax) < 8 or z == az else None
    for s in (-1, 1):
        line(c, (ax + s, g + 1, az), (ax + s * 6, g + 7, az), WHITE), line(c, (ax + s, g + 1, az + 0), (ax + s * 5, g + 6, az), WHITE)
        px = ax + s * 6                          # pump: cabinet, dial face, hose and globe
        k.put(c, px, g + 1, az, GRAY), k.put(c, px, g + 2, az, RED), k.put(c, px, g + 3, az, WHITE)
        k.put(c, px, g + 4, az, k.slab("minecraft:smooth_quartz_slab"))
        for f, q in (("south", 1), ("north", -1)):
            k.put(c, px, g + 3, az + q, S("minecraft:stone_button", face="wall", facing=f, powered=False)), k.put(c, px, g + 2, az + q, S("minecraft:tripwire_hook", facing=f, attached=False, powered=False))
    k.put(c, ax, g + 1, az, WHITE), k.put(c, ax, g + 2, az, S("minecraft:barrel", facing="up", open=False))
    # --- diner car
    dx1, dx2, dz1, dz2 = 33, 58, 8, 16
    f0 = g + 1
    for x in range(dx1, dx2 + 1):
        for z in range(dz1, dz2 + 1):
            e1, e2 = min(x - dx1, dx2 - x), min(z - dz1, dz2 - z)
            if e1 + e2 < 2:
                continue
            e = e1 == 0 or e2 == 0 or e1 + e2 == 2 and e1 < 2 and e2 < 2
            k.put(c, x, g, z, "minecraft:stone"), k.put(c, x, f0, z, STEEL if e else "minecraft:white_concrete" if (x + z) % 2 else "minecraft:black_concrete")
            for v in range(1, 5):
                k.put(c, x, f0 + v, z, AIR if not e else RED if v == 1 else ALU if v == 4 or (x - dx1) % 6 == 0 and e2 == 0 else "minecraft:light_blue_stained_glass")
            k.put(c, x, f0 + 5, z, k.slab("minecraft:smooth_quartz_slab") if e else ALU if e2 < 3 or e1 < 3 else AIR if False else ALU)
            if e1 > 1 and e2 > 2:
                k.put(c, x, f0 + 6, z, RED if z in (dz1 + 3, dz2 - 3) or e1 == 2 else ALU)
    k.fill(c, 52, f0 + 1, dz1 + 1, 52, f0 + 4, dz2 - 1, ALU)
    opening(c, 52, f0 + 1, 13, "minecraft:oak_door", "east")
    room(c, 53, dz1 + 1, 57, dz2 - 1, f0 + 1, 4, "bathroom", STRIP, [(52, 13)], 8, "oak", "red")
    y = f0 + 1
    for x in range(36, 51):                      # galley against the back wall
        i = x - 36
        if i in (2, 3):
            eq(c, x, y, 9, "candlelight:quartz_stove", facing="south", lit=False, open=False)
        elif i == 6:
            eq(c, x, y, 9, "refurbished_furniture:light_gray_kitchen_sink", facing="south")
        elif i in (10, 11):
            k.put(c, x, y, 9, WHITE), k.put(c, x, y + 1, 9, "minecraft:light_gray_concrete")
        else:
            k.put(c, x, y, 9, st("candlelight:quartz_counter", facing="south"))
            if i == 8:
                eq(c, x, y + 1, 9, "actuallyadditions:coffee_machine", facing="south")
            elif i in (0, 13):
                k.put(c, x, y + 1, 9, "minecraft:potted_dandelion" if i else S("minecraft:lantern", hanging=False, waterlogged=False))
        if 37 <= x <= 50:                        # counter and stools
            k.put(c, x, y, 11, st("candlelight:quartz_counter", facing="south"))
            if x % 2:
                k.put(c, x, y, 12, st("another_furniture:red_stool", low=False, waterlogged=False))
            if x % 5 == 0:
                k.put(c, x, y + 1, 11, S("minecraft:candle", candles=1, lit=False, waterlogged=False))
    for x in (35, 39, 48):                       # booths across the front windows
        if x + 2 < 52:
            for z in (14, 15):
                k.put(c, x, y, z, st("another_furniture:red_sofa", facing="east", type="single")), k.put(c, x + 2, y, z, st("another_furniture:red_sofa", facing="west", type="single"))
                k.put(c, x + 1, y, z, k.slab("minecraft:smooth_quartz_slab", "top"))
    k.put(c, 34, y, 12, "minecraft:jukebox")
    for x in (37, 42, 47):
        k.put(c, x, f0 + 4, 12, STRIP), k.put(c, x, f0 + 4, 10, STRIP)
    chest(c, 50, y, 10, "p19_terra_roadside_stop", "west")
    opening(c, 45, y, dz2, DOOR, "north")
    k.fill(c, 44, f0, dz2 + 1, 46, f0, dz2 + 1, k.stair("minecraft:smooth_quartz_stairs", "north"))
    k.fill(c, 44, f0 + 4, dz2 + 1, 46, f0 + 4, dz2 + 1, st("mcwroofs:red_striped_awning", facing="south", shape="straight"))
    for i, h in enumerate((1, 2, 3, 2, 1)):      # winged crest over the door
        k.fill(c, 43 + i, f0 + 6, dz2 - 2, 43 + i, f0 + 6 + h, dz2 - 2, "minecraft:yellow_concrete" if i == 2 else RED)
    # --- sign: two posts, a wheel and boards, facing both directions of the road
    sx, sz = 42, 34
    for z in (sz - 1, sz + 1):
        k.fill(c, sx, g + 1, z, sx, g + 14, z, STEEL)
    k.fill(c, sx, g, sz - 2, sx, g, sz + 2, "minecraft:polished_andesite")
    for y0, half, col in ((g + 6, 3, "minecraft:light_blue_concrete"), (g + 9, 4, "minecraft:yellow_concrete")):
        k.fill(c, sx, y0, sz - half, sx, y0 + 1, sz + half, col), k.fill(c, sx, y0 + 2, sz - half, sx, y0 + 2, sz + half, k.slab("minecraft:smooth_quartz_slab"))
    for a in range(-5, 6):
        for b in range(-5, 6):
            r = math.hypot(a, b)
            t = math.degrees(math.atan2(b, a)) % 72
            if r <= 4.6:
                star = r < 1.6 + 2.2 * abs(((t + 54) % 72) / 36 - 1)
                k.put(c, sx, g + 17 + b, sz + a, RED if r > 3.7 else "minecraft:yellow_concrete" if star else WHITE)
    # Lot life: vehicles, phone box, picnic corner, gas tank, bins, poles.
    k.car(c, 20, g, 32, "east", "orange", rng, False), k.car(c, 53, g, 21, "north", "white", rng, False)
    k.truck(c, 51, g, 31, "west", "blue", rng, "createdeco:red_shipping_container")
    for y0 in range(1, 4):
        for a, b in ((30, 18), (32, 18), (30, 16), (32, 16)):
            k.put(c, a, g + y0, b, RED)
        for a, b in ((31, 16), (30, 17), (32, 17)):
            k.put(c, a, g + y0, b, "minecraft:light_gray_stained_glass")
    k.fill(c, 30, g + 4, 16, 32, g + 4, 18, RED), k.fill(c, 30, g, 16, 32, g, 18, "minecraft:stone")
    k.put(c, 31, g + 2, 17, S("minecraft:stone_button", face="wall", facing="south", powered=False)), k.fill(c, 31, g + 1, 18, 31, g + 3, 18, AIR)
    tube(c, (35, g + 2, 4), (43, g + 2, 4), 1.3, WHITE), k.fill(c, 36, g + 1, 4, 36, g + 1, 4, STEEL), k.fill(c, 42, g + 1, 4, 42, g + 1, 4, STEEL)
    for x, z in ((5, 27), (5, 33)):
        k.fill(c, x, g + 1, z, x + 1, g + 1, z, k.slab("minecraft:oak_slab", "top"))
        k.bench(c, x, g + 1, z - 1, "south", 2, "oak"), k.bench(c, x, g + 1, z + 1, "north", 2, "oak")
    k.tree(c, 4, g + 1, 30, "acacia" if False else "oak", rng), k.tree(c, 58, g + 1, 5, "oak", rng)
    for x in (8, 30, 52):
        if (x, g, 49) in c.blocks:
            k.fill(c, x, g + 1, 49, x, g + 10, 49, S("minecraft:stripped_spruce_log", axis="y")), k.fill(c, x, g + 9, 47, x, g + 9, 51, "minecraft:spruce_fence")
    k.street_lamp(c, 12, g, 36, lit=False), k.street_lamp(c, 56, g, 36, lit=False)
    k.scatter_plants(c, 1, 1, 61, 51, rng, .12, ["minecraft:short_grass", "minecraft:short_grass", "minecraft:dead_bush", "minecraft:dandelion"], g + 1)
    wash(c, rng, .16)
    tidy(c)
    return c
