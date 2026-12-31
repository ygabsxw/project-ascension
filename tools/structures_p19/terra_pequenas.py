"""Estruturas pequenas: cinco tipos comuns, cada um com três plantas no mesmo pool."""
from structures_p19.terra_util import *

STEEL, BARS, IRON = "immersiveengineering:sheetmetal_steel", "minecraft:iron_bars", "minecraft:iron_block"
STRIP = S("simplylight:illuminant_panel", facing="down")
LAMP = S("minecraft:lantern", hanging=True, waterlogged=False)
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
PC, MODEM, CAP, SUN = "computercraft:computer_normal", "computercraft:wireless_modem_advanced", "immersiveengineering:capacitor_lv", "extended_industrialization:lv_solar_panel"
PUMP, TANK, PIPE = "create:mechanical_pump", "create:fluid_tank", "create:fluid_pipe"
RECOVERY = "Os equipamentos saem com picareta. O resto é material comum."


def trio(slug, title, category, function, plans, biomes, spacing, g, loot, manual, era=3, organization="Independente", validation="visual"):
    """Registra as três plantas de um tipo: a primeira nasce no mundo, as outras são peças do mesmo pool."""
    for i, (tail, name, floors, build) in enumerate(plans):
        kw = dict(title=f"{title}: {name}", category=category, function=function, era=era, organization=organization, floors=floors, manual=manual, recovery=RECOVERY, validation=validation)
        if i == 0:
            natural(slug, biomes=biomes, placement=place("land", g, spacing, 1, 32), loot={slug: loot}, pool=[(slug + t, 1) for t, *_ in plans], **kw)(build)
        else:
            piece(slug + tail, biomes=(), loot={}, **kw)(build)


def bed(c, x, y, z, d, color):
    """Cama com o pé em (x, z) e a cabeceira na direção d."""
    dx, dz = VEC[d]
    k.put(c, x, y, z, S(f"minecraft:{color}_bed", facing=d, part="foot", occupied=False)), k.put(c, x + dx, y, z + dz, S(f"minecraft:{color}_bed", facing=d, part="head", occupied=False))


def desk(c, x, y, z, f, wood="spruce", radio=None):
    """Mesa com computador voltado para f e cadeira; radio é a posição do modem ao lado."""
    dx, dz = VEC[f]
    k.put(c, x, y, z, k.slab(f"minecraft:{wood}_slab", "top")), eq(c, x, y + 1, z, PC, facing=f, state="off"), k.put(c, x + dx, y, z + dz, k.stair(f"minecraft:{wood}_stairs", f))
    if radio:
        k.put(c, radio[0], y, radio[1], k.slab(f"minecraft:{wood}_slab", "top")), eq(c, radio[0], y + 1, radio[1], MODEM, facing="down", on=False)


def crate(c, x, y, z, f="up"):
    k.put(c, x, y, z, S("minecraft:barrel", facing=f, open=False))


def stove(c, x, y, z, f):
    k.put(c, x, y, z, S("minecraft:smoker", facing=f, lit=False))


def gable(c, x1, z1, x2, z2, y, axis, stair, ridge, wall, over=1):
    """Telhado de duas águas; y é a última camada da parede e axis a direção da cumeeira."""
    a1, a2, b1, b2 = (x1, x2, z1, z2) if axis == "x" else (z1, z2, x1, x2)
    lo, hi = ("south", "north") if axis == "x" else ("east", "west")
    i = 0
    while b1 - 1 + i <= b2 + 1 - i:
        p, q = b1 - 1 + i, b2 + 1 - i
        for a in range(a1 - over, a2 + over + 1):
            for b, f in ((p, lo), (q, hi)):
                k.put(c, *((a, y + i, b) if axis == "x" else (b, y + i, a)), k.stair(stair, f) if p != q else ridge)
        if i:
            for a in range(a1, a2 + 1):
                for b in range(p + 1, q):
                    k.put(c, *((a, y + i, b) if axis == "x" else (b, y + i, a)), wall if a in (a1, a2) else AIR)
        i += 1
    return y + i - 1


def box(c, x1, y1, z1, x2, y2, z2, wall, floor, post=None):
    """Volume oco: piso em y1, paredes até y2, cantos em post."""
    k.fill(c, x1, y1, z1, x2, y1, z2, floor), k.fill(c, x1, y1 + 1, z1, x2, y2, z2, AIR)
    for y in range(y1 + 1, y2 + 1):
        k.walls(c, x1, y, z1, x2, y, z2, wall)
    if post:
        for x in (x1, x2):
            for z in (z1, z2):
                k.fill(c, x, y1 + 1, z, x, y2, z, post)


def leg(c, a, b, state):
    """Perna inclinada sem degraus soltos: cada recuo repete a coluna anterior na mesma camada."""
    px, pz = a[0], a[2]
    for y in range(a[1], b[1] + 1):
        t = (y - a[1]) / max(1, b[1] - a[1])
        x, z = round(a[0] + (b[0] - a[0]) * t), round(a[2] + (b[2] - a[2]) * t)
        k.put(c, px, y, pz, state), k.put(c, x, y, pz, state), k.put(c, x, y, z, state)
        px, pz = x, z


def scatter(c, g, rng, plants, soil, chance=.12):
    for x in range(c.sx):
        for z in range(c.sz):
            if k.get(c, x, g, z) in soil and k.is_air(c, x, g + 1, z) and (x, g + 1, z) in c.blocks and rng.random() < chance:
                k.put(c, x, g + 1, z, rng.choice(plants))


# ---------------------------------------------------------------- 1. ranger post

GREEN = ("minecraft:grass_block", "minecraft:podzol")
FERNS = ["minecraft:fern", "minecraft:short_grass", "minecraft:fern", "minecraft:sweet_berry_bush"]


def forest_lot(w, h, d, seed, g=3):
    c = canvas(w, h, d)
    ground(c, g, "minecraft:grass_block", "minecraft:dirt", seed=seed, margin=4, patch=("minecraft:podzol", .6))
    return c, random.Random(seed), g


def ranger_cabin():
    c, rng, g = forest_lot(19, 14, 17, 311)
    LOG, W = S("minecraft:spruce_log", axis="y"), "minecraft:spruce_planks"
    box(c, 4, g, 4, 13, g + 4, 10, S("minecraft:stripped_spruce_log", axis="x"), W, LOG)
    k.fill(c, 4, g, 4, 13, g, 4, "minecraft:cobblestone"), k.fill(c, 4, g, 10, 13, g, 10, "minecraft:cobblestone")
    for x in (4, 13):
        for z in range(5, 10):
            k.fill(c, x, g + 1, z, x, g + 4, z, S("minecraft:stripped_spruce_log", axis="z"))
    gable(c, 4, 4, 13, 10, g + 4, "x", "minecraft:dark_oak_stairs", "minecraft:dark_oak_planks", W)
    k.fill(c, 3, g, 11, 14, g, 13, W)                   # porch under a lower roof
    for x in range(3, 15):
        for z, h in ((12, "top"), (13, "bottom")):
            k.put(c, x, g + 4, z, k.slab("minecraft:dark_oak_slab", h))
    for x in (3, 7, 10, 14):
        k.fill(c, x, g + 1, 13, x, g + 3, 13, LOG)
    for x in (4, 5, 6, 11, 12, 13):
        k.put(c, x, g + 1, 13, "minecraft:spruce_fence")
    for x, z in ((6, 10), (11, 10), (7, 4), (11, 4)):
        k.fill(c, x, g + 2, z, x + 1, g + 3, z, "minecraft:glass_pane") if z == 4 else k.fill(c, x, g + 2, z, x, g + 3, z, "minecraft:glass_pane")
    opening(c, 9, g + 1, 10, "minecraft:spruce_door", "north")
    k.fill(c, 2, g, 6, 3, g + 10, 8, "minecraft:cobblestone"), k.fill(c, 2, g + 7, 6, 2, g + 10, 8, AIR), k.put(c, 3, g + 11, 7, k.slab("minecraft:cobblestone_slab"))
    k.fill(c, 4, g + 1, 6, 4, g + 3, 8, "minecraft:cobblestone"), k.put(c, 4, g + 1, 7, S("minecraft:campfire", facing="east", lit=False, signal_fire=False, waterlogged=False)), k.put(c, 4, g + 2, 7, AIR)
    bed(c, 12, g + 1, 6, "north", "green"), k.put(c, 11, g + 1, 5, "minecraft:bookshelf"), chest(c, 12, g + 1, 9, "p19_small_ranger_post", "west")
    desk(c, 8, g + 1, 5, "south", "spruce", (9, 5)), k.put(c, 7, g + 1, 5, "minecraft:cartography_table"), eq(c, 5, g + 1, 5, CAP)
    stove(c, 5, g + 1, 9, "north"), k.put(c, 6, g + 1, 9, "minecraft:crafting_table"), crate(c, 7, g + 1, 9)
    k.put(c, 8, g + 6, 7, S("minecraft:spruce_log", axis="x")), k.fill(c, 5, g + 5, 7, 12, g + 5, 7, S("minecraft:stripped_spruce_log", axis="x")), k.put(c, 7, g + 4, 7, LAMP), k.put(c, 11, g + 4, 7, LAMP)
    for x in range(14, 17):                              # firewood and a chopping block
        k.fill(c, x, g + 1, 6, x, g + 1 + (x < 16), 7, S("minecraft:spruce_log", axis="z"))
    k.put(c, 15, g + 1, 11, S("minecraft:stripped_spruce_log", axis="y")), k.fill(c, 9, g, 14, 9, g, 16, "minecraft:gravel")
    k.fill(c, 1, g + 1, 12, 1, g + 4, 12, LOG), eq(c, 1, g + 5, 12, SUN)
    k.put(c, 5, g + 1, 12, k.stair("minecraft:spruce_stairs", "north")), crate(c, 13, g + 1, 12)
    scatter(c, g, rng, FERNS, GREEN), tidy(c)
    return c


