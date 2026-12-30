"""Viaduto ferroviário de pedra e aço, com estação elevada e casa do sinaleiro sobre maciços de alvenaria."""
from structures_p19.cidade_kit import *

G, D = 16, 32          # terreno no centro do modelo; tabuleiro
ZT = 13                # eixo da via, igual nas três peças
SB, AND, COB = "minecraft:stone_bricks", "minecraft:polished_andesite", "minecraft:cobblestone"
STB = "minecraft:stone_brick_stairs"
GATE = "ascension:p19_viaduct"
OFFICE = "p19_city_viaduct_office"
BIOMES = ["minecraft:windswept_forest", "minecraft:taiga", "minecraft:old_growth_pine_taiga", "minecraft:forest", "minecraft:meadow",
          "minecraft:stony_peaks", "biomesoplenty:highland", "biomesoplenty:coniferous_forest", "biomesoplenty:seasonal_forest",
          "bloomingnature:highland_woods", "bloomingnature:larch_forest", "regions_unexplored:mountains", "regions_unexplored:pine_slopes"]
COMMON = dict(era=3, organization="", biomes=BIOMES, validation="visual",
              recovery="Trilhos à mão; semáforo e bancadas com picareta. A alvenaria é da estrutura.")


def masonry(x, y, z):
    """Alvenaria com fiadas, umidade embaixo e pedra lavada em cima."""
    n = noise(33, x + z, y, 2.6)
    if y < G + 4 and n > .58:
        return "minecraft:mossy_stone_bricks"
    if n > .8:
        return "minecraft:cracked_stone_bricks"
    if n < .16:
        return COB if y < D - 6 else "minecraft:andesite"
    return SB


def mfill(c, x1, y1, z1, x2, y2, z2):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for y in range(y1, y2 + 1):
                k.put(c, x, y, z, masonry(x, y, z))


def arch(c, x1, x2, crown, z1, z2, top, ring=AND, rise=1.0, fill=True, axis="x"):
    """Vão em arco entre x1 e x2 (livres), com aduelas no intradorso e tímpano até top."""
    m, r = (x1 + x2) / 2, (x2 - x1 + 1) / 2
    for x in range(x1, x2 + 1):
        t = min(1, abs(x - m) / r)
        y0 = crown - round((1 - math.sqrt(1 - t * t)) * r * rise)
        for z in range(z1, z2 + 1):
            p = (x, z) if axis == "x" else (z, x)
            for y in range(y0 + 1, top + 1):
                if y <= y0 + 1 + (t > .75) + (t > .92):
                    k.put(c, p[0], y, p[1], ring)
                elif fill:
                    k.put(c, p[0], y, p[1], masonry(p[0], y, p[1]))
    return crown


def pier(c, x1, x2, z1=8, z2=18):
    """Pilar que desce até o fundo do modelo, com talhamar, saia e imposta."""
    for y in range(0, D):
        e = 1 if y < G + 4 else 0
        f = 1 if y < G + 9 else 0
        for x in range(x1 - e, x2 + e + 1):
            for z in range(z1 - e - f, z2 + e + f + 1):
                if (z < z1 or z > z2) and x in (x1 - e, x2 + e) and x2 > x1:
                    continue
                k.put(c, x, y, z, masonry(x, y, z))
    for z, s in ((z1 - 2, "south"), (z2 + 2, "north")):
        for x in range(x1, x2 + 1):
            k.put(c, x, G + 4, z, k.stair(STB, s))
    for z, s in ((z1 - 1, "south"), (z2 + 1, "north")):
        for x in range(x1, x2 + 1):
            k.put(c, x, G + 9, z, k.stair(STB, s))
    for z in range(z1, z2 + 1):
        for x, s in ((x1 - 1, "east"), (x2 + 1, "west")):
            k.put(c, x, G + 4, z, k.stair(STB, s))


