"""Quebra-gelo polar preso no pack: casco completo, interiores secos e acampamento de campanha no gelo."""
from structures_p19.mar_comum import *

R = "immersiveengineering:sheetmetal_colored_red"
W = "immersiveengineering:sheetmetal_colored_white"
CREAM = "minecraft:white_concrete"
BLACK = "minecraft:black_concrete"
DECK = "minecraft:green_terracotta"
LOOT = {
    "p19_sea_icebreaker": table((3, [("bread", 3), ("cooked_cod", 3), ("coal", 4), "leather", ("spruce_planks", 2)]),
                                (1, [("leather_boots", 2), ("compass", 2), "spyglass", "map"])),
    "p19_sea_icebreaker_tech": table((2, [("create:andesite_alloy", 4), ("iron_ingot", 3), ("copper_ingot", 3), "create:brass_ingot"]),
                                     (1, [("redstone", 3), ("prismarine_crystals", 2), "create:precision_mechanism"]))}
G = 8


def pack_ice(c, hull_cells, seed):
    """Banquisa com fendas de água, cristas de pressão na proa e canal reaberto na popa."""
    d = distance(c, hull_cells)
    for (x, z), v in d.items():
        if (x, z) in hull_cells or v > 9 + 9 * noise(seed, x, z, 7):
            continue
        lead = abs(noise(seed + 2, x, z, 9) - .5) < .035 and v > 2 or z > 74 and abs(x - 24 - (z - 74) * .3) < 5 - 3 * noise(seed, x, z, 3)
        if lead:
            k.put(c, x, G, z, WATER, keep=True)
            continue
        ice = "minecraft:blue_ice" if noise(seed + 4, x, z, 3) > .74 else "minecraft:packed_ice"
        for y in range(G - 1 - int(3 * noise(seed + 5, x, z, 6)), G + 1):
            k.put(c, x, y, z, ice, keep=True)
        ridge = max(0, 3.4 - v) * (1.1 if z < 40 else .45) * noise(seed + 6, x, z, 2.4) + 3.2 * max(0, noise(seed + 8, x, z, 6) - .72) / .28
        for y in range(G + 1, G + 1 + round(ridge)):
            k.put(c, x, y, z, ice if noise(seed + y, x, z, 2) > .35 else "minecraft:snow_block", keep=True)
        if ridge < .5 and noise(seed + 3, x, z, 5) > .42:
            k.put(c, x, G, z, "minecraft:snow_block")


def windlass(c, x, y, z):
    k.fill(c, x - 1, y, z, x + 1, y, z, "create:industrial_iron_block")
    k.put(c, x, y + 1, z, st("create:shaft", axis="x"))
    for a in (-1, 1):
        k.put(c, x + a, y + 1, z, st("create:large_cogwheel", axis="x"))
        for i in range(1, 4):
            k.put(c, x + a, y, z - i, S("minecraft:chain", axis="z", waterlogged=False), keep=True)


def crane(c, x, y, z, reach_, side, h=6):
    """Guindaste de pedestal com lança em treliça e carga suspensa."""
    k.fill(c, x, y, z, x, y + h, z, YELLOW)
    for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.put(c, x + a, y, z + e, "create:industrial_iron_block")
        k.put(c, x + a, y + h - 1, z + e, k.slab("minecraft:smooth_stone_slab", "top"))
    k.put(c, x, y + h + 1, z, "minecraft:tinted_glass")
    for i in range(1, reach_ + 1):
        k.put(c, x + side * i, y + h + (i > 3) + (i > 7), z, YELLOW if i % 3 else "immersiveengineering:steel_scaffolding_standard")
    tip = x + side * reach_
    for v in range(4):
        k.put(c, tip, y + h - v + (1 if reach_ > 7 else 0), z, S("minecraft:chain", axis="y", waterlogged=False))
    return tip


