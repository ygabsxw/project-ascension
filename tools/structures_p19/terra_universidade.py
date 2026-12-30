"""Campus universitário em quatro peças: biblioteca circular, laboratórios em torres, auditório em leque e moradia em onda."""
from structures_p19.terra_util import *

BRICK, STONE, STONE_S, CONC = "minecraft:bricks", "minecraft:smooth_quartz", "minecraft:smooth_quartz_slab", "minecraft:light_gray_concrete"
COPPER, STEEL, SKY = "minecraft:waxed_oxidized_copper", "immersiveengineering:sheetmetal_steel", "minecraft:light_blue_stained_glass"
WOOD, DARK, BARS = "minecraft:spruce_planks", "minecraft:dark_oak_planks", "minecraft:iron_bars"
PANE, PAVE = "minecraft:light_blue_stained_glass_pane", "minecraft:polished_andesite"
STRIP = S("simplylight:illuminant_panel", facing="down")
GLASSDOOR = "mcwdoors:metal_windowed_door"
GATE = "ascension:p19_university_"
G = 4
LOOT = {
    "p19_university_library": table((3, [("book", 5), ("paper", 4), ("ink_sac", 3), ("map", 2), ("feather", 2)]), (1, [("compass", 2), ("spyglass", 1), ("clock", 2), ("name_tag", 1)])),
    "p19_university_labs": table((2, [("glass_bottle", 4), ("redstone", 3), ("quartz", 3), ("copper_ingot", 3), ("paper", 3)]),
                                 (2, [("create:electron_tube", 2), ("immersiveengineering:component_electronic", 2), ("computercraft:disk", 3), ("amethyst_shard", 2)])),
    "p19_university_home": table((3, [("bread", 4), ("apple", 3), ("paper", 3), ("leather", 2), ("string", 2), ("candle", 2)]), (1, [("music_disc_cat", 1), ("book", 4), ("lantern", 2)]))}
COMMON = dict(category="educacao", era=4, validation="pendente",
              recovery="Computadores, telas e bancadas do Create saem com picareta ou chave. Livros das estantes de bloco voltam como livros.")
LAWN = ["minecraft:short_grass", "minecraft:short_grass", "minecraft:dandelion", "minecraft:azure_bluet", "minecraft:oxeye_daisy", "minecraft:fern"]


def paved(c, cells, joint=5):
    """Piso de praça com juntas de tijolo; só entra onde há solo."""
    for x, z in cells:
        if (x, G, z) in c.blocks:
            n = noise(71, x, z, 3)
            k.put(c, x, G, z, BRICK if (x % joint == 0 or z % joint == 0) and n < .85 else PAVE if n < .8 else "minecraft:andesite")


def band_floor(c, x1, z1, x2, z2, y, floor=WOOD):
    k.fill(c, x1, y, z1, x2, y, z2, floor)


# ---------------------------------------------------------------- root: library, tower and square

@natural("p19_terra_university", title="Campus universitário", function="Biblioteca, laboratórios, auditório e moradia",
         biomes=["minecraft:plains", "minecraft:meadow", "minecraft:forest", "minecraft:birch_forest", "minecraft:sunflower_plains", "biomesoplenty:grassland",
                 "biomesoplenty:pasture", "regions_unexplored:prairie", "regions_unexplored:grassland"],
         placement=place("land", G, 80, 3, 112), loot=LOOT,
         pools={"p19_university_labs": [("p19_university_labs", 1)], "p19_university_hall": [("p19_university_hall", 1)], "p19_university_housing": [("p19_university_housing", 1)]},
         floors=[("Salão de leitura e praça", 4, 9, 6), ("Primeira galeria", 10, 15, 11), ("Segunda galeria", 16, 21, 17), ("Cúpula e campanário", 22, 40, 28)],
         manual=["Da praça saem três caminhos: laboratórios a oeste, auditório a leste e moradia ao norte.",
                 "A escada helicoidal da biblioteca fica no fundo do salão e serve às duas galerias.",
                 "O campanário tem escada até o sino. Os mostradores do relógio são pintados e não marcam hora."], **COMMON)