def ranger_tower():
    c, rng, g = forest_lot(15, 21, 15, 322)
    LOG, W, FENCE = S("minecraft:spruce_log", axis="y"), "minecraft:spruce_planks", "minecraft:spruce_fence"
    T = g + 9
    for x in (4, 10):
        for z in (4, 10):
            k.fill(c, x, g + 1, z, x, T + 4, z, LOG), k.put(c, x, g, z, "minecraft:cobblestone")
    for y in (g + 4,):                                   # one ring and crossed braces
        k.fill(c, 5, y, 4, 9, y, 4, S("minecraft:stripped_spruce_log", axis="x")), k.fill(c, 5, y, 10, 9, y, 10, S("minecraft:stripped_spruce_log", axis="x"))
        k.fill(c, 4, y, 5, 4, y, 9, S("minecraft:stripped_spruce_log", axis="z")), k.fill(c, 10, y, 5, 10, y, 9, S("minecraft:stripped_spruce_log", axis="z"))
    for z in (4, 10):
        line(c, (5, g + 5, z), (9, T - 1, z), FENCE, keep=True), line(c, (9, g + 5, z), (5, T - 1, z), FENCE, keep=True)
    for x in (4, 10):
        line(c, (x, g + 5, 5), (x, T - 1, 9), FENCE, keep=True), line(c, (x, g + 5, 9), (x, T - 1, 5), FENCE, keep=True)
    k.fill(c, 2, T, 2, 12, T, 12, W), k.walls(c, 2, T + 1, 2, 12, T + 1, 12, FENCE)
    for y in range(T + 1, T + 5):
        for x in range(4, 11):
            for z in range(4, 11):
                edge = x in (4, 10) or z in (4, 10)
                corner = x in (4, 10) and z in (4, 10)
                k.put(c, x, y, z, LOG if corner else (W if y in (T + 1, T + 4) else "minecraft:glass_pane") if edge else AIR)
    for i in range(4):
        for x in range(3 + i, 12 - i):
            for z in range(3 + i, 12 - i):
                e = x in (3 + i, 11 - i) or z in (3 + i, 11 - i)
                f = "south" if z == 3 + i else "north" if z == 11 - i else "east" if x == 3 + i else "west"
                k.put(c, x, T + 5 + i, z, k.stair("minecraft:dark_oak_stairs", f) if e else AIR if i < 3 else "minecraft:dark_oak_planks")
    k.put(c, 7, T + 8, 7, "minecraft:dark_oak_planks")
    ladder(c, 9, g + 1, T, 9, "north"), k.fill(c, 9, g + 1, 10, 9, T - 1, 10, W), k.put(c, 9, T + 1, 9, AIR)
    opening(c, 7, T + 1, 4, "minecraft:spruce_door", "south")
    desk(c, 5, T + 1, 7, "east", "spruce", (5, 8)), k.put(c, 5, T + 1, 9, S("minecraft:cartography_table")), eq(c, 5, T + 1, 5, CAP), k.put(c, 5, T + 1, 6, k.slab("minecraft:spruce_slab", "top")), k.put(c, 5, T + 2, 6, st("supplementaries:globe", facing="east"))
    bed(c, 9, T + 1, 6, "north", "green"), chest(c, 7, T + 1, 9, "p19_small_ranger_post", "north"), k.put(c, 7, T + 7, 7, LAMP)
    k.put(c, 7, T + 9, 7, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False)) if T + 9 < c.sy else None
    eq(c, 12, T + 1, 12, SUN), k.put(c, 12, T, 12, W)
    for x, z, h in ((5, 5, 2), (6, 5, 1), (5, 6, 1)):    # stores between the legs
        for v in range(h):
            crate(c, x, g + 1 + v, z)
    k.put(c, 5, g + 1, 9, S("minecraft:hay_block", axis="x")), k.put(c, 8, g + 1, 5, "minecraft:crafting_table"), k.put(c, 6, g + 1, 9, S("minecraft:water_cauldron", level=2))
    scatter(c, g, rng, FERNS, GREEN), tidy(c)
    return c


def ranger_dugout():
    c, rng, g = forest_lot(19, 13, 17, 333)
    LOG, W = S("minecraft:dark_oak_log", axis="z"), "minecraft:spruce_planks"
    for x in range(19):                                  # turf mound, cut flat by the stone front
        for z in range(13):
            q = ((x - 9) / 8.2) ** 2 + ((z - 7) / 7) ** 2 + (noise(8, x, z, 3) - .5) * .2
            if q < 1 and (x, g, z) in c.blocks:
                h = g + round(6.6 * math.sqrt(1 - q))
                k.fill(c, x, g, z, x, h, z, "minecraft:dirt"), k.put(c, x, h, z, "minecraft:grass_block" if noise(9, x, z, 3) < .7 else "minecraft:moss_block")
    k.fill(c, 4, g - 1, 3, 14, g - 1, 11, "minecraft:cobblestone")
    for z in range(3, 12):                               # log barrel, floor one step below the ground
        for x in range(4, 15):
            for y in range(g - 1, g + 5):
                q = math.hypot((x - 9) / 5.4, max(0, y - g) / 4.9)
                if q <= 1:
                    k.put(c, x, y, z, W if y == g - 1 else LOG if q > .8 or z in (3, 11) else AIR)
    for x in range(2, 17):                               # retaining front with a round window
        for y in range(g - 1, g + 6):
            if math.hypot((x - 9) / 7.6, max(0, y - g) / 6.2) <= 1:
                k.put(c, x, y, 12, "minecraft:mossy_cobblestone" if noise(10, x, y, 2) > .55 else "minecraft:cobblestone")
    for x in range(5, 14):
        k.put(c, x, g + 4 - (abs(x - 9) > 3), 13, k.slab("minecraft:dark_oak_slab", "top"))
    k.fill(c, 8, g, 11, 8, g + 1, 13, AIR), k.door(c, 8, g, 12, "minecraft:dark_oak_door", "north"), k.fill(c, 7, g - 1, 13, 9, g - 1, 14, "minecraft:cobblestone"), k.fill(c, 7, g, 13, 9, g + 3, 14, AIR)
    for x in (7, 8, 9):
        k.put(c, x, g, 14, k.stair("minecraft:cobblestone_stairs", "south"))
    for x, y in ((11, 1), (12, 1), (11, 2), (12, 2)):
        k.fill(c, x, g + y, 11, x, g + y, 12, "minecraft:glass")
    for z in (5, 8):
        k.put(c, 9, g + 3, z, LAMP)
    k.fill(c, 4, g + 1, 7, 4, g + 7, 7, "minecraft:cobblestone"), k.put(c, 4, g + 8, 7, "minecraft:cobblestone_wall"), stove(c, 5, g, 7, "east")
    bed(c, 12, g, 5, "north", "brown"), bed(c, 12, g, 9, "north", "brown")
    desk(c, 7, g, 4, "south", "dark_oak", (8, 4)), k.put(c, 9, g, 4, "minecraft:cartography_table"), eq(c, 6, g, 4, CAP), chest(c, 6, g, 10, "p19_small_ranger_post", "east")
    crate(c, 5, g, 9), k.put(c, 5, g, 6, "minecraft:crafting_table"), k.put(c, 5, g, 8, S("minecraft:water_cauldron", level=3))
    k.fill(c, 15, g + 1, 14, 15, g + 3, 14, "minecraft:dark_oak_fence"), eq(c, 15, g + 4, 14, SUN)
    for z in (13, 14):
        k.put(c, 3, g + 1, z, S("minecraft:dark_oak_log", axis="z"))
    scatter(c, g, rng, FERNS, GREEN)
    for x in range(3, 16):
        for z in range(2, 11):
            y = next((v for v in range(12, g, -1) if (b := k.get(c, x, v, z)) and b != AIR), g)
            if y < 12 and k.get(c, x, y, z) == "minecraft:grass_block" and rng.random() < .22:
                k.put(c, x, y + 1, z, rng.choice(FERNS[:2]))
    tidy(c)
    return c