def tent(c, x, y, z, n):
    """Barraca polar em arco, porta ao sul."""
    for i in range(n):
        for dx, dy in ((-3, 0), (-3, 1), (-2, 2), (-1, 3), (0, 3), (1, 3), (2, 2), (3, 1), (3, 0)):
            k.put(c, x + dx, y + dy, z + i, "minecraft:orange_wool" if i % 3 else "minecraft:white_wool")
        k.fill(c, x - 2, y, z + i, x + 2, y + 1, z + i, AIR)
        k.fill(c, x - 1, y + 2, z + i, x + 1, y + 2, z + i, AIR)
        k.fill(c, x - 2, y - 1, z + i, x + 2, y - 1, z + i, "minecraft:spruce_planks")
    for dx in range(-2, 3):
        for dy in range(3):
            if abs(dx) + dy < 4:
                k.put(c, x + dx, y + dy, z, "minecraft:orange_wool")
    for dx in (-2, 2):
        k.fill(c, x + dx, y, z + n - 1, x + dx, y + 1, z + n - 1, "minecraft:white_wool")


@natural("p19_sea_icebreaker", title="Quebra-gelo preso na banquisa", category="embarcação",
         function="Navio polar de pesquisa e apoio, com laboratório de testemunhos", era=4, organization="Abyssal Research",
         biomes=["minecraft:frozen_ocean", "minecraft:deep_frozen_ocean", "minecraft:snowy_beach"],
         placement=place("coast", G, 56, 1, 50),
         floors=[("Praça de máquinas e porões", 3, 6, 5), ("Cabines", 7, 10, 9), ("Convés e refeitório", 11, 15, 13),
                 ("Oficiais e rádio", 16, 19, 18), ("Passadiço", 20, 24, 22)],
         loot=LOOT, manual=["Motores e geradores saem frios e sem combustível. Conferir a chave do Create antes de retirar.",
                            "Sonar e consoles do passadiço saem desligados e sem ligação elétrica.",
                            "O casco abaixo da linha d'água é estanque."],
         recovery="Usar chave do Create nos motores a diesel e hélices, picareta nos tanques. Eletrônica sai com picareta comum.",
         validation="visual")