def deck(c, x1, x2, niches=(), z1=8, z2=18):
    """Tabuleiro: cornija sobre modilhões, guarda-corpo com refúgios, passeio e via contínua."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            k.put(c, x, D, z, SB)
            for y in range(D + 1, D + 8):
                k.put(c, x, y, z, AIR)
        for z, s in ((z1 - 1, "south"), (z2 + 1, "north")):
            k.put(c, x, D, z, AND)
            k.put(c, x, D - 1, z, k.stair(STB, s, "top") if x % 2 else AIR)
            k.put(c, x, D + 1, z, SB if x % 6 in (0, 1) else "minecraft:stone_brick_wall")
            k.put(c, x, D + 2, z, k.slab("minecraft:polished_andesite_slab"))
        for z in range(ZT - 2, ZT + 3):
            k.put(c, x, D, z, "minecraft:gravel" if (x * 5 + z * 3) % 7 else "minecraft:cobblestone")
            k.put(c, x, D - 1, z, SB)
        k.put(c, x, D + 1, ZT, S("minecraft:rail", shape="east_west", waterlogged=False))
    for x in niches:
        for z, s in ((z1 - 2, 1), (z2 + 2, -1)):
            mfill(c, x - 1, D - 2, z, x + 1, D, z)
            k.fill(c, x - 1, D + 1, z + s, x + 1, D + 2, z + s, AIR)
            k.fill(c, x - 1, D + 1, z, x + 1, D + 1, z, SB)
            k.fill(c, x - 1, D + 2, z, x + 1, D + 2, z, k.slab("minecraft:polished_andesite_slab"))
            for a in (-2, 2):
                k.fill(c, x + a, D + 1, z + s, x + a, D + 2, z + s, SB)
                k.put(c, x + a, D + 3, z + s, k.lantern(False) if a < 0 else k.slab("minecraft:stone_brick_slab"))
            for a, y in ((-1, D - 3), (0, D - 3), (1, D - 3), (0, D - 4)):
                k.put(c, x + a, y, z, k.stair(STB, "south" if s > 0 else "north", "top"))


def join(c, side, x, pool=EMPTY):
    place_jigsaw(c, x, D - 1, ZT, side + "_up", GATE, GATE, pool if pool == EMPTY else "ascension:" + pool, SB)


@natural("p19_city_rail_viaduct", title="Viaduto do Vale Fundo", category="ferrovia", function="Travessia ferroviária sobre vale",
         placement=place("land", G, 88, 2, 96), floors=[("Tabuleiro", D, D + 4, D + 2), ("Base dos pilares", G - 1, G + 3, G + 1)],
         loot={OFFICE: table((3, [("rail", 6), ("coal", 5), ("paper", 4), ("bread", 3), "clock"]), (1, [("create:andesite_alloy", 3), ("iron_nugget", 5), "powered_rail"]))},
         pools={"p19_city_viaduct_station": [("p19_city_viaduct_station", 1)], "p19_city_viaduct_signal": [("p19_city_viaduct_signal", 1)]},
         manual=["Três peças no mesmo nível: viaduto, estação a leste e casa do sinaleiro a oeste.",
                 "Os pilares descem 16 blocos abaixo do ponto central do terreno; em vale mais fundo, prolongar com o mesmo tijolo.",
                 "A via é contínua e sem energia: vagonetes precisam de trilhos energizados colocados pelo jogador."], **COMMON)
def viaduct():
    rng = random.Random(3107)
    c = canvas(77, 44, 27)
    P = [(0, 1), (12, 14), (25, 28), (48, 51), (62, 64), (75, 76)]
    for a, b in P:
        pier(c, a, b)
    for (_, a), (b, _) in ((P[0], P[1]), (P[1], P[2]), (P[3], P[4]), (P[4], P[5])):
        arch(c, a + 1, b - 1, D - 2, 8, 18, D - 1, AND)
        for z in (7, 19):  # archivolt stands proud of the wall
            arch(c, a + 1, b - 1, D - 2, z, z, D - 1, AND, fill=False)
    deck(c, 0, 76, (13, 26, 50, 63))
    # Steel arch between the two tall piers.
    x1, x2, m = 29, 47, 38
    BEAM, WEB = "immersiveengineering:sheetmetal_steel", STEELSCAF
    for z in (9, 13, 17):
        last = None
        for x in range(x1, x2 + 1):
            y = D - 3 - round(9 * ((x - m) / 9.5) ** 2)
            for v in range(min(y, last if last is not None else y), max(y, last if last is not None else y) + 1):
                k.put(c, x, v, z, BEAM)
                k.put(c, x, v - 1, z, BEAM)
            last = y
            k.put(c, x, D - 2, z, BEAM)
            if (x - m) % 4 == 0:
                k.fill(c, x, y + 1, z, x, D - 3, z, WEB, keep=True)
    for x in range(x1, x2 + 1):
        for z in range(8, 19):
            k.put(c, x, D - 1, z, BEAM if z in (8, 18) or x % 4 == 2 else GRATE)
            k.put(c, x, D, z, "minecraft:gravel" if abs(z - ZT) < 3 else "minecraft:spruce_planks")
        for z in (7, 19):
            k.put(c, x, D, z, BEAM)
            k.put(c, x, D - 1, z, AIR)
            k.put(c, x, D + 1, z, GUARD)
            k.put(c, x, D + 2, z, GUARD if x % 4 == 2 else AIR)
        if (x - m) % 4 == 0:  # cross bracing under the deck
            y = D - 3 - round(9 * ((x - m) / 9.5) ** 2)
            strut(c, (x, y - 1, 9), (x, max(y - 1, y - 1), 17), WEB, True)
            if D - 3 - y > 3:
                strut(c, (x, y, 10), (x, D - 3, 16), WEB, True)
    for a, s in ((28, 1), (48, -1)):  # skewbacks
        for z in (8, 9, 10, 12, 13, 14, 16, 17, 18):
            k.put(c, a + s, G + 3, z, AND)
            k.put(c, a + s, G + 2, z, k.stair(STB, "west" if s > 0 else "east", "top"))
    # Rock and scree at the pier feet, inspection ladder and scaffold left by the crew.
    for a, b in P[1:5]:
        for z in (4, 22):
            x = (a + b) // 2 + rng.randint(-2, 2)
            for i in range(9):
                X, Z = x + rng.randint(-3, 3), z + rng.randint(-2, 2)
                k.fill(c, X, G - 3, Z, X, G - 1 + rng.randint(0, 2), Z, rng.choice(["minecraft:stone", "minecraft:mossy_cobblestone", "minecraft:andesite", COB]), keep=True)
    for y in range(G - 6, D):
        k.put(c, 65, y, 13, S("minecraft:ladder", facing="east", waterlogged=False))
        k.protect(c, (65, y, 13))
    k.fill(c, 65, D, 13, 65, D, 13, k.trapdoor("minecraft:iron_trapdoor", "west", "top")) if False else None
    for x, z in ((16, 6), (16, 9), (20, 6), (20, 9)):
        k.fill(c, x, G - 5, z - 1, x, G + 7, z - 1, S("minecraft:scaffolding", bottom=False, distance=0, waterlogged=False))
    k.fill(c, 16, G + 8, 5, 20, G + 8, 8, "minecraft:spruce_planks")
    k.put(c, 17, G + 9, 6, BARREL)
    k.put(c, 18, G + 9, 6, k.slab("minecraft:stone_brick_slab"))
    # Handcar left on the walkway beside the rails.
    k.put(c, 40, D + 1, 16, BARREL)
    k.put(c, 41, D + 1, 16, S("supplementaries:sack", open=False))
    k.put(c, 55, D + 1, 10, "minecraft:smithing_table")
    k.put(c, 56, D + 1, 10, BARREL)
    join(c, "east", 76, "p19_city_viaduct_station")
    join(c, "west", 0, "p19_city_viaduct_signal")
    return c


def terrace(c, x1, x2, z1, z2, bays, vault=True):
    """Maciço de alvenaria: contrafortes, arcadas cegas e porão abobadado no nível do terreno."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            rim = min(x - x1, x2 - x, z - z1, z2 - z) < 2
            for y in range(0 if rim else G - 1, D + 1):
                if rim or y in (G - 1, G) or y >= G + 9:
                    k.put(c, x, y, z, masonry(x, y, z))
                else:
                    k.put(c, x, y, z, AIR)
            k.put(c, x, G, z, "minecraft:cobbled_deepslate" if not rim else masonry(x, G, z))
            for y in range(D + 1, min(c.sy, D + 8)):
                k.put(c, x, y, z, AIR)
    for a, b in bays:  # recessed blind arches on both long faces, buttress between them
        for z, s in ((z1, -1), (z2, 1)):
            mfill(c, a - 1, 0, z + s, a - 1, D - 3, z + s)
            mfill(c, b + 1, 0, z + s, b + 1, D - 3, z + s)
            arch(c, a, b, D - 5, z + s, z + s, D - 3, AND)
            k.put(c, a - 1, D - 2, z + s, k.stair(STB, "south" if s < 0 else "north", "top"))
            k.put(c, b + 1, D - 2, z + s, k.stair(STB, "south" if s < 0 else "north", "top"))


