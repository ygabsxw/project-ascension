"""Estruturas pequenas e comuns: píer de pesca, marco de mar e esconderijo de mergulho."""
from structures_p19.genesis_comum import *

PIER, MARK, DIVE = "p19_small_fishing_pier", "p19_small_sea_marker", "p19_small_diver_cache"
RF = "refurbished_furniture:"
SPR, SLOG, COB = "minecraft:spruce_planks", "minecraft:stripped_spruce_log", "minecraft:cobblestone"
SFEN, SSTAIR, SSLAB = S("minecraft:spruce_fence"), "minecraft:spruce_stairs", "minecraft:spruce_slab"
WHITE, ORNG, RED = "minecraft:white_concrete", "minecraft:orange_concrete", "minecraft:red_concrete"
BEACH = ["minecraft:beach", "regions_unexplored:grassy_beach", "biomesoplenty:dune_beach", "minecraft:stony_shore",
         "biomesoplenty:gravel_beach", "regions_unexplored:gravel_beach"]
SHALLOW = ["minecraft:ocean", "minecraft:lukewarm_ocean", "minecraft:warm_ocean", "minecraft:cold_ocean"]


def trio(slug, second, third, **kw):
    """Decoradores da raiz e das duas variantes: mesmo pool, mesma tabela de loot, textos próprios."""
    base = {a: kw.pop(a) for a in ("category", "era", "organization", "biomes") if a in kw}
    place_, loot, val = kw.pop("placement"), kw.pop("loot"), kw.pop("validation", "visual")
    head = natural(slug, placement=place_, loot=loot, validation=val, pool=[(slug, 1), (slug + "_b", 1), (slug + "_c", 1)], **base, **kw)
    return head, piece(slug + "_b", validation=val, **base, **second), piece(slug + "_c", validation=val, **base, **third)


def end(c, sea=None, wet=False):
    rehang(c)
    k.finish(c)
    if wet or sea is not None:
        soak(c, sea)
    connect_extra(c)
    c.finished = True
    return c


def net(axis="x"):
    """Rede de corda: painel vertical em x ou z, ou malha deitada em y."""
    on = dict(x=("up", "down", "east", "west"), z=("up", "down", "north", "south"), y=H4)[axis]
    return S("supplementaries:rope", knot=False, waterlogged=False, **{a: a in on for a in ("up", "down", "north", "south", "east", "west")})