def icebreaker():
    rng = random.Random(1941)
    c = canvas(51, 37, 92)
    cx, z0, y0 = 24, 9, 2
    H = Hull(66, 17, 9, rake=11, bow=22, stern=9, counter=3, bilge=.35, fine=.62, square=.78, sheer=3)
    pred = H.pred(cx, y0, z0)

    def plate(x, y, z):
        u = z - z0
        if y == y0 + H.top(u) and pred(x, y - 1, z):
            return DECK if abs(x - cx) < H.half(u, y - y0) - 1 else R
        if y <= G - 1:
            return "minecraft:brown_terracotta" if noise(5, z, y * 3, 5) > .6 else "minecraft:red_terracotta"
        if y in (G, G + 1) and u < 40:
            return "minecraft:gray_concrete" if (z + y) % 7 else "factory_blocks:rust_plates"
        return R if (x * 3 + z + y) % 23 else "factory_blocks:srust"
    core = skin(c, (cx - 9, y0, z0, cx + 9, y0 + 12, z0 + 65), pred, plate)
    hull_cells = {(x, z) for x, y, z in ((x, G, z) for x in range(c.sx) for z in range(c.sz)) if pred(x, G, z)}
    # Ice-class frames, decks and watertight bulkheads.
    level(c, core, 3, "immersiveengineering:concrete")
    engine = {(x, z) for x in range(cx - 5, cx + 6) for z in range(58, 71)}
    level(c, core, 7, lambda x, z: "minecraft:spruce_planks" if z < 57 else GRATE, engine)
    for zb in (26, 39, 56):
        for x, y, z in core:
            if z == zb and y not in (3, 7):
                k.put(c, x, y, z, STEEL if y < 7 else CREAM)
    for x, y, z in core:  # visible frames in the holds
        if z % 4 == 1 and y in (4, 5, 6) and (x - 1, y, z) not in core | set() or z % 4 == 1 and y in (4, 5, 6) and (x + 1, y, z) not in core:
            if z not in (26, 39, 56):
                k.put(c, x, y, z, "immersiveengineering:steel_scaffolding_standard")
    for zb in (26, 39, 56):
        for y in (4, 8):
            k.door(c, cx + (3 if y == 4 else 0), y, zb, "mcwdoors:metal_reinforced_door", "north")
    # Bulwark and rails.
    for u in range(0, 66):
        z, t = z0 + u, H.top(u)
        w = H.half(u, t)
        if w < 0:
            continue
        for x in range(c.sx):
            if abs(x - cx) <= w and (abs(x - cx) + 1 > w or not abs(x - cx) <= H.half(max(0, u - 1), H.top(u - 1)) or u == 65):
                k.put(c, x, y0 + t + 1, z, R if u < 20 else RAIL)
                if u < 9:
                    k.put(c, x, y0 + t + 2, z, k.slab("minecraft:red_nether_brick_slab"))
    # Superstructure: three stepped tiers with bridge wings, funnel aft.
    house(c, 19, 36, 29, 58, 12, 4, CREAM, W, deck=DECK, step=3)
    house(c, 19, 37, 29, 50, 17, 3, CREAM, "minecraft:orange_concrete", deck=DECK, step=3)
    house(c, 18, 36, 30, 44, 21, 4, CREAM, "minecraft:orange_concrete", win=(1, 2), step=9, cut=3, deck=W)
    k.fill(c, 18, 20, 36, 30, 20, 44, DECK)
    for sx, x1, x2 in ((-1, 14, 17), (1, 31, 34)):  # bridge wings
        k.fill(c, x1, 20, 38, x2, 20, 41, DECK)
        for x in range(x1, x2 + 1):
            for z in (38, 41):
                k.put(c, x, 21, z, W)
        k.fill(c, 14 if sx < 0 else 34, 21, 38, 14 if sx < 0 else 34, 21, 41, W)
        k.put(c, x1 + 1, 21, 39, "minecraft:tinted_glass") if sx < 0 else k.put(c, x2 - 1, 21, 39, "minecraft:tinted_glass")
        k.put(c, 14 if sx < 0 else 34, 22, 38, st("immersiveengineering:floodlight", facing="up", active=False))
        for v in range(17, 20):
            k.put(c, 18 if sx < 0 else 30, v, 40, "immersiveengineering:steel_scaffolding_standard")
        xd = 18 if sx < 0 else 30
        k.door(c, xd, 21, 40, "mcwdoors:metal_windowed_door", "east" if sx < 0 else "west")
    for x in (20, 24, 28):  # brow over the bridge glass
        k.put(c, x, 25, 35, k.slab("minecraft:smooth_stone_slab"))
    k.fill(c, 19, 25, 36, 29, 25, 36, W)
    # Funnel with twin stripes and exhausts.
    for y in range(17, 27):
        for x in range(22, 27):
            for z in range(52, 57):
                if (x in (22, 26) and z in (52, 56)):
                    continue
                k.put(c, x, y, z, "minecraft:orange_concrete" if y in (21, 22) else BLACK if y > 24 else CREAM)
    for x, z in ((23, 54), (25, 54), (24, 53)):
        k.fill(c, x, 27, z, x, 28, z, "factory_blocks:exhaust")
    for x, z in ((21, 53), (27, 53), (21, 55), (27, 55)):
        k.put(c, x, 17, z, "factory_blocks:vent")
    radar(c, 24, 26, 40, 8)
    for x in (20, 28):
        k.put(c, x, 26, 38, "minecraft:smooth_quartz")
        k.put(c, x, 27, 38, "minecraft:white_concrete")
    # Tier rails, outside ladders and companion stairs.
    tier_rail(c, [(x, 58) for x in range(19, 30)] + [(x, z) for x in (19, 29) for z in range(51, 59)], 17)
    tier_rail(c, [(x, 50) for x in range(19, 30)] + [(x, z) for x in (19, 29) for z in range(45, 51)], 21)
    flight(c, 18, 12, 59, "north", 5, "minecraft:polished_andesite_stairs")
    k.fill(c, 18, 16, 54, 18, 16, 54, DECK)
    k.clear(c, 19, 17, 54, 19, 18, 54)
    k.clear(c, 18, 17, 54, 18, 18, 54)
    k.door(c, 24, 17, 50, "mcwdoors:metal_reinforced_door", "north")
    flight(c, 30, 17, 53, "north", 4, "minecraft:polished_andesite_stairs")
    k.fill(c, 30, 16, 49, 30, 16, 53, DECK)
    k.fill(c, 30, 20, 47, 30, 20, 49, DECK)
    k.clear(c, 29, 17, 54, 30, 18, 54)
    k.fill(c, 30, 16, 54, 30, 16, 54, DECK)
    k.clear(c, 29, 21, 48, 30, 22, 49)
    k.door(c, 24, 21, 44, "mcwdoors:metal_reinforced_door", "north")
    for x in (19, 29):
        k.door(c, x, 12, 52, "mcwdoors:metal_reinforced_door", "east" if x == 19 else "west")
    k.door(c, 24, 12, 58, "mcwdoors:metal_reinforced_door", "north")
    # Bridge: consoles under the glass, wheel, chart table.
    console(c, 21, 27, 38, 21, "south")
    eq(c, 24, 21, 39, "simulated:steering_wheel", facing="south", on_floor=True)
    eq(c, 22, 21, 41, "create_submarine:sonar", face="floor", facing="south")
    eq(c, 27, 21, 42, "simulated:navigation_table", facing="up")
    eq(c, 20, 21, 42, "computercraft:computer_normal", facing="east")
    k.put(c, 24, 21, 41, S("refurbished_furniture:spruce_chair", facing="north", tucked=False))
    chest(c, 28, 21, 41, "p19_sea_icebreaker", "west")
    for x in (21, 24, 27):
        k.put(c, x, 24, 41, S("mcwlights:white_ceiling_light", lit=False, part="base"))
    # Officers and radio.
    k.fill(c, 20, 17, 44, 28, 19, 44, CREAM)
    k.fill(c, 24, 17, 39, 24, 19, 43, CREAM)
    for x in (22, 26):
        k.door(c, x, 17, 44, "mcwdoors:spruce_classic_door", "north")
    lt = S("mcwlights:white_ceiling_light", lit=False, part="base")
    furnish(Room(c, 20, 39, 23, 43, 17, 3, [(22, 44)], "bedroom", rng, "spruce", "red"), lt)
    furnish(Room(c, 25, 39, 28, 43, 17, 3, [(26, 44)], "bedroom", rng, "dark_oak", "blue"), lt)
    r = Room(c, 20, 45, 28, 49, 17, 3, [(24, 50), (22, 44), (26, 44)], "office", rng, "spruce")
    for x in (20, 21):
        eq(c, x, 17, 48, "computercraft:monitor_normal" if x == 20 else "computercraft:computer_normal", facing="north")
    k.put(c, 20, 17, 46, "factory_blocks:circuit")
    wall_items(r, "east", [lambda f: S("mcwfurnitures:spruce_double_drawer", facing=f, connection="single"), lambda f: "minecraft:cartography_table",
                           lambda f: S("minecraft:barrel", facing="up", open=False)])
    ceiling_lights(r, lt)
    # Main deck tier: mess and labs on a central passage, stair lobby aft.
    from structures_p12.interiors import plan_corridor
    k.fill(c, 20, 12, 51, 28, 15, 51, CREAM)
    k.door(c, 24, 12, 51, "mcwdoors:spruce_classic_door", "north")
    k.protect(c, (24, 12, 50), (24, 13, 50))
    plan_corridor(c, 20, 38, 28, 50, 12, 3, "z", 1, 6, CREAM, "mcwdoors:spruce_classic_door", rng,
                  ["kitchen", "cafe", "lab", "clinic"], light=lt, wood="spruce", color="red")
    k.fill(c, 20, 15, 38, 28, 15, 50, "immersiveengineering:sheetmetal_iron")
    chest(c, 24, 12, 38, "p19_sea_icebreaker", "south")
    flight(c, 20, 8, 53, "east", 4, "minecraft:polished_andesite_stairs")
    k.fill(c, 20, 12, 54, 23, 12, 54, RAIL)
    for x in (22, 27):
        k.put(c, x, 15, 54, lt)
    k.put(c, 28, 12, 56, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="bottom"))
    k.put(c, 28, 13, 56, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="top"))
    # Cabins on the lower deck, dry lab with ice cores forward.
    k.clear(c, 20, 8, 52, 24, 10, 54)
    plan_corridor(c, 18, 40, 30, 50, 8, 3, "z", 1, 5, "minecraft:spruce_planks", "mcwdoors:spruce_classic_door", rng,
                  ["bedroom", "dorm", "bathroom", "bedroom"], light=lt, wood="spruce", color="gray")
    k.fill(c, 17, 8, 51, 31, 10, 51, "minecraft:spruce_planks")
    k.door(c, 24, 8, 51, "mcwdoors:spruce_classic_door", "north")
    lab = Room(c, 18, 28, 30, 38, 8, 3, [(24, 39), (24, 26)], "lab", rng, "birch")
    for x in (18, 19, 29, 30):  # ice cores in racks
        for z in range(28, 37, 2):
            for v in (8, 9, 10):
                k.put(c, x, v, z, S("minecraft:light_blue_stained_glass") if (x + z + v) % 3 else "minecraft:packed_ice")
    for x in range(21, 28):
        k.put(c, x, 8, 33, "minecraft:smooth_quartz")
        if x % 2:
            k.put(c, x, 9, 33, rng.choice(["minecraft:brewing_stand", "supplementaries:jar", S("refurbished_furniture:computer", facing="north", powered=False)]))
    eqf(c, 27, 8, 29, "jurassicreborn:fossil_cleaner")
    eq(c, 21, 8, 29, "mekanism:basic_fluid_tank")
    chest(c, 23, 8, 28, "p19_sea_icebreaker_tech", "south")
    for x in (21, 27):
        for z in (30, 36):
            k.put(c, x, 10, z, lt)
    store = Room(c, 20, 19, 28, 25, 8, 3, [(24, 26)], "storage", rng, "spruce")
    furnish(store, lt)
    # Holds: ballast tanks forward, cargo amidships, engine room aft with grated gallery.
    for z in range(20, 25, 2):
        for x in (22, 26):
            eq(c, x, 4, z, "create_submarine:ballast_tank", bottom=True, top=True)
    for x, z, a in ((19, 29, "x"), (19, 33, "x"), (28, 30, "x")):
        for dx in range(3 if x < 25 else 2):
            for v in (4, 5):
                k.put(c, x + dx, v, z, S("createdeco:blue_shipping_container" if z != 33 else "createdeco:orange_shipping_container", axis=a, large=False))
                k.put(c, x + dx, v, z + 1, S("createdeco:blue_shipping_container" if z != 33 else "createdeco:orange_shipping_container", axis=a, large=False))
    for x, z in ((29, 35), (30, 35), (29, 37), (18, 37), (19, 37)):
        k.crate_stack(c, x, 4, z, rng, 2)
    for x in (25, 26):  # carga peiada no eixo do porão de ré e bobina de cabo
        for z in (43, 44, 45):
            k.crate_stack(c, x, 4, z, rng, 2)
    for v in (4, 5):
        k.put(c, 25, v, 35, "minecraft:waxed_cut_copper")
        k.put(c, 26, v, 35, "minecraft:waxed_cut_copper")
    flight(c, 25, 4, 49, "south", 4, "minecraft:polished_andesite_stairs")
    k.fill(c, 24, 4, 53, 26, 6, 53, STEEL)
    k.clear(c, 25, 8, 52, 26, 10, 54)
    for x in range(18, 31, 3):  # fuel tanks amidships
        if x not in (24, 27):
            for z in (42, 44, 46):
                eq(c, x, 4, z, "create:fluid_tank", shape="window", top=False, bottom=True)
                eq(c, x, 5, z, "create:fluid_tank", shape="plain", top=True, bottom=False)
    for x in (18, 21, 30):
        for z in (43, 45):
            k.put(c, x, 4, z, st("create:fluid_pipe", north=True, south=True, east=False, west=False, up=False, down=False))
    for x in (20, 28):  # twin main engines on beds
        k.fill(c, x - 1, 4, 60, x + 1, 4, 67, "create:industrial_iron_block")
        for z in range(61, 67):
            eq(c, x, 5, z, "createdieselgenerators:large_diesel_engine", facing="south", pipe=(z == 61))
            k.put(c, x, 6, z, "factory_blocks:large_plating" if z % 2 else "factory_blocks:gvent")
        k.put(c, x, 5, 67, st("create:shaft", axis="z"))
        k.put(c, x, 5, 68, st("create:cogwheel", axis="z"))
        k.fill(c, x, 7, 61, x, 10, 61, "factory_blocks:exhaust")
    k.fill(c, 20, 10, 61, 28, 10, 61, "factory_blocks:large_pipes")
    for x in (23, 25):
        eq(c, x, 4, 58, "mekanism:basic_energy_cube", facing="up")
    eq(c, 24, 4, 58, "tfmg:electric_motor", facing="up")
    k.put(c, 24, 4, 70, "factory_blocks:pgcircuit")
    eq(c, 24, 5, 70, "computercraft:monitor_normal", facing="north")
    chest(c, 22, 4, 70, "p19_sea_icebreaker_tech", "north")
    ladder(c, 24, 4, 10, 57, "south")
    k.put(c, 24, 7, 57, S("minecraft:ladder", facing="south", waterlogged=False))
    for x in range(19, 30):
        if (x, 58) in engine:
            k.put(c, x, 8, 58, RAIL, keep=True) if x != 24 else None
    for x in (18, 30):
        for z in range(58, 70):
            k.put(c, x, 8, z, RAIL, keep=True)
    for x, z in ((20, 58), (28, 58), (24, 64), (24, 68)):
        k.put(c, x, 10, z, lamp())
    # Working deck forward: hatch, crane, windlass, containers.
    k.fill(c, 22, 12, 28, 26, 12, 32, "minecraft:gray_concrete")
    k.fill(c, 22, 13, 28, 26, 13, 32, k.slab("minecraft:smooth_stone_slab"))
    tip = crane(c, 20, 12, 25, 13, -1)
    windlass(c, 24, 13, 18)
    for dx in range(3):
        k.put(c, 28 + (dx == 9), 12, 27 + dx, S("createdeco:orange_shipping_container", axis="z", large=False))
        k.put(c, 28, 13, 27 + dx, S("createdeco:orange_shipping_container", axis="z", large=False))
    k.fill(c, 24, 14, 13, 24, 19, 13, S("immersiveengineering:steel_post"))
    k.put(c, 24, 20, 13, lamp("up"))
    # Helideck on posts over the winch deck.
    disc(c, 24, 16, 67, 6, "minecraft:gray_concrete")
    disc(c, 24, 16, 67, 6, "minecraft:yellow_concrete", 5.1)
    for dz in range(-2, 3):
        for dx in (-2, 2):
            k.put(c, 24 + dx, 16, 67 + dz, CREAM)
    k.fill(c, 23, 16, 67, 25, 16, 67, CREAM)
    for x, z in ((20, 63), (28, 63), (20, 71), (28, 71)):
        k.fill(c, x, 12, z, x, 15, z, "immersiveengineering:steel_scaffolding_standard")
    ladder(c, 24, 12, 16, 73, "north") if pred(24, 11, 73) else None
    eq(c, 24, 12, 69, "simulated:rope_winch", facing="south", axis_along_first=False)
    for x in (22, 26):
        k.crate_stack(c, x, 12, 66, rng, 2)
    # Shafts, propellers and rudder.
    for x in (20, 28):
        for z in range(72, 76):
            if not pred(x, 4, z):
                k.put(c, x, 4, z, st("create:shaft", axis="z"))
        eq(c, x, 4, 76, "create_submarine:submarine_propeller", facing="south")
    k.fill(c, 24, 2, 74, 24, 7, 76, "minecraft:gray_concrete")
    # Ice, gangway and the drilling camp.
    pack_ice(c, hull_cells, 71)
    k.fill(c, 33, 12, 48, 33, 12, 50, AIR)
    for u in (32, 33):
        k.put(c, u, 12, 49, AIR)
    flight(c, 37, 9, 49, "west", 3, "minecraft:spruce_stairs", 1, support="minecraft:spruce_fence")
    k.fill(c, 33, 11, 49, 34, 11, 49, "minecraft:spruce_planks")
    k.fill(c, 33, 12, 49, 34, 13, 49, AIR)
    k.fill(c, 37, G, 47, 42, G, 51, "minecraft:snow_block")
    k.clear(c, 38, 9, 47, 43, 12, 51)
    for x in range(35, 47):
        for z in range(52, 66):
            if (x - 41) ** 2 + (z - 58) ** 2 < 46:
                k.fill(c, x, G - 1, z, x, G, z, "minecraft:packed_ice")
                k.put(c, x, G, z, "minecraft:snow_block")
                k.clear(c, x, 9, z, x, 15, z)
    tent(c, 42, 9, 53, 6)
    rm = Room(c, 40, 54, 44, 57, 9, 2, [(42, 59)], rng=rng)
    bed(rm, 40, 55, "north", "orange")
    chest(c, 44, 9, 54, "p19_sea_icebreaker", "west")
    k.put(c, 42, 9, 54, "minecraft:cartography_table")
    k.put(c, 42, 11, 56, k.lantern(True))
    for dx, dz in ((-1, 0), (1, 0), (0, 1)):  # coring tripod
        k.fill(c, 38 + dx, 9, 62 + dz, 38 + dx, 10, 62 + dz, S("minecraft:iron_bars"))
    k.put(c, 38, 11, 62, "create:industrial_iron_block")
    eq(c, 38, 10, 62, "create:mechanical_drill", facing="down")
    k.put(c, 38, 9, 62, AIR)
    k.put(c, 38, G, 62, WATER)
    for x in (41, 42, 43):
        k.put(c, x, 9, 62, S("minecraft:light_blue_stained_glass") if x % 2 else "minecraft:packed_ice")
    for i, z in enumerate(range(60, 84, 5)):  # flag line marking the safe path
        x = 40 - i
        if k.get(c, x, G, z).endswith(("ice", "snow_block")):
            k.fill(c, x, 9, z, x, 10, z, S("minecraft:spruce_fence"))
            k.put(c, x, 11, z, "minecraft:red_wool")
    k.put(c, tip, 15, 25, "minecraft:spruce_planks")
    k.weather(c, rng, .3, box=(0, 0, 0, 50, 36, 91), vegetation=False, roof_holes=False, glass_loss=.02, debris=False, cobwebs=False)
    k.finish(c)
    snow(c, 9, chance=.55, depth=3)
    soak(c, G)
    seal_report(c, "icebreaker", G)
    c.finished = True
    return c