def parapet(c, cells):
    for x, z in cells:
        k.put(c, x, D + 1, z, SB if (x + z) % 5 == 0 else "minecraft:stone_brick_wall")
        k.put(c, x, D + 2, z, k.slab("minecraft:polished_andesite_slab"))


def outer_stair(c, x, z, facing, n, width=2):
    """Escada externa de alvenaria encostada no maciço, do tabuleiro até bem abaixo do terreno."""
    dx, dz = VEC[facing]
    px, pz = VEC[CW[facing]]
    for i in range(n):
        for w in range(width):
            a, b = x + dx * i + px * w, z + dz * i + pz * w
            y = D - i
            if y < 1:
                return
            for v in range(0, y):
                k.put(c, a, v, b, masonry(a, v, b))
            k.put(c, a, y, b, k.stair(STB, OPP[facing]))
            for v in range(1, 5):
                k.put(c, a, y + v, b, AIR)
        a, b = x + dx * i + px * width, z + dz * i + pz * width
        for v in range(0, y + 1):
            k.put(c, a, v, b, masonry(a, v, b))
        k.put(c, a, y + 1, b, "minecraft:stone_brick_wall")
        k.put(c, a, y + 2, b, AIR)


@piece("p19_city_viaduct_station", title="Estação Vale Fundo", category="ferrovia", function="Embarque, bilheteria e moradia do chefe",
       floors=[("Porão abobadado", G, G + 7, G + 3), ("Plataforma e saguão", D + 1, D + 5, D + 3), ("Moradia do chefe", D + 6, D + 10, D + 8)], loot={}, **COMMON)