trio("p19_small_ranger_post", "Posto de guarda-florestal", "patrulha", "Vigia de incêndio, mapa da trilha e pernoite",
     [("", "cabana", [("Sala e varanda", 3, 7, 5)], ranger_cabin), ("_b", "torre de vigia", [("Depósito entre os pés", 3, 6, 5), ("Cabine de vigia", 12, 16, 14)], ranger_tower), ("_c", "abrigo semienterrado", [("Sala sob a relva", 2, 6, 4)], ranger_dugout)],
     ["minecraft:taiga", "minecraft:old_growth_pine_taiga", "minecraft:old_growth_spruce_taiga", "minecraft:forest", "regions_unexplored:blackwood_taiga"], 40, 3,
     table((2, [("bread", 4), ("sweet_berries", 4), ("map", 2), ("torch", 3)]), (1, [("iron_axe", 1), ("compass", 2), ("leather", 3), ("arrow", 3)])),
     ["O painel e o capacitor servem para o rádio, mas esperam ligação.", "A lareira e o fogão estão apagados."])


# ---------------------------------------------------------------- 2. radio hut

ROCKY = ("minecraft:stone", "minecraft:gravel", "minecraft:grass_block")


def rock_lot(w, h, d, seed, g=2, top="minecraft:grass_block"):
    c = canvas(w, h, d)
    ground(c, g, top, "minecraft:stone", seed=seed, margin=4, patch=("minecraft:stone", .5))
    return c, random.Random(seed), g


def dish(c, x, y, z, r, d, skin="minecraft:white_concrete"):
    """Refletor parabólico inclinado para o céu na direção d, com braço e alimentador."""
    dx, dz = VEC[d]
    n = math.sqrt(2)
    for a in range(-r - 1, r + 2):
        for b in range(-r - 1, r + 2):
            for e in range(-r - 1, r + 2):
                along = ((a * dx + e * dz) + b) / n                  # axis points up and outward
                rad = math.sqrt(max(0, a * a + b * b + e * e - along * along))
                if rad <= r + .3 and abs(along - rad * rad / (2.2 * r)) < .62:
                    k.put(c, x + a, y + b, z + e, skin)
    f = round(r * .75)
    line(c, (x, y, z), (x + dx * f, y + f, z + dz * f), BARS, keep=True), k.put(c, x + dx * f, y + f, z + dz * f, "minecraft:red_concrete")


def radio_relay():
    c, rng, g = rock_lot(17, 20, 15, 411)
    k.fill(c, 8, g, 4, 14, g, 10, "minecraft:andesite")
    for y in range(g + 1, g + 15):                       # square mast, red and white
        col = "minecraft:red_concrete" if (y - g - 1) // 3 % 2 == 0 else "minecraft:white_concrete"
        s = 0 if y < g + 8 else 1
        for x in (9 + s, 13 - s):
            for z in (5 + s, 9 - s):
                k.put(c, x, y, z, col)
        if (y - g) % 3 == 0:
            k.walls(c, 9 + s, y, 5 + s, 13 - s, y, 9 - s, BARS), [k.put(c, x, y, z, col) for x in (9 + s, 13 - s) for z in (5 + s, 9 - s)]
    k.fill(c, 11, g + 1, 6, 11, g + 14, 6, STEEL), ladder(c, 11, g + 1, g + 10, 7, "south"), k.fill(c, 9, g + 11, 5, 13, g + 11, 9, "minecraft:andesite_slab"), k.put(c, 11, g + 11, 7, AIR), ladder(c, 11, g + 11, g + 11, 7, "south")
    k.fill(c, 10, g + 15, 6, 12, g + 15, 8, k.slab("minecraft:polished_andesite_slab")), mast(c, 11, g + 15, g + 16, 7, BARS)
    for x, z, y in ((14, 7, 9), (8, 7, 12), (11, 10, 9)):   # drum antennas with short arms
        k.put(c, x, g + y, z, "minecraft:white_concrete"), k.put(c, x, g + y + 1, z, "minecraft:white_concrete")
        k.put(c, x + (x == 8) - (x == 14), g + y, z - (z == 10), STEEL, keep=True)
    # Equipment shelter: prefab with a mono-pitch roof.
    box(c, 2, g, 5, 7, g + 3, 10, "minecraft:light_gray_concrete", "minecraft:polished_andesite", "minecraft:gray_concrete")
    k.fill(c, 1, g + 4, 4, 8, g + 4, 7, k.slab("minecraft:polished_deepslate_slab", "top")), k.fill(c, 1, g + 4, 8, 8, g + 4, 11, k.slab("minecraft:polished_deepslate_slab")), k.fill(c, 2, g + 4, 5, 7, g + 4, 7, "minecraft:polished_deepslate")
    opening(c, 4, g + 1, 10, "minecraft:iron_door", "north"), k.put(c, 3, g + 2, 11, S("minecraft:stone_button", face="wall", facing="south", powered=False)), k.put(c, 5, g + 2, 9, S("minecraft:stone_button", face="wall", facing="north", powered=False))
    k.fill(c, 2, g + 2, 7, 2, g + 2, 8, "minecraft:glass")
    desk(c, 4, g + 1, 6, "south", "birch", (3, 6)), eq(c, 6, g + 1, 6, CAP), eq(c, 6, g + 2, 6, CAP), k.put(c, 5, g + 1, 6, "minecraft:bookshelf"), chest(c, 6, g + 1, 9, "p19_small_radio_hut", "west"), crate(c, 3, g + 1, 9), k.put(c, 4, g + 3, 8, STRIP)
    eq(c, 6, g + 5, 6, SUN), eq(c, 4, g + 5, 6, SUN)
    k.put(c, 7, g + 1, 11, "minecraft:gravel"), scatter(c, g, rng, ["minecraft:short_grass"], ("minecraft:grass_block",)), tidy(c)
    return c