def library():
    rng = random.Random(1088)
    c = canvas(63, 43, 63)
    g = G
    ground(c, g, "minecraft:grass_block", seed=108, margin=6)
    cx, cz = 31, 18
    walk = {(x, z) for x in range(63) for z in range(63) if abs(x - 31) <= 3 and z > 30 or abs(z - 45) <= 2 or abs(x - 6) <= 1 and z < 46
            or math.hypot(x - 31, z - 45) < 9.4 or math.hypot(x - cx, z - cz) < 18.3 or 6 <= x <= 16 and abs(z - 18) <= 1}
    paved(c, walk)
    # --- drum: glass skin set behind a three-tier brick arcade, sixteen bays
    disc(c, cx, g, cz, 15.4, STONE)
    disc(c, cx, g, cz, 12.4, "minecraft:polished_diorite")
    disc(c, cx, g, cz, 9, WOOD), disc(c, cx, g, cz, 4.2, PAVE), disc(c, cx, g, cz, 3.2, COPPER, 2.4)
    for y in range(g + 1, g + 19):
        disc(c, cx, y, cz, 12.4, AIR)
    for x in range(cx - 16, cx + 17):
        for z in range(cz - 16, cz + 17):
            r = math.hypot(x - cx, z - cz)
            if not 12.5 < r <= 15.45:
                continue
            f = (math.degrees(math.atan2(z - cz, x - cx)) / 22.5) % 1 - .5     # -.5..5, zero in the middle of a bay
            for t in range(3):
                y0 = g + 6 * t
                arch = 3.2 + 1.9 * math.cos(min(1, abs(f) / .33) * math.pi / 2)
                for v in range(1, 7):
                    y = y0 + v
                    if v == 6:
                        s = STONE if r > 14.4 else BRICK if r > 13.4 else DARK
                    elif r <= 13.4:
                        s = STEEL if abs(f) > .4 else DARK if v == 1 else SKY
                    elif abs(f) > .33:
                        s = STONE if v == 4 and r > 14.4 else BRICK
                    else:
                        s = AIR if v <= arch else BRICK
                    k.put(c, x, y, z, s)
            if r > 13.4:
                k.put(c, x, g + 19, z, BRICK if abs(f) > .33 else k.slab(STONE_S))
    for t in (1, 2):                             # galleries
        y = g + 6 * t
        disc(c, cx, y, cz, 12.4, WOOD, 7.7)
        disc(c, cx, y, cz, 8.4, DARK, 7.7)
        disc(c, cx, y + 1, cz, 8.4, BARS, 7.7)
    disc(c, cx, g + 18, cz, 13, STONE, 10.6)
    dome(c, cx, g + 19, cz, 12, 9, SKY, COPPER, 16, AIR)
    disc(c, cx, g + 19, cz, 10.6, AIR), disc(c, cx, g + 18, cz, 10.6, AIR)
    disc(c, cx, g + 28, cz, 2.4, COPPER), cylinder(c, cx, g + 29, g + 30, cz, 1.4, COPPER, COPPER)
    k.put(c, cx, g + 31, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # Radial stacks: shelves between the bays, on every level; the south bays and the stair stay clear.
    for t in range(3):
        y = g + 6 * t
        for i in range(16):
            a = math.radians(i * 22.5)
            deg = i * 22.5
            if abs(deg - 270) < 30 or t == 0 and abs(deg - 90) < 40:
                continue
            for r in (10, 11, 12):
                x, z = round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
                k.fill(c, x, y + 1, z, x, y + (3 if t < 2 else 2), z, "minecraft:bookshelf")
                k.put(c, x, y + (4 if t < 2 else 3), z, k.slab("minecraft:dark_oak_slab"))
        for i in range(16):
            a = math.radians(i * 22.5 + 11.25)
            if t == 0 and abs(i * 22.5 + 11.25 - 90) < 40 or abs(i * 22.5 + 11.25 - 270) < 24:
                continue
            x, z = round(cx + math.cos(a) * 11.3), round(cz + math.sin(a) * 11.3)
            if k.is_air(c, x, y + 1, z) and i % 2 == 0:
                k.put(c, x, y + 1, z, st("mcwfurnitures:dark_oak_modern_desk", facing="north", connection="single"))
                k.put(c, x, y + 2, z, S("minecraft:candle", candles=2, lit=False, waterlogged=False))
        for i in range(8):
            a = math.radians(i * 45 + 22.5)
            k.put(c, round(cx + math.cos(a) * 9.8), y + (5 if t < 2 else 5), round(cz + math.sin(a) * 9.8), STRIP) if t < 2 else None
    # Reading room: four curved tables around the brass floor star.
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            r = math.hypot(x - cx, z - cz)
            q = math.degrees(math.atan2(z - cz, x - cx)) % 90
            if 5.4 < r <= 6.4 and 16 < q < 74:
                k.put(c, x, g + 1, z, k.slab("minecraft:dark_oak_slab", "top"))
                if (x + z) % 3 == 0:
                    k.put(c, x, g + 2, z, S("minecraft:candle", candles=1, lit=False, waterlogged=False) if x % 2 else S("cluttered:book_open", facing="north", waterlogged=False))
            elif 7.4 < r <= 8.2 and 18 < q < 72 and (x + z) % 2:
                k.put(c, x, g + 1, z, st("refurbished_furniture:dark_oak_chair", facing="west" if x - cx > abs(z - cz) else "east" if cx - x > abs(z - cz) else "north" if z > cz else "south", tucked=False))
    k.put(c, cx, g + 1, cz, STONE), k.put(c, cx, g + 2, cz, st("supplementaries:globe", facing="south"))
    sx, sz = cx, cz - 10                          # helical stair on the axis, opposite the door
    for y in range(g, g + 13):
        k.fill(c, sx - 1, y, sz - 1, sx + 1, y, sz + 1, AIR)
    spiral(c, sx, sz, g, g + 12, "minecraft:dark_oak_stairs", STEEL, WOOD)
    for t in (1, 2):
        for x in range(sx - 2, sx + 3):
            for z in range(sz - 2, sz + 3):
                if max(abs(x - sx), abs(z - sz)) == 2 and k.get(c, x, g + 6 * t, z) in (WOOD, DARK) and k.is_air(c, x, g + 6 * t + 1, z) and not (z == sz + 2 and t == 1 or x == sx + 2 and t == 2):
                    k.put(c, x, g + 6 * t + 1, z, BARS)
    # Doors in the south bay, desk beside them.
    k.fill(c, cx - 2, g + 1, cz + 12, cx + 2, g + 4, cz + 16, AIR)
    k.fill(c, cx - 2, g + 1, cz + 13, cx + 2, g + 4, cz + 13, SKY)
    wide_door(c, cx, g + 1, cz + 13, GLASSDOOR, "north", 1, 0)
    k.fill(c, cx - 1, g + 1, cz + 13, cx - 1, g + 4, cz + 13, STEEL), k.fill(c, cx + 2, g + 1, cz + 13, cx + 2, g + 4, cz + 13, STEEL)
    k.fill(c, cx - 3, g + 5, cz + 15, cx + 3, g + 5, cz + 17, STONE)
    for x in (cx - 3, cx + 3):
        k.fill(c, x, g + 1, cz + 17, x, g + 4, cz + 17, STONE)
    for x in range(cx - 6, cx - 3):
        k.put(c, x, g + 1, cz + 9, st("mcwfurnitures:dark_oak_modern_desk", facing="north", connection="single"))
    eq(c, cx - 5, g + 2, cz + 9, "computercraft:computer_normal", facing="north", state="off")
    k.put(c, cx - 5, g + 1, cz + 10, st("refurbished_furniture:dark_oak_chair", facing="north", tucked=False))
    for t, a in ((0, 0.2), (1, 3.34), (2, 1.77)):
        x, z = round(cx + math.cos(a) * 11.3), round(cz + math.sin(a) * 11.3)
        chest(c, x, g + 6 * t + 1, z, "p19_university_library", "west" if t == 0 else "east" if t == 1 else "north")

    # --- campanile
    tx, tz, H = 50, 34, g + 24
    k.fill(c, tx - 3, g, tz - 3, tx + 3, g, tz + 3, PAVE)
    for y in range(g + 1, H + 7):
        for x in range(tx - 2, tx + 3):
            for z in range(tz - 2, tz + 3):
                ax, az = abs(x - tx), abs(z - tz)
                if max(ax, az) < 2:
                    k.put(c, x, y, z, AIR)
                    continue
                corner = ax == 2 and az == 2
                belfry = H < y < H + 6
                s = BRICK
                if corner or y % 8 == 4:
                    s = STONE if y % 8 == 4 else BRICK
                if min(ax, az) == 0 and not belfry and y % 8 in (6, 7, 0, 1) and y < H - 5:
                    s = PANE
                if belfry and not corner:
                    s = AIR if y > H + 1 and y < H + 5 or min(ax, az) == 0 and y != H + 1 and y < H + 5 else BRICK if y != H + 1 else "minecraft:brick_wall"
                k.put(c, x, y, z, s)
    for d in H4:                                 # painted clock faces
        dx, dz = VEC[d]
        for a in range(-2, 3):
            for b in range(-2, 3):
                if abs(a) + abs(b) < 4:
                    k.put(c, tx + dx * 2 + (a if dz else 0), H - 4 + b, tz + dz * 2 + (a if dx else 0), "minecraft:black_concrete" if (a, b) in ((0, 0), (0, 1), (0, 2), (1, 0)) else STONE)
        for a in range(-3, 4):
            k.put(c, tx + dx * 3 + (a if dz else 0), H, tz + dz * 3 + (a if dx else 0), k.stair("minecraft:quartz_stairs", OPP[d], "top"))
    k.fill(c, tx - 2, H, tz - 2, tx + 2, H, tz + 2, STONE)
    for i, r in enumerate((3, 2, 2, 1, 1, 0, 0)):
        k.fill(c, tx - r, H + 7 + i, tz - r, tx + r, H + 7 + i, tz + r, COPPER)
    k.fill(c, tx - 1, g + 1, tz - 1, tx + 1, H, tz + 1, AIR)
    spiral(c, tx, tz, g, H, "minecraft:brick_stairs", STEEL, STONE)
    k.put(c, tx, H + 6, tz, S("minecraft:bell", attachment="ceiling", facing="north", powered=False)), k.fill(c, tx, H + 1, tz, tx, H + 2, tz, AIR)
    opening(c, tx - 2, g + 1, tz, "minecraft:dark_oak_door", "east")

    # --- square: armillary on a stepped plinth, hedged lawns, benches, lamps
    disc(c, 31, g, 45, 4.4, STONE), disc(c, 31, g + 1, 45, 3.2, k.slab(STONE_S)), disc(c, 31, g + 1, 45, 1.6, STONE)
    k.put(c, 31, g + 2, 45, STONE)
    for i in range(24):
        a = i * math.tau / 24
        k.put(c, 31 + round(math.cos(a) * 3), g + 6 + round(math.sin(a) * 3), 45, COPPER)
        k.put(c, 31, g + 6 + round(math.sin(a) * 3), 45 + round(math.cos(a) * 3), COPPER)
    k.fill(c, 31, g + 3, 45, 31, g + 9, 45, BARS)
    k.put(c, 31, g + 6, 45, STONE)
    for x1, z1, x2, z2 in ((10, 50, 24, 58), (38, 50, 52, 58), (10, 34, 24, 40)):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if (x in (x1, x2) or z in (z1, z2)) and k.get(c, x, g, z) == "minecraft:grass_block" and not (x1 + 6 <= x <= x1 + 8):
                    k.put(c, x, g + 1, z, k.leaves("minecraft:spruce_leaves"))
        k.tree(c, x1 + 3, g + 1, (z1 + z2) // 2, "birch", rng), k.tree(c, x2 - 3, g + 1, (z1 + z2) // 2, "oak", rng)
    for x, z, f in ((25, 41, "south"), (36, 41, "south"), (25, 50, "north"), (36, 50, "north")):
        k.bench(c, x, g + 1, z, f, 2, "dark_oak")
    for x, z in ((26, 56), (36, 56), (16, 42), (46, 48), (9, 26), (9, 8), (56, 42)):
        if (x, g, z) in c.blocks:
            k.street_lamp(c, x, g, z, lit=False)
    socket(c, 0, g + 1, 45, "west", GATE + "labs", pool="ascension:p19_university_labs")
    socket(c, 62, g + 1, 45, "east", GATE + "hall", pool="ascension:p19_university_hall")
    socket(c, 6, g + 1, 0, "north", GATE + "housing", pool="ascension:p19_university_housing")
    k.scatter_plants(c, 1, 1, 61, 61, rng, .1, LAWN, g + 1)
    wash(c, rng, .12)
    tidy(c)
    return c


# ---------------------------------------------------------------- laboratories: three glass-cornered towers around a stair

@piece("p19_university_labs", title="Laboratórios do campus", function="Três torres de laboratório em torno de uma escada, com estufa", biomes=(), loot={},
       floors=[("Térreo", 4, 9, 6), ("Primeiro andar", 10, 15, 11), ("Segundo andar", 16, 21, 17), ("Cobertura", 22, 33, 24)],
       manual=["As torres de tijolo levam dutos e reservatórios; as salas ficam livres de coluna.", "A estufa ao sul abre pelo lado do caminho."], **COMMON)
def labs():
    rng = random.Random(1957)
    c = canvas(49, 36, 55)
    g, fh, n = G, 6, 3
    ground(c, g, "minecraft:grass_block", seed=195, margin=6)
    cx, cz = 24, 23
    paved(c, {(x, z) for x in range(49) for z in range(55) if abs(z - 45) <= 2 and x > 20 or abs(x - cx) <= 2 and 27 < z < 48})
    towers = [(5, 19, "west", ("lab", "classroom", "lab")), (16, 4, "north", ("server", "lab", "office")), (31, 17, "east", ("workshop", "lab", "classroom"))]
    top = g + fh * n
    # Core: brick, open well with the helical stair.
    x1, z1, x2, z2 = cx - 4, cz - 4, cx + 4, cz + 4
    k.walls(c, x1, g, z1, x2, top + 5, z2, BRICK)
    k.fill(c, x1 + 1, g, z1 + 1, x2 - 1, top + 4, z2 - 1, AIR)
    for f in range(n + 1):
        k.fill(c, x1 + 1, g + f * fh, z1 + 1, x2 - 1, g + f * fh, z2 - 1, PAVE)
        if f:
            k.walls(c, x1, g + f * fh, z1, x2, g + f * fh, z2, CONC)
    k.fill(c, x1 - 1, top + 5, z1 - 1, x2 + 1, top + 5, z2 + 1, CONC)
    k.fill(c, x1 + 1, top + 6, z1 + 1, x2 - 1, top + 6, z2 - 1, SKY)
    for i, (x0, z0, side, kinds) in enumerate(towers):
        X2, Z2 = x0 + 12, z0 + 12
        tcx, tcz = x0 + 6, z0 + 6
        k.fill(c, x0, g - 1, z0, X2, g - 1, Z2, CONC)
        for f in range(n):
            y = g + f * fh
            k.fill(c, x0, y, z0, X2, y, Z2, CONC), k.fill(c, x0 + 1, y, z0 + 1, X2 - 1, y, Z2 - 1, WOOD if kinds[f] in ("classroom", "office") else "minecraft:polished_diorite")
            for x in range(x0, X2 + 1):
                for z in range(z0, Z2 + 1):
                    e = x in (x0, X2) or z in (z0, Z2)
                    a = min(abs(x - tcx), abs(z - tcz))
                    for v in range(1, fh):
                        if not e:
                            k.put(c, x, y + v, z, AIR)
                        else:        # brick spandrel in the middle, glass wrapped around the corners
                            k.put(c, x, y + v, z, STEEL if a == 3 else BRICK if a < 3 or v == 1 else CONC if v == fh - 1 else SKY)
        k.fill(c, x0, top, z0, X2, top, Z2, CONC), k.fill(c, x0 + 1, top, z0 + 1, X2 - 1, top, Z2 - 1, "minecraft:andesite")
        k.ring(c, x0, top + 1, z0, X2, Z2, k.slab("immersiveengineering:slab_concrete"))
        # Service towers on the free faces, tall and blind, with a slot of light and an exhaust.
        for d in H4:
            if d == OPP[side]:
                continue
            dx, dz = VEC[d]
            px, pz = tcx + dx * 7, tcz + dz * 7
            ox, oz = (0, 2) if dx else (2, 0)
            ht = top + (8 if d == side else 5)
            ex, ez = px + dx * 2, pz + dz * 2
            k.fill(c, min(px, ex) - ox, g, min(pz, ez) - oz, max(px, ex) + ox, ht, max(pz, ez) + oz, BRICK)
            k.fill(c, px, g + 1, pz, px + dx, ht - 1, pz + dz, STEEL)
            k.fill(c, ex, g + 3, ez, ex, ht - 2, ez, "minecraft:gray_stained_glass")
            k.fill(c, min(px, ex) - ox, ht, min(pz, ez) - oz, max(px, ex) + ox, ht, max(pz, ez) + oz, k.slab(STONE_S))
            k.put(c, px, ht, pz, "factory_blocks:fan"), k.put(c, px, ht + 1, pz, "factory_blocks:exhaust")
        # Bridge between room and core on every floor.
        dx, dz = VEC[OPP[side]]
        for f in range(n):
            y = g + f * fh
            p, q = tcx + dx * 6, tcz + dz * 6
            while not (x1 < p < x2 and z1 < q < z2):
                for s in (-1, 0, 1):
                    a, b = p + (s if dz else 0), q + (s if dx else 0)
                    k.put(c, a, y, b, PAVE)
                    k.fill(c, a, y + 1, b, a, y + 3, b, AIR), k.put(c, a, y + 4, b, CONC)
                    k.protect(c, (a, y + 1, b), (a, y + 2, b))
                for s in (-2, 2):
                    a, b = p + (s if dz else 0), q + (s if dx else 0)
                    if k.is_air(c, a, y + 1, b) or (a, y + 1, b) not in c.blocks:
                        k.put(c, a, y, b, CONC), k.fill(c, a, y + 1, b, a, y + 3, b, SKY), k.put(c, a, y + 4, b, CONC)
                p, q = p + dx, q + dz
            door = (tcx + dx * 6, tcz + dz * 6)
            kind = kinds[f]
            room(c, x0 + 1, z0 + 1, X2 - 1, Z2 - 1, y + 1, fh - 1, kind, STRIP, [door, (door[0] + (1 if dz else 0), door[1] + (1 if dx else 0)), (door[0] - (1 if dz else 0), door[1] - (1 if dx else 0))],
                 i * 5 + f, "birch", "cyan", loot="p19_university_labs" if (i + f) % 3 == 1 else None)
            if kind in ("lab", "workshop"):      # island bench, the rooms are wide
                for a in range(-2, 3):
                    if k.is_air(c, tcx + a, y + 1, tcz):
                        k.put(c, tcx + a, y + 1, tcz, STEEL if abs(a) == 2 else k.slab(STONE_S, "top"))
                        if a == 0 and k.is_air(c, tcx, y + 2, tcz):
                            eq(c, tcx, y + 2, tcz, "computercraft:computer_normal", facing="south", state="off")
                        if a in (-1, 1) and k.is_air(c, tcx + a, y + 2, tcz):
                            k.put(c, tcx + a, y + 2, tcz, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False) if kind == "lab" else st("create:cogwheel", axis="y"))
            if kind == "lab":                    # second bench: terminal, glassware and stools
                bz = tcz + 3
                for a in range(-3, 4):
                    if k.is_air(c, tcx + a, y + 1, bz):
                        k.put(c, tcx + a, y + 1, bz, STEEL if abs(a) in (0, 3) else k.slab(STONE_S, "top"))
                        if a == 0:
                            eq(c, tcx, y + 2, bz, "computercraft:computer_normal", facing="north", state="off")
                        elif a in (-2, 2):
                            k.put(c, tcx + a, y + 2, bz, "minecraft:flower_pot" if a < 0 else S("minecraft:candle", candles=3, lit=False, waterlogged=False))
                    if a % 2 and k.is_air(c, tcx + a, y + 1, bz - 1):
                        k.put(c, tcx + a, y + 1, bz - 1, st("another_furniture:light_gray_stool", low=False, waterlogged=False))
    for y in range(g, top + 1):
        k.fill(c, cx - 1, y, cz - 1, cx + 1, y, cz + 1, AIR)
    spiral(c, cx, cz, g, top, "minecraft:polished_andesite_stairs", STEEL, PAVE)
    for f in range(1, n + 1):
        i = f * fh % 8
        dx, dz, _ = RING8[i]
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                if max(abs(x - cx), abs(z - cz)) == 2 and not (abs(x - cx - dx) + abs(z - cz - dz) <= 1):
                    k.put(c, x, g + f * fh + 1, z, BARS, keep=True)
    # Main door south under a canopy.
    wide_door(c, cx, g + 1, z2, GLASSDOOR, "north", 1, 0)
    k.fill(c, cx - 2, g + 4, z2 + 1, cx + 3, g + 4, z2 + 4, CONC)
    for x in (cx - 2, cx + 3):
        k.fill(c, x, g + 1, z2 + 4, x, g + 3, z2 + 4, STEEL)
    for f in range(n):
        k.fill(c, cx - 2, g + f * fh + 2, z2, cx - 2, g + f * fh + 4, z2, SKY), k.fill(c, cx + 3, g + f * fh + 2, z2, cx + 3, g + f * fh + 4, z2, SKY)
        k.put(c, cx + 3, g + f * fh + 5, cz + 3, STRIP), k.put(c, cx - 3, g + f * fh + 5, cz - 3, STRIP)
        k.put(c, cx + 3, g + f * fh + 1, cz + 3, "minecraft:potted_fern")
    # Greenhouse: a glass vault with two beds.
    a1, b1, a2, b2 = 5, 37, 15, 50
    k.fill(c, a1, g, b1, a2, g, b2, BRICK)
    vault(c, a1, b1, a2, b2, g + 1, "z", "minecraft:glass", 6, STEEL, 4, "minecraft:glass")
    for x in (a1, a2):
        k.fill(c, x, g + 1, b1, x, g + 1, b2, BRICK)
    k.fill(c, a1 + 1, g, b1 + 1, a2 - 1, g, b2 - 1, "minecraft:gravel")
    for x in (7, 8, 12, 13):
        for z in range(b1 + 2, b2 - 1):
            k.put(c, x, g, z, "minecraft:grass_block")
            k.put(c, x, g + 1, z, rng.choice(["minecraft:fern", "minecraft:allium", "minecraft:cornflower", "minecraft:azure_bluet", "minecraft:oxeye_daisy"]))
    k.fill(c, 10, g + 1, b1, 10, g + 4, b1, STEEL), k.fill(c, 10, g + 1, b2, 10, g + 4, b2, AIR)
    opening(c, 10, g + 1, b2, GLASSDOOR, "north"), k.fill(c, 10, g + 3, b2, 10, g + 4, b2, "minecraft:glass")
    paved(c, {(x, z) for x in range(9, 23) for z in range(51, 54)} | {(x, z) for x in range(20, 23) for z in range(45, 54)})
    for x, z, t in ((40, 38, "birch"), (43, 10, "oak"), (8, 10, "birch"), (34, 40, "birch"), (30, 51, "oak")):
        k.tree(c, x, g + 1, z, t, rng)
    k.street_lamp(c, 29, g, 42, lit=False), k.street_lamp(c, 18, g, 48, lit=False)
    socket(c, 48, g + 1, 45, "east", name=GATE + "labs")
    k.scatter_plants(c, 1, 1, 47, 53, rng, .14, LAWN, g + 1)
    wash(c, rng, .12)
    tidy(c)
    return c


# ---------------------------------------------------------------- auditorium: a fan whose rake is the facade

@piece("p19_university_hall", title="Auditório do campus", function="Sala de conferências em leque com saguão sob a plateia", biomes=(), loot={},
       floors=[("Palco, saguão e corredores", 4, 9, 6), ("Plateia", 10, 17, 13), ("Cobertura", 18, 25, 20)],
       manual=["O saguão fica sob a plateia. Os corredores laterais levam à frente do palco; o corredor central sobe até a última fila."], **COMMON)
def auditorium():
    rng = random.Random(1927)
    c = canvas(55, 28, 55)
    g = G
    ground(c, g, "minecraft:grass_block", seed=91, margin=6)
    cx, cz = 29, 6                                # apex of the fan, behind the stage
    R1, R2 = 13, 38
    def polar(x, z):
        return math.hypot(x - cx, z - cz), math.degrees(math.atan2(x - cx, z - cz))      # zero looks south
    def rake(r):
        return max(0, min(9, int((r - 17) // 2) + 1)) if r >= 17 else 0
    paved(c, {(x, z) for x in range(55) for z in range(55) if abs(z - 45) <= 2 and x < 32 or polar(x, z)[0] < 43 and polar(x, z)[0] > 35 and abs(polar(x, z)[1]) < 34})
    half = 35
    cells = {(x, z): polar(x, z) for x in range(1, 54) for z in range(1, 54)}
    fan = {p for p, (r, a) in cells.items() if R1 - 1 < r <= R2 and abs(a) <= half}
    def roof(r):
        return g + 13 + round((r - R1) * .17)
    for (x, z) in fan:
        r, a = cells[x, z]
        out = any((x + dx, z + dz) not in fan for dx, dz in VEC.values())
        rib = any(abs(r * math.sin(math.radians(a - b))) < .62 for b in (-24, -12, 0, 12, 24))
        top = roof(r)
        k.put(c, x, g - 1, z, CONC), k.put(c, x, g, z, WOOD if r < 30 else "minecraft:polished_diorite")
        k.fill(c, x, g + 1, z, x, top - 1, z, AIR)
        k.put(c, x, top, z, STONE if out else COPPER)
        k.put(c, x, top - 1, z, DARK) if not out else None
        if rib and not out:
            k.put(c, x, top + 1, z, k.slab(STONE_S))
        if out:
            back = r > R2 - 1.2
            for y in range(g + 1, top):
                v = y - g
                s = BRICK if v < 9 and not back else STONE if v >= top - g - 1 else BRICK
                if back:             # glazed foyer below, blank rake box above
                    s = AIR if v < 1 else (SKY if v < 6 else STONE if v in (6, 7) else WOOD if int(a * r / 40) % 2 else DARK)
                k.put(c, x, y, z, s)
    # Side fins: blades of brick along both radial walls.
    for s in (-1, 1):
        for r in range(R1 + 2, R2 + 1, 4):
            for e in (1, 2):
                a = math.radians(s * (half + 57.3 * e / r))
                x, z = round(cx + math.sin(a) * r), round(cz + math.cos(a) * r)
                k.fill(c, x, g, z, x, roof(r) - (0 if e == 1 else 2), z, STONE if e == 2 else BRICK)
    # Rake: rows two deep, one step up, timber fronts; hollow over the foyer.
    for (x, z) in fan:
        r, a = cells[x, z]
        if any((x + dx, z + dz) not in fan for dx, dz in VEC.values()):
            continue
        h = rake(r)
        aisle = abs(a) > 26
        if h and not aisle and r < R2 - 1:
            k.put(c, x, g + h, z, WOOD)
            low = g + h - 1 if h > 5 else g
            k.fill(c, x, low if h > 5 else g + 1, z, x, g + h - 1, z, DARK)
            row = int(r - 17) % 2
            if abs(x - cx) <= 1:
                k.put(c, x, g + h, z, k.stair("minecraft:spruce_stairs", "south")) if row == 0 else None
            elif row == 1 and abs(a) < 24.5 and r < R2 - 2:
                k.put(c, x, g + h + 1, z, st("another_furniture:red_sofa", facing="north", type="single"))
    for (x, z) in fan:                           # panelled walls between rake and side aisles
        r, a = cells[x, z]
        if 24.6 < abs(a) <= 26.6 and 17 <= r < R2 - 1:
            h = rake(r)
            k.fill(c, x, g + 1, z, x, g + h + 1, z, DARK if int(r) % 3 else WOOD)
            if abs(a) < 25.4 and h:
                k.put(c, x, g + h + 1, z, BARS)
    # Foyer under the last rows, r 27 to 37: bar, seats, pictures; open to both side aisles.
    for (x, z) in fan:
        r, a = cells[x, z]
        if 26.9 < r <= 28.6 and abs(a) <= 24:
            k.fill(c, x, g + 1, z, x, g + rake(r) - 1, z, WOOD if int(a) % 5 else DARK)
        elif r > 28.6 and abs(a) < 26.6 and r < R2 - 1:
            k.fill(c, x, g + 1, z, x, g + min(5, rake(r) - 2), z, AIR)
            if 24.6 < abs(a) and (int(r) in (30, 31, 32, 33)):
                k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
    for a in (-18, -9, 9, 18):
        x, z = round(cx + math.sin(math.radians(a)) * 34), round(cz + math.cos(math.radians(a)) * 34)
        k.fill(c, x, g + 1, z, x, g + 5, z, STONE)
    for dx in (-3, -2, -1, 0, 1, 2, 3):          # bar on the back wall of the foyer
        k.put(c, cx + dx, g + 1, cz + 30, k.slab(STONE_S, "top") if dx % 2 else DARK)
    k.put(c, cx + 1, g + 2, cz + 30, "minecraft:potted_fern"), k.put(c, cx - 2, g + 2, cz + 30, S("minecraft:candle", candles=2, lit=False, waterlogged=False))
    eq(c, cx - 1, g + 2, cz + 30, "actuallyadditions:coffee_machine", facing="south")
    for a in (-21, -14, 14, 21):
        x, z = round(cx + math.sin(math.radians(a)) * 31), round(cz + math.cos(math.radians(a)) * 31)
        if k.is_air(c, x, g + 1, z):
            k.put(c, x, g + 1, z, st("another_furniture:red_sofa", facing="south", type="single"))
        k.put(c, x, g + 5, z, STRIP) if k.is_air(c, x, g + 5, z) else None
    chest(c, cx + 3, g + 1, cz + 29, "p19_university_library", "south") if k.is_air(c, cx + 3, g + 1, cz + 29) else chest(c, cx + 6, g + 1, cz + 31, "p19_university_library", "south")
    z = cz + 38
    for d in (0, 1):
        while (cx + d, z) not in fan:
            z -= 1
    k.fill(c, cx - 1, g + 1, z - 1, cx + 2, g + 4, z + 1, AIR), k.fill(c, cx - 1, g + 1, z, cx + 2, g + 4, z, SKY)
    wide_door(c, cx, g + 1, z, GLASSDOOR, "north", 1, 0)
    k.fill(c, cx - 3, g + 6, z + 1, cx + 4, g + 6, z + 3, STONE)
    # --- stage house: taller box around the apex, raised stage, screen, wings and back rooms
    x1, x2, z1, z2 = cx - 11, cx + 11, 5, 17
    k.fill(c, x1, g - 1, z1, x2, g, z2, CONC)
    top = g + 19
    k.walls(c, x1, g + 1, z1, x2, top, z2, BRICK)
    k.fill(c, x1 + 1, g + 1, z1 + 1, x2 - 1, top - 1, z2 - 1, AIR)
    k.fill(c, x1, top, z1, x2, top, z2, CONC), k.ring(c, x1, top + 1, z1, x2, z2, k.slab(STONE_S))
    for x in range(x1, x2 + 1, 4):               # stone ribs outside
        k.fill(c, x, g, z1 - 1, x, top - 2, z1 - 1, STONE)
    for zz in range(z1 + 2, z2, 4):
        k.fill(c, x1 - 1, g, zz, x1 - 1, top - 2, zz, STONE), k.fill(c, x2 + 1, g, zz, x2 + 1, top - 2, zz, STONE)
    k.fill(c, cx - 7, g + 1, z2, cx + 7, g + 9, z2, AIR)          # proscenium
    k.fill(c, cx - 8, g + 10, z2, cx + 8, g + 10, z2, COPPER)
    for x in (cx - 8, cx + 8):
        k.fill(c, x, g + 1, z2, x, g + 10, z2, COPPER)
    for (x, zz), (r, a) in cells.items():        # open the fan's inner wall in front of the stage
        if z2 < zz < z2 + 4 and abs(x - cx) <= 7 and (x, zz) in fan:
            k.fill(c, x, g + 1, zz, x, g + 10, zz, AIR)
            k.put(c, x, g, zz, WOOD)
    k.fill(c, x1 + 1, g + 1, z1 + 5, x2 - 1, g + 1, z2, DARK)
    k.fill(c, cx - 7, g + 1, z2 + 1, cx + 7, g + 1, z2 + 1, k.stair("minecraft:dark_oak_stairs", "north"))
    k.fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z1 + 4, WOOD)
    k.fill(c, x1 + 1, g + 1, z1 + 5, x2 - 1, g + 11, z1 + 5, "minecraft:red_wool")          # backdrop
    k.fill(c, cx - 4, g + 4, z1 + 5, cx + 4, g + 8, z1 + 5, STONE)                          # screen, clean
    for x in (x1 + 2, x2 - 2):
        k.fill(c, x, g + 1, z1 + 5, x, g + 3, z1 + 5, AIR)
        k.put(c, x, g + 1, z1 + 5, k.stair("minecraft:dark_oak_stairs", "south"))
        k.protect(c, (x, g + 1, z1 + 4), (x, g + 2, z1 + 4), (x, g + 2, z1 + 5), (x, g + 3, z1 + 5))
    for s in (-1, 1):
        for i in range(3):
            k.fill(c, cx + s * (8 + i % 2), g + 2, z1 + 7 + i * 2, cx + s * (8 + i % 2), g + 9, z1 + 7 + i * 2, "minecraft:red_wool")
    for zz in (z1 + 7, z1 + 10):                 # lighting battens
        k.fill(c, x1 + 1, g + 12, zz, x2 - 1, g + 12, zz, STEEL)
        for x in range(cx - 6, cx + 7, 4):
            k.put(c, x, g + 11, zz, S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))
    k.fill(c, cx - 5, g + 2, z1 + 10, cx - 4, g + 2, z1 + 10, DARK), k.put(c, cx - 5, g + 2, z1 + 10, S("minecraft:lectern", facing="south", has_book=False, powered=False))
    k.put(c, cx - 4, g + 2, z1 + 10, AIR)
    for x in (cx + 1, cx + 3, cx + 5):
        k.put(c, x, g + 2, z1 + 9, st("refurbished_furniture:dark_oak_chair", facing="south", tucked=False))
    k.fill(c, x1 + 1, g + 5, z1 + 1, x2 - 1, g + 5, z1 + 4, WOOD)
    k.fill(c, x1 - 1, g + 7, z1 - 1, x2 + 1, top + 1, z1 + 4, AIR)          # back rooms drop to one storey behind the fly tower
    k.fill(c, x1, g + 6, z1, x2, g + 6, z1 + 4, COPPER), k.ring(c, x1, g + 7, z1, x2, z1 + 4, k.slab(STONE_S))
    k.fill(c, x1, g + 7, z1 + 5, x2, top, z1 + 5, BRICK), k.fill(c, x1, top + 1, z1 + 5, x2, top + 1, z1 + 5, k.slab(STONE_S))
    k.fill(c, x1 + 1, g + 7, z1 + 6, x2 - 1, g + 11, z1 + 6, "minecraft:red_wool"), k.fill(c, x1 + 1, g + 1, z1 + 6, x2 - 1, g + 1, z1 + 6, DARK)
    k.fill(c, cx - 4, g + 4, z1 + 6, cx + 4, g + 8, z1 + 6, STONE)
    for x in range(x1 + 2, x2 - 1, 4):           # stage lights and louvres high on the fly tower
        k.fill(c, x, g + 9, z1 + 4, x + 1, top - 3, z1 + 4, COPPER)
        k.fill(c, x, top - 4, z2 + 1, x + 1, top - 2, z2 + 1, COPPER) if roof(z2 + 1 - cz) < top - 5 else None
    for zz in range(z1 + 8, z2 - 1, 4):
        for x in (x1, x2):
            k.fill(c, x, g + 9, zz, x, top - 4, zz + 1, "minecraft:gray_stained_glass")
    room(c, x1 + 1, z1 + 1, cx - 2, z1 + 4, g + 1, 4, "locker", STRIP, [(x1 + 2, z1 + 5), (cx - 1, z1 + 2)], 3, "dark_oak", "red", loot="p19_university_home")
    k.fill(c, cx - 1, g + 1, z1 + 1, cx - 1, g + 4, z1 + 4, WOOD)
    opening(c, cx - 1, g + 1, z1 + 2, "minecraft:dark_oak_door", "east")
    room(c, cx, z1 + 1, x2 - 1, z1 + 4, g + 1, 4, "storage", STRIP, [(x2 - 2, z1 + 5), (cx - 1, z1 + 2)], 4, "dark_oak", "red")
    opening(c, x2, g + 1, z1 + 3, "mcwdoors:metal_reinforced_door", "west")
    for r in (20, 26, 32):                       # lamps under the timber ceiling
        for a in (-20, -7, 7, 20):
            x, zz = round(cx + math.sin(math.radians(a)) * r), round(cz + math.cos(math.radians(a)) * r)
            k.put(c, x, roof(polar(x, zz)[0]) - 2, zz, STRIP)
    # Garden.
    for x, zz, t in ((8, 38, "oak"), (6, 14, "birch"), (13, 22, "birch"), (49, 20, "birch"), (51, 40, "oak"), (14, 51, "birch")):
        k.tree(c, x, g + 1, zz, t, rng)
    k.street_lamp(c, 12, g, 42, lit=False), k.street_lamp(c, 20, g, 49, lit=False)
    k.bench(c, 7, g + 1, 48, "north", 2, "dark_oak")
    socket(c, 0, g + 1, 45, "west", name=GATE + "hall")
    k.scatter_plants(c, 1, 1, 53, 53, rng, .14, LAWN, g + 1)
    wash(c, rng, .12)
    tidy(c)
    return c


# ---------------------------------------------------------------- housing: a wave of seven bays

@piece("p19_university_housing", title="Moradia estudantil", function="Quartos em edifício ondulado, com sala comum", biomes=(), loot={},
       floors=[("Sala comum, cozinha e quartos", 4, 8, 6), ("Primeiro andar", 9, 13, 10), ("Segundo andar", 14, 18, 15), ("Terraço", 19, 26, 20)],
       manual=["Duas escadas, nas pontas do corredor. A porta de cada quarto fica no lado do corredor; as sacadas dão para o sul."], **COMMON)
def housing():
    rng = random.Random(1948)
    c = canvas(67, 28, 43)
    g, fh, n = G, 5, 3
    ground(c, g, "minecraft:grass_block", seed=48, margin=6)
    off = [0, 1, 3, 5, 5, 3, 1]
    top = g + fh * n
    def bay(i):
        return 3 + i * 8, 6 + off[i]
    paved(c, {(x, z) for x in range(67) for z in range(43) if abs(x - 6) <= 1 and z > 20 or 6 <= x <= 40 and 34 <= z <= 36 or 27 <= x <= 35 and 26 < z < 36})
    for i in range(7):                           # masses first, so neighbours share walls
        x0, z0 = bay(i)
        k.fill(c, x0, g - 1, z0, x0 + 8, g, z0 + 16, CONC)
        for f in range(n):
            y = g + f * fh
            k.walls(c, x0, y + 1, z0, x0 + 8, y + fh - 1, z0 + 16, BRICK)
            k.fill(c, x0, y + fh, z0, x0 + 8, y + fh, z0 + 16, CONC)
            k.fill(c, x0 + 1, y, z0 + 1, x0 + 7, y, z0 + 15, WOOD)
    for i in range(7):
        x0, z0 = bay(i)
        for f in range(n):
            y = g + f * fh
            k.fill(c, x0 + 1, y + 1, z0 + 1, x0 + 7, y + fh - 1, z0 + 15, AIR)
            for z in (z0 + 6, z0 + 10):
                k.fill(c, x0 + 1, y + 1, z, x0 + 7, y + fh - 1, z, STONE if f == 0 and i in (3, 4) else "minecraft:calcite")
            if i:                                # corridor through the shared wall, two wide at least
                lo, hi = max(z0, bay(i - 1)[1]) + 7, min(z0, bay(i - 1)[1]) + 9
                k.fill(c, x0, y + 1, lo, x0, y + 3, hi, AIR), k.fill(c, x0, y, lo, x0, y, hi, WOOD)
                k.protect(c, *[(x0, y + v, z) for z in range(lo, hi + 1) for v in (1, 2)])
            for z in (z0 + 7, z0 + 8, z0 + 9):
                k.put(c, x0 + 4, y, z, "minecraft:red_wool") if f and z == z0 + 8 else None
            k.put(c, x0 + 4, y + fh - 1, z0 + 8, STRIP)
            common = f == 0 and i in (3, 4)
            if i in (0, 6):                      # light at both ends of the corridor
                xe = x0 if i == 0 else x0 + 8
                k.fill(c, xe, y + 1, z0 + 7, xe, y + 3, z0 + 9, SKY), k.fill(c, xe, y + 1, z0 + 12, xe, y + 3, z0 + 13, SKY)
            stair_bay = i in (0, 6)
            # South room, with balcony; north room, with paired windows.
            if not common:
                k.fill(c, x0 + 2, y + 2, z0 + 16, x0 + 6, y + 3, z0 + 16, PANE)
                if f:
                    k.fill(c, x0 + 1, y, z0 + 17, x0 + 7, y, z0 + 18, CONC)
                    k.fill(c, x0 + 1, y + 1, z0 + 18, x0 + 7, y + 1, z0 + 18, ("minecraft:orange_terracotta", "minecraft:white_terracotta", "minecraft:yellow_terracotta")[(i + 2 * f) % 3]), k.put(c, x0 + 1, y + 1, z0 + 17, "minecraft:gray_stained_glass_pane"), k.put(c, x0 + 7, y + 1, z0 + 17, "minecraft:gray_stained_glass_pane")
                    opening(c, x0 + 3, y + 1, z0 + 16, GLASSDOOR, "north")
                opening(c, x0 + 5, y + 1, z0 + 10, "minecraft:birch_door", "south")
                kind = "bathroom" if i in (1, 5) and f == 1 else "living" if i == 3 and f == 2 else "bedroom"
                doors = [(x0 + 5, z0 + 10)] + ([(x0 + 3, z0 + 16)] if f else [])
                room(c, x0 + 1, z0 + 11, x0 + 7, z0 + 15, y + 1, fh - 1, kind, STRIP, doors, i * 9 + f, "birch", ("red", "blue", "green", "yellow")[(i + f) % 4],
                     loot="p19_university_home" if (i, f) in ((2, 1), (5, 2)) else None)
            if stair_bay:
                sx = x0 + 4
                k.fill(c, x0 + 2, y + 1, z0 + 6, x0 + 6, y + 4, z0 + 6, AIR)
                k.fill(c, x0 + 3, y + 2, z0, x0 + 5, y + 4, z0, PANE)
            else:
                for x in (x0 + 2, x0 + 5):
                    k.fill(c, x, y + 2, z0, x + 1, y + 3, z0, PANE)
                opening(c, x0 + 3, y + 1, z0 + 6, "minecraft:birch_door", "north")
                kind = ("kitchen" if i in (3, 4) else "classroom" if i == 2 else "bathroom" if i == 5 else "dorm") if f == 0 else "kitchen" if i == 4 and f == 1 else "bedroom"
                room(c, x0 + 1, z0 + 1, x0 + 7, z0 + 5, y + 1, fh - 1, kind, STRIP, [(x0 + 3, z0 + 6)], i * 7 + f + 50, "birch", ("cyan", "orange", "red")[(i + f) % 3],
                     loot="p19_university_home" if (i, f) == (3, 0) else None)
    for i in (0, 6):                             # stairs: helix in the north half of both end bays
        x0, z0 = bay(i)
        sx, sz = x0 + 4, z0 + 3
        for y in range(g, top + 1):
            k.fill(c, sx - 1, y, sz - 1, sx + 1, y, sz + 1, AIR)
        spiral(c, sx, sz, g, top if i == 0 else g + 10, "minecraft:birch_stairs", BRICK, WOOD)
        if i == 6:
            k.fill(c, sx - 1, top, sz - 1, sx + 1, top, sz + 1, CONC)
    x0, z0 = bay(0)                              # stair head on the roof terrace
    k.walls(c, x0 + 1, top + 1, z0, x0 + 7, top + 4, z0 + 6, BRICK), k.fill(c, x0 + 2, top + 1, z0 + 1, x0 + 6, top + 3, z0 + 5, AIR), k.fill(c, x0, top + 5, z0 - 1, x0 + 8, top + 5, z0 + 7, k.slab(STONE_S))
    k.fill(c, x0 + 1, top + 4, z0, x0 + 7, top + 4, z0 + 6, CONC)
    opening(c, x0 + 6, top + 1, z0 + 6, GLASSDOOR, "north")
    # Common room: two bays joined, a bowed glass front into the garden.
    xa, za = bay(3)
    k.fill(c, xa + 8, g + 1, za + 11, xa + 8, g + 4, za + 15, AIR), k.fill(c, xa + 8, g, za + 11, xa + 8, g, za + 15, WOOD)
    bx = xa + 8
    for x in range(xa, xa + 17):
        d = round(5 * math.sqrt(max(0, 1 - ((x - bx) / 8.6) ** 2)))
        for z in range(za + 16, za + 17 + d):
            k.put(c, x, g, z, WOOD), k.put(c, x, g + 5, z, CONC), k.put(c, x, g - 1, z, CONC)
            edge = z == za + 16 + d or x in (xa, xa + 16)
            k.fill(c, x, g + 1, z, x, g + 4, z, SKY if edge else AIR)
        if (x - xa) % 4 == 0:
            k.fill(c, x, g + 1, za + 16 + d, x, g + 4, za + 16 + d, STONE)
        for z in range(za + 16, za + 17 + d):    # seal steps of the bow
            for s in (-1, 1):
                e = round(5 * math.sqrt(max(0, 1 - ((x + s - bx) / 8.6) ** 2)))
                if z > za + 16 + e and k.is_air(c, x, g + 1, z):
                    k.fill(c, x, g + 1, z, x, g + 4, z, SKY)
    k.fill(c, xa + 1, g + 1, za + 16, xa + 15, g + 4, za + 16, AIR), k.put(c, bx, g + 1, za + 16, AIR)
    k.fill(c, bx, g + 1, za + 11, bx, g + 4, za + 11, STONE)
    for x in (xa + 4, xa + 12):                  # way in from the corridor
        k.fill(c, x - 1, g + 1, za + 10, x + 1, g + 3, za + 10, AIR)
        k.protect(c, *[(x + s, g + v, za + 9 + t) for s in (-1, 0, 1) for v in (1, 2) for t in (0, 1, 2)])
    dz = za + 21
    wide_door(c, bx, g + 1, dz, GLASSDOOR, "north", 1, 0)
    k.fill(c, bx, g + 3, dz, bx + 1, g + 4, dz, SKY)
    for x, z, f in ((xa + 2, za + 14, "east"), (xa + 2, za + 15, "east"), (xa + 5, za + 17, "north"), (xa + 6, za + 17, "north"), (xa + 14, za + 14, "west"), (xa + 14, za + 15, "west")):
        k.put(c, x, g + 1, z, st("another_furniture:orange_sofa", facing=f, type="single"))
    k.put(c, xa + 4, g + 1, za + 15, k.slab("minecraft:birch_slab", "top")), k.put(c, xa + 12, g + 1, za + 15, k.slab("minecraft:birch_slab", "top"))
    k.put(c, xa + 12, g + 2, za + 15, "minecraft:potted_fern")
    k.put(c, xa + 11, g + 1, za + 18, "minecraft:jukebox"), k.fill(c, xa + 12, g + 1, za + 18, xa + 12, g + 2, za + 18, "minecraft:bookshelf")
    for x in (xa + 4, xa + 12):
        k.put(c, x, g + 4, za + 14, STRIP), k.put(c, x, g + 4, za + 18, STRIP)
    # Roof: turf between parapets, planters, drying lines, water tanks.
    for i in range(7):
        x0, z0 = bay(i)
        for x in range(x0, x0 + 9):
            for z in range(z0, z0 + 17):
                e = z in (z0, z0 + 16) or i in (0, 6) and x == (x0 if i == 0 else x0 + 8)
                if k.get(c, x, top, z) == CONC and k.is_air(c, x, top + 1, z) or (x, top + 1, z) not in c.blocks:
                    if e:
                        k.put(c, x, top + 1, z, BRICK if (x - x0) % 8 == 0 else k.slab(STONE_S))
                    elif 11 <= z - z0 <= 14 and 1 < x - x0 < 7 and i % 2 == 0:
                        k.put(c, x, top, z, "minecraft:grass_block")
                        k.put(c, x, top + 1, z, rng.choice(LAWN)) if rng.random() < .5 else None
        if i in (2, 5):                          # round tanks on a steel cradle
            k.fill(c, x0 + 2, top + 1, z0 + 2, x0 + 6, top + 1, z0 + 6, STEEL)
            cylinder(c, x0 + 4, top + 2, top + 5, z0 + 4, 2.3, COPPER, COPPER), disc(c, x0 + 4, top + 6, z0 + 4, 1.4, k.slab(STONE_S))
        for x in range(x0 + 1, x0 + 8):          # boarded walk along the terrace
            for z in (z0 + 7, z0 + 8, z0 + 9):
                k.put(c, x, top, z, WOOD) if k.is_air(c, x, top + 1, z) else None
        if i in (3, 4):                          # pergola over the middle bays
            for x in (x0 + 1, x0 + 7):
                for z in (z0 + 6, z0 + 14):
                    k.fill(c, x, top + 1, z, x, top + 3, z, "minecraft:dark_oak_fence")
            for z in range(z0 + 5, z0 + 16, 2):
                k.fill(c, x0, top + 4, z, x0 + 8, top + 4, z, k.slab("minecraft:dark_oak_slab"))
            k.fill(c, x0 + 1, top + 4, z0 + 5, x0 + 1, top + 4, z0 + 15, DARK), k.fill(c, x0 + 7, top + 4, z0 + 5, x0 + 7, top + 4, z0 + 15, DARK)
            k.fill(c, x0 + 3, top + 1, z0 + 11, x0 + 5, top + 1, z0 + 11, k.slab("minecraft:birch_slab", "top"))
            k.bench(c, x0 + 3, top + 1, z0 + 13, "north", 2, "dark_oak")
    for x, z, t in ((44, 34, "birch"), (52, 32, "oak"), (57, 26, "birch"), (15, 30, "birch"), (20, 39, "oak"), (12, 39, "birch")):
        if k.get(c, x, g, z) == "minecraft:grass_block":
            k.tree(c, x, g + 1, z, t, rng)
    for x, z in ((9, 32), (24, 33), (42, 38)):
        k.street_lamp(c, x, g, z, lit=False)
    k.bench(c, 38, g + 1, 38, "north", 2, "birch")
    socket(c, 6, g + 1, 42, "south", name=GATE + "housing")
    k.scatter_plants(c, 1, 1, 65, 41, rng, .14, LAWN, g + 1)
    wash(c, rng, .12)
    tidy(c)
    return c