def shack(c, x1, z1, x2, z2, y, h, wall, post, stairs, slab_, axis="x", door=None, wins=(), sill=COB, glass="minecraft:glass_pane", floor=SPR):
    """Casinha com cantos em tora, rodapé, porta, janelas e telhado de duas águas."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            k.put(c, x, y - 1, z, floor)
            edge = x in (x1, x2) or z in (z1, z2)
            for v in range(h):
                k.put(c, x, y + v, z, AIR if not edge else post if x in (x1, x2) and z in (z1, z2) else sill if v == 0 else wall)
    for x, z in wins:
        k.put(c, x, y + 1, z, S(glass) if "pane" in glass else glass)
    roofs(c, [(x1, z1, x2, z2, axis)], y + h - 1, stairs, slab_, wall)
    if door:
        x, z, f, kind = door
        k.put(c, x, y - 1, z, floor)
        k.door(c, x, y, z, kind, f)


def dory(c, cx, y, z, widths, hull, seat=None):
    """Bote aberto: fundo na camada y, borda em y+1, proa na menor z. widths = meia largura por fileira."""
    for i, w in enumerate(widths):
        for a in range(-w, w + 1):
            rim = abs(a) == w or i in (0, len(widths) - 1)
            k.put(c, cx + a, y, z + i, hull if rim else SPR)
            k.put(c, cx + a, y + 1, z + i, hull if rim else AIR)
    for i in seat or ():
        for a in range(-widths[i] + 1, widths[i]):
            k.put(c, cx + a, y + 1, z + i, S(SSLAB, type="bottom", waterlogged=False))


def shore(c, g, q, seed, grass=.3):
    """Areia de um lado só; o mar aberto fica sem bloco."""
    return bank(c, g, q, seed, grass=grass, rise=1)


# ----------------------------------------------------------------------------- 1. píer de pesca

GP = 6
pier_a, pier_b, pier_c = trio(
    PIER, title="Píer de pesca", category="Costa", function="píer com casa de isca", era=1, biomes=BEACH, placement=place("coast", GP, 40, 1, 24),
    loot={PIER: table((3, [("cod", 4), ("salmon", 3), ("string", 4), ("bread", 3), ("kelp", 3)]), (1, [("fishing_rod", 3), ("bucket", 2), ("lead", 2), ("nautilus_shell", 1)]))},
    manual=["A casa de isca fica na areia. O píer sai da porta norte e termina em cruz.", "O varal de rede e as caixas ficam na ponta."],
    recovery="Leve defumador, tear, congelador e barris.", floors=[("Casa e píer", GP + 1, GP + 6, GP + 4)],
    second=dict(title="Rampa de pesca", function="rampa de barco com galpão aberto", recovery="Leve polia de corda, bancada de ferraria e caldeirão.",
                manual=["O bote no berço é cenário feito de blocos.", "A polia do galpão é real, mas está sem força: ligue uma fonte de rotação do Create."], floors=[("Rampa e galpão", GP, GP + 6, GP + 4)]),
    third=dict(title="Plataforma da rede", function="plataforma de estacas com rede de alavanca", recovery="Leve defumador, polia de corda e barris.",
               manual=["A passarela curta liga a areia à plataforma.", "A rede suspensa é cenário. Defumador, caldeirão e bancada ficam nas laterais."], floors=[("Plataforma", GP + 2, GP + 9, GP + 5)]))


@pier_a
def fishing_pier():
    """Casa de isca na areia e píer estreito em cruz sobre estacas."""
    rng, g = random.Random(5101), GP
    c = canvas(21, 17, 24)
    y = g + 2
    shore(c, g, lambda x, z: (23.5 - z) / 8 + abs(x - 10) / 60, 61)
    pier(c, 9, 2, 11, 15, y - 1, 0, SPR, SLOG, every=5)
    pier(c, 4, 1, 16, 4, y - 1, 0, SPR, SLOG, every=6)
    for x in range(4, 17):
        for z in range(1, 5):
            if (x in (4, 16) or z == 1 or z == 4 and not 8 < x < 12) and x not in (6, 14):
                k.put(c, x, y, z, SFEN)
    for z in range(6, 14, 4):
        for x in (9, 11):
            k.put(c, x, y, z, SFEN)
        k.put(c, 11, y + 1, z, k.lantern())
    for x in range(4, 17):
        for z in range(14, 22):
            k.fill(c, x, g - 2, z, x, y - 2, z, COB)
            k.put(c, x, y - 1, z, SPR)
    shack(c, 6, 15, 14, 21, y, 4, WHITE, S(SLOG, axis="y"), SSTAIR, SSLAB, "x", (10, 15, "south", "mcwdoors:spruce_classic_door"),
          wins=((7, 15), (8, 15), (12, 15), (13, 15), (6, 18), (14, 18), (8, 21), (12, 21)))
    k.fill(c, 10, y, 21, 10, y + 1, 21, AIR)
    k.door(c, 10, y, 21, "mcwdoors:spruce_classic_door", "north")
    for i in range(2):
        for x in (9, 10, 11):
            k.put(c, x, y - 1 - i, 22 + i, k.stair(SSTAIR, "north"))
            k.fill(c, x, y - i, 22 + i, x, y + 2, 22 + i, AIR)
    # Balcão de isca, defumador, congelador e varas
    for x in (11, 12):
        k.put(c, x, y, 18, S("mcwfurnitures:spruce_counter", facing="west"))
        k.put(c, x, y + 1, 18, S("cluttered:assorted_glass_jars", facing="north", waterlogged=False) if x == 12 else "supplementaries:jar")
    eq(c, 13, y, 16, "minecraft:smoker", facing="west")
    eq(c, 13, y, 20, RF + "light_freezer", facing="west")
    eq(c, 7, y, 16, "minecraft:loom", facing="east")
    chest(c, 7, y, 20, PIER, "east")
    k.put(c, 7, y, 18, BARREL)
    k.put(c, 7, y + 1, 18, "minecraft:potted_fern")
    for x in range(8, 11):
        for z in range(17, 20):
            k.put(c, x, y, z, "minecraft:light_blue_carpet" if x == 9 or z == 18 else "minecraft:white_carpet")
    k.put(c, 10, y + 3, 18, k.lantern(True))
    # Varal de peixe e barris na cruz do píer
    for x in (5, 8):
        k.fill(c, x, y, 3, x, y + 2, 3, SFEN)
    k.fill(c, 5, y + 3, 3, 8, y + 3, 3, S(SLOG, axis="x"))
    for x in (6, 7):
        k.fill(c, x, y + 1, 3, x, y + 2, 3, net("x"))
    for x, z in ((13, 3), (14, 3)):
        k.put(c, x, y, z, S("hybrid_aquatic:oak_crate"))
    k.put(c, 13, y + 1, 3, S("hybrid_aquatic:buoy", facing="north", waterlogged=False))
    dory(c, 17, g, 6, (0, 1, 1, 1, 1, 1, 1), "minecraft:light_blue_concrete", (3,))
    for x in range(12, 16):  # amarra do bote
        k.put(c, x, g + 1, 9, S("minecraft:chain", axis="x", waterlogged=False))
    return end(c, g)


@pier_b
def boat_ramp():
    """Rampa de tábuas entrando na água, trilho de berço e galpão aberto de duas águas."""
    rng, g = random.Random(5102), GP
    c = canvas(21, 20, 24)
    y = g + 1
    shore(c, g, lambda x, z: (24 - z) / 11 + abs(x - 10) / 40, 62)
    for x in range(4, 17):
        for z in range(12, 23):
            k.fill(c, x, g - 3, z, x, g - 1, z, COB)
            k.put(c, x, g, z, "minecraft:cobblestone" if noise(4, x, z, 3) > .5 else "minecraft:andesite")
            k.fill(c, x, y, z, x, y + 8, z, AIR)
    for i, z in enumerate(range(11, 2, -1)):  # rampa: meio bloco por fileira
        for x in range(7, 14):
            v = g - (i + 1) // 2
            half_ = i % 2 == 0
            k.fill(c, x, max(0, v - 2), z, x, v - 1, z, "minecraft:stone_bricks")
            k.put(c, x, v, z, S(SSLAB, type="bottom", waterlogged=False) if half_ else SPR if x not in (8, 12) else S(SLOG, axis="z"))
    for z in range(2, 12, 3):
        for x in (6, 14):
            k.fill(c, x, 0, z, x, g + 1, z, S(SLOG, axis="y"))
            k.put(c, x, g + 2, z, k.lantern() if z == 2 else SFEN)
    # Galpão: seis esteios, tesouras e telhado; parede só nos fundos
    for x in (5, 15):
        for z in (12, 17, 22):
            k.fill(c, x, y, z, x, y + 4, z, S(SLOG, axis="y"))
        k.fill(c, x, y + 4, 13, x, y + 4, 21, S(SLOG, axis="z"))
        for z in (13, 16, 18, 21):
            k.put(c, x, y + 3, z, SFEN)
    for z in (12, 17, 22):
        k.fill(c, 6, y + 4, z, 14, y + 4, z, S(SLOG, axis="x"))
    for x in range(6, 15):
        k.fill(c, x, y, 22, x, y + 3, 22, SPR if x % 3 else S(SLOG, axis="y"))
        if x in (7, 8, 12, 13):
            k.put(c, x, y + 1, 22, S("minecraft:glass_pane"))
    k.fill(c, 10, y, 22, 10, y + 1, 22, AIR)
    k.door(c, 10, y, 22, "mcwdoors:spruce_classic_door", "north")
    roofs(c, [(5, 12, 15, 22, "z")], y + 4, "minecraft:dark_oak_stairs", "minecraft:dark_oak_slab", lambda x, v, z: SPR if z == 22 or v == y + 5 else SFEN)
    # Bote no berço
    for z in (13, 17):
        k.fill(c, 8, y, z, 12, y, z, S(SLOG, axis="x"))
    dory(c, 10, y + 1, 11, (0, 1, 1, 2, 2, 2, 2, 1), "minecraft:light_blue_concrete", (3, 5))
    k.fill(c, 10, y + 2, 14, 10, y + 5, 14, S("minecraft:stripped_birch_log", axis="y"))
    k.put(c, 10, y + 5, 14, AIR)
    # Oficina na lateral
    eq(c, 10, y + 3, 17, "create:rope_pulley", axis="x")
    eq(c, 14, y, 19, "minecraft:smithing_table")
    eq(c, 14, y, 20, "minecraft:crafting_table")
    eq(c, 6, y, 20, "minecraft:cauldron")
    eq(c, 6, y, 21, "minecraft:grindstone", face="floor", facing="east")
    chest(c, 14, y, 21, PIER, "west")
    for x, z in ((6, 18), (6, 19)):
        k.put(c, x, y, z, "hybrid_aquatic:oak_crate")
    k.put(c, 6, y + 1, 18, BARREL)
    for z in (19, 20):
        k.put(c, 14, y + 2, z, net("z"))
        k.put(c, 14, y + 3, z, net("z"))
    for x in (7, 13):
        k.put(c, x, y + 3, 17, k.lantern(True))
    return end(c, g)


@pier_c
def net_platform():
    """Plataforma alta de estacas com rede quadrada pendurada em duas lanças e contrapeso de pedra."""
    rng, g = random.Random(5103), GP
    c = canvas(21, 20, 24)
    y = g + 3
    shore(c, g, lambda x, z: (24.5 - z) / 5.5 + max(0, 10 - x) / 14, 63)
    for x, z in ((6, 10), (14, 10), (6, 16), (14, 16), (10, 10), (10, 16)):
        k.fill(c, x, 0, z, x, y - 2, z, S(SLOG, axis="y"))
    for a, b_ in (((6, g + 1, 10), (9, y - 1, 10)), ((14, g + 1, 10), (11, y - 1, 10))):
        line(c, a, b_, SFEN, keep=True)
    oct_ = lambda x, z: 5 <= x <= 15 and 9 <= z <= 17 and abs(x - 10) + abs(z - 13) <= 7
    for x in range(4, 17):
        for z in range(8, 19):
            if oct_(x, z):
                k.put(c, x, y - 1, z, SPR if (x + z) % 5 else "minecraft:stripped_spruce_wood")
                if not all(oct_(x + a, z + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1))) and not (9 <= x <= 11 and z in (9, 17)):
                    k.put(c, x, y, z, SFEN)
    for z in range(18, 23):  # passarela com degraus até a areia
        for x in (9, 10, 11):
            v = y - 1 - max(0, z - 20)
            k.put(c, x, v, z, SPR if z < 21 else k.stair(SSTAIR, "north"))
            k.fill(c, x, v + 1, z, x, v + 3, z, AIR)
            if x != 10 and z < 21:
                k.put(c, x, v + 1, z, SFEN)
        if z == 19:
            k.fill(c, 10, 2, z, 10, y - 2, z, S(SLOG, axis="y"))
    # Pórtico, duas lanças inclinadas, rede e contrapeso
    for x in (7, 13):
        k.fill(c, x, y, 11, x, y + 5, 11, S(SLOG, axis="y"))
        line(c, (x, y + 5, 11), (x, y + 9, 3), S("minecraft:stripped_spruce_wood"))
        line(c, (x, y + 5, 12), (x, y + 3, 16), S("minecraft:stripped_spruce_wood"))
    k.fill(c, 7, y + 5, 11, 13, y + 5, 11, S(SLOG, axis="x"))
    k.fill(c, 7, y + 9, 3, 13, y + 9, 3, S(SLOG, axis="x"))
    k.fill(c, 7, y + 3, 16, 13, y + 3, 16, S(SLOG, axis="x"))
    for x in (9, 11):
        k.put(c, x, y + 2, 16, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, x, y + 1, 16, COB)
    for x in range(6, 15):
        for z in range(1, 8):
            rim = x in (6, 14) or z in (1, 7)
            k.put(c, x, y, z, S(SSLAB, type="bottom", waterlogged=False) if rim else net("y"))
    for x, z in ((7, 3), (13, 3)):
        k.fill(c, x, y + 1, z, x, y + 8, z, S("minecraft:chain", axis="y", waterlogged=False))
    # Postes de luz e postos de trabalho nas laterais
    for x in (8, 12):
        k.fill(c, x, y, 13, x, y + 2, 13, SFEN)
    eq(c, 6, y, 13, "minecraft:smoker", facing="east")
    eq(c, 6, y, 14, "minecraft:cauldron")
    eq(c, 10, y + 4, 11, "create:rope_pulley", axis="x")
    eq(c, 14, y, 14, "minecraft:crafting_table")
    chest(c, 14, y, 13, PIER, "west")
    k.put(c, 14, y, 12, BARREL)
    k.put(c, 6, y, 12, "hybrid_aquatic:oak_crate")
    k.put(c, 8, y + 3, 13, k.lantern())
    k.put(c, 12, y + 3, 13, k.lantern())
    return end(c, g)


# ----------------------------------------------------------------------------- 2. marco de mar

GM = 13
mark_a, mark_b, mark_c = trio(
    MARK, title="Boia-laboratório", category="Mar aberto", function="boia habitável de medição", era=3, organization="Aether Institute",
    biomes=SHALLOW, placement=place("coast", GM, 40, 1, 20),
    loot={MARK: table((3, [("bread", 3), ("glass_bottle", 3), ("copper_ingot", 3), ("dried_kelp", 3), ("redstone", 2)]), (1, [("spyglass", 1), ("compass", 3), ("map", 3), ("prismarine_crystals", 2)]))},
    manual=["Encoste o barco na ponte flutuante e entre pela porta sul.", "A escada interna leva ao terraço da antena."],
    recovery="Leve computador, barômetro, tanque e sensores de luz.", floors=[("Cabine", GM, GM + 6, GM + 3)],
    second=dict(title="Farolete de estacas", function="farol de navegação", recovery="Leve holofote, tanque e bancada.",
                manual=["Encoste no patamar sul e suba pela escada de mão.", "O holofote está desligado. Leve energia até ele para acender."], floors=[("Casa da lanterna", GM + 4, GM + 9, GM + 6)]),
    third=dict(title="Balsa de medição", function="catamarã com pórtico de sonda", recovery="Leve sonar, polia de corda, computador e barômetro.",
               manual=["Embarque pela ponte da popa, entre os dois flutuadores.", "O sonar fica pendurado no vão central. A polia está sem força."], floors=[("Convés", GM + 1, GM + 6, GM + 4)]))


def mooring(c, x, z, dx, dz, top):
    """Amarra em catenária e poita de concreto. Fica livre no fundo: o relevo varia."""
    for i, v in enumerate(range(top, 1, -1)):
        a = round(3.4 * (i / (top - 2)) ** 2) if top > 2 else 0
        k.put(c, x + dx * a, v, z + dz * a, S("minecraft:chain", axis="y", waterlogged=True))
        b_ = round(3.4 * ((i + 1) / (top - 2)) ** 2)
        if b_ != a and v > 2:
            k.put(c, x + dx * b_, v, z + dz * b_, S("minecraft:chain", axis="y", waterlogged=True))
    e = round(3.4 * ((top - 2) / (top - 2)) ** 2)
    k.fill(c, x + dx * e - 1, 0, z + dz * e - 1, x + dx * e + 1, 1, z + dz * e + 1, "minecraft:gray_concrete")


@mark_a
def lab_buoy():
    """Flutuador em toro laranja, cabine cônica branca, terraço e mastro de sensores."""
    g = GM
    c = canvas(19, 29, 19)
    m, y = 9, g + 1
    for v, r in ((g - 3, 2), (g - 2, 3), (g - 1, 5), (g, 6)):
        disc(c, m, v, m, r, "minecraft:red_terracotta" if v < g else ORNG)
    k.fill(c, m, g - 6, m, m, g - 4, m, "minecraft:gray_concrete")
    disc(c, m, y, m, 6, ORNG, 5.0)
    disc(c, m, y, m, 5, S("minecraft:smooth_stone_slab", type="bottom", waterlogged=False), 3.4)
    disc(c, m, g, m, 5, "minecraft:smooth_stone")
    for d in range(-1, 2):  # quatro defensas e embarque ao sul
        k.put(c, m + d, y, m + 6, S("minecraft:smooth_stone_slab", type="bottom", waterlogged=False))
        for a, e in ((d, -6), (-6, d), (6, d)):
            k.put(c, m + a, y, m + e, "minecraft:black_concrete")
    for z in range(m + 7, c.sz):  # ponte flutuante de embarque
        for x in range(m - 1, m + 2):
            k.put(c, x, g, z, ORNG if x != m else "minecraft:smooth_stone")
    cylinder(c, m, y, y + 3, m, 3, WHITE)
    disc(c, m, y + 3, m, 3, ORNG, 2.35)
    for a in range(-1, 2):
        for p in ((m + a, m - 3), (m - 3, m + a), (m + 3, m + a)):
            k.put(c, p[0], y + 1, p[1], "minecraft:light_blue_stained_glass")
            k.put(c, p[0], y + 2, p[1], "minecraft:light_blue_stained_glass")
    k.fill(c, m, y, m + 3, m, y + 1, m + 3, AIR)
    k.door(c, m, y, m + 3, "mcwdoors:metal_windowed_door", "north")
    disc(c, m, y + 4, m, 4, S("minecraft:smooth_stone_slab", type="top", waterlogged=False))
    disc(c, m, y + 4, m, 2, WHITE)
    disc(c, m, y + 5, m, 4, S("minecraft:iron_bars"), 3.4)
    ladder(c, m - 2, y, y + 4, m, "east")
    k.put(c, m - 3, y + 1, m, WHITE)
    k.put(c, m - 3, y + 2, m, WHITE)
    # Interior: bancada em arco, tanque e rádio
    k.put(c, m - 1, y, m - 2, "minecraft:smooth_quartz")
    k.put(c, m, y, m - 2, "minecraft:smooth_quartz")
    eq(c, m, y + 1, m - 2, RF + "computer", facing="south")
    k.put(c, m - 1, y + 1, m - 2, "supplementaries:jar")
    eq(c, m + 1, y, m - 2, "create_submarine:barometer", facing="south")
    eq(c, m + 2, y, m - 1, "mekanism:basic_fluid_tank")
    chest(c, m + 2, y, m + 1, MARK, "west")
    k.put(c, m, y, m, "minecraft:orange_carpet")
    k.put(c, m, y + 3, m, k.lantern(True))
    # Mastro em treliça com painéis e luz de topo
    for a, e in ((1, 0), (0, 1), (1, 1)):
        k.fill(c, m + a, y + 5, m + e, m + a, y + 8, m + e, S("minecraft:iron_bars"))
    k.fill(c, m, y + 5, m, m, y + 9, m, S("immersiveengineering:steel_post"))
    for a, e in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        k.put(c, m + a, y + 9, m + e, S("minecraft:smooth_stone_slab", type="top", waterlogged=False))
        eq(c, m + a, y + 10, m + e, "minecraft:daylight_detector")
    k.fill(c, m, y + 10, m, m, y + 11, m, ORNG)
    k.put(c, m, y + 12, m, lamp("up", "red"))
    for x, z, dx, dz in ((m - 4, m - 1, -1, 0), (m + 4, m + 1, 1, 0)):
        mooring(c, x, z, dx, dz, g - 1)
    return end(c, g)


@mark_b
def pile_light():
    """Farolete: quatro estacas abertas com contraventos, casa quadrada listrada e lanterna de vidro."""
    g = GM
    c = canvas(15, 32, 15)
    m, y = 7, g + 5
    post = "minecraft:stripped_dark_oak_log"
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.fill(c, m + sx * 4, 0, m + sz * 4, m + sx * 4, y - 2, m + sz * 4, S(post, axis="y"))
    for v in (g + 1, g - 7):  # travessas e escoras diagonais entre elas
        for i in range(-3, 4):
            for e in (-4, 4):
                k.put(c, m + i, v, m + e, S(post, axis="x"))
                k.put(c, m + e, v, m + i, S(post, axis="z"))
    for e in (-4, 4):
        line(c, (m - 3, g - 6, m + e), (m + 3, g, m + e), "minecraft:stripped_dark_oak_wood")
        line(c, (m + e, g - 6, m - 3), (m + e, g, m + 3), "minecraft:stripped_dark_oak_wood")
    for x in range(m - 2, m + 3):  # patamar de atracação
        for z in range(m + 5, c.sz):
            k.put(c, x, g, z, SPR)
    for x in (m - 2, m + 2):
        k.fill(c, x, 2, c.sz - 1, x, g + 1, c.sz - 1, S(post, axis="y"))
    k.fill(c, m - 4, y - 1, m - 4, m + 4, y - 1, m + 4, SPR)
    for i in range(-4, 5):
        for p in ((m + i, m - 4), (m + i, m + 4), (m - 4, m + i), (m + 4, m + i)):
            if p != (m, m + 4):
                k.put(c, p[0], y, p[1], S("minecraft:dark_oak_fence"))
    # Escada de mão ao sul, da água ao deque
    k.fill(c, m, 4, m + 4, m, y - 1, m + 4, S(post, axis="y"))
    ladder(c, m, g + 1, y - 1, m + 5, "south")
    k.put(c, m, y - 1, m + 4, SPR)
    # Casa listrada
    for v in range(4):
        for a in range(-2, 3):
            for e in range(-2, 3):
                rim = abs(a) == 2 or abs(e) == 2
                k.put(c, m + a, y + v, m + e, (RED if v % 2 else WHITE) if rim else AIR)
    k.door(c, m, y, m + 2, "mcwdoors:spruce_classic_door", "north")
    for a, e in ((-2, 0), (2, 0), (0, -2)):
        k.put(c, m + a, y + 1, m + e, "minecraft:glass")
    k.fill(c, m - 3, y + 4, m - 3, m + 3, y + 4, m + 3, SPR)
    ladder(c, m - 1, y, y + 4, m - 1, "south")
    for i in range(-3, 4):
        for p in ((m + i, m - 3), (m + i, m + 3), (m - 3, m + i), (m + 3, m + i)):
            k.put(c, p[0], y + 5, p[1], S("minecraft:iron_bars"))
    # Lanterna: quatro pilares, vidro, cúpula verde
    for a, e in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        k.put(c, m + a, y + 5, m + e, RED)
        k.fill(c, m + a, y + 6, m + e, m + a, y + 7, m + e, "minecraft:glass")
    k.put(c, m, y + 5, m, WHITE)
    eq(c, m, y + 6, m, "immersiveengineering:floodlight", facing="north")
    disc(c, m, y + 8, m, 2, "minecraft:waxed_oxidized_cut_copper_slab")
    disc(c, m, y + 8, m, 1, "minecraft:waxed_oxidized_cut_copper")
    k.put(c, m, y + 9, m, "minecraft:waxed_oxidized_cut_copper")
    k.put(c, m, y + 10, m, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # Interior mínimo e sino do deque
    eq(c, m + 1, y, m - 1, "mekanism:basic_fluid_tank")
    eq(c, m + 1, y, m, "minecraft:cartography_table")
    chest(c, m + 1, y, m + 1, MARK, "west")
    k.put(c, m, y + 3, m, k.lantern(True))
    k.put(c, m + 3, y, m + 3, BARREL)
    k.put(c, m - 3, y, m + 3, "hybrid_aquatic:oak_crate")
    return end(c, g)


@mark_c
def survey_raft():
    """Catamarã de dois flutuadores com pórtico em A, sonda pendurada e toldo na popa."""
    g = GM
    c = canvas(17, 26, 21)
    m, y = 8, g + 1
    for sx in (-1, 1):  # flutuadores afilados
        for z in range(2, 19):
            w = 0 if z in (2, 18) else 1
            for a in range(-w, w + 1):
                k.put(c, m + sx * 5 + a, g, z, "minecraft:yellow_concrete")
                if not a and 3 < z < 17:
                    k.put(c, m + sx * 5, g - 1, z, "minecraft:gray_concrete")
    for x in range(m - 5, m + 6):
        for z in range(5, 17):
            well = abs(x - m) <= 1 and 6 <= z <= 9
            if not well:
                k.put(c, x, y, z, S(SSLAB, type="bottom", waterlogged=False) if z in (5, 16) else SPR)
                if abs(x - m) < 4 and z in (5, 11, 16):
                    k.put(c, x, g, z, S(SLOG, axis="x"))
    d = y + 1
    for z in range(5, 16):
        for x in (m - 5, m + 5):
            if z % 5:
                k.put(c, x, d, z, SFEN)
    for z in range(6, 10):
        for x in (m - 2, m + 2):
            k.put(c, x, d, z, S("minecraft:iron_bars"))
    for sx in (-1, 1):  # pórtico em A sobre o poço
        k.fill(c, m + sx * 4, d, 7, m + sx * 4, d + 2, 7, ORNG)
        k.fill(c, m + sx * 3, d + 2, 7, m + sx * 3, d + 5, 7, ORNG)
        k.fill(c, m + sx * 4, d, 9, m + sx * 4, d + 1, 9, ORNG)
        k.put(c, m + sx * 4, d + 2, 8, ORNG)
    k.fill(c, m - 3, d + 6, 7, m + 3, d + 6, 7, ORNG)
    for z in range(17, c.sz):  # ponte de embarque na popa
        for x in range(m - 1, m + 2):
            k.put(c, x, g, z, SPR)
    eq(c, m, d + 5, 7, "create:rope_pulley", axis="x")
    k.fill(c, m, g - 5, 7, m, d + 4, 7, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, m, g - 6, 7, "minecraft:yellow_concrete")
    eq(c, m, g - 7, 7, "create_submarine:sonar", face="ceiling", facing="north")
    # Toldo da popa e mesa de instrumentos
    for x in (m - 4, m + 4):
        for z in (12, 15):
            k.fill(c, x, d, z, x, d + 2, z, SFEN)
    for x in range(m - 5, m + 6):
        for z in range(11, 17):
            k.put(c, x, d + 3 + (1 if z in (13, 14) else 0), z, "minecraft:white_wool" if x % 2 else "minecraft:light_blue_wool")
    for x in (m - 3, m - 2, m - 1):
        k.put(c, x, d, 14, S(SSLAB, type="top", waterlogged=False))
    eq(c, m - 3, d + 1, 14, RF + "computer", facing="north")
    eq(c, m - 1, d + 1, 14, "create_submarine:barometer", facing="north")
    k.put(c, m - 2, d + 1, 14, "supplementaries:jar")
    k.put(c, m - 2, d, 13, S(RF + "spruce_chair", facing="south", tucked=False))
    eq(c, m + 3, d, 14, RF + "blue_cooler", facing="north")
    chest(c, m + 2, d, 14, MARK, "north")
    k.fill(c, m + 5, d, 12, m + 5, d + 7, 12, S("immersiveengineering:steel_post"))
    k.put(c, m + 5, d + 8, 12, lamp("up", "red"))
    for x, z, dz in ((m - 5, 4, -1), (m + 5, 16, 1)):
        mooring(c, x, z, 0, dz, g - 1)
    k.put(c, m - 3, d, 10, S("hybrid_aquatic:buoy", facing="north", waterlogged=False))
    return end(c, g)


# ----------------------------------------------------------------------------- 3. esconderijo de mergulho

GD = 3
YEL, CUT = "minecraft:yellow_concrete", "minecraft:waxed_cut_copper"
dive_a, dive_b, dive_c = trio(
    DIVE, title="Sino de mergulho", category="Fundo do mar", function="abrigo de ar para mergulhador", era=3, organization="Abyssal Research",
    biomes=SHALLOW + ["minecraft:deep_ocean", "minecraft:deep_lukewarm_ocean", "minecraft:deep_cold_ocean"], placement=place("seabed", GD, 40, 1, 20),
    loot={DIVE: table((3, [("dried_kelp", 4), ("copper_ingot", 3), ("glass_bottle", 3), ("iron_nugget", 3), ("prismarine_shard", 2)]), (1, [("create:copper_diving_boots", 1), ("spyglass", 1), ("bucket", 3), ("nautilus_shell", 1)]))},
    manual=["Entre por baixo da borda e suba a escada: o sino guarda um bolsão de ar.", "Não quebre a cúpula nem os vidros, ou o ar se perde."],
    recovery="Leve compressor, pressurizador e tanques.", floors=[("Bolsão de ar", GD + 1, GD + 8, GD + 5)],
    second=dict(title="Contêineres afundados", function="carga perdida no leito", recovery="Leve tanque, congelador e caixas de andesito.",
                manual=["O contêiner azul está aberto na ponta leste e alagado.", "O laranja caiu em pé. Entre pelo topo."], floors=[("Contêiner deitado", GD, GD + 6, GD + 3)]),
    third=dict(title="Minissubmersível encalhado", function="submersível de pesquisa naufragado", recovery="Leve hélice, sonar, propulsores e barômetro.",
               manual=["O rombo no lado leste dá acesso à cabine alagada.", "O casco é feito de blocos e não navega."], floors=[("Cabine", GD, GD + 6, GD + 4)]))


@dive_a
def diving_bell():
    """Sino de cobre sobre quatro pés, com bolsão de ar, painel de gases ao lado e cabo rompido no leito."""
    g, m = GD, 8
    c = canvas(17, 17, 17)
    y = g + 3
    for v in range(g + 1, y):
        disc(c, m, v, m, 4, WATER)
    for a, e in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        k.fill(c, m + a, g + 1, m + e, m + a, y - 1, m + e, "minecraft:waxed_copper_block")
    cylinder(c, m, y, y + 3, m, 3, "minecraft:waxed_copper_block")
    disc(c, m, y, m, 4, CUT, 3.4)
    disc(c, m, y + 3, m, 3, CUT, 2.35)
    dome(c, m, y + 4, m, 3, 3, "minecraft:waxed_copper_block", rib=CUT, ribs=4)
    for a, e in ((3, 0), (-3, 0), (0, -3)):
        for i in (-1, 0, 1):
            for v in (1, 2):
                k.put(c, m + (a or i), y + v, m + (e or i), "minecraft:light_blue_stained_glass")
    # Piso de grade na parte norte, vão e escada ao sul
    disc(c, m, y, m, 2, AIR)
    for x in range(m - 2, m + 3):
        for z in range(m - 2, m + 2):
            if math.hypot(x - m, z - m) <= 2.35:
                k.put(c, x, y, z, GRATE)
    ladder(c, m, g + 1, y + 1, m + 2, "north")
    eq(c, m - 1, y + 1, m - 1, "pneumaticcraft:air_compressor", facing="south")
    k.put(c, m, y + 1, m - 2, "minecraft:smooth_quartz")
    eq(c, m, y + 2, m - 2, "create_submarine:barometer", facing="south")
    chest(c, m + 1, y + 1, m - 1, DIVE, "south")
    k.put(c, m, y + 6, m, LANT)
    # Olhal, cabo rompido e bancada de gases do lado de fora
    k.put(c, m, y + 8, m, CUT)
    k.fill(c, m, y + 9, m, m, y + 10, m, S("minecraft:chain", axis="y", waterlogged=True))
    foot = {(x, z) for x in range(m - 3, m + 4) for z in range(m - 3, m + 4)}
    apron(c, g, 5201, 5, 0, foot=foot, spots=[(x, z) for x in range(6, 11) for z in range(12, 17)])
    for x in range(1, 7):
        if not k.is_air(c, x, g, 3) and k.is_air(c, x, g + 1, 3):
            k.put(c, x, g + 1, 3, S("minecraft:chain", axis="x", waterlogged=True))
    k.fill(c, 13, g + 1, 9, 14, g + 1, 12, IRON)
    for z in (9, 10):
        eq(c, 14, g + 2, z, "mekanism:basic_fluid_tank")
    eq(c, 14, g + 2, 11, "create_submarine:iron_pressurizer")
    k.put(c, 14, g + 2, 12, YELLOW)
    k.fill(c, 12, g + 1, 10, 12, g + 1, 10, "factory_blocks:small_pipes")
    for v in (g + 1, g + 2):
        k.put(c, 12, v, 10, "factory_blocks:small_pipes")
    k.put(c, 12, y, 10, CUT)
    return sea_end(c, g, 5202)


def sea_end(c, g, seed, dead=False):
    """Cenário do leito: algas e coral ralos, waterlogged coerente e nada de migalha solta."""
    rng = random.Random(seed)
    k.finish(c)
    reef(c, rng, (0, 0, 0, c.sx - 1, g + 4, c.sz - 1), .5, CORALS_DEAD if dead else CORALS_WARM, kelp_p=.03, pickle_p=.03, fan_p=.04, grass_p=.2,
         coralize_p=0, sea=99, lichen_p=0)
    soak(c)
    connect_extra(c)
    c.finished = True
    return c


@dive_b
def sunken_boxes():
    """Contêiner azul deitado e aberto, outro laranja cravado em pé e inclinado, e a carga espalhada."""
    g = GD
    c = canvas(20, 17, 18)
    blue, orange = "minecraft:blue_concrete", ORNG
    for x in range(2, 13):  # deitado, 11x5x5
        for a in range(5):
            for v in range(5):
                rim = a in (0, 4) or v in (0, 4)
                side = f"minecraft:{'light_blue' if x % 2 else 'blue'}_concrete" if 0 < v < 4 else blue
                k.put(c, x, g + v, 3 + a, WATER if not rim and x > 2 else side if v else "minecraft:spruce_planks")
    k.fill(c, 2, g, 3, 2, g + 4, 7, blue)
    for z, x2 in ((2, 14), (8, 14)):  # folhas da porta abertas
        for x in (13, x2):
            k.fill(c, x, g + 1, z, x, g + 3, z, blue)
            k.put(c, x, g + 2, z, S("minecraft:iron_bars"))
    for i in range(11):  # em pé, inclinado para oeste
        ox = 13 - i // 3
        for a in range(5):
            for e in range(5):
                rim = a in (0, 4) or e in (0, 4)
                k.put(c, ox + a, g - 1 + i, 11 + e, ("minecraft:orange_terracotta" if (a + e) % 2 and i not in (0, 10) else orange) if rim else orange if i == 0 else WATER)
    for v in range(g + 1, g + 9):  # escada interna caída junto da parede norte
        k.put(c, 15 - (v - g + 1) // 3, v, 12, GRATE if v % 3 == 0 else WATER)
    # Carga
    eq(c, 3, g + 1, 4, RF + "light_freezer", facing="east")
    eq(c, 3, g + 1, 6, "mekanism:basic_fluid_tank")
    eq(c, 5, g + 1, 4, "create:andesite_casing")
    eq(c, 5, g + 2, 4, "create:andesite_casing")
    eq(c, 6, g + 1, 4, "create:andesite_casing")
    chest(c, 4, g + 1, 6, DIVE, "north", waterlogged=True)
    for x, v, z in ((7, 1, 6), (8, 1, 6), (8, 2, 6), (10, 1, 4), (16, 1, 5), (17, 1, 7), (17, 2, 7), (5, 1, 12), (8, 1, 14)):
        k.put(c, x, g + v, z, ("hybrid_aquatic:oak_crate", BARREL)[(x + z) % 2])
    apron(c, g, 5203, 6, 1, spots=[(x, z) for x in range(14, 20) for z in (4, 5, 6)] + [(17, 7), (5, 12), (8, 14), (7, 13)])
    for x in range(9, 13):
        k.put(c, x, g + 1, 9, S("minecraft:chain", axis="x", waterlogged=True))
    return sea_end(c, g, 5204)


@dive_c
def stranded_sub():
    """Elipsoide amarelo com nariz de vidro cravado no leito, popa erguida, duto de hélice e rombo lateral."""
    g = GD
    s = canvas(15, 14, 21)
    m, cy, cz = 7, 4, 9
    pred = lambda x, y, z: ((x - m) / 3.4) ** 2 + ((y - cy) / 3.2) ** 2 + ((z - cz) / 7.4) ** 2 <= 1

    def plate(x, y, z):
        return "minecraft:light_blue_stained_glass" if z < 5 and y > cy - 2 else "minecraft:black_concrete" if y == cy - 3 or z == 5 else WHITE if z in (11, 12) else YEL
    core = skin(s, (0, 0, 0, 14, 8, 18), pred, plate, inside=WATER)
    level(s, core, cy - 2, "minecraft:smooth_stone")
    # Torre, lemes, duto e hélice
    k.fill(s, m - 1, cy + 3, 9, m + 1, cy + 4, 11, YEL)
    k.put(s, m, cy + 5, 10, "minecraft:light_blue_stained_glass")
    k.put(s, m + 1, cy + 5, 11, S("minecraft:iron_bars"))
    k.put(s, m + 1, cy + 6, 11, S("minecraft:iron_bars"))
    disc_z = [(a, b_) for a in range(-2, 3) for b_ in range(-2, 3) if max(abs(a), abs(b_)) == 2 and abs(a) + abs(b_) < 4]
    for z in (17, 18):
        for a, b_ in disc_z:
            k.put(s, m + a, cy + b_, z, "minecraft:black_concrete" if z == 18 else WHITE)
    for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.put(s, m + a, cy + b_, 17, "minecraft:gray_concrete")
    k.put(s, m, cy, 17, "minecraft:gray_concrete")
    eq(s, m, cy, 18, "create_submarine:submarine_propeller", facing="south")
    for sx in (-1, 1):
        k.fill(s, m + sx * 4, cy, 12, m + sx * 5, cy, 14, YEL)
        eq(s, m + sx * 4, cy - 1, 8, "create_submarine:water_thruster", facing="south")
        k.fill(s, m + sx * 4, cy - 2, 6, m + sx * 4, cy - 2, 12, "minecraft:gray_concrete")
    # Rombo a leste e cabine
    for y, z in ((cy - 1, 9), (cy, 9), (cy - 1, 10), (cy, 10), (cy + 1, 10)):
        for x in range(m + 2, m + 5):
            k.put(s, x, y, z, WATER)
    k.put(s, m - 1, cy - 1, 5, "minecraft:smooth_quartz")
    k.put(s, m + 1, cy - 1, 5, "minecraft:smooth_quartz")
    eq(s, m - 1, cy, 5, "create_submarine:sonar", face="floor", facing="south")
    eq(s, m + 1, cy, 5, "create_submarine:barometer", facing="south")
    k.put(s, m, cy - 1, 7, S("minecraft:dark_oak_stairs", facing="south", half="bottom", shape="straight", waterlogged=True))
    chest(s, m - 1, cy - 1, 11, DIVE, "north", waterlogged=True)
    k.put(s, m, cy + 2, 10, LANT)
    c = canvas(18, 15, 22)
    shear(s, c, dx=2, dy=g - 1, dz=1, pitch=.17, cz=8)
    apron(c, g, 5205, 6, 1, spots=[(x, z) for x in range(14, 18) for z in (10, 11)])
    for x in range(m + 5, m + 9):  # fuga limpa diante do rombo
        for z in (10, 11):
            for v in range(g + 1, g + 4):
                if (x, v, z) in c.blocks:
                    k.put(c, x, v, z, WATER)
    for x, z in ((15, 9), (15, 13), (14, 14)):
        k.put(c, x, g + 1, z, YEL)
    return sea_end(c, g, 5206)

