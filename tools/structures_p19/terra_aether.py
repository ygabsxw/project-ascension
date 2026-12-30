"""Observatórios do Aether Institute: a torre da fenda no pântano e a casa de medição nas ilhas do Aether."""
from structures_p19.terra_util import *

ROT = [(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)) for i in range(8)]
COPPER = "minecraft:waxed_weathered_cut_copper"


def drawing(c, cx, y, cz, r, line_state, node, base=None, nodes=7, twist=0.0):
    """Círculo traçado em um só gesto: aro externo que entra em espiral até o aro interno."""
    if base:
        disc(c, cx, y, cz, r, base)
    for ra in (r - .3, r * .34):
        disc(c, cx, y, cz, ra, line_state, ra - .5)
    for i in range(240):
        a = twist + i / 240 * math.tau * 1.25
        rr = r - .3 - (r * .66 - .3) * i / 240
        k.put(c, round(cx + math.cos(a) * rr), y, round(cz + math.sin(a) * rr), line_state)
    for i in range(nodes):
        a = twist + i * math.tau / nodes
        k.put(c, round(cx + math.cos(a) * (r - .4)), y, round(cz + math.sin(a) * (r - .4)), node)


def rift_tower(c, g, cx, cz):
    """Volume principal: embasamento, tambor de reboco com pilares, galeria e cúpula partida."""
    top = g + 8
    for y in range(g, top + 1):
        disc(c, cx, y, cz, 9, AIR)
        wall = "minecraft:stone_bricks" if y <= g + 1 or y == top else "supplementaries:daub"
        disc(c, cx, y, cz, 10, wall, 9.35)
    disc(c, cx, g, cz, 9.3, "minecraft:spruce_planks")
    disc(c, cx, g + 1, cz, 11, k.slab("minecraft:stone_brick_slab"), 10.35, keep=True)
    # Eight timber piers with stone feet, two windows between each pair.
    for i in range(16):
        a = i * math.tau / 16 + math.pi / 16
        px, pz = round(cx + math.cos(a) * 11), round(cz + math.sin(a) * 11)
        if i % 2:
            k.fill(c, px, g - 1, pz, px, g + 2, pz, "minecraft:stone_bricks")
            k.fill(c, px, g + 3, pz, px, top - 1, pz, S("minecraft:stripped_spruce_log", axis="y"))
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 4 * .0
        for off in (-.12, 0, .12):
            wx, wz = round(cx + math.cos(a + off) * 10), round(cz + math.sin(a + off) * 10)
            k.fill(c, wx, g + 3, wz, wx, g + 6, wz, "minecraft:light_blue_stained_glass_pane")
        fx, fz = round(cx + math.cos(a) * 11), round(cz + math.sin(a) * 11)
        k.put(c, fx, g + 2, fz, k.slab("minecraft:spruce_slab", "top"), keep=True)
    # Gallery.
    disc(c, cx, top, cz, 12, "minecraft:spruce_planks", 10.4)
    disc(c, cx, top, cz, 9.3, "minecraft:spruce_planks")
    disc(c, cx, top + 1, cz, 12, "minecraft:stone_brick_wall", 11.4)
    for i in range(32):
        a = i * math.tau / 32
        x, z = round(cx + math.cos(a) * 11), round(cz + math.sin(a) * 11)
        f = min(H4, key=lambda d: VEC[d][0] * math.cos(a) + VEC[d][1] * math.sin(a))
        k.put(c, x, top - 1, z, k.stair("minecraft:spruce_stairs", f, "top"), keep=True)
    return top


def broken(seed, bearing):
    """Vão da luneta mais painéis perdidos no lado do vento."""
    def missing(dx, dy, dz):
        a = (math.atan2(dz, dx) - bearing + math.pi) % math.tau - math.pi
        return abs(a) * math.hypot(dx, dz) < 2.6 and dy > 1 or (abs(a) < 1.5 and dy > 2 and noise(seed, dx * 2 + dz, dy * 2, 3) > .46)
    return missing


def orrery(c, x, y, z, r):
    """Planetário de latão suspenso, com braços de barra e corpos coloridos."""
    k.put(c, x, y, z, "minecraft:glowstone")
    for i, (a, body) in enumerate(((.4, "minecraft:lapis_block"), (2.3, "minecraft:copper_block"), (4.0, "minecraft:amethyst_block"))):
        rr = r - i
        ex, ez = round(x + math.cos(a) * rr), round(z + math.sin(a) * rr)
        line(c, (x, y, z), (ex, y, ez), S("minecraft:lightning_rod", facing="east" if abs(math.cos(a)) > .7 else "south", powered=False, waterlogged=False), keep=True)
        k.put(c, ex, y, ez, body)