def station():
    rng = random.Random(3108)
    c = canvas(56, 58, 45)
    x1, x2, z1, z2 = 0, 49, 7, 36
    bays = [(4, 12), (15, 23), (26, 34), (37, 45)]
    terrace(c, x1, x2, z1, z2, bays)
    # Store rooms under the terrace, open to the south through three real arches.
    for a, b in bays[:3]:
        m = (a + b) // 2
        for z in (z2 + 1, z2, z2 - 1):
            for x in range(a + 2, b - 1):
                h = 6 - (abs(x - m) > 1)
                k.fill(c, x, G + 1, z, x, G + h, z, AIR)
        for x in range(a + 1, b):
            k.put(c, x, G + 7, z2, AND)
        for x in (a + 1, b - 1):
            k.fill(c, x, G + 1, z2, x, G + 6, z2, AND)
    for x in (13, 24, 35):
        for z in range(z1 + 2, z2 - 1, 7):
            mfill(c, x, G + 1, z, x + 1, G + 8, z + 1)
        for z in range(z1 + 2, z2 - 1):
            k.put(c, x, G + 8, z, AND)
            k.put(c, x + 1, G + 8, z, AND)
    for a, b in bays:  # vault ribs
        for z in range(z1 + 2, z2 - 1, 7):
            for x, y in ((a - 1, G + 7), (b + 1, G + 7), (a, G + 8), (b, G + 8)):
                k.put(c, x, y, z, k.stair(STB, "west" if x < (a + b) / 2 else "east", "top"), keep=True)
    lights(c, 8, 12, 45, 32, G + 8, 9)
    for x in (4, 5, 6, 15, 16, 19):
        k.put(c, x, G + 1, 10, BARREL)
        k.put(c, x, G + 1, 11, S("supplementaries:sack", open=False))
    shelf_row(c, 26, 9, 33, 9, G + 1, rng, "south")
    heap(c, 41, 13, 3, 3, 3, G + 1, ["minecraft:coal_block", "minecraft:black_concrete_powder"], rng)
    k.fill(c, 27, G + 1, 24, 32, G + 1, 24, k.slab("minecraft:spruce_slab", "top"))
    k.put(c, 28, G + 2, 24, "minecraft:cartography_table")
    chest(c, 18, G + 1, 10, OFFICE, "south")
    for z in range(z1 + 2, 26):  # solid block carrying the clock tower
        mfill(c, 46, G + 1, z, 47, G + 8, z)
    # Deck: rails to the buffer stop, low platform to the north, high platform to the south.
    k.fill(c, x1, D, ZT - 2, 45, D, ZT + 2, "minecraft:gravel")
    for x in range(x1, 45):
        k.put(c, x, D + 1, ZT, S("minecraft:rail", shape="east_west", waterlogged=False))
    k.fill(c, 45, D + 1, ZT - 1, 45, D + 2, ZT + 1, "minecraft:stripped_dark_oak_log")
    k.fill(c, 44, D + 2, ZT - 1, 44, D + 2, ZT + 1, "minecraft:red_concrete")
    for x in range(x1, x2 + 1):
        for z in range(ZT + 3, z2 + 1):
            k.put(c, x, D + 1, z, "minecraft:smooth_stone" if z == ZT + 3 else "mcwpaths:andesite_flagstone" if z < 21 else AND)
        k.put(c, x, D + 1, ZT + 2, k.slab("minecraft:smooth_stone_slab", "top")) if x < 45 else None
    parapet(c, [(x, z1) for x in range(x1, x2 + 1)] + [(x2, z) for z in range(z1, ZT + 3)])
    for x in range(x1, x2 + 1):
        if not 9 <= x <= 36:
            k.put(c, x, D + 2, z2, "minecraft:stone_brick_wall")
    for z in range(ZT + 3, z2 + 1):
        k.put(c, x2, D + 2, z, "minecraft:stone_brick_wall")
        if z > ZT + 5:
            k.put(c, x1, D + 2, z, "minecraft:stone_brick_wall")
    for x in (3, 13, 23, 33, 43):
        k.put(c, x, D + 1, z1 + 2, k.stair("minecraft:spruce_stairs", "north"))
        k.put(c, x + 1, D + 1, z1 + 2, k.stair("minecraft:spruce_stairs", "north"))
    # Station building: T-shaped plan, steep slate roof, cross gable towards the tracks.
    F = D + 1
    LIME, TRIM = "minecraft:calcite", "minecraft:stripped_dark_oak_log"
    def skin(x, y, z):
        return SB if y <= F + 1 else "minecraft:bricks"
    W = rect(10, 22, 35, 30) | rect(17, 21, 27, 33)
    v = Vol(c, W, F, [5, 5], skin, [AND, "minecraft:spruce_planks"], "minecraft:spruce_planks", corner=AND, band=AND)
    ok = lambda x, z: 21 <= x <= 23 or 31 <= x <= 32  # noqa: E731
    v.windows(0, w=2, step=4, sill=1, h=2, m=2, cill=STB, lintel="minecraft:stone_brick_slab", skip=lambda x, z: z == 21 and 20 <= x <= 24 or z == 33 and 20 <= x <= 24)
    v.windows(1, w=2, step=4, sill=1, h=2, m=2, cill=STB, arch=STB)
    v.outline(F + 5, k.slab("minecraft:polished_andesite_slab", "top"))
    v.outline(v.top, lambda s: k.stair(STB, OPP[s], "top"))
    v.hip("minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", 1, v.top + 1)
    for z, s, w in ((21, "north", 19), (33, "south", 34)):  # cross gables over both fronts
        gable(c, 18, min(z, z), 26, max(z, z), v.top + 1, "z", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", "minecraft:bricks", 1, 1)
        q = 25 if s == "north" else 29
        for i in range(6):
            for x in (17 + i, 27 - i):
                for zz in range(min(z, q), max(z, q) + 1):
                    if k.get(c, x, v.top + 1 + i, zz) == AIR:
                        k.put(c, x, v.top + 1 + i, zz, k.stair("minecraft:deepslate_tile_stairs", "east" if x < 22 else "west"))
        for zz in range(min(z, q), max(z, q) + 1):
            k.put(c, 22, v.top + 6, zz, k.slab("minecraft:deepslate_tile_slab"))
        k.put(c, 22, v.top + 3, z, S("supplementaries:clock_block", facing=s, two_faced=False, hour=9, waterlogged=False))
    v.door(21, 21, "north", "mcwdoors:dark_oak_classic_door", double=(1, 0), over="minecraft:glass_pane")
    v.door(21, 33, "south", "mcwdoors:dark_oak_classic_door", double=(1, 0), over="minecraft:glass_pane")
    INT = "minecraft:white_terracotta"
    P = "minecraft:dark_oak_planks"
    # Ground floor: hall across the middle, ticket office west, waiting room east.
    wall(c, 17, 23, 17, 29, F + 1, F + 4, INT, [(17, 28)], "mcwdoors:dark_oak_classic_door", "west")
    k.fill(c, 17, F + 2, 24, 17, F + 2, 26, "minecraft:iron_bars")
    for z in (24, 25, 26):
        k.put(c, 18, F + 1, z, S("mcwfurnitures:dark_oak_counter", facing="east"))
    wall(c, 27, 23, 27, 29, F + 1, F + 4, INT, [(27, 25)], "mcwdoors:dark_oak_classic_door", "east")
    k.fill(c, 18, F, 22, 26, F, 32, "minecraft:polished_diorite")
    for x in range(18, 27, 2):
        for z in range(22, 33, 2):
            k.put(c, x, F, z, "minecraft:polished_deepslate")
    r = room(c, 11, 23, 16, 29, F + 1, 4, "office", [(17, 28)], "dark_oak", seed=2, light=LAMP, loot=OFFICE)
    k.fill(c, 28, F + 1, 23, 28, F + 1, 23, "minecraft:cauldron")
    for x in (29, 31, 33):
        k.bench(c, x, F + 1, 29, "north", 2, "dark_oak")
        k.bench(c, x, F + 1, 23, "south", 2, "dark_oak") if x != 29 else None
    k.put(c, 34, F + 1, 26, S("handcrafted:oven", facing="west", lit=False) if "lit" in states().get("handcrafted:oven", {}) else "minecraft:smoker")
    k.fill(c, 34, F + 2, 26, 34, F + 4, 26, "minecraft:bricks")
    # Stairs to the flat, enclosed behind the hall.
    steps(c, 26, F + 1, 32, "north", 5, "minecraft:dark_oak_stairs")
    lights(c, 14, 24, 33, 31, F + 4, 5)
    # Flat upstairs: living, kitchen, bedroom.
    Y = F + 6
    wall(c, 18, 23, 18, 29, Y, Y + 3, INT, [(18, 26)], "mcwdoors:dark_oak_cottage_door", "west")
    wall(c, 27, 23, 27, 29, Y, Y + 3, INT, [(27, 24)], "mcwdoors:dark_oak_cottage_door", "east")
    for z in range(28, 32):
        k.put(c, 25, Y, z, S("minecraft:dark_oak_fence"))
    k.put(c, 26, Y, 32, S("minecraft:dark_oak_fence"))
    room(c, 11, 23, 17, 29, Y, 4, "bedroom", [(18, 26)], "dark_oak", "red", 5, LAMP)
    room(c, 28, 23, 34, 29, Y, 4, "kitchen", [(27, 24)], "dark_oak", "brown", 6, LAMP)
    room(c, 19, 22, 24, 27, Y, 4, "living", [(18, 26), (26, 28)], "dark_oak", "green", 7, LAMP)
    # Platform canopy on slim iron columns with brackets.
    for x in range(5, 42, 6):
        k.fill(c, x, F + 1, 18, x, F + 5, 18, S("minecraft:dark_oak_fence") if False else "minecraft:polished_blackstone_wall")
        for s in (-1, 1):
            k.put(c, x + s, F + 5, 18, k.stair("minecraft:dark_oak_stairs", "west" if s < 0 else "east", "top") if False else k.stair("minecraft:dark_oak_stairs", "east" if s < 0 else "west", "top"))
        k.put(c, x, F + 5, 17, k.stair("minecraft:dark_oak_stairs", "south", "top"))
        k.put(c, x, F + 5, 19, k.stair("minecraft:dark_oak_stairs", "north", "top"))
    for x in range(3, 44):
        for z, t in ((15, "top"), (16, "top"), (17, "double"), (18, "double"), (19, "double"), (20, "top")):
            k.put(c, x, F + 6, z, k.slab("minecraft:dark_oak_slab" if t == "double" else "minecraft:deepslate_tile_slab", t), keep=True)
        k.put(c, x, F + 5, 15, S("minecraft:dark_oak_fence") if False else k.trapdoor("minecraft:dark_oak_trapdoor", "south", "top", True), keep=True)
    for x in (8, 14, 26, 32, 38):
        k.put(c, x, F + 5, 18, LAMP)
        k.bench(c, x, F + 1, 20, "north", 2, "dark_oak") if x not in (20, 26) else None
    for x in (10, 34):
        k.put(c, x, F + 1, 19, S("refurbished_furniture:spruce_crate", open=False))
        k.put(c, x + 1, F + 1, 19, S("supplementaries:sack", open=False))
    # Clock and water tower at the east end.
    t = Vol(c, rect(40, 24, 46, 30, 0), F, [5, 5, 5], skin, [AND, "minecraft:spruce_planks", "minecraft:spruce_planks"], "minecraft:spruce_planks", corner=AND, band=AND)
    t.windows(1, w=1, step=3, sill=1, h=2, m=3, cill=STB)
    t.outline(F + 10, k.slab("minecraft:polished_andesite_slab", "top"))
    for s, (x, z) in {"north": (43, 24), "south": (43, 30), "west": (40, 27), "east": (46, 27)}.items():
        dx, dz = VEC[s]
        k.put(c, x, F + 13, z, S("supplementaries:clock_block", facing=s, two_faced=False, hour=9, waterlogged=False))
        for a in (-1, 1):
            k.put(c, x + (a if dz else 0), F + 13, z + (a if dx else 0), "minecraft:calcite")
        for y in (12, 14):
            for a in (-1, 0, 1):
                k.put(c, x + (a if dz else 0), F + y, z + (a if dx else 0), "minecraft:calcite")
    t.outline(t.top, lambda s: k.stair(STB, OPP[s], "top"))
    t.hip("minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", 1, t.top + 1)
    k.fill(c, 43, t.top + 4, 27, 43, t.top + 6, 27, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    t.door(43, 24, "north", "mcwdoors:dark_oak_classic_door")
    ladder(c, 45, F + 1, F + 11, 29, "north") if False else None
    k.fill(c, 45, F + 1, 29, 45, F + 10, 29, S("minecraft:ladder", facing="north", waterlogged=False))
    k.protect(c, *[(45, y, 29) for y in range(F, F + 12)])
    k.put(c, 41, F + 1, 29, BARREL)
    k.put(c, 41, F + 1, 28, BARREL)
    k.put(c, 41, F + 6, 29, "minecraft:smithing_table")
    k.put(c, 43, F + 11, 27, "factory_blocks:gears")
    k.fill(c, 43, F + 12, 27, 43, F + 14, 27, S("minecraft:chain", axis="y", waterlogged=False))
    # Water crane by the buffer.
    k.fill(c, 38, D + 1, z1 + 1, 38, D + 5, z1 + 1, "minecraft:cut_copper")
    k.fill(c, 38, D + 6, z1 + 1, 38, D + 6, z1 + 4, "minecraft:cut_copper")
    k.put(c, 38, D + 5, z1 + 4, S("minecraft:chain", axis="y", waterlogged=False))
    # Way down: masonry stair along the south face to the ground and below it.
    k.fill(c, 45, D + 2, z2, 48, D + 3, z2, AIR)
    k.fill(c, 46, D + 1, z2 + 1, 48, D + 1, z2 + 3, AND)
    mfill(c, 46, 0, z2 + 1, 48, D, z2 + 3)
    for p in ((49, 1), (49, 2), (49, 3), (48, 3), (47, 3), (46, 3)):
        k.put(c, p[0] if p[0] < 49 else 48, D + 2, z2 + p[1], "minecraft:stone_brick_wall")
    k.fill(c, 46, D + 2, z2 + 1, 47, D + 4, z2 + 2, AIR)
    k.put(c, 45, D + 1, z2 + 1, k.stair(STB, "east"))
    k.put(c, 45, D + 1, z2 + 2, k.stair(STB, "east"))
    for z in (1, 2):
        mfill(c, 45, 0, z2 + z, 45, D, z2 + z)
    outer_stair(c, 44, z2 + 2, "west", 30, 1)
    outer_stair(c, 44, z2 + 1, "west", 30, 1) if False else None
    for i in range(30):  # second lane by the wall, clear of the arcade openings
        x, y = 44 - i, D - i
        if y < 1:
            break
        mfill(c, x, 0, z2 + 1, x, y - 1, z2 + 1)
        k.put(c, x, y, z2 + 1, k.stair(STB, "east"))
        k.fill(c, x, y + 1, z2 + 1, x, y + 4, z2 + 1, AIR)
    join(c, "west", 0)
    return c


@piece("p19_city_viaduct_signal", title="Casa do sinaleiro", category="ferrovia", function="Comando de chaves e abrigo da turma de via",
       floors=[("Alojamento", D, D + 4, D + 2), ("Cabine de sinais", D + 5, D + 9, D + 7)], loot={}, **COMMON)
def signal():
    rng = random.Random(3109)
    c = canvas(34, 50, 33)
    x1, x2, z1, z2 = 4, 33, 7, 24
    terrace(c, x1, x2, z1, z2, [(8, 15), (18, 25)])
    for z in range(z1 + 2, z2 - 1, 5):  # solid ribs: the hollow has no use here
        mfill(c, x1 + 2, G + 1, z, x2 - 2, G + 8, z)
    # Rounded bastion closing the line.
    for x in range(0, 5):
        for z in range(z1, z2 + 1):
            if math.hypot(5 - x, max(0, abs(z - 15.5) - 4)) <= 5.4:
                mfill(c, x, 0, z, x, D, z)
                k.fill(c, x, D + 1, z, x, D + 7, z, AIR)
    k.fill(c, 7, D, ZT - 2, x2, D, ZT + 2, "minecraft:gravel")
    for x in range(9, x2 + 1):
        k.put(c, x, D + 1, ZT, S("minecraft:rail", shape="east_west", waterlogged=False))
    k.fill(c, 8, D + 1, ZT - 1, 8, D + 2, ZT + 1, "minecraft:stripped_dark_oak_log")
    k.fill(c, 9, D + 2, ZT - 1, 9, D + 2, ZT + 1, "minecraft:red_concrete")
    edge = {(x, z) for x in range(0, 34) for z in range(0, 33) if k.get(c, x, D, z) != AIR and (x, z) != (33, z)}
    rim = [(x, z) for x, z in edge if any((x + a, z + b) not in edge for a, b in N4) and x < 33 and z >= z1 and z <= z2]
    parapet(c, [p for p in rim if not (p[1] == z2 and 26 <= p[0] <= 28)])
    for z in range(z1, z2 + 1):
        if z in (z1, z2):
            parapet(c, [(33, z)])
    # Signal box: stone base, timber lantern storey projecting over the track side.
    base = Vol(c, rect(13, 17, 22, 23), D, [5], masonry, "minecraft:spruce_planks", "minecraft:spruce_planks", corner=AND)
    base.windows(0, ("east", "west", "north"), 2, 4, 1, 2, 2, cill=STB, lintel="minecraft:stone_brick_slab", skip=lambda x, z: z == 17 and x > 17)
    base.door(20, 17, "north", "mcwdoors:spruce_cottage_door")
    T, F = "minecraft:stripped_spruce_log", D + 5
    top = Vol(c, rect(12, 16, 23, 23), F, [4], "minecraft:spruce_planks", "minecraft:spruce_planks", "minecraft:spruce_planks", corner=T, band=T)
    for s in ("north", "east", "west"):
        for run in top.runs(s):
            for i, (x, z) in enumerate(run[1:-1]):
                k.fill(c, x, F + 2, z, x, F + 3, z, T if i % 4 == 3 else "minecraft:glass_pane")
    for x in range(12, 24, 3):  # brackets under the overhang
        k.put(c, x, F - 1, 16, k.stair("minecraft:spruce_stairs", "south", "top"))
    top.hip("minecraft:spruce_stairs", "minecraft:spruce_slab", 1, F + 5) if False else None
    top.hip("minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", 2, F + 4)
    k.fill(c, 21, F + 1, 21, 21, F + 9, 21, "minecraft:bricks")
    k.put(c, 21, F + 1, 20, "minecraft:smoker") if False else None
    # Lever frame facing the track, desk behind, stairs up from the crew room.
    for x in range(15, 21):
        k.put(c, x, F + 1, 18, "minecraft:polished_deepslate")
        k.put(c, x, F + 2, 18, S("minecraft:lever", face="floor", facing="north", powered=False))
    k.put(c, 14, F + 1, 18, "minecraft:cartography_table")
    k.put(c, 13, F + 1, 22, S("minecraft:lectern", facing="east", has_book=False, powered=False))
    k.put(c, 18, F + 1, 22, S("handcrafted:spruce_desk", facing="north", color="none", waterlogged=False))
    k.put(c, 18, F + 1, 21, S("refurbished_furniture:spruce_chair", facing="south", tucked=False))
    chest(c, 19, F + 1, 22, OFFICE, "north")
    lights(c, 15, 19, 21, 20, F + 3, 5)
    steps(c, 14, D + 1, 18, "south", 5, "minecraft:spruce_stairs") if False else steps(c, 19, D + 1, 22, "west", 5, "minecraft:spruce_stairs")
    for x in (15, 16, 17):
        k.put(c, x, F + 1, 21, S("minecraft:spruce_fence"), keep=True)
    k.put(c, 18, F + 1, 22, S("handcrafted:spruce_desk", facing="west", color="none", waterlogged=False)) if False else None
    room(c, 14, 18, 21, 20, D + 1, 4, "dorm", [(20, 17)], "spruce", "brown", 9, LAMP)
    # Semaphore, relay hut, tools and the tower stair.
    for x, h in ((27, 8), (30, 6)):
        k.fill(c, x, D + 1, 17, x, D + h, 17, "minecraft:polished_blackstone_wall")
        eq(c, x, D + h + 1, 17, "railways:semaphore", facing="east")
    hut = Vol(c, rect(10, 8, 13, 10), D, [3], "minecraft:bricks", AND, AND)
    gable(c, 10, 8, 13, 10, D + 3, "x", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", "minecraft:bricks", 1, 0)
    k.fill(c, 11, D + 1, 10, 11, D + 2, 10, AIR)
    k.door(c, 11, D + 1, 10, "mcwdoors:metal_door", "north")
    for x in range(18, 27):  # spare rails and sleepers
        k.put(c, x, D + 1, 9, S("minecraft:stripped_spruce_log", axis="x"))
        if x < 25:
            k.put(c, x, D + 2, 9, S("minecraft:stripped_spruce_log", axis="x"))
    k.put(c, 28, D + 1, 9, BARREL)
    k.put(c, 28, D + 1, 21, BARREL)
    k.put(c, 5, D + 1, 19, S("minecraft:campfire", facing="north", lit=False, signal_fire=False, waterlogged=False))
    k.put(c, 5, D + 1, 21, k.stair("minecraft:spruce_stairs", "south"))
    k.fill(c, 26, D + 1, z2, 28, D + 3, z2, AIR)
    mfill(c, 26, 0, z2 + 1, 28, D, z2 + 2)
    k.fill(c, 26, D + 1, z2 + 1, 28, D + 4, z2 + 2, AIR)
    for z in (1, 2, 3):
        mfill(c, 29, 0, z2 + z, 29, D, z2 + z)
        k.put(c, 29, D + 1, z2 + z, "minecraft:stone_brick_wall")
    for x in range(26, 29):
        mfill(c, x, 0, z2 + 3, x, D, z2 + 3)
        k.put(c, x, D + 1, z2 + 3, "minecraft:stone_brick_wall")
    for lane in (1, 2, 3):
        for i in range(26):
            x, y = 25 - i, D - i
            mfill(c, x, 0, z2 + lane, x, y - 1 if lane < 3 else y, z2 + lane)
            if lane < 3:
                k.put(c, x, y, z2 + lane, k.stair(STB, "east"))
                k.fill(c, x, y + 1, z2 + lane, x, y + 4, z2 + lane, AIR)
            else:
                k.put(c, x, y + 1, z2 + 3, "minecraft:stone_brick_wall")
    join(c, "east", 33)
    return c