def radio_cabin():
    c, rng, g = rock_lot(17, 19, 15, 422)
    W, TRIM = "minecraft:cobblestone", "minecraft:spruce_planks"
    box(c, 3, g, 4, 10, g + 4, 10, W, TRIM, "minecraft:stone_bricks")
    for x in range(3, 11):
        for z in range(4, 11):
            if noise(5, x, z, 2) > .7 and (x in (3, 10) or z in (4, 10)):
                k.put(c, x, g + 2, z, "minecraft:mossy_cobblestone")
    gable(c, 3, 4, 10, 10, g + 4, "x", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tiles", TRIM)
    opening(c, 5, g + 1, 10, "minecraft:spruce_door", "north"), k.fill(c, 7, g + 2, 10, 8, g + 3, 10, "minecraft:glass_pane"), k.fill(c, 3, g + 2, 7, 3, g + 3, 7, "minecraft:glass_pane"), k.fill(c, 6, g + 2, 4, 7, g + 3, 4, "minecraft:glass_pane")
    # Mast at the gable, tied to the roof.
    k.fill(c, 12, g, 6, 14, g, 8, "minecraft:stone_bricks"), k.fill(c, 13, g + 1, 7, 13, g + 6, 7, STEEL), k.fill(c, 13, g + 7, 7, 13, g + 14, 7, "minecraft:iron_bars")
    mast(c, 13, g + 14, g + 15, 7, BARS), k.fill(c, 11, g + 4, 7, 12, g + 4, 7, STEEL)
    for y, w in ((8, 3), (11, 2), (13, 1)):              # yagi booms
        k.fill(c, 13, g + y, 7 - w, 13, g + y, 7 + w, BARS), k.put(c, 13, g + y, 7, "minecraft:red_concrete")
    eq(c, 13, g + 1, 9, SUN), k.put(c, 13, g, 9, "minecraft:stone_bricks")
    bed(c, 9, g + 1, 6, "north", "red"), desk(c, 6, g + 1, 5, "south", "spruce", (7, 5)), eq(c, 8, g + 1, 5, CAP), k.put(c, 5, g + 1, 5, "minecraft:bookshelf"), k.put(c, 4, g + 1, 5, "minecraft:cartography_table")
    stove(c, 4, g + 1, 9, "east"), k.fill(c, 4, g + 2, 9, 4, g + 8, 9, W), k.put(c, 4, g + 9, 9, "minecraft:cobblestone_wall"), chest(c, 9, g + 1, 9, "p19_small_radio_hut", "west"), crate(c, 8, g + 1, 9)
    k.fill(c, 4, g + 5, 7, 9, g + 5, 7, S("minecraft:stripped_spruce_log", axis="x")), k.put(c, 6, g + 4, 7, LAMP)
    for x, z in ((1, 11), (2, 12)):
        k.put(c, x, g + 1, z, S("minecraft:spruce_log", axis="x"), keep=False) if (x, g, z) in c.blocks else None
    k.fill(c, 5, g, 11, 5, g, 13, "minecraft:gravel"), scatter(c, g, rng, ["minecraft:short_grass", "minecraft:fern"], ("minecraft:grass_block",)), tidy(c)
    return c


def radio_bunker():
    c, rng, g = rock_lot(19, 17, 17, 433)
    CON, DARK = "minecraft:light_gray_concrete", "minecraft:gray_concrete"
    cx, cz = 9, 7
    def ngon(x, z):                                      # octagon distance
        a, b = abs(x - cx), abs(z - cz)
        return max(a, b, (a + b) * .72)
    for y in range(g - 1, g + 5):                        # battered walls
        r = 6.2 - max(0, y - g - 1) * .5
        for x in range(19):
            for z in range(17):
                q = ngon(x, z)
                if q <= r and (x, g, z) in c.blocks:
                    k.put(c, x, y, z, "minecraft:polished_andesite" if y <= g else CON if q > 3.6 or y == g + 4 else AIR)
    for x in range(19):
        for z in range(17):
            if 3.6 < ngon(x, z) <= 4.8:
                k.put(c, x, g + 5, z, DARK)
    for x in (7, 8, 10, 11):                             # slit windows, all through the thick wall
        k.fill(c, x, g + 2, 1, x, g + 2, 3, AIR), k.put(c, x, g + 2, 3, "minecraft:glass_pane")
    for z in (6, 7, 8):
        k.fill(c, 13, g + 2, z, 15, g + 2, z, AIR), k.put(c, 13, g + 2, z, "minecraft:glass_pane")
    k.fill(c, 8, g + 1, 11, 10, g + 3, 14, CON), k.fill(c, 9, g + 1, 10, 9, g + 2, 14, AIR), k.fill(c, 9, g, 11, 9, g, 14, "minecraft:polished_andesite"), k.fill(c, 8, g + 3, 14, 10, g + 3, 14, "minecraft:yellow_concrete")
    k.door(c, 9, g + 1, 13, "minecraft:spruce_door", "north")
    desk(c, 8, g + 1, 4, "south", "birch", (9, 4)), eq(c, 10, g + 1, 4, PC, facing="south", state="off"), eq(c, 12, g + 1, 6, CAP), eq(c, 12, g + 1, 7, CAP)
    bed(c, 6, g + 1, 7, "north", "gray"), chest(c, 6, g + 1, 8, "p19_small_radio_hut", "east"), crate(c, 12, g + 1, 8), k.put(c, 7, g + 1, 10, "minecraft:crafting_table"), stove(c, 11, g + 1, 10, "north")
    for x in (8, 10):
        k.put(c, x, g + 4, 7, STRIP)
    # Dish on a pedestal, seen from far away; hatch ladder outside.
    k.fill(c, 9, g + 5, 7, 9, g + 6, 7, STEEL), k.fill(c, 8, g + 5, 7, 10, g + 5, 7, DARK), dish(c, 9, g + 8, 7, 4, "north"), k.fill(c, 9, g + 7, 7, 9, g + 8, 7, STEEL)
    mast(c, 6, g + 5, g + 10, 9, BARS), eq(c, 12, g + 5, 9, SUN)
    for x, z in ((3, 13), (15, 13), (16, 4), (2, 3)):
        rock(c, x, g, z, 1, ["minecraft:stone", "minecraft:andesite"], rng)
    scatter(c, g, rng, ["minecraft:short_grass"], ("minecraft:grass_block",)), tidy(c)
    return c


trio("p19_small_radio_hut", "Posto de rádio", "comunicação", "Repete o sinal entre vales e guarda o operador",
     [("", "repetidora", [("Abrigo de equipamentos", 2, 6, 4), ("Plataforma do mastro", 13, 18, 14)], radio_relay), ("_b", "cabana com mastro", [("Sala do operador", 2, 6, 4)], radio_cabin), ("_c", "bunker com antena", [("Sala de escuta", 2, 5, 4), ("Cobertura e refletor", 7, 15, 10)], radio_bunker)],
     ["minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:stony_peaks", "regions_unexplored:pine_slopes"], 44, 2,
     table((2, [("paper", 4), ("bread", 3), ("redstone", 3), ("copper_ingot", 3)]), (1, [("spyglass", 1), ("clock", 1), ("gold_nugget", 3), ("lapis_lazuli", 2)])),
     ["As antenas são cena. O modem sobre a mesa é real e espera um computador ligado."], era=4, organization="Atlas Corporation")


# ---------------------------------------------------------------- 3. water works

def sand_lot(w, h, d, seed, g=2):
    c = canvas(w, h, d)
    ground(c, g, "minecraft:coarse_dirt", "minecraft:sandstone", seed=seed, margin=4, patch=("minecraft:sandstone", .45))
    return c, random.Random(seed), g


def pipes(c, *pts, ends=()):
    pipe(c, list(pts), PIPE, ends)


def water_tower():
    c, rng, g = sand_lot(15, 20, 15, 511)
    LOG, W = S("minecraft:stripped_acacia_log", axis="y"), "minecraft:acacia_planks"
    for x, z in ((3, 3), (11, 3), (3, 11), (11, 11)):    # raking legs
        sx, sz = 1 if x < 7 else -1, 1 if z < 7 else -1
        leg(c, (x, g + 1, z), (x + sx, g + 8, z + sz), LOG), k.put(c, x, g, z, "minecraft:cut_sandstone")
    k.fill(c, 4, g + 5, 4, 10, g + 5, 4, S("minecraft:stripped_acacia_log", axis="x")), k.fill(c, 4, g + 5, 10, 10, g + 5, 10, S("minecraft:stripped_acacia_log", axis="x"))
    disc(c, 7, g + 8, 7, 5, W), disc(c, 7, g + 9, 7, 5, "minecraft:acacia_fence", 4.4)
    for y in range(g + 9, g + 14):                       # stave tank with iron hoops
        disc(c, 7, y, 7, 3.2, "minecraft:gray_concrete" if y in (g + 10, g + 12) else S("minecraft:stripped_spruce_log", axis="y"), 2.4), disc(c, 7, y, 7, 2, S("minecraft:water", level=0) if y < g + 13 else AIR)
    for i, r in enumerate((4, 2.8, 1.5)):
        disc(c, 7, g + 14 + i, 7, r, "minecraft:waxed_weathered_cut_copper")
    k.put(c, 7, g + 17, 7, st("supplementaries:wind_vane", wind_strength="0", waterlogged=False)) if g + 17 < c.sy else None
    # Valve room below, walls of mud brick, pump and riser up to the tank.
    box(c, 5, g, 5, 9, g + 4, 9, "minecraft:mud_bricks", "minecraft:cut_sandstone")
    k.fill(c, 5, g + 4, 5, 9, g + 4, 9, "minecraft:mud_bricks"), opening(c, 7, g + 1, 9, "minecraft:acacia_door", "north"), k.put(c, 5, g + 2, 7, "minecraft:glass_pane"), k.put(c, 9, g + 2, 7, "minecraft:glass_pane")
    pipes(c, (7, g + 2, 6), (7, g + 8, 6)), eq(c, 7, g + 1, 6, PUMP, facing="up"), eq(c, 6, g + 1, 6, "create:hand_crank", facing="up"), chest(c, 8, g + 1, 6, "p19_small_water_works", "south"), crate(c, 6, g + 1, 8), k.put(c, 8, g + 3, 8, LAMP)
    k.put(c, 7, g + 8, 7, W)
    ladder(c, 11, g + 1, g + 8, 7, "east"), k.fill(c, 10, g + 1, 7, 10, g + 7, 7, LOG), k.put(c, 11, g + 9, 7, AIR), k.put(c, 12, g + 9, 7, AIR)
    for z in (12, 13):                                   # trough
        k.put(c, 5, g + 1, z, S("minecraft:water_cauldron", level=3)) if (5, g, z) in c.blocks else None
    crate(c, 12, g + 1, 5), eq(c, 12, g + 1, 9, TANK), eq(c, 12, g + 2, 9, TANK)
    scatter(c, g, rng, ["minecraft:dead_bush"], ("minecraft:coarse_dirt",), .06), tidy(c)
    return c


def water_well():
    c, rng, g = sand_lot(19, 19, 17, 523)
    CUT, W = "minecraft:cut_sandstone", "minecraft:acacia_planks"
    # Farm wind pump: lattice, many-bladed wheel, tail.
    for x in (3, 9):
        for z in (4, 10):
            leg(c, (x, g + 1, z), (5 if x < 6 else 7, g + 11, 6 if z < 7 else 8), S("minecraft:stripped_spruce_log", axis="y"))
    for y, w in ((4, 2), (8, 1)):
        k.walls(c, 6 - w, g + y, 7 - w, 6 + w, g + y, 7 + w, "minecraft:spruce_fence")
    k.fill(c, 5, g + 12, 6, 7, g + 12, 8, W), k.fill(c, 6, g + 1, 7, 6, g + 12, 7, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, 6, g + 12, 7, STEEL)
    k.fill(c, 6, g + 13, 4, 6, g + 13, 11, STEEL), k.fill(c, 6, g + 12, 11, 6, g + 14, 12, "minecraft:red_concrete")
    for x in range(1, 12):
        for y in range(g + 8, c.sy):
            q = math.hypot(x - 6, y - g - 13)
            if q <= 4.3:
                k.put(c, x, y, 3, "minecraft:gray_concrete" if q < .6 else BARS if q < 1.6 or (x - 6) * (y - g - 13) == 0 or abs(x - 6) == abs(y - g - 13) else "minecraft:white_wool")
    disc(c, 6, g, 7, 2.3, CUT), disc(c, 6, g + 1, 7, 2.3, CUT, 1.3), disc(c, 6, g, 7, 1, S("minecraft:water", level=0)), disc(c, 6, g - 1, 7, 1, S("minecraft:water", level=0)), k.fill(c, 5, g - 2, 6, 7, g - 2, 8, "minecraft:sandstone")
    eq(c, 9, g + 1, 7, PUMP, facing="east"), k.put(c, 8, g + 1, 7, st(PIPE, east=True, west=True, north=False, south=False, up=False, down=False)), k.put(c, 10, g + 1, 7, st(PIPE, east=True, west=True, north=False, south=False, up=False, down=False))
    # Open-sided pump shed with tank, bench and stores.
    k.fill(c, 11, g, 4, 16, g, 11, CUT)
    k.fill(c, 16, g + 1, 4, 16, g + 3, 11, "minecraft:mud_bricks"), k.fill(c, 11, g + 1, 4, 16, g + 3, 4, "minecraft:mud_bricks"), k.fill(c, 11, g + 1, 11, 16, g + 3, 11, "minecraft:mud_bricks")
    k.fill(c, 11, g + 1, 5, 11, g + 3, 5, "minecraft:mud_bricks"), k.fill(c, 11, g + 1, 10, 11, g + 3, 10, "minecraft:mud_bricks"), k.fill(c, 11, g + 3, 6, 11, g + 3, 9, S("minecraft:stripped_acacia_log", axis="z"))
    for x in range(10, 18):
        k.fill(c, x, g + 4 + (x - 10) // 3, 3, x, g + 4 + (x - 10) // 3, 12, k.slab("minecraft:acacia_slab", "bottom" if (x - 10) % 3 < 2 else "top"))
    for x in (13, 14, 15, 16):
        for z in (4, 11):
            k.fill(c, x, g + 4, z, x, g + 3 + (x - 10) // 3, z, "minecraft:mud_bricks")
    k.fill(c, 16, g + 4, 4, 16, g + 5, 11, "minecraft:mud_bricks")
    for v in (1, 2):
        eq(c, 11 + 1, g + v, 7, TANK)
    k.put(c, 15, g + 1, 5, "minecraft:crafting_table"), k.put(c, 14, g + 1, 5, k.slab("minecraft:acacia_slab", "top")), eq(c, 14, g + 2, 5, "create:hand_crank", facing="up"), chest(c, 15, g + 1, 10, "p19_small_water_works", "west"), crate(c, 15, g + 1, 8), crate(c, 15, g + 2, 8), crate(c, 15, g + 1, 7)
    bed(c, 13, g + 1, 10, "west", "orange"), k.put(c, 14, g + 4, 8, LAMP)
    for x in (4, 5, 6, 7):
        k.put(c, x, g + 1, 13, S("minecraft:water_cauldron", level=3))
    scatter(c, g, rng, ["minecraft:dead_bush"], ("minecraft:coarse_dirt",), .06), tidy(c)
    return c


def water_filter():
    c, rng, g = sand_lot(21, 12, 19, 533)
    CUT, WALL, COP = "minecraft:cut_sandstone", "minecraft:smooth_sandstone", "minecraft:waxed_weathered_cut_copper"
    box(c, 3, g, 3, 17, g + 3, 9, WALL, CUT, "minecraft:mud_bricks")
    k.fill(c, 3, g + 1, 3, 17, g + 1, 3, "minecraft:mud_bricks"), k.fill(c, 3, g + 1, 9, 17, g + 1, 9, "minecraft:mud_bricks")
    vault(c, 3, 3, 17, 9, g + 4, "x", COP, 4, "minecraft:mud_bricks", 7, ends=WALL)
    for x in (5, 8, 12, 15):
        for z in (3, 9):
            k.fill(c, x, g + 2, z, x, g + 3, z, "minecraft:light_blue_stained_glass")
    opening(c, 10, g + 1, 9, "minecraft:acacia_door", "north")
    for x in (3, 17):                                    # round light in each gable
        k.fill(c, x, g + 4, 5, x, g + 5, 7, "minecraft:light_blue_stained_glass"), k.put(c, x, g + 6, 6, "minecraft:light_blue_stained_glass")
    for x in (5, 7, 9):                                  # three settling vessels on one header
        eq(c, x, g + 1, 4, TANK), eq(c, x, g + 2, 4, TANK)
    pipes(c, (5, g + 3, 4), (9, g + 3, 4), (11, g + 3, 4), (11, g + 1, 4)), eq(c, 12, g + 1, 4, PUMP, facing="east"), k.put(c, 13, g + 1, 4, st(PIPE, east=True, west=True, north=False, south=False, up=False, down=False))
    k.put(c, 14, g + 1, 4, S("minecraft:water_cauldron", level=3)), k.put(c, 16, g + 1, 4, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)), desk(c, 16, g + 1, 6, "west", "acacia"), chest(c, 16, g + 1, 8, "p19_small_water_works", "west")
    k.put(c, 14, g + 1, 8, "minecraft:crafting_table"), crate(c, 13, g + 1, 8), bed(c, 5, g + 1, 8, "west", "cyan"), crate(c, 6, g + 1, 8), k.put(c, 7, g + 1, 8, "minecraft:bookshelf")
    for x in (6, 14):
        k.put(c, x, g + 6, 6, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, x, g + 5, 6, LAMP), k.put(c, x, g + 7, 6, S("minecraft:chain", axis="y", waterlogged=False))
    # Three open beds in steps: gravel, sand, clean water.
    for i, fill in enumerate(("minecraft:gravel", "minecraft:sand", None)):
        x = 3 + i * 5
        x += i > 1 and 1 or 0
        k.fill(c, x, g - 1, 12, x + 4, g + 1, 16, CUT), k.fill(c, x + 1, g + 1, 13, x + 3, g + 1, 15, S("minecraft:water", level=0) if not fill else AIR)
        k.fill(c, x + 1, g, 13, x + 3, g, 15, fill or S("minecraft:water", level=0)), k.fill(c, x + 1, g + 1, 13, x + 3, g + 1, 15, S("minecraft:water", level=0))
    k.fill(c, 7, g + 1, 14, 8, g + 1, 14, S("minecraft:smooth_sandstone_slab", type="bottom", waterlogged=True))
    k.fill(c, 10, g, 10, 11, g, 11, CUT)
    scatter(c, g, rng, ["minecraft:dead_bush"], ("minecraft:coarse_dirt",), .06), tidy(c)
    return c


trio("p19_small_water_works", "Obra de água", "infraestrutura", "Capta, guarda ou limpa água em terra seca",
     [("", "caixa-d'água", [("Casa de válvulas", 2, 6, 4), ("Passarela do tanque", 10, 18, 12)], water_tower), ("_b", "poço com bomba", [("Poço e galpão da bomba", 2, 6, 4)], water_well), ("_c", "casa de filtros", [("Filtros e leitos", 2, 6, 4)], water_filter)],
     ["minecraft:desert", "minecraft:badlands", "minecraft:wooded_badlands", "biomesoplenty:dryland", "regions_unexplored:joshua_desert"], 40, 2,
     table((2, [("glass_bottle", 4), ("bread", 3), ("clay_ball", 3), ("cactus", 2)]), (1, [("bucket", 2), ("copper_ingot", 4), ("iron_ingot", 2), ("string", 2)])),
     ["A bomba, os tanques e os canos do Create são reais e estão desligados.", "A água dos leitos é comum: serve para encher balde."])


# ---------------------------------------------------------------- 4. trail shelter

def snow_lot(w, h, d, seed, g=2):
    c = canvas(w, h, d)
    ground(c, g, "minecraft:snow_block", "minecraft:stone", seed=seed, margin=4, patch=("minecraft:packed_ice", .8))
    return c, random.Random(seed), g


def snowed(c, seed, box_=None):
    tidy(c), k.finish(c), snow(c, seed, box_, 2, .75)
    c.finished = True
    return c


def shelter_igloo():
    c, rng, g = snow_lot(17, 13, 19, 612)
    SHELL, RIB, FLOOR = "minecraft:snow_block", "minecraft:orange_concrete", "minecraft:spruce_planks"
    cx, cz = 8, 7
    dome(c, cx, g + 1, cz, 6, 6, "minecraft:white_concrete", "minecraft:white_concrete", 6, AIR), disc(c, cx, g, cz, 5.3, FLOOR), disc(c, cx, g, cz, 6, "minecraft:gray_concrete", 5.4)
    for x in range(17):
        for z in range(14):
            if k.get(c, x, g + 1, z) == "minecraft:white_concrete":
                k.put(c, x, g + 1, z, RIB)
    for i in range(6):                                   # low windows
        a = math.radians(60 * i + 30)
        x, z = round(cx + 5.7 * math.cos(a)), round(cz + 5.7 * math.sin(a))
        if z < 12 and k.get(c, x, g + 2, z) not in (AIR, None):
            k.put(c, x, g + 2, z, "minecraft:light_blue_stained_glass")
    k.fill(c, 6, g + 1, 13, 10, g + 3, 16, "minecraft:white_concrete"), k.fill(c, 6, g + 3, 13, 6, g + 3, 16, AIR), k.fill(c, 10, g + 3, 13, 10, g + 3, 16, AIR), k.fill(c, 7, g + 4, 13, 9, g + 4, 16, k.slab("minecraft:smooth_quartz_slab"))
    k.fill(c, 7, g + 1, 12, 9, g + 2, 16, AIR), k.fill(c, 8, g + 3, 12, 8, g + 3, 16, AIR), k.fill(c, 7, g, 12, 9, g, 16, FLOOR)   # cold porch
    k.fill(c, 6, g + 1, 16, 10, g + 3, 16, RIB), k.fill(c, 7, g + 1, 16, 9, g + 2, 16, AIR), k.fill(c, 7, g + 1, 12, 9, g + 3, 12, "minecraft:white_concrete"), opening(c, 8, g + 1, 12, "minecraft:spruce_door", "north")
    crate(c, 7, g + 1, 14), k.put(c, 9, g + 1, 14, S("minecraft:spruce_log", axis="z"))
    bed(c, 4, g + 1, 6, "south", "orange"), bed(c, 12, g + 1, 6, "south", "orange"), desk(c, 8, g + 1, 3, "south", "spruce", (9, 3)), eq(c, 7, g + 1, 3, CAP), k.put(c, 6, g + 1, 3, "minecraft:bookshelf")
    stove(c, 10, g + 1, 3, "south"), chest(c, 5, g + 1, 10, "p19_small_trail_shelter", "north"), crate(c, 11, g + 1, 10), k.put(c, cx, g + 6, cz, STRIP)
    k.fill(c, 7, g + 1, 7, 9, g + 1, 8, "minecraft:orange_carpet"), mast(c, 14, g + 1, g + 7, 12, BARS), eq(c, 2, g + 2, 13, SUN), k.put(c, 2, g + 1, 13, STEEL)
    for z in (13, 15, 17):                               # route markers
        for x in (4, 12):
            k.fill(c, x, g + 1, z, x, g + 1 + (z != 15), z, "minecraft:spruce_fence") if z == 17 and (x, g, z) in c.blocks else None
    return snowed(c, 61)


def shelter_containers():
    c, rng, g = snow_lot(19, 16, 17, 627)
    def container(x1, y, z1, x2, z2, col, axis):
        """Contêiner oco: pele nervurada, cantos de aço e portas abertas em uma ponta."""
        k.fill(c, x1, y, z1, x2, y, z2, "minecraft:spruce_planks"), k.fill(c, x1, y + 1, z1, x2, y + 3, z2, AIR), k.fill(c, x1, y + 4, z1, x2, y + 4, z2, f"minecraft:{col}_concrete")
        for v in range(1, 4):
            for x in range(x1, x2 + 1):
                for z in range(z1, z2 + 1):
                    if x in (x1, x2) or z in (z1, z2):
                        k.put(c, x, y + v, z, STEEL if x in (x1, x2) and z in (z1, z2) else f"minecraft:{col}_concrete" if (x if axis == "x" else z) % 2 else f"minecraft:{col}_terracotta")
        k.fill(c, x1, y, z1, x2, y, z1, STEEL), k.fill(c, x1, y, z2, x2, y, z2, STEEL)
    for x, z in ((3, 6), (3, 10), (13, 6), (13, 10), (8, 6), (8, 10)):
        k.put(c, x, g, z, "minecraft:stone_bricks"), k.put(c, x, g + 1, z, "minecraft:stone_bricks")
    k.fill(c, 4, g + 1, 7, 12, g + 1, 9, AIR)
    container(3, g + 2, 6, 13, 10, "orange", "x"), container(8, g + 7, 3, 12, 13, "blue", "z")
    for z in (3, 4, 12, 13):                             # struts below the crossed box
        if z in (3, 13):
            for x in (8, 12):
                k.fill(c, x, g + 1, z, x, g + 6, z, STEEL), k.put(c, x, g, z, "minecraft:stone_bricks")
    k.fill(c, 4, g + 6, 7, 7, g + 6, 9, "minecraft:orange_concrete")
    # lower: day room
    k.fill(c, 5, g + 4, 10, 6, g + 4, 10, "minecraft:glass"), k.fill(c, 5, g + 4, 6, 6, g + 4, 6, "minecraft:glass"), opening(c, 3, g + 3, 8, "minecraft:spruce_door", "east")
    k.fill(c, 1, g + 2, 7, 2, g + 2, 9, "minecraft:spruce_slab"), k.fill(c, 1, g + 1, 7, 1, g + 1, 9, k.stair("minecraft:spruce_stairs", "east")), k.put(c, 2, g + 2, 8, k.slab("minecraft:spruce_slab", "top")), k.fill(c, 1, g + 2, 7, 1, g + 2, 9, AIR), k.fill(c, 2, g + 2, 7, 2, g + 2, 9, k.slab("minecraft:spruce_slab", "top"))
    stove(c, 5, g + 3, 7, "south"), k.put(c, 6, g + 3, 7, "minecraft:crafting_table"), crate(c, 7, g + 3, 7), k.put(c, 6, g + 3, 9, k.stair("minecraft:spruce_stairs", "south")), k.put(c, 7, g + 3, 9, k.slab("minecraft:spruce_slab", "top")), k.put(c, 8, g + 3, 9, k.stair("minecraft:spruce_stairs", "south"))
    eq(c, 12, g + 3, 7, CAP), chest(c, 12, g + 3, 9, "p19_small_trail_shelter", "west"), k.put(c, 6, g + 5, 8, STRIP), k.put(c, 9, g + 5, 9, STRIP)
    k.fill(c, 11, g + 3, 6, 11, g + 6, 6, "minecraft:orange_concrete"), ladder(c, 11, g + 3, g + 7, 7, "south")
    # upper: bunks north, watch window south
    k.fill(c, 9, g + 9, 13, 11, g + 9, 13, "minecraft:light_blue_stained_glass"), k.fill(c, 9, g + 9, 3, 11, g + 9, 3, "minecraft:glass_pane"), bed(c, 9, g + 8, 5, "north", "blue")
    desk(c, 11, g + 8, 11, "west", "spruce", (11, 12)), k.put(c, 9, g + 8, 12, "minecraft:cartography_table"), crate(c, 9, g + 8, 7), bed(c, 9, g + 8, 10, "north", "blue"), k.put(c, 10, g + 10, 5, STRIP), k.put(c, 10, g + 10, 10, STRIP)
    eq(c, 9, g + 12, 5, SUN), eq(c, 11, g + 12, 5, SUN), mast(c, 12, g + 12, g + 12, 13, BARS)
    for x, z in ((15, 6), (16, 7), (15, 7)):
        crate(c, x, g + 1, z) if (x, g, z) in c.blocks else None
    return snowed(c, 62)


def shelter_aframe():
    c, rng, g = snow_lot(17, 16, 17, 633)
    W, STAIR, BEAM = "minecraft:spruce_planks", "minecraft:deepslate_tile_stairs", S("minecraft:stripped_dark_oak_log", axis="y")
    x0, x1, z1, z2, F = 2, 14, 3, 12, g + 1
    k.fill(c, 3, g, z1, 13, g, z2, "minecraft:stone_bricks"), k.fill(c, 3, F, z1, 13, F, z2, W), k.fill(c, 5, F, z2 + 1, 11, F, z2 + 2, W)
    prof = [0, 0, 1, 1, 2, 2, 3, 3, 4, 5, 5]                # inset per layer: steeper than 45 degrees
    for i, s in enumerate(prof):
        a, b, y = x0 + s, x1 - s, F + 1 + i
        step = i + 1 < len(prof) and prof[i + 1] > s
        for z in range(z1 - 1, z2 + 2):
            k.put(c, a, y, z, k.stair(STAIR, "east") if step else "minecraft:deepslate_tiles"), k.put(c, b, y, z, k.stair(STAIR, "west") if step else "minecraft:deepslate_tiles")
            if z1 <= z <= z2:
                k.fill(c, a + 1, y, z, b - 1, y, z, AIR if z1 < z < z2 else W)
        for z in (z1 - 1, z2 + 1):
            k.put(c, a, y, z, BEAM), k.put(c, b, y, z, BEAM)
    k.fill(c, 7, F + 12, z1 - 1, 9, F + 12, z2 + 1, "minecraft:deepslate_tile_slab")
    for y in range(F + 1, F + 10):                       # glazed front
        s = prof[y - F - 1]
        for x in range(x0 + s + 2, x1 - s - 1):
            k.put(c, x, y, z2, BEAM if x == 8 and y > F + 3 else S("minecraft:stripped_dark_oak_log", axis="x") if y == F + 5 else "minecraft:light_blue_stained_glass")
    k.fill(c, 7, F + 1, z2, 9, F + 3, z2, W), opening(c, 8, F + 1, z2, "minecraft:dark_oak_door", "north")
    k.fill(c, 7, F, z2 + 3, 9, F, z2 + 3, k.stair("minecraft:spruce_stairs", "north"))
    k.fill(c, 5, F + 5, z1 + 1, 11, F + 5, 7, W), k.fill(c, 5, F + 6, 7, 11, F + 6, 7, "minecraft:spruce_fence")
    ladder(c, 8, F + 1, F + 5, 7, "south"), k.fill(c, 8, F + 1, 6, 8, F + 4, 6, S("minecraft:stripped_dark_oak_log", axis="y")), k.put(c, 8, F + 6, 7, AIR)
    bed(c, 6, F + 6, 5, "north", "red"), bed(c, 10, F + 6, 5, "north", "red"), crate(c, 8, F + 6, 4), k.fill(c, 7, F + 8, z1, 9, F + 8, z1, "minecraft:glass_pane")
    stove(c, 5, F + 1, 4, "south"), k.put(c, 6, F + 1, 4, "minecraft:crafting_table"), k.put(c, 4, F + 1, 4, S("minecraft:water_cauldron", level=2)), chest(c, 4, F + 1, 6, "p19_small_trail_shelter", "east")
    desk(c, 11, F + 1, 4, "south", "dark_oak", (10, 4)), eq(c, 12, F + 1, 4, CAP), k.put(c, 12, F + 1, 7, "minecraft:bookshelf"), k.fill(c, 6, F + 1, 9, 10, F + 1, 10, "minecraft:red_carpet")
    for z in (9, 10):
        k.put(c, 4, F + 1, z, k.stair("minecraft:spruce_stairs", "west")), k.put(c, 12, F + 1, z, k.stair("minecraft:spruce_stairs", "east"))
    k.put(c, 8, F + 11, 9, S("minecraft:chain", axis="y", waterlogged=False)), k.fill(c, 8, F + 9, 9, 8, F + 11, 9, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, 8, F + 8, 9, LAMP), k.put(c, 6, F + 4, 5, LAMP), k.put(c, 10, F + 4, 5, LAMP)
    k.fill(c, 15, g + 1, 13, 15, g + 3, 13, "minecraft:spruce_fence") if (15, g, 13) in c.blocks else None
    eq(c, 13, g + 1, 15, SUN)
    return snowed(c, 63)


trio("p19_small_trail_shelter", "Abrigo de trilha", "refúgio", "Pernoite e rádio para quem cruza a neve",
     [("", "iglu técnico", [("Sala redonda e antecâmara", 2, 7, 4)], shelter_igloo), ("_b", "contêineres cruzados", [("Sala de estar", 4, 7, 6), ("Beliche e mirante", 9, 12, 11)], shelter_containers), ("_c", "refúgio triangular", [("Sala", 3, 7, 5), ("Mezanino", 8, 13, 10)], shelter_aframe)],
     ["minecraft:snowy_taiga", "minecraft:snowy_slopes", "minecraft:grove", "minecraft:ice_spikes", "biomesoplenty:tundra", "regions_unexplored:frozen_tundra"], 40, 2,
     table((2, [("bread", 4), ("coal", 3), ("torch", 3), ("rabbit_stew", 1)]), (1, [("leather_boots", 1), ("iron_ingot", 2), ("white_wool", 3), ("map", 2)])),
     ["O fogão está apagado: use o carvão do baú.", "Painel solar, capacitor e rádio esperam ligação."], era=4)


# ---------------------------------------------------------------- 5. prospect mine

STONES = ["minecraft:stone", "minecraft:andesite", "minecraft:cobblestone", "minecraft:tuff"]
GEO = "advancedperipherals:geo_scanner"


def mine_adit():
    c, rng, g = rock_lot(19, 14, 19, 711, 3)
    for x in range(19):                                  # rocky knoll behind the portal
        for z in range(15):
            q = ((x - 9) / 8.6) ** 2 + ((z - 7) / 7.4) ** 2 + (noise(71, x, z, 3) - .4) * .35
            if q < 1 and (x, g, z) in c.blocks:
                h = g + round(8.4 * (1 - q) ** .55)
                for y in range(g, h + 1):
                    n = noise(72, x + y, z - y, 3)
                    k.put(c, x, y, z, "minecraft:andesite" if n > .66 else "minecraft:tuff" if n < .3 else "minecraft:stone")
                k.put(c, x, h, z, "minecraft:grass_block" if h > g + 2 and noise(73, x, z, 3) > .45 else "minecraft:stone")
    LOG, W = "minecraft:spruce_log", "minecraft:spruce_planks"
    for z in range(4, 15):                               # drive with timber sets
        k.fill(c, 7, g + 1, z, 11, g + 4, z, "minecraft:stone", keep=False) if z < 13 else None
        k.fill(c, 8, g + 1, z, 10, g + 3, z, AIR), k.fill(c, 8, g, z, 10, g, z, "minecraft:cobblestone")
        if z % 3 == 1 and z < 14:
            for x in (8, 10):
                k.fill(c, x, g + 1, z, x, g + 2, z, "minecraft:spruce_fence")
            k.fill(c, 8, g + 3, z, 10, g + 3, z, S(LOG, axis="x"))
    k.fill(c, 4, g + 1, 3, 13, g + 3, 6, AIR), k.fill(c, 4, g, 3, 13, g, 6, "minecraft:cobblestone")     # working chamber
    for x, y, z, o in ((3, 1, 4, "iron_ore"), (3, 2, 4, "iron_ore"), (3, 2, 5, "coal_ore"), (6, 1, 2, "copper_ore"), (7, 2, 2, "copper_ore"), (7, 1, 2, "copper_ore"), (12, 3, 2, "coal_ore"), (11, 2, 2, "coal_ore"), (14, 1, 5, "iron_ore")):
        k.put(c, x, g + y, z, "minecraft:" + o)
    for x in (4, 13):
        for z in (3, 6):
            k.fill(c, x, g + 1, z, x, g + 3, z, S("minecraft:stripped_spruce_log", axis="y"))
    k.fill(c, 9, g + 1, 4, 9, g + 1, 17, S("minecraft:rail", shape="north_south", waterlogged=False)), k.fill(c, 9, g, 15, 9, g, 17, "minecraft:cobblestone")
    eq(c, 5, g + 1, 3, GEO, orientation="north_up"), k.put(c, 6, g + 1, 3, "minecraft:crafting_table"), eq(c, 11, g + 1, 3, "create:mechanical_drill", facing="north"), eq(c, 11, g + 1, 4, "create:hand_crank", facing="south")
    chest(c, 12, g + 1, 6, "p19_small_prospect_mine", "north"), crate(c, 5, g + 1, 6), crate(c, 6, g + 1, 6), k.put(c, 6, g + 3, 4, LAMP), k.put(c, 12, g + 3, 4, LAMP), k.put(c, 9, g + 2, 7, AIR)
    for z in (9, 12):
        k.put(c, 9, g + 3, z, LAMP)
    for x in (7, 11):                                    # portal
        k.fill(c, x, g + 1, 14, x, g + 4, 14, S(LOG, axis="y"))
    k.fill(c, 6, g + 5, 14, 12, g + 5, 14, S(LOG, axis="x")), k.fill(c, 8, g + 4, 14, 10, g + 4, 14, W)
    for x in range(6, 13):
        k.put(c, x, g + 6, 14, k.slab("minecraft:spruce_slab")), k.put(c, x, g + 5, 15, k.slab("minecraft:spruce_slab", "top"))
    for x, z in ((4, 15), (5, 16), (4, 16)):             # spoil and tools outside
        if (x, g, z) in c.blocks:
            k.fill(c, x, g + 1, z, x, g + 1 + (x == 4 and z == 15), z, rng.choice(["minecraft:cobblestone", "minecraft:andesite"]))
    crate(c, 13, g + 1, 15), eq(c, 14, g + 1, 15, "create:depot")
    scatter(c, g, rng, ["minecraft:short_grass"], ("minecraft:grass_block",)), tidy(c)
    return c


def mine_silo():
    c, rng, g = rock_lot(21, 18, 15, 722, 3)
    LEG, CORR = "minecraft:polished_deepslate", "minecraft:light_gray_concrete"
    cx, cz = 14, 7
    k.fill(c, 10, g, 3, 18, g, 11, "minecraft:andesite")
    for x, z in ((11, 4), (17, 4), (11, 10), (17, 10)):
        k.fill(c, x, g + 1, z, x, g + 6, z, LEG)
    for i, r in enumerate((1.2, 2.2, 3.2)):              # hopper bottom
        disc(c, cx, g + 4 + i, cz, r, STEEL)
    k.put(c, cx, g + 3, cz, BARS)
    k.fill(c, 11, g + 6, 4, 17, g + 6, 4, STEEL), k.fill(c, 11, g + 6, 10, 17, g + 6, 10, STEEL)
    for y in range(g + 7, g + 13):
        disc(c, cx, y, cz, 3.2, "minecraft:gray_concrete" if y in (g + 7, g + 10) else CORR, 2.4)
    disc(c, cx, g + 7, cz, 2.2, "minecraft:cobblestone"), disc(c, cx, g + 8, cz, 2.2, "minecraft:cobblestone")
    disc(c, cx, g + 13, cz, 3.4, STEEL), disc(c, cx, g + 14, cz, 1.8, STEEL), ladder(c, cx, g + 1, g + 13, 11, "south"), k.fill(c, cx, g + 1, 10, cx, g + 13, 10, STEEL)
    # Conveyor gallery from the feed pit to the silo head.
    a, b = (2, g + 2), (cx - 2, g + 14)
    for x in range(2, cx - 1):
        y = round(a[1] + (b[1] - a[1]) * (x - 2) / (b[0] - 2))
        for z in (6, 7, 8):
            k.put(c, x, y, z, "minecraft:black_concrete" if z == 7 else STEEL), k.put(c, x, y - 1, z, STEEL if z != 7 else AIR, keep=True) if x > 2 else None
        if x > 2:
            k.fill(c, x, y - 1, 7, x, y - 1, 7, "minecraft:black_concrete")
        for z in (6, 8):
            k.put(c, x, y + 1, z, "minecraft:yellow_concrete" if x % 4 == 0 else BARS)
    for x in (6, 9):                                     # trestle
        y = round(a[1] + (b[1] - a[1]) * (x - 2) / (b[0] - 2)) - 2
        k.fill(c, x, g + 1, 6, x, y, 6, LEG), k.fill(c, x, g + 1, 8, x, y, 8, LEG)
    for x, z in ((3, 4), (3, 10), (2, 10), (4, 11), (2, 4)):
        k.put(c, x, g + 1, z, "minecraft:cobblestone") if (x, g, z) in c.blocks else None
    # Scale house between the legs.
    box(c, 4, g, 10, 9, g + 3, 13, "minecraft:spruce_planks", "minecraft:polished_andesite", S("minecraft:spruce_log", axis="y"))
    for x in range(3, 11):
        k.fill(c, x, g + 4, 9, x, g + 4, 11, k.slab("minecraft:deepslate_tile_slab", "top")), k.fill(c, x, g + 4, 12, x, g + 4, 14, k.slab("minecraft:deepslate_tile_slab"))
    k.fill(c, 5, g + 4, 11, 8, g + 4, 11, "minecraft:deepslate_tiles")
    opening(c, 9, g + 1, 12, "minecraft:spruce_door", "west"), k.fill(c, 6, g + 2, 13, 7, g + 2, 13, "minecraft:glass_pane"), k.put(c, 6, g + 2, 10, "minecraft:glass_pane")
    desk(c, 5, g + 1, 11, "south", "spruce"), eq(c, 6, g + 1, 11, CAP), chest(c, 8, g + 1, 11, "p19_small_prospect_mine", "south"), crate(c, 7, g + 1, 11), k.put(c, 7, g + 3, 12, LAMP)
    eq(c, 14, g + 1, 7, "create:depot"), eq(c, 12, g + 1, 5, "create:millstone"), crate(c, 16, g + 1, 5), crate(c, 16, g + 1, 6)
    k.put(c, 12, g + 5, 10, AIR), scatter(c, g, rng, ["minecraft:short_grass"], ("minecraft:grass_block",)), tidy(c)
    return c


def acessos_lavra(c):
    """Quatro prumadas de pedreira. O terreno encosta na escada na altura local.

    As variantes dividem a altura inicial. Abaixo do piso só gravamos apoios e
    degraus, sem preencher o vale nem limpar a rocha entre os pilares.
    """
    h = 42
    c.sy += h
    c.blocks = {(x, y + h, z): v for (x, y, z), v in c.blocks.items()}
    # Escolher os vãos entre equipamento, tenda e pilhas de pedra.
    norte, sul, oeste, leste = {(19, 19): (2, 7, 14, 13),
                                (21, 15): (9, 15, 5, 7),
                                (21, 19): (8, 6, 5, 15)}[c.sx, c.sz]
    for x, z, dx, dz, face in ((norte, 0, 0, 1, "north"), (sul, c.sz - 1, 0, -1, "south"),
                                (0, oeste, 1, 0, "west"), (c.sx - 1, leste, -1, 0, "east")):
        for y in range(h + 1):
            c.set(x + dx, y, z + dz, "minecraft:cobblestone")
            c.set(x, y, z, "minecraft:ladder", {"facing": face, "waterlogged": "false"})
        for i in range(4):
            px, pz = x + i * dx, z + i * dz
            if i > 0:
                c.set(px, h, pz, "minecraft:spruce_planks")
            for y in range(h + 1, h + 4):
                pos = px, y, pz
                old = c.blocks.get(pos)
                if old and old[0] not in ("minecraft:air", "minecraft:short_grass"):
                    raise ValueError(f"desembarque ocupado: {pos} {old[0]}")
                c.set(*pos, "minecraft:air")
    return h


def mine_drillcamp():
    c, rng, g = rock_lot(21, 17, 19, 733, 3)
    LOG, CLOTH = S("minecraft:stripped_spruce_log", axis="y"), "minecraft:green_wool"
    hx, hz = 6, 6
    k.fill(c, 3, g, 3, 9, g, 9, "minecraft:spruce_planks"), k.put(c, hx, g, hz, "minecraft:polished_deepslate")
    for x, z in ((2, 2), (10, 2), (2, 10), (10, 10)):     # derrick legs meet at a crown block
        leg(c, (x, g + 1, z), (hx + (x > hx) - (x < hx), g + 11, hz + (z > hz) - (z < hz)), LOG)
    for y, w in ((5, 3), (9, 1)):
        k.walls(c, hx - w, g + y, hz - w, hx + w, g + y, hz + w, "minecraft:spruce_fence", )
    k.fill(c, hx - 1, g + 12, hz - 1, hx + 1, g + 12, hz + 1, STEEL), k.fill(c, hx, g + 4, hz, hx, g + 11, hz, S("minecraft:chain", axis="y", waterlogged=False)), k.fill(c, hx, g + 2, hz, hx, g + 3, hz, STEEL)
    eq(c, hx, g + 1, hz, "create:mechanical_drill", facing="down"), k.put(c, hx, g + 13, hz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    eq(c, 9, g + 1, 6, PUMP, facing="west"), eq(c, 10, g + 1, 6, TANK), eq(c, 10, g + 2, 6, TANK), k.fill(c, 7, g + 1, 6, 8, g + 1, 6, st(PIPE, east=True, west=True, north=False, south=False, up=False, down=False))
    for x in range(3, 8):                                # core rack
        k.put(c, x, g + 1, 12, k.slab("minecraft:spruce_slab", "top")), k.put(c, x, g + 2, 12, S(("minecraft:basalt", "minecraft:deepslate", "minecraft:bone_block", "minecraft:basalt", "minecraft:deepslate")[x - 3], axis="z"))
    # Ridge tent, eleven deep blocks of canvas on poles, open to the rig.
    x1, x2, z1, z2 = 12, 18, 6, 14
    k.fill(c, x1, g, z1, x2, g, z2, "minecraft:spruce_planks")
    for i in range(4):
        for z in range(z1, z2 + 1):
            for x in {x1 + i, x2 - i}:
                k.fill(c, x, g + 1 + i, z, x, g + 1 + i + (i < 1), z, CLOTH if z % 4 else "minecraft:white_wool")
    for i in range(4):
        k.fill(c, x1 + 1 + i, g + 1, z1, x2 - 1 - i, g + 1 + i, z1, "minecraft:green_wool") if x1 + 1 + i <= x2 - 1 - i else None
    k.fill(c, 15, g + 1, z2 + 1, 15, g + 4, z2 + 1, "minecraft:spruce_fence"), k.fill(c, 15, g + 5, z1 - 1, 15, g + 5, z2 + 1, S("minecraft:stripped_spruce_log", axis="z"))
    bed(c, 13, g + 1, 9, "north", "green"), bed(c, 17, g + 1, 9, "north", "green"), crate(c, 15, g + 1, 7), eq(c, 14, g + 1, 7, GEO, orientation="north_up"), chest(c, 16, g + 1, 7, "p19_small_prospect_mine", "south")
    desk(c, 17, g + 1, 11, "west", "spruce"), k.put(c, 13, g + 1, 11, "minecraft:cartography_table"), crate(c, 13, g + 1, 13), k.put(c, 15, g + 3, 10, LAMP)
    k.put(c, 10, g + 1, 14, S("minecraft:campfire", facing="south", lit=False, signal_fire=False, waterlogged=False))
    for x, z in ((8, 14), (10, 16)):
        k.put(c, x, g + 1, z, S("minecraft:spruce_log", axis="z" if x == 8 else "x"))
    crate(c, 4, g + 1, 8), crate(c, 4, g + 1, 9), rock(c, 16, g, 3, 2, STONES, rng)
    scatter(c, g, rng, ["minecraft:short_grass"], ("minecraft:grass_block",)), tidy(c)
    return c


trio("p19_small_prospect_mine", "Lavra de prospecção", "mineração", "Procura e retira amostras de minério",
     [("", "boca de mina", [("Galeria e frente de lavra", 3, 7, 5)], mine_adit), ("_b", "silo e esteira", [("Balança e pé do silo", 3, 7, 5), ("Topo do silo", 13, 17, 14)], mine_silo), ("_c", "acampamento de sondagem", [("Sonda e barraca", 3, 8, 4)], mine_drillcamp)],
     ["minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:windswept_forest", "minecraft:stony_peaks", "minecraft:wooded_badlands"], 40, 3,
     table((2, [("raw_iron", 4), ("raw_copper", 4), ("coal", 4), ("torch", 3)]), (1, [("iron_pickaxe", 1), ("flint", 3), ("bread", 3), ("raw_gold", 1)])),
     ["A broca e a manivela do Create são reais e estão paradas.", "O geo scanner funciona ligado a um computador."])