LOOT = {
    "p19_aether_rift_observatory": table((3, [("paper", 4), ("book", 3), ("ink_sac", 2), ("glass_pane", 2), ("candle", 2)]),
                                         (2, [("ars_nouveau:source_gem", 4), ("amethyst_shard", 4), ("ars_nouveau:magebloom_fiber", 2), ("lapis_lazuli", 3)]),
                                         (1, ["spyglass", ("botania:mana_powder", 3), ("clock", 2)])),
    "p19_aether_rift_chamber": table((2, [("amethyst_shard", 4), ("ars_nouveau:source_gem", 3), ("quartz", 2)]),
                                     (1, [("botania:mana_pearl", 2), ("ender_pearl", 1), ("echo_shard", 1)]))}


@natural("p19_aether_rift_observatory", title="Observatório Arcano da Fenda", category="ciência", function="Observação do céu, registro e estudo de fonte e mana",
         era=5, organization="Aether Institute",
         biomes=["minecraft:dark_forest", "minecraft:swamp", "regions_unexplored:blackwood_taiga", "regions_unexplored:fen", "regions_unexplored:old_growth_bayou",
                 "biomesoplenty:ominous_woods", "biomesoplenty:bog", "biomesoplenty:mystic_grove", "bloomingnature:marshland"],
         placement=place("land", 10, 56, 1, 40), loot=LOOT, validation="pendente",
         floors=[("Câmara selada", 2, 9, 6), ("Salão e biblioteca", 10, 17, 14), ("Cúpula da luneta", 18, 30, 21)],
         manual=["A mesa do escriba e a câmara de imbuição voltam a trabalhar quando receberem fonte por jarros ou retransmissores próprios.",
                 "A piscina de mana está vazia. Aponte um dispersor abastecido por flores da casa do jogador.",
                 "A luneta é cenário: reaproveite cobre e latão com picareta."],
         recovery="Mesa do escriba, câmara, pedestais, piscina e dispersor saem com picareta. Esvazie antes de retirar.")
def rift_observatory():
    rng = random.Random(1905)
    c = canvas(45, 34, 45)
    g, cx, cz = 10, 24, 22
    ground(c, g, "minecraft:grass_block", seed=7, margin=7, patch=("minecraft:podzol", .56))
    strata(c, 7)
    # Slow bog on the west side and the worn way to the door.
    for x in range(3, 17):
        for z in range(28, 41):
            if math.hypot((x - 9) / 1.35, z - 34) < 3.6 + noise(5, x, z, 4) * 2.4:
                k.put(c, x, g, z, "minecraft:water")
                k.put(c, x, g - 1, z, "minecraft:mud")
                if noise(8, x, z, 1.5) > .78:
                    k.put(c, x, g + 1, z, "minecraft:lily_pad")
    path(c, [(26, 44), (25, 39), (24, 33)], 3, rng, ["minecraft:stone_bricks", "minecraft:mossy_stone_bricks", "minecraft:cobblestone", "minecraft:mossy_cobblestone"], g)
    top = rift_tower(c, g, cx, cz)

    # --- hall: the drawing in the middle, work along the wall
    drawing(c, cx, g, cz, 7, "minecraft:dark_prismarine", "minecraft:sea_lantern", "minecraft:polished_diorite", 6, .5)
    for a0 in range(0, 360, 9):
        a = math.radians(a0)
        x, z = round(cx + math.cos(a) * 8.6), round(cz + math.sin(a) * 8.6)
        if a0 % 45 in (18, 27) and not 70 < a0 < 110 and not (a0 > 335 or a0 < 25) and not 160 < a0 < 200:
            k.fill(c, x, g + 1, z, x, g + (5 if a0 % 2 else 3), z, "minecraft:bookshelf")
            k.put(c, x, g + (6 if a0 % 2 else 4), z, k.slab("minecraft:spruce_slab"))
    eq(c, cx - 1, g + 1, cz - 7, "ars_nouveau:scribes_table")
    k.put(c, cx - 1, g + 1, cz - 5, k.stair("minecraft:spruce_stairs", "south"))
    k.put(c, cx + 1, g + 1, cz - 7, "minecraft:lectern")
    eq(c, cx, g + 1, cz, "ars_nouveau:imbuement_chamber", facing="up")
    for dx, dz in ((-3, 0), (3, 0), (0, 3), (0, -3)):
        eq(c, cx + dx, g + 1, cz + dz, "ars_nouveau:arcane_pedestal", facing="up")
    eq(c, cx - 5, g + 1, cz + 5, "botania:mana_pool")
    k.put(c, cx - 6, g + 1, cz + 4, "botania:livingrock_bricks")
    k.put(c, cx - 6, g + 2, cz + 4, "botania:livingwood_log")
    eq(c, cx - 6, g + 3, cz + 4, "botania:mana_spreader")
    for x, z in ((cx + 5, cz + 6), (cx + 6, cz + 5)):
        eq(c, x, g + 1, z, "ars_nouveau:source_jar", fill=0)
    k.put(c, cx + 6, g + 1, cz - 5, st("supplementaries:globe_sepia", facing="west"))
    chest(c, cx - 6, g + 1, cz - 5, "p19_aether_rift_observatory", "south")
    orrery(c, cx, g + 6, cz, 5)
    k.put(c, cx, g + 7, cz, S("minecraft:chain", axis="y", waterlogged=False))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        k.put(c, round(cx + math.cos(a) * 7), top - 1, round(cz + math.sin(a) * 7), k.lantern(True))

    # --- dome level: telescope on a stone pier, cabinet of plates, one bed rolled up
    dome(c, cx, top + 1, cz, 9.4, 10, "minecraft:light_blue_stained_glass", COPPER, 8, AIR, broken(31, math.radians(-52)))
    disc(c, cx, top + 1, cz, 9.4, "minecraft:stone_bricks", 8.8)
    disc(c, cx, top + 2, cz, 9.4, COPPER, 8.8)
    disc(c, cx, top, cz, 3, "minecraft:polished_andesite")
    disc(c, cx, top, cz, 6, COPPER, 5.3)
    for y in (1, 2):
        disc(c, cx, top + y, cz, 1.2, "minecraft:stone_bricks")
    k.put(c, cx, top + 3, cz, "create:brass_casing")
    b0 = math.radians(-52)
    ux, uz = math.cos(b0), math.sin(b0)
    tube(c, (cx - ux * 2.4, top + 3, cz - uz * 2.4), (cx + ux * 8.6, top + 12, cz + uz * 8.6), 1.1, "minecraft:waxed_exposed_cut_copper", "minecraft:black_concrete", 1.6)
    tube(c, (cx + ux * 7.8, top + 11.4, cz + uz * 7.8), (cx + ux * 8.8, top + 12.2, cz + uz * 8.8), 1.9, "create:brass_block", "minecraft:light_blue_stained_glass")
    k.put(c, round(cx - ux * 3), top + 2, round(cz - uz * 3), S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.put(c, round(cx - ux * 4), top + 1, round(cz - uz * 4), k.stair("minecraft:spruce_stairs", "west"))
    for a0 in (150, 163, 176, 189, 202):
        a = math.radians(a0)
        x, z = round(cx + math.cos(a) * 7.6), round(cz + math.sin(a) * 7.6)
        k.put(c, x, top + 1, z, st("minecraft:chiseled_bookshelf", facing="east"))
        k.put(c, x, top + 2, z, "supplementaries:book_pile" if a0 % 2 else S("minecraft:candle", candles=2, lit=False, waterlogged=False))
    k.put(c, cx + 3, top + 1, cz + 6, "minecraft:cartography_table")
    k.put(c, cx + 2, top + 1, cz + 6, st("handcrafted:spruce_table"))
    k.put(c, cx + 2, top + 2, cz + 6, st("supplementaries:globe", facing="north"))
    chest(c, cx - 5, top + 1, cz + 5, "p19_aether_rift_observatory", "north")
    # Glass that fell in, already swept to one side.
    for x, z in ((cx + 5, cz - 5), (cx + 6, cz - 4), (cx + 4, cz - 6), (cx + 5, cz - 4)):
        k.put(c, x, top + 1, z, "minecraft:light_blue_carpet")
    # Door to the gallery, south.
    k.fill(c, cx, top + 1, cz + 9, cx, top + 3, cz + 10, AIR)
    k.put(c, cx, top + 3, cz + 9, "minecraft:stone_bricks")
    opening(c, cx, top + 1, cz + 9, "mcwdoors:spruce_classic_door", "north")

    # --- stair turret with its own cone roof
    sx, sz = cx + 12, cz
    spiral(c, sx, sz, 2, top, "minecraft:stone_brick_stairs", S("minecraft:stripped_spruce_log", axis="y"), "minecraft:stone_bricks", "minecraft:stone_bricks", 2.75)
    for i, r in enumerate((3.4, 2.6, 1.7, .9, 0)):
        disc(c, sx, top + 5 + i, sz, r, "minecraft:dark_prismarine")
    disc(c, sx, top + 4, sz, 3.4, k.slab("minecraft:spruce_slab", "top"), 2.8)
    mast(c, sx, top + 10, top + 10, sz)
    for y in (g + 4, top + 2):
        for dx, dz in ((3, 0), (0, 3), (0, -3)):
            k.put(c, sx + dx, y, sz + dz, "minecraft:glass_pane")
    for y in (g, top):
        for x in (cx + 9, cx + 10):
            k.fill(c, x, y + 1, sz, x, y + 3, sz, AIR)
            k.put(c, x, y, sz, "minecraft:stone_bricks")
            k.protect(c, (x, y + 1, sz), (x, y + 2, sz))
    k.put(c, cx + 10, g + 3, sz, "minecraft:chiseled_stone_bricks")
    for y in (5, 13, 20):
        k.put(c, sx - 1, y + 2, sz + 1, k.lantern(True), keep=True)

    # --- sealed chamber: perfect circle under the hall
    for y in range(2, 10):
        r = 8.2 if y < 7 else 8.2 - (y - 6) * 1.4
        disc(c, cx, y, cz, r + 1, "minecraft:deepslate_bricks")
        if 2 < y < 9:
            disc(c, cx, y, cz, r - .3, AIR)
    disc(c, cx, 1, cz, 8, "minecraft:deepslate_bricks")
    disc(c, cx, 2, cz, 8, "minecraft:polished_deepslate")
    drawing(c, cx, 2, cz, 7.4, "minecraft:calcite", "minecraft:sea_lantern", "minecraft:polished_deepslate", 7, .2)
    disc(c, cx, 2, cz, 1.2, "ars_nouveau:smooth_sourcestone")
    k.put(c, cx, 2, cz, "minecraft:crying_obsidian")
    for i in range(7):
        a = .2 + (i + .5) * math.tau / 7
        x, z = round(cx + math.cos(a) * 7.7), round(cz + math.sin(a) * 7.7)
        k.fill(c, x, 3, z, x, 6, z, "ars_nouveau:sourcestone_large_bricks")
        a = .2 + i * math.tau / 7
        eq(c, round(cx + math.cos(a) * 5), 3, round(cz + math.sin(a) * 5), "ars_nouveau:arcane_pedestal", facing="up") if i not in (0, 3) else None
    k.put(c, cx, 8, cz, k.lantern(True, True))
    chest(c, cx - 6, 3, cz, "p19_aether_rift_chamber", "east")
    for x in range(cx + 8, cx + 11):
        k.fill(c, x, 2, cz - 1, x, 6, cz + 1, "minecraft:deepslate_bricks")
        k.fill(c, x, 3, cz, x, 4, cz, AIR)
    k.fill(c, cx + 7, 3, cz, cx + 7, 4, cz, AIR)
    opening(c, cx + 9, 3, cz, "mcwdoors:metal_reinforced_door", "west")

    # --- library wing to the west and porch to the south
    lib = AETHER.with_(roof_pitch=None, cornice="minecraft:dark_prismarine_stairs", trim_slab="minecraft:spruce_slab", sill="minecraft:spruce_stairs")
    w = k.Building(c, 3, 15, 14, 27, g, 1, 5, lib, rng, bay=4)
    w.shell(bands=False).windows(("north", "south", "west"), h=2, lintel=True)
    w.pitched_roof("x", 1)
    k.fill(c, 13, g, 20, 14, g, 23, "minecraft:spruce_planks")
    k.fill(c, 12, g + 1, 20, 16, g + 3, 23, AIR)
    for x in (13, 14):
        for z in (19, 24):
            k.fill(c, x, g, z, x, g + 5, z, "minecraft:stone_bricks")
        k.fill(c, x, g + 4, 19, x, g + 4, 24, S("minecraft:stripped_spruce_log", axis="z"))
        k.fill(c, x, g + 5, 19, x, g + 5, 24, k.slab("minecraft:dark_prismarine_slab"))
    for z in (17, 19, 23):
        k.fill(c, 6, g + 1, z, 9, g + 2, z, "minecraft:bookshelf")
        k.put(c, 7, g + 3, z, "supplementaries:book_pile")
    k.fill(c, 5, g + 1, 25 - 1, 5, g + 1, 24, st("handcrafted:spruce_desk", facing="east", color="none"))
    k.put(c, 6, g + 1, 21, st("handcrafted:spruce_desk", facing="north", color="none"))
    k.put(c, 7, g + 1, 21, st("handcrafted:spruce_desk", facing="north", color="none"))
    k.put(c, 6, g + 2, 21, S("cluttered:book_open", facing="north", waterlogged=False))
    k.put(c, 7, g + 2, 21, S("minecraft:candle", candles=3, lit=False, waterlogged=False))
    k.put(c, 5, g + 1, 21, k.stair("minecraft:spruce_stairs", "west"))
    k.fill(c, 5, g + 1, 17, 5, g + 2, 18, st("ars_nouveau:archwood_planks"))
    k.put(c, 5, g + 3, 17, "minecraft:potted_dead_bush")
    chest(c, 11, g + 1, 17, "p19_aether_rift_observatory", "south", barrel=True)
    for x in (6, 10):
        k.fill(c, x, g + 5, 17, x, g + 5, 25, S("minecraft:stripped_spruce_log", axis="z"))
        k.put(c, x, g + 4, 20, k.lantern(True))
    # Porch with steps.
    k.fill(c, cx - 2, g, cz + 10, cx + 2, g, cz + 13, "minecraft:stone_bricks")
    k.fill(c, cx - 2, g + 1, cz + 11, cx + 2, g + 5, cz + 14, AIR)
    for x in (cx - 3, cx + 3):
        k.fill(c, x, g, cz + 11, x, g + 1, cz + 13, "minecraft:stone_bricks")
        k.fill(c, x, g + 2, cz + 13, x, g + 4, cz + 13, S("minecraft:stripped_spruce_log", axis="y"))
        k.put(c, x, g + 2, cz + 11, "minecraft:stone_brick_wall")
        k.put(c, x, g + 2, cz + 12, "minecraft:stone_brick_wall")
    for i in range(4):
        k.fill(c, cx - 4 + i, g + 5 + i, cz + 9, cx - 4 + i, g + 5 + i, cz + 14, k.stair("minecraft:dark_prismarine_stairs", "east"), keep=True)
        k.fill(c, cx + 4 - i, g + 5 + i, cz + 9, cx + 4 - i, g + 5 + i, cz + 14, k.stair("minecraft:dark_prismarine_stairs", "west"), keep=True)
        k.fill(c, cx - 3 + i, g + 5 + i, cz + 13, cx + 3 - i, g + 5 + i, cz + 13, "supplementaries:daub", keep=True)
    k.fill(c, cx, g + 8, cz + 11, cx, g + 8, cz + 14, "minecraft:dark_prismarine")
    k.put(c, cx, g + 4, cz + 13, k.lantern(True))
    k.fill(c, cx - 1, g + 1, cz + 9, cx, g + 3, cz + 10, AIR)
    k.fill(c, cx - 1, g + 3, cz + 10, cx, g + 3, cz + 10, "minecraft:chiseled_stone_bricks")
    wide_door(c, cx - 1, g + 1, cz + 10, "mcwdoors:spruce_classic_door", "north", 1, 0)

    # --- garden of standing stones, repeating the drawing outside
    gx, gz = 36, 37
    for i in range(7):
        a = i * math.tau / 7 + .4
        x, z = round(gx + math.cos(a) * 4.6), round(gz + math.sin(a) * 4.6)
        if (x, z) != (gx, gz) and i != 4:
            k.fill(c, x, g + 1, z, x, g + 2 + i % 3, z, rng.choice(["minecraft:mossy_cobblestone", "ars_nouveau:sourcestone", "minecraft:tuff"]))
        elif i == 4:
            k.fill(c, x, g + 1, z, x + 2, g + 1, z, "ars_nouveau:sourcestone")
    disc(c, gx, g, gz, 3, "minecraft:calcite", 2.2)
    k.put(c, gx, g + 1, gz, k.lantern(False, True))
    for x, z, h in ((7, 7, 8), (17, 5, 7), (38, 8, 9), (41, 27, 7)):
        k.tree(c, x, g + 1, z, "dark_oak", rng, h)
    k.scatter_plants(c, 1, 1, 43, 43, rng, .22, ["minecraft:fern", "minecraft:short_grass", "minecraft:short_grass", "minecraft:brown_mushroom", "minecraft:blue_orchid", "minecraft:fern"], g + 1)
    wash(c, rng, .3, (0, g, 0, 44, 33, 44))
    tidy(c)
    return c


# --------------------------------------------------------------------------- sky observatory

HS, HB, HT = "aether:holystone", "aether:holystone_bricks", "deep_aether:holystone_tiles"
SKY_LOOT = {"p19_aether_sky_observatory": table((3, [("paper", 4), ("book", 2), ("copper_ingot", 3), ("glass_pane", 2), ("feather", 3)]),
                                                (2, [("aether:ambrosium_shard", 4), ("aether:zanite_gemstone", 2), ("amethyst_shard", 2), ("ars_nouveau:source_gem", 2)]),
                                                (1, [("spyglass", 1), ("compass", 2), ("aether:blue_berry", 3)]))}


@natural("p19_aether_sky_observatory", title="Observatório das Ilhas", category="ciência", function="Medição do céu e da deriva das ilhas",
         era=5, organization="Aether Institute", dimension="aether:the_aether",
         biomes=["aether:skyroot_meadow", "aether:skyroot_grove", "aether:skyroot_woodland", "deep_aether:golden_heights", "deep_aether:aerlavender_fields"],
         placement=place("land", 6, 56, 1, 44), loot=SKY_LOOT, validation="pendente",
         floors=[("Rotunda de trabalho", 6, 12, 10), ("Terraço da luneta", 13, 22, 16)],
         manual=["O telescópio é cenário de cobre e latão. O piso do terraço traz o norte medido.",
                 "Altar, freezer e incubadora esperam ambrósio do jogador."],
         recovery="Altar, freezer, incubadora e jarros saem com picareta. Colunas e azulejos voltam como pedra clara.")
def sky_observatory():
    rng = random.Random(1906)
    c = canvas(47, 38, 47)
    g, cx, cz = 6, 25, 22
    ground(c, g, "aether:aether_grass_block", "aether:aether_dirt", seed=61, margin=9)
    strata(c, 3, HS, ("aether:aether_dirt",))
    # Rotunda: battered base, twelve bays between paired half-columns.
    top = g + 7
    for y in range(g - 1, top + 1):
        disc(c, cx, y, cz, 12, HS if y < g + 1 else HB, 11.3 if y > g else -1)
        if g < y < top:
            disc(c, cx, y, cz, 11.2, AIR)
    disc(c, cx, g, cz, 11.2, HT)
    disc(c, cx, g + 1, cz, 13, k.slab("aether:holystone_brick_slab"), 12.4, keep=True)
    disc(c, cx, top, cz, 13, HB)
    disc(c, cx, top, cz, 12.3, HT)
    disc(c, cx, top - 1, cz, 13, HS, 12.4, keep=True)
    for i in range(12):
        a = i * math.tau / 12 + math.pi / 12
        for off in (-.07, .07):
            x, z = round(cx + math.cos(a + off) * 13), round(cz + math.sin(a + off) * 13)
            k.fill(c, x, g + 1, z, x, top - 1, z, st("aether:pillar", axis="y"))
        b = a + math.pi / 12
        for off in (-.09, 0, .09):
            x, z = round(cx + math.cos(b + off) * 12), round(cz + math.sin(b + off) * 12)
            k.fill(c, x, g + 3, z, x, g + 5, z, "aether:quicksoil_glass")
    # Parapet of the terrace and the open colonnade above it.
    disc(c, cx, top + 1, cz, 13, "aether:holystone_brick_wall", 12.3)
    for i in range(12):
        a = i * math.tau / 12 + math.pi / 12
        x, z = round(cx + math.cos(a) * 10), round(cz + math.sin(a) * 10)
        broken_col = i in (4, 5)
        h = {4: 3, 5: 5}.get(i, 8)
        k.fill(c, x, top + 1, z, x, top + h, z, st("aether:pillar", axis="y"))
        k.put(c, x, top + 1, z, "deep_aether:chiseled_holystone")
        if not broken_col:
            k.put(c, x, top + 8, z, st("aether:pillar_top", facing="up"))
    for x in range(cx - 12, cx + 13):
        for z in range(cz - 12, cz + 13):
            d = math.hypot(x - cx, z - cz)
            a = math.atan2(z - cz, x - cx) % math.tau
            if 9.2 < d < 11.2 and not math.radians(118) < a < math.radians(195):
                k.put(c, x, top + 9, z, HB)
                k.put(c, x, top + 10, z, COPPER if 9.8 < d < 10.7 else k.slab("aether:holystone_brick_slab"))
    for x, z, s in ((cx - 9, cz + 6, HB), (cx - 8, cz + 7, HB), (cx - 10, cz + 4, k.slab("aether:holystone_brick_slab"))):   # fallen lintel, stacked aside
        k.put(c, x, top + 1, z, s)
    # Terrace floor: meridian line and graduated circle.
    drawing(c, cx, top, cz, 9, COPPER, "deep_aether:gilded_holystone_bricks", HT, 12, 0)
    k.fill(c, cx, top, cz - 12, cx, top, cz + 12, "aether:zanite_block")
    # Fork mount and twenty-block tube.
    for y in (1, 2):
        disc(c, cx, top + y, cz, 3 - y * .6, HB)
    bx, by, bz = math.cos(2.2) * .62, .62, math.sin(2.2) * .62
    L = math.sqrt(bx * bx + by * by + bz * bz)
    u = (bx / L, by / L, bz / L)
    p0 = (cx, top + 8, cz)
    hx, hz = -u[2] / math.hypot(u[0], u[2]), u[0] / math.hypot(u[0], u[2])
    for s in (-1, 1):
        line(c, (round(cx + hx * 2 * s), top + 3, round(cz + hz * 2 * s)), (round(cx + hx * 3.4 * s), top + 8, round(cz + hz * 3.4 * s)), "minecraft:waxed_oxidized_cut_copper", thick=0)
        tube(c, (cx + hx * 2.2 * s, top + 8, cz + hz * 2.2 * s), (cx + hx * 4.6 * s, top + 8, cz + hz * 4.6 * s), 1.3, "create:brass_block")
    disc(c, cx, top + 3, cz, 2.6, "minecraft:waxed_oxidized_cut_copper")
    tube(c, tuple(p0[i] - u[i] * 7 for i in range(3)), tuple(p0[i] + u[i] * 12 for i in range(3)), 1.7, "minecraft:waxed_exposed_cut_copper", "minecraft:black_concrete", 2.4, "minecraft:light_blue_stained_glass")
    for t in (-6.5, -1, 4, 11.2):
        tube(c, tuple(p0[i] + u[i] * t for i in range(3)), tuple(p0[i] + u[i] * (t + 1.2) for i in range(3)), 2.2 + (t + 7) * .05, "create:brass_block", None if t < 11 else "minecraft:light_blue_stained_glass")
    e = tuple(round(p0[i] - u[i] * 9) for i in range(3))
    tube(c, tuple(p0[i] - u[i] * 7 for i in range(3)), tuple(p0[i] - u[i] * 9.5 for i in range(3)), .6, "create:brass_block")
    k.put(c, cx + 4, top + 1, cz - 4, k.stair("aether:skyroot_stairs", "east"))
    k.put(c, cx + 6, top + 1, cz - 3, S("minecraft:lectern", facing="west", has_book=False, powered=False))
    # Outer stair hugging the rotunda, from the west lawn to the terrace.
    pts = []
    for j in range(2000):
        a = math.radians(95) + j / 2000 * math.radians(120)
        q = (round(cx + math.cos(a) * 14.4), round(cz + math.sin(a) * 14.4))
        if not pts or q != pts[-1] and (abs(q[0] - pts[-1][0]) + abs(q[1] - pts[-1][1]) == 1):
            pts.append(q)
    y = g
    for i, (x, z) in enumerate(pts):
        up = i % 3 == 2 and y < top
        if up:
            y += 1
        a = math.atan2(z - cz, x - cx)
        for w in (0, 1, 2):
            px, pz = round(x + math.cos(a) * w * .9), round(z + math.sin(a) * w * .9)
            k.fill(c, px, g, pz, px, y, pz, HB)
            k.fill(c, px, y + 1, pz, px, y + 4, pz, AIR)
            if w == 2:
                k.fill(c, px, y + 1, pz, px, y + 1, pz, "aether:holystone_brick_wall")
        if y == top:
            last = (x, z)
    a = math.atan2(last[1] - cz, last[0] - cx)
    for r in (12, 12.5, 13, 13.6, 14.4):
        for o in (-.06, 0, .06):
            x, z = round(cx + math.cos(a + o) * r), round(cz + math.sin(a + o) * r)
            k.put(c, x, top, z, HB)
            k.fill(c, x, top + 1, z, x, top + 3, z, AIR)

    # --- rotunda interior: central pier, work bays on the wall
    for y in range(g + 1, top):
        disc(c, cx, y, cz, 1.6, HB)
    for i in range(8):
        a = i * math.tau / 8 + math.pi / 8
        x, z = round(cx + math.cos(a) * 6), round(cz + math.sin(a) * 6)
        k.fill(c, x, g + 1, z, x, top - 1, z, st("aether:pillar", axis="y"))
    disc(c, cx, g, cz, 6, COPPER, 5.4)
    for i in range(24):
        a = i * math.tau / 24
        x, z = round(cx + math.cos(a) * 10.4), round(cz + math.sin(a) * 10.4)
        if i in (5, 6, 7, 17, 18, 19, 0):
            continue
        if i in (1, 2, 3, 10, 11):
            k.fill(c, x, g + 1, z, x, g + 3, z, "aether:skyroot_bookshelf")
        elif i in (13, 14, 15):
            k.put(c, x, g + 1, z, "aether:skyroot_planks")
            k.put(c, x, g + 2, z, [S("cluttered:book_open", facing="east", waterlogged=False), st("supplementaries:globe", facing="east"), S("cluttered:assorted_glass_jars", facing="east", waterlogged=False)][i - 13])
    eq(c, cx + 7, g + 1, cz - 7, "aether:altar")
    eq(c, cx + 5, g + 1, cz - 8, "aether:freezer")
    eq(c, cx + 8, g + 1, cz - 5, "aether:incubator")
    for dx, dz in ((-7, 7), (-6, 8)):
        eq(c, cx + dx, g + 1, cz + dz, "ars_nouveau:source_jar", fill=0)
    chest(c, cx - 9, g + 1, cz + 4, "p19_aether_sky_observatory", "east")
    k.put(c, cx - 5, g + 1, cz - 4, st("handcrafted:birch_table"))
    k.put(c, cx - 4, g + 1, cz - 4, st("handcrafted:birch_table"))
    k.put(c, cx - 5, g + 2, cz - 4, "minecraft:white_carpet")
    k.put(c, cx - 4, g + 1, cz - 3, k.stair("aether:skyroot_stairs", "south"))
    for i in range(0, 8, 2):
        a = i * math.tau / 8 + math.pi / 4
        k.put(c, round(cx + math.cos(a) * 8), top - 1, round(cz + math.sin(a) * 8), st("deep_aether:skyjade_lantern", hanging=True))
    # Doors: south to the court, north to the cliff.
    for s, f in ((1, "north"), (-1, "south")):
        z = cz + 12 * s
        k.fill(c, cx - 2, g + 1, z, cx + 1, g + 5, z, HB)
        k.fill(c, cx - 2, g + 1, z + s, cx + 1, g + 4, z + s, AIR)
        k.fill(c, cx - 3, g + 1, z + s, cx - 3, g + 5, z + s, st("aether:pillar", axis="y"))
        k.fill(c, cx + 2, g + 1, z + s, cx + 2, g + 5, z + s, st("aether:pillar", axis="y"))
        k.fill(c, cx - 3, g + 5, z + s, cx + 2, g + 5, z + s, "deep_aether:chiseled_holystone")
        k.fill(c, cx - 1, g + 1, z - s, cx, g + 3, z - s, AIR)
        wide_door(c, cx - 1, g + 1, z, "aether:skyroot_door", f, 1, 0)
    # Keeper's house: skyroot gable joined to the east bay.
    house = AETHER.with_(wall="aether:skyroot_planks", accent=HB, pilaster="aether:stripped_skyroot_log", base=HB, base_slab="aether:holystone_brick_slab",
                         trim_slab="aether:skyroot_slab", cornice="deep_aether:holystone_tile_stairs", sill="aether:skyroot_stairs", floor="aether:skyroot_planks", roof="aether:skyroot_planks",
                         interior="aether:skyroot_planks", door="aether:skyroot_door", glass="aether:quicksoil_glass_pane", window="pane", roof_pitch=None, light=st("deep_aether:skyjade_lantern", hanging=True))
    h = k.Building(c, 30, 32, 43, 44, g, 1, 5, house, rng, bay=4)
    h.shell(bands=False).windows(("east", "south", "west"), h=2)
    h.pitched_roof("x", 1, gable="aether:skyroot_planks")
    h.entrance("west", 38, 2, True)
    k.fill(c, 40, g + 1, 33, 41, g + 13, 34, HB)
    k.fill(c, 32, g + 1, 34, 41, g + 4, 34, AIR, keep=True)
    from structures_p12.interiors import bed
    r = Room(c, 32, 34, 41, 42, g + 1, 4, doors=[(31, 37), (31, 38)], rng=rng)
    bed(r, 39, 41, "south", "light_blue")
    bed(r, 41, 41, "south", "light_blue")
    k.put(c, 40, g + 1, 42, BARREL)
    k.fill(c, 34, g + 1, 34, 37, g + 1, 34, "aether:skyroot_bookshelf")
    k.put(c, 35, g + 2, 34, "minecraft:potted_oxeye_daisy")
    k.put(c, 40, g + 1, 35, S("minecraft:campfire", facing="south", lit=False, signal_fire=False, waterlogged=False)) if False else k.put(c, 40, g + 1, 35, st("minecraft:smoker", facing="south", lit=False))
    k.put(c, 41, g + 1, 35, "minecraft:cauldron")
    k.put(c, 35, g + 1, 38, st("handcrafted:birch_table"))
    k.put(c, 35, g + 1, 39, k.stair("aether:skyroot_stairs", "south"))
    k.put(c, 35, g + 1, 37, k.stair("aether:skyroot_stairs", "north"))
    chest(c, 33, g + 1, 42, "p19_aether_sky_observatory", "north")
    k.fill(c, 32, g + 5, 38, 41, g + 5, 38, st("aether:stripped_skyroot_log", axis="x"))
    k.put(c, 36, g + 4, 38, st("deep_aether:skyjade_lantern", hanging=True))
    # Court, path, trees and two small clouds caught on the edge.
    path(c, [(cx, 36), (22, 40), (18, 46)], 3, rng, [HS, HB, "aether:mossy_holystone"], g) if False else None
    for i in range(60):
        z = 35 + i * 11 / 60
        for dx in (-1, 0, 1):
            x = round(cx - .5 - (z - 35) * .35 + dx)
            if k.get(c, x, g, round(z)).startswith("aether:aether_grass") and rng.random() < .85:
                k.put(c, x, g, round(z), rng.choice([HS, HB, "aether:mossy_holystone"]))
    for x, z, hh in ((7, 9, 6), (41, 8, 7), (8, 38, 6)):
        k.fill(c, x, g + 1, z, x, g + hh, z, st("aether:skyroot_log", axis="y"))
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    if dx * dx + dz * dz + dy * dy * 2 <= 8.5 and rng.random() > .08:
                        k.put(c, x + dx, g + hh + dy, z + dz, "aether:skyroot_leaves", keep=True)
    for x, z, r in ((4, 24, 2), (42, 22, 2)):
        for dx in range(-r - 1, r + 2):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) <= r + 1:
                    k.put(c, x + dx, g + 1, z + dz, "aether:cold_aercloud", keep=True)
    return c
