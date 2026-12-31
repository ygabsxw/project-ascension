"""Três estruturas únicas: pátio de reciclagem, praça de esportes e biblioteca-arquivo."""
from structures_p19.terra_util import *
from structures_p19.terra_pequenas import BARS, CAP, LAMP, MODEM, PC, STEEL, STRIP, SUN, bed, box, crate, desk, leg, stove

CHAIN = S("minecraft:chain", axis="y", waterlogged=False)


def heap(c, cx, cz, y, r, h, blocks, rng, area=None):
    """Monte de material solto; area = (x1, z1, x2, z2) limita ao boxe."""
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            if area and not (area[0] <= x <= area[2] and area[1] <= z <= area[3]):
                continue
            t = h * (1 - math.hypot(x - cx, z - cz) / (r + .6)) + (noise(cx * 7 + cz, x, z, 2) - .5) * 1.6
            for v in range(round(t)):
                if k.is_air(c, x, y + v, z):
                    k.put(c, x, y + v, z, rng.choice(blocks))


def conveyor(c, a, b, axis, low=None):
    """Esteira de cena: correia preta entre abas de aço, com guarda-corpo amarelo a cada quatro blocos e cavaletes até low."""
    i, j = (0, 2) if axis == "x" else (2, 0)
    n = abs(b[i] - a[i])
    s = 1 if b[i] > a[i] else -1
    last = None
    for q in range(n + 1):
        y = round(a[1] + (b[1] - a[1]) * q / n)
        for w in (-1, 0, 1):
            p = [0, y, 0]
            p[i], p[j] = a[i] + s * q, a[j] + w
            k.put(c, *p, STEEL if w else "minecraft:black_concrete")
            if last is not None and last != y:           # close the step
                k.put(c, p[0], min(y, last), p[2], STEEL if w else "minecraft:black_concrete")
            if w and q % 4 == 2:
                k.put(c, p[0], y + 1, p[2], "minecraft:yellow_concrete")
            if w and low is not None and q % 5 == 4:
                for v in range(low, y):
                    k.put(c, p[0], v, p[2], "minecraft:polished_deepslate", keep=False) if k.is_air(c, p[0], v, p[2]) else None
        last = y


# ---------------------------------------------------------------- 1. recycling yard

YARD_LOOT = {"p19_industry_recycling_yard": table((3, [("iron_nugget", 5), ("copper_ingot", 4), ("glass_bottle", 4), ("string", 3), ("paper", 3), ("leather", 2)]),
                                                  (2, [("create:andesite_alloy", 3), ("immersiveengineering:component_iron", 2), ("bucket", 1), ("iron_ingot", 3), ("gold_nugget", 3)]))}
RUST = ["immersiveengineering:sheetmetal_steel", "minecraft:brown_terracotta", "minecraft:orange_terracotta", "minecraft:gray_concrete", "minecraft:light_gray_terracotta", "minecraft:brown_terracotta"]
GLASSES = ["minecraft:green_stained_glass", "minecraft:lime_stained_glass", "minecraft:glass", "minecraft:brown_stained_glass", "minecraft:light_blue_stained_glass"]
PLASTIC = ["minecraft:white_wool", "minecraft:white_wool", "minecraft:light_gray_wool", "minecraft:light_blue_wool", "minecraft:cyan_wool", "minecraft:light_gray_wool", "minecraft:red_wool"]
COPPER = ["minecraft:waxed_weathered_cut_copper", "minecraft:waxed_exposed_cut_copper", "minecraft:terracotta", "minecraft:waxed_exposed_cut_copper"]
TYRE = ["minecraft:black_concrete", "minecraft:gray_concrete", "minecraft:black_terracotta"]


@natural("p19_industry_recycling_yard", title="Pátio de Reciclagem Volta", category="indústria", function="Recebe, separa, prensa e empilha sucata", era=4,
         organization="Independente", biomes=["minecraft:forest", "minecraft:birch_forest", "minecraft:windswept_forest", "regions_unexplored:deciduous_forest", "minecraft:wooded_badlands"],
         placement=place("land", 3, 96, 1, 56), loot=YARD_LOOT, validation="visual",
         floors=[("Galpão, boxes e pátio", 3, 7, 5), ("Passarela de triagem e controle", 7, 12, 10), ("Cobertura e pórtico", 13, 20, 16)],
         manual=["O caminhão pesa na balança, descarrega no galpão e a esteira sobe até os separadores.", "Cada boxe guarda um material. O monte sob a lança é o que ainda vai para a prensa.",
                 "Esteiras e pórtico são cena. Prensa, moinho, bacia e depósitos do Create são reais e estão parados."],
         recovery="Prensa, moinhos, computadores e capacitores saem com picareta. As pilhas são blocos comuns.")
def recycling_yard():
    rng = random.Random(1904)
    c = canvas(60, 24, 47)
    g = 3
    ground(c, g, "minecraft:coarse_dirt", "minecraft:dirt", seed=190, margin=5, patch=("minecraft:gravel", .5))
    SLAB, DARK, YEL = "minecraft:light_gray_concrete", "minecraft:gray_concrete", "minecraft:yellow_concrete"
    def pave(x1, z1, x2, z2, block):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if (x, g, z) in c.blocks and noise(191, x, z, 3) < .78:
                    k.put(c, x, g, z, block)
    pave(12, 21, 58, 43, "minecraft:andesite"), pave(13, 21, 21, 46, DARK), pave(39, 16, 58, 22, "minecraft:andesite")
    # --- sorting hall: portal frames, ribbed skin, long roof light
    x1, z1, x2, z2, H = 11, 6, 37, 20, g + 9
    k.fill(c, x1, g, z1, x2, g, z2, "minecraft:polished_andesite"), k.fill(c, x1, g + 1, z1, x2, H + 6, z2, AIR)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                a = x if z in (z1, z2) else z
                post = z in (z1, z2) and (x - x1) % 5 == 1 or x in (x1, x2) and z in (z1, z2)
                for v in range(1, 10):
                    k.put(c, x, g + v, z, STEEL if post else SLAB if v < 3 else "minecraft:light_blue_stained_glass" if v == 8 and a % 5 not in (0, 1) else "minecraft:cyan_terracotta" if a % 2 else "minecraft:green_terracotta")
    def roof(z):
        return (7 - abs(z - 13)) * .5                    # half block per step
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            h = roof(z) + .5
            y = H + math.floor(h)
            if 11 <= z <= 15:
                k.put(c, x, H + 6, z, "minecraft:gray_concrete" if z == 13 else k.slab("minecraft:polished_deepslate_slab", "bottom"))
                if z in (11, 15):
                    for v in (3, 4, 5):
                        k.put(c, x, H + v, z, STEEL if (x - x1) % 5 == 1 or v == 3 else "minecraft:light_blue_stained_glass")
                elif x in (x1, x2):
                    k.fill(c, x, H + 1, z, x, H + 5, z, "minecraft:cyan_terracotta")
            else:
                k.put(c, x, y, z, "minecraft:polished_deepslate" if h % 1 else k.slab("minecraft:polished_deepslate_slab"))
                if x in (x1, x2) and z1 <= z <= z2:
                    k.fill(c, x, H + 1, z, x, y - 1, z, "minecraft:cyan_terracotta") if y > H + 1 else None
    for x in range(x1 + 1, x2, 5):                       # rafters
        for z in range(z1 + 1, z2):
            if not 11 < z < 15:
                k.put(c, x, H - 1 + math.floor(roof(z)), z, STEEL)
            else:
                k.put(c, x, H + 2, z, STEEL)
        k.put(c, x, H + 1, 13, STRIP)
    for a, b, h in ((14, 20, 6), (29, 33, 5)):           # tipping bay and belt outlet, roller doors half up
        k.fill(c, a, g + 1, z2, b, g + h, z2, AIR), k.fill(c, a, g + h, z2, b, g + h, z2, YEL)
        for x in (a - 1, b + 1):
            k.fill(c, x, g + 1, z2, x, g + h, z2, YEL)
    k.fill(c, 23, g + 1, z2, 26, g + 4, z2, AIR), k.fill(c, 23, g + 4, z2, 26, g + 4, z2, STEEL)
    # Material arrives in a loose pile; the belt climbs to the picking deck.
    heap(c, 17, 16, g + 1, 3, 3, RUST + PLASTIC[:3] + GLASSES[:2], rng, (13, 14, 20, 19))
    conveyor(c, (13, g + 1, 10), (19, g + 5, 10), "x", g + 1), conveyor(c, (19, g + 5, 10), (33, g + 5, 10), "x")
    for x in range(18, 34):
        for z in (8, 9, 11, 12):
            if z in (8, 12) or x > 19:
                k.put(c, x, g + 4, z, k.slab("minecraft:polished_andesite_slab", "top"))
        for z in (9, 11):                                # belt flanks sit on the deck edge
            k.put(c, x, g + 4, z, STEEL)
        k.put(c, x, g + 5, 9, AIR if x > 19 else STEEL), k.put(c, x, g + 5, 11, AIR if x > 19 else STEEL)
        for z in (8, 9, 11, 12):
            if x > 19:
                k.fill(c, x, g + 5, z, x, g + 7, z, AIR)
        if x % 5 == 4 or x in (18, 33):
            for z in (8, 12):
                k.fill(c, x, g + 1, z, x, g + 3, z, STEEL)
        if x > 19:
            k.put(c, x, g + 4, 7, k.slab("minecraft:polished_andesite_slab", "top")) if x < 24 else k.put(c, x, g + 5, 7, BARS)
            k.put(c, x, g + 5, 13, BARS), k.put(c, x, g + 4, 13, STEEL)
    k.fill(c, 24, g + 4, 7, 33, g + 4, 7, STEEL)
    flight(c, 28, g + 1, 14, "west", 4, "minecraft:polished_andesite_stairs", 1, None, STEEL)
    k.fill(c, 23, g + 4, 13, 24, g + 4, 14, STEEL), k.fill(c, 23, g + 5, 13, 24, g + 6, 13, AIR), k.put(c, 23, g + 5, 14, BARS)
    ladder(c, 21, g + 1, g + 4, 7, "south")
    for x in (22, 26, 30):                               # drop chutes over the bins
        for z in (8, 12):
            k.put(c, x, g + 5, z, S("minecraft:composter", level=0))
    for i, mix in enumerate((GLASSES, COPPER, PLASTIC)):
        a = 20 + i * 4
        for z in (8, 9, 10, 11, 12):
            k.fill(c, a - 1, g + 1, z, a - 1, g + 2, z, DARK)
        for x in range(a, a + 3):
            for z in (9, 10, 11):
                for v in range(1, 2 + (rng.random() < .55)):
                    k.put(c, x, g + v, z, rng.choice(mix))
    k.fill(c, 31, g + 1, 8, 31, g + 2, 12, DARK)
    # Baler: yellow frame, press over a basin, bales pushed out to the south.
    for x in (34, 36):
        for z in (8, 12):
            k.fill(c, x, g + 1, z, x, g + 7, z, YEL)
    k.fill(c, 34, g + 7, 8, 36, g + 7, 12, STEEL), k.fill(c, 34, g + 1, 9, 36, g + 1, 11, DARK), k.fill(c, 34, g + 5, 9, 36, g + 6, 11, STEEL), k.fill(c, 35, g + 6, 10, 35, g + 7, 10, AIR)
    eq(c, 35, g + 2, 10, "create:basin"), eq(c, 35, g + 4, 10, "create:mechanical_press", facing="north"), k.fill(c, 34, g + 5, 9, 36, g + 5, 9, STEEL)
    eq(c, 36, g + 1, 14, "create:depot"), eq(c, 36, g + 1, 15, "create:millstone")
    for x, z, h in ((33, 16, 2), (35, 17, 2), (33, 18, 1), (35, 19, 1)):
        for v in range(h):
            k.fill(c, x, g + 1 + v, z, x + 1, g + 1 + v, z, rng.choice(["minecraft:brown_terracotta", "minecraft:light_gray_terracotta", STEEL]))
    k.put(c, 24, g + 1, 18, "minecraft:cauldron"), crate(c, 22, g + 1, 18), crate(c, 22, g + 1, 17), k.put(c, 27, g + 1, 18, S("minecraft:anvil", facing="east"))
    # --- annex: lockers and washroom below, glazed control above
    k.fill(c, 4, g, 7, 10, g, 19, "minecraft:polished_andesite"), k.fill(c, 4, g + 1, 7, 10, g + 11, 19, AIR)
    for y in range(g + 1, g + 10):
        for x in range(4, 11):
            for z in range(7, 20):
                if x == 4 or z in (7, 19):
                    k.put(c, x, y, z, "minecraft:bricks" if y < g + 5 else STEEL if y == g + 5 else SLAB)
    k.fill(c, 5, g + 5, 8, 10, g + 5, 18, "minecraft:spruce_planks"), k.fill(c, 3, g + 10, 6, 10, g + 10, 20, k.slab("minecraft:polished_deepslate_slab")), k.fill(c, 5, g + 10, 8, 10, g + 10, 18, "minecraft:polished_deepslate")
    k.fill(c, 5, g + 1, 13, 10, g + 4, 13, "minecraft:white_terracotta"), k.fill(c, 4, g + 7, 9, 4, g + 8, 17, "minecraft:glass"), k.fill(c, 5, g + 7, 19, 9, g + 8, 19, "minecraft:glass"), k.fill(c, x1, g + 7, 9, x1, g + 8, 15, "minecraft:glass")
    for z in (9, 11, 16):
        k.put(c, 4, g + 3, z, "minecraft:glass")
    flight(c, 10, g + 1, 18, "north", 5, "minecraft:spruce_stairs", 1, None, "minecraft:spruce_planks")
    k.fill(c, 9, g + 6, 14, 9, g + 6, 18, BARS), opening(c, 7, g + 1, 19, "minecraft:spruce_door", "north"), opening(c, 7, g + 1, 13, "minecraft:spruce_door", "north")
    for x in (5, 6, 7, 8):                               # steel lockers, bench, basins
        k.fill(c, x, g + 1, 8, x, g + 2, 8, S("minecraft:barrel", facing="south", open=False))
    k.fill(c, 6, g + 1, 10, 8, g + 1, 10, k.slab("minecraft:spruce_slab", "top")), k.put(c, 7, g + 2, 10, "minecraft:potted_dead_bush"), k.put(c, 7, g + 4, 11, STRIP)
    k.put(c, 10, g + 1, 9, S("minecraft:water_cauldron", level=1)), k.put(c, 10, g + 1, 10, "minecraft:cauldron"), k.put(c, 10, g + 1, 12, S("minecraft:hopper", facing="down", enabled=True)), k.put(c, 5, g + 1, 12, k.stair("minecraft:quartz_stairs", "west"))
    k.fill(c, 5, g + 1, 14, 5, g + 1, 16, k.stair("minecraft:spruce_stairs", "west")), k.put(c, 7, g + 4, 16, STRIP), k.put(c, 5, g + 1, 17, "minecraft:potted_fern"), crate(c, 5, g + 1, 18)
    for z in (9, 11, 13):                                # control desk looks down into the hall
        k.put(c, 10, g + 6, z, k.slab("minecraft:spruce_slab", "top")), k.put(c, 9, g + 6, z, k.stair("minecraft:spruce_stairs", "west"))
    for z in (10, 12):
        k.put(c, 10, g + 6, z, k.slab("minecraft:spruce_slab", "top"))
    eq(c, 10, g + 7, 9, PC, facing="west", state="off"), eq(c, 10, g + 7, 11, PC, facing="west", state="off"), eq(c, 10, g + 7, 12, MODEM, facing="down", on=False), k.put(c, 10, g + 7, 13, S("minecraft:candle", candles=1, lit=False, waterlogged=False))
    eq(c, 5, g + 6, 8, CAP), eq(c, 6, g + 6, 8, CAP), k.fill(c, 7, g + 6, 8, 8, g + 7, 8, "minecraft:bookshelf"), chest(c, 5, g + 6, 11, "p19_industry_recycling_yard", "east"), k.put(c, 5, g + 6, 13, "minecraft:cartography_table"), k.put(c, 5, g + 6, 16, st("another_furniture:cyan_sofa", facing="east", type="single")), k.put(c, 5, g + 6, 17, st("another_furniture:cyan_sofa", facing="east", type="single"))
    for z in (10, 15):
        k.put(c, 7, g + 9, z, STRIP)
    k.fill(c, x1, g + 6, 17, x1, g + 7, 17, AIR), k.fill(c, 12, g + 5, 16, 13, g + 5, 18, STEEL), k.fill(c, 13, g + 6, 16, 13, g + 6, 18, BARS), k.put(c, 12, g + 6, 18, BARS), k.put(c, 12, g + 6, 16, BARS), k.fill(c, 10, g + 6, 17, 10, g + 7, 17, AIR)
    for z in (9, 12):
        eq(c, 6, g + 11, z, SUN), eq(c, 8, g + 11, z, SUN)
    # --- three bays of heavy blocks, open to the yard
    for x in (40, 46, 52, 58):
        for z in range(5, 16):
            top = g + 4 if z < 12 else g + 3 if z < 14 else g + 2
            for y in range(g + 1, top + 1):
                k.put(c, x, y, z, SLAB if (z + 2 * (y % 2)) % 4 else DARK) if (x, g, z) in c.blocks else None
    k.fill(c, 40, g + 1, 5, 58, g + 4, 5, SLAB), k.fill(c, 41, g, 6, 57, g, 15, DARK)
    for x in range(41, 58, 2):
        k.put(c, x, g + 5, 5, SLAB)
    for x, mix, r, h in ((43, RUST, 5, 6), (49, GLASSES, 4, 4), (55, COPPER, 5, 5)):
        heap(c, x, 8, g + 1, r, h, mix, rng, (x - 2, 6, x + 2, 15)), k.put(c, x - 3, g + 5, 8, YEL)
        k.put(c, x - 3, g + 5, 6, {43: "minecraft:brown_terracotta", 49: "minecraft:lime_stained_glass", 55: "minecraft:waxed_exposed_cut_copper"}[x])
    # --- stacker boom and its cone
    conveyor(c, (31, g + 1, 18), (31, g + 9, 30), "z", g + 1), heap(c, 31, 34, g + 1, 5, 6, RUST, rng), k.fill(c, 30, g + 9, 31, 32, g + 9, 31, YEL)
    # --- gantry crane on two rails
    for z in (24, 41):
        for x in range(36, 59):
            if (x, g, z) in c.blocks:
                k.put(c, x, g, z, DARK), k.put(c, x, g + 1, z, S("minecraft:rail", shape="east_west", waterlogged=False))
    B = g + 15
    for z in (24, 41):
        for a, b in ((43, 46), (51, 48)):
            leg(c, (a, g + 2, z), (b, B - 1, z), YEL), k.fill(c, a - 1, g + 1, z, a + 1, g + 1, z, STEEL)
        k.fill(c, 44, g + 7, z, 50, g + 7, z, YEL), k.fill(c, 43, g + 2, z, 51, g + 2, z, STEEL)
    for x in (46, 48):
        truss(c, x, B, 20, x, 45, 2, YEL, BARS)
        k.fill(c, x, B, 20, x, B, 45, YEL)
    for z in (20, 24, 41, 45):
        k.fill(c, 46, B, z, 48, B, z, STEEL), k.fill(c, 46, B + 2, z, 48, B + 2, z, STEEL)
    k.fill(c, 46, B + 3, 30, 48, B + 3, 32, STEEL), k.fill(c, 47, B + 2, 30, 47, B + 2, 32, DARK), k.fill(c, 47, g + 9, 31, 47, B + 1, 31, CHAIN), k.fill(c, 47, B, 31, 47, B, 31, STEEL)
    k.fill(c, 46, g + 8, 31, 48, g + 8, 31, STEEL)
    for x in (45, 49):
        k.fill(c, x, g + 6, 31, x, g + 8, 31, DARK)
    for z in (30, 32):
        k.fill(c, 46, g + 7, z, 48, g + 7, z, DARK)
    k.fill(c, 46, g + 7, 31, 48, g + 7, 31, "minecraft:brown_terracotta")
    k.fill(c, 45, B - 4, 38, 47, B - 1, 40, YEL), k.fill(c, 45, B - 3, 38, 47, B - 2, 39, "minecraft:glass"), k.fill(c, 46, B - 3, 39, 46, B - 2, 39, AIR)     # cab
    # Under the crane: wrecks, bales, tyres.
    for x, z, f, col in ((40, 28, "east", "red"), (40, 32, "east", "white"), (54, 34, "north", "blue")):
        k.car(c, x, g, z, f, col, rng)
    for x in range(41, 46, 2):
        for z in (36, 38):
            for v in range(1 + (x < 45) + (x == 41 and z == 36)):
                k.fill(c, x, g + 1 + v, z, x + 1, g + 1 + v, z + 1, rng.choice(["minecraft:brown_terracotta", "minecraft:light_gray_terracotta", "minecraft:cyan_terracotta", "minecraft:orange_terracotta"]))
    heap(c, 54, 27, g + 1, 3, 3, TYRE, rng), heap(c, 25, 41, g + 1, 3, 3, PLASTIC, rng)
    shipping(c, 50, g + 1, 39, "x", "blue")
    # --- gate: weighbridge, scale house, truck
    k.fill(c, 14, g, 29, 20, g, 40, STEEL), k.fill(c, 14, g, 29, 20, g, 29, YEL), k.fill(c, 14, g, 40, 20, g, 40, YEL)
    k.truck(c, 17, g, 34, "north", "white", rng)
    box(c, 5, g, 30, 11, g + 4, 36, "minecraft:bricks", "minecraft:spruce_planks", STEEL)
    k.fill(c, 4, g + 5, 29, 13, g + 5, 37, k.slab("minecraft:polished_deepslate_slab", "top")), k.fill(c, 5, g + 5, 30, 11, g + 5, 36, "minecraft:polished_deepslate"), k.fill(c, 5, g + 6, 30, 9, g + 6, 36, k.slab("minecraft:polished_deepslate_slab"))
    k.fill(c, 11, g + 2, 31, 11, g + 3, 34, "minecraft:glass"), k.fill(c, 5, g + 2, 32, 5, g + 3, 34, "minecraft:glass"), opening(c, 8, g + 1, 36, "minecraft:spruce_door", "north")
    desk(c, 10, g + 1, 32, "west", "spruce", (10, 33)), eq(c, 6, g + 1, 31, CAP), k.fill(c, 7, g + 1, 31, 8, g + 2, 31, "minecraft:bookshelf"), stove(c, 6, g + 1, 35, "east"), crate(c, 6, g + 1, 34), k.put(c, 6, g + 1, 33, "minecraft:potted_dead_bush"), chest(c, 10, g + 1, 35, "p19_industry_recycling_yard", "west"), k.put(c, 8, g + 4, 34, STRIP)
    k.fill(c, 12, g + 1, 41, 12, g + 2, 41, YEL), k.fill(c, 12, g + 3, 41, 12, g + 9, 41, "minecraft:red_concrete")
    for v in range(3, 10, 2):
        k.put(c, 12, g + v, 41, "minecraft:white_concrete")
    # --- fence with gaps, weeds, litter
    for x in range(60):
        for z in range(47):
            if (x in (2, 57) and 2 <= z <= 44 or z in (2, 44) and 2 <= x <= 57) and (x, g, z) in c.blocks and k.is_air(c, x, g + 1, z) and not (z == 44 and 12 <= x <= 22) and noise(195, x, z, 4) < .68:
                p = (x + z) % 5 == 0
                k.fill(c, x, g + 1, z, x, g + 3 - (not p), z, DARK if p else BARS)
            elif (x, g, z) in c.blocks and k.is_air(c, x, g + 1, z) and (x, g + 1, z) in c.blocks:
                s = k.get(c, x, g, z)
                if s == "minecraft:coarse_dirt" and rng.random() < .1:
                    k.put(c, x, g + 1, z, "minecraft:dead_bush")
                elif s == "minecraft:andesite" and rng.random() < .025:
                    k.put(c, x, g + 1, z, rng.choice(["minecraft:gray_carpet", "minecraft:brown_carpet", "minecraft:light_gray_carpet"]))
    for x, z in ((24, 27), (37, 43), (38, 20)):
        k.street_lamp(c, x, g, z, lit=False) if k.is_air(c, x, g + 1, z) else None
    wash(c, rng, .12, (0, g, 0, 59, 12, 46), .4), tidy(c)
    return c


# ---------------------------------------------------------------- 2. sports ground

SPORT_LOOT = {"p19_city_sports_ground": table((3, [("bread", 4), ("glass_bottle", 4), ("apple", 3), ("string", 3), ("slime_ball", 2), ("leather", 2)]),
                                              (1, [("leather_boots", 2), ("name_tag", 1), ("clock", 1), ("golden_apple", 1), ("firework_rocket", 3)]))}


@natural("p19_city_sports_ground", title="Praça de Esportes do Vale", category="lazer", function="Jogos de quadra, natação e vestiários", era=5,
         organization="Independente", biomes=["minecraft:meadow", "minecraft:flower_forest", "minecraft:birch_forest", "minecraft:old_growth_birch_forest", "regions_unexplored:deciduous_forest"],
         placement=place("land", 5, 96, 1, 56), loot=SPORT_LOOT, validation="visual",
         floors=[("Quadra, piscina e vestiários", 1, 9, 8), ("Degraus e cabine", 10, 14, 13), ("Cobertura dobrada", 15, 23, 18)],
         manual=["Os vestiários ficam sob a arquibancada; o túnel central leva à quadra.", "A piscina está vazia e tem escada: cabe água nela.", "O placar é um painel sem texto. Os refletores estão apagados."],
         recovery="Computadores, capacitores e painéis solares saem com picareta.")
def sports_ground():
    rng = random.Random(1950)
    c = canvas(59, 26, 47)
    g = 5
    ground(c, g, "minecraft:grass_block", "minecraft:dirt", seed=195, margin=5)
    CON, WHITE, DARK, WOOD = "minecraft:light_gray_concrete", "minecraft:white_concrete", "minecraft:gray_concrete", "minecraft:spruce_planks"
    TEAL, ORANGE, BLUE = "minecraft:cyan_concrete", "minecraft:orange_terracotta", "minecraft:cyan_concrete"
    for x in range(59):                                  # plaza paving
        for z in range(47):
            if (x, g, z) in c.blocks and 2 < z < 44 and 3 < x < 56 and noise(196, x, z, 3) < .85 and (z < 23 or 34 < x < 39 or z > 40 and 28 < x < 42):
                k.put(c, x, g, z, "minecraft:polished_andesite" if (x // 3 + z // 3) % 2 else "minecraft:andesite")
    # --- grandstand: rows rise to the north, rooms fit under them
    X1, X2, ZF, ZB = 7, 49, 19, 8                        # front row at ZF, back at ZB
    k.fill(c, X1, g, ZB - 1, X2, g, ZF, "minecraft:polished_andesite")
    for i in range(6):
        z = ZF - 2 * i
        for x in range(X1, X2 + 1):
            aisle = x in (17, 18, 38, 39)
            for zz in (z, z - 1):
                k.put(c, x, g + 1 + i, zz, CON)
            k.put(c, x, g + 2 + i, z - 1, AIR), k.put(c, x, g + 2 + i, z, AIR)
            if aisle:
                k.put(c, x, g + 1 + i, z, k.stair("minecraft:stone_brick_stairs", "north"))
            elif not (rng.random() < .05):
                k.put(c, x, g + 2 + i, z - 1, k.stair("minecraft:warped_stairs" if (x // 7 + i) % 3 else "minecraft:quartz_stairs", "north"))
    k.fill(c, X1, g + 6, ZB - 1, X2, g + 6, ZB, CON), k.fill(c, X1, g + 7, ZB - 1, X2, g + 7, ZB - 1, "minecraft:stone_brick_wall")
    for x in (X1, X2):                                   # stepped side walls
        for i in range(6):
            for z in (ZF - 2 * i, ZF - 2 * i - 1):
                k.fill(c, x, g + 1, z, x, g + 2 + i, z, DARK)
        k.fill(c, x, g + 1, ZB - 1, x, g + 7, ZB, DARK)
    # hollow under the rows: rooms from z 9 to 15, ceiling follows the steps
    for x in range(X1 + 1, X2):
        for z in range(ZB, 16):
            top = g + (ZF - z) // 2
            for y in range(g + 1, min(top, g + 5) + 1):
                k.put(c, x, y, z, AIR)
        k.fill(c, x, g + 1, ZB - 1, x, g + 5, ZB - 1, "minecraft:bricks" if x % 6 else CON), k.fill(c, x, g + 1, 15, x, g + 2, 15, CON)
    walls = (15, 26, 30, 41)
    for x in walls:
        for z in range(ZB, 15):
            k.fill(c, x, g + 1, z, x, g + (ZF - z) // 2, z, "minecraft:white_terracotta")
    for z in range(ZB - 1, ZF + 1):                      # tunnel through the middle
        k.fill(c, 27, g + 1, z, 29, g + 3, z, AIR), k.fill(c, 27, g, z, 29, g, z, "minecraft:cyan_terracotta")
        k.fill(c, 27, g + 4, z, 29, g + 4, z, CON) if z > 11 else None
        for x in (26, 30):
            k.fill(c, x, g + 1, z, x, g + 4, z, TEAL)
    k.fill(c, 26, g + 4, ZF + 1, 30, g + 4, ZF + 1, TEAL), k.fill(c, 26, g + 5, 12, 30, g + 5, ZF, "minecraft:air"), k.fill(c, 27, g + 4, 12, 29, g + 4, ZF, CON)
    for x in (26, 30):
        k.fill(c, x, g + 5, 13, x, g + 5, ZF, "minecraft:stone_brick_wall")
    k.fill(c, 27, g + 5, ZF, 29, g + 5, ZF, "minecraft:stone_brick_wall"), k.fill(c, 25, g + 4, ZB - 2, 31, g + 4, ZB - 2, TEAL)
    for z in (9, 14):
        k.put(c, 28, g + 3 if z > 11 else g + 4, z, S("minecraft:lantern", hanging=True, waterlogged=False))
    for x in (26, 30):
        opening(c, x, g + 1, 10, "minecraft:birch_door", "east")
    for a, b, col in ((16, 25, "cyan"), (31, 40, "orange")):       # two changing rooms with showers
        for x in range(a, b + 1):
            k.fill(c, x, g + 1, 8, x, g + 2, 8, S("minecraft:barrel", facing="south", open=False)) if (x - a) % 3 != 2 else k.put(c, x, g + 1, 8, k.slab("minecraft:birch_slab", "top"))
        k.fill(c, a + 2, g + 1, 11, b - 3, g + 1, 11, k.slab("minecraft:birch_slab", "top")), k.fill(c, a + 2, g, 10, b - 3, g, 12, f"minecraft:{col}_terracotta")
        for x in range(a, b + 1, 3):
            k.fill(c, x, g, 13, min(x + 1, b), g, 14, "minecraft:polished_diorite"), k.put(c, x + 2, g + 1, 14, "minecraft:quartz_block") if x + 2 <= b else None
            k.put(c, x + 2, g + 1, 13, "minecraft:quartz_block") if x + 2 <= b else None
            k.put(c, x, g + 2, 14, S("minecraft:tripwire_hook", facing="north", attached=False, powered=False))
        for x in (a + 2, b - 2):
            k.put(c, x, g + 4, 10, STRIP)
        k.fill(c, a + 3, g + 4, 7, a + 6, g + 4, 7, "minecraft:glass")
        k.put(c, a + 3, g + 2, 11, "minecraft:white_carpet"), k.put(c, b - 4, g + 2, 11, f"minecraft:{col}_carpet")
    chest(c, 25, g + 1, 12, "p19_city_sports_ground", "west")
    # west: first aid and referee; east: store and plant
    opening(c, 11, g + 1, 7, "minecraft:spruce_door", "north"), opening(c, 45, g + 1, 7, "minecraft:spruce_door", "north"), k.fill(c, 13, g + 2, 7, 14, g + 3, 7, "minecraft:glass"), k.fill(c, 43, g + 3, 7, 43, g + 3, 7, "minecraft:glass")
    desk(c, 9, g + 1, 8, "south", "birch"), k.put(c, 8, g + 1, 8, "minecraft:bookshelf"), k.fill(c, 13, g + 1, 10, 13, g + 1, 12, "minecraft:white_wool"), k.put(c, 13, g + 2, 10, "minecraft:light_blue_carpet"), k.put(c, 14, g + 1, 8, S("minecraft:water_cauldron", level=2)), k.put(c, 8, g + 1, 11, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)), k.put(c, 8, g + 1, 12, "minecraft:quartz_block"), k.put(c, 11, g + 4, 10, STRIP)
    eq(c, 42, g + 1, 8, CAP), eq(c, 42, g + 2, 8, CAP), eq(c, 48, g + 1, 9, "create:mechanical_pump", facing="south"), vessel(c, 47, g + 1, 10, 2, 3), k.put(c, 45, g + 4, 10, STRIP), chest(c, 42, g + 1, 11, "p19_city_sports_ground", "east")
    for x, z in ((42, 13), (43, 13), (42, 12)):
        crate(c, x, g + 1, z)
    for x, b in ((45, "minecraft:orange_wool"), (46, "minecraft:white_wool"), (47, "minecraft:orange_wool")):
        k.put(c, x, g + 1, 14, b)
    # --- folded roof: pleats of six blocks on raking frames, floating twelve blocks past the posts
    def half(x, z):                                      # height in half blocks: pleats on a rising plane
        q = (x - 4) % 8
        return 2 * (g + 12) + min(q, 8 - q) + max(0, z - 9) // 2 + max(0, 9 - z) // 2
    SKIN, EDGE = "minecraft:smooth_quartz", "minecraft:warped_planks"
    for x in range(4, 53):
        for z in range(4, 24):
            t, rim = half(x, z), z in (4, 23) or x in (4, 52)
            k.put(c, x, t // 2 - 1, z, EDGE if rim else SKIN)
            if t % 2:
                k.put(c, x, t // 2, z, k.slab("minecraft:warped_slab" if rim else "minecraft:smooth_quartz_slab"))
    for x in range(12, 52, 8):                           # one frame per valley, tied down at the back
        k.fill(c, x, g + 7, 7, x, g + 10, 7, STEEL), k.fill(c, x, g + 1, 5, x, g + 10, 5, STEEL), k.fill(c, x, g + 6, 6, x, g + 6, 6, STEEL), k.fill(c, x, g + 10, 6, x, g + 10, 6, STEEL)
        line(c, (x, g + 7, 7), (x, g + 11, 14), STEEL, keep=True)
        for z in range(5, 22):
            y = half(x, z) // 2 - 2
            k.put(c, x, y, z, STEEL)
            if z in (15, 20):
                k.put(c, x, y - 1, z, STRIP)
    # Commentary box hangs at the back row.
    k.fill(c, 24, g + 7, 8, 32, g + 10, 10, TEAL), k.fill(c, 25, g + 7, 8, 31, g + 9, 9, AIR), k.fill(c, 24, g + 6, 7, 32, g + 6, 10, CON), k.fill(c, 25, g + 8, 10, 31, g + 9, 10, "minecraft:glass"), k.fill(c, 24, g + 7, 7, 32, g + 10, 7, TEAL), k.fill(c, 26, g + 8, 7, 30, g + 9, 7, "minecraft:glass")
    opening(c, 32, g + 7, 8, "minecraft:birch_door", "west"), k.fill(c, 33, g + 7, 7, 33, g + 8, 8, AIR)
    for x in range(25, 31):
        k.put(c, x, g + 7, 9, k.slab("minecraft:birch_slab", "top"))
    eq(c, 26, g + 8, 9, PC, facing="north", state="off"), eq(c, 28, g + 8, 9, PC, facing="north", state="off"), eq(c, 30, g + 8, 9, MODEM, facing="down", on=False), k.put(c, 28, g + 9, 8, S("minecraft:lantern", hanging=True, waterlogged=False))
    for x in (26, 28):
        k.put(c, x, g + 7, 8, k.stair("minecraft:birch_stairs", "north"))
    # --- court
    a1, b1, a2, b2 = 8, 24, 34, 39
    k.fill(c, a1, g, b1, a2, g, b2, ORANGE), k.fill(c, a1 + 2, g, b1 + 2, a2 - 2, g, b2 - 2, BLUE)
    k.walls(c, a1 + 2, g, b1 + 2, a2 - 2, g, b2 - 2, WHITE), k.fill(c, 21, g, b1 + 2, 21, g, b2 - 2, WHITE)
    for x in range(a1 + 2, a2 - 1):
        for z in range(b1 + 2, b2 - 1):
            for px, r in ((21, 3), (a1 + 3, 5.2), (a2 - 3, 5.2)):
                if abs(math.hypot(x - px, z - 31.5) - r) < .5:
                    k.put(c, x, g, z, WHITE)
            if noise(198, x, z, 2) > .88:
                k.put(c, x, g, z, "minecraft:cyan_terracotta")
    for x, s in ((a1 + 1, 1), (a2 - 1, -1)):             # hoops, and goals below
        k.fill(c, x - s, g + 1, 31, x - s, g + 5, 31, DARK), k.put(c, x, g + 5, 31, DARK), k.fill(c, x + s, g + 4, 30, x + s, g + 6, 32, WHITE), k.put(c, x + s, g + 5, 31, "minecraft:red_concrete")
        k.put(c, x + 2 * s, g + 4, 31, S("minecraft:hopper", facing="down", enabled=True)) if s < 0 else k.put(c, x + 2 * s, g + 4, 31, S("minecraft:iron_trapdoor", facing="west", half="top", open=False, powered=False, waterlogged=False))
        for z in range(b1 - 1, b2 + 2):                  # ball fence
            xx = a1 - 1 if s > 0 else a2 + 1
            k.fill(c, xx, g + 1, z, xx, g + 4 - (noise(197, z, xx, 3) > .72) * 2, z, BARS if (z - b1) % 4 else DARK) if (xx, g, z) in c.blocks and not (s < 0 and 30 <= z <= 33) else None
    for x in (12, 14, 16, 26, 28, 30):                   # team benches
        k.put(c, x, g + 1, 22, k.stair("minecraft:spruce_stairs", "north")), k.put(c, x + 1, g + 1, 22, k.stair("minecraft:spruce_stairs", "north"))
    k.put(c, 24, g + 1, 33, "minecraft:orange_wool"), k.put(c, 15, g + 1, 22, S("minecraft:water_cauldron", level=1)) if k.is_air(c, 15, g + 1, 22) else None
    # --- empty pool, four lanes, deeper at the south end
    p1, q1, p2, q2 = 40, 24, 52, 40
    k.fill(c, p1 - 1, g, q1 - 2, p2 + 1, g, q2 + 1, "minecraft:polished_diorite")
    k.fill(c, p1, g - 4, q1, p2, g, q2, "minecraft:light_blue_concrete"), k.walls(c, p1, g, q1, p2, g, q2, WHITE)
    for x in range(p1 + 1, p2):
        for z in range(q1 + 1, q2):
            deep = g - 1 if z < 28 else g - 2 if z < 32 else g - 3
            lane = (x - p1) % 3 == 0
            k.put(c, x, deep - 1, z, "minecraft:blue_concrete" if lane and 26 < z < 38 else "minecraft:light_blue_concrete" if (x + z) % 7 else "minecraft:prismarine_bricks")
            k.fill(c, x, deep, z, x, g, z, AIR)
            if z == 38 and rng.random() < .8 or rng.random() < .07:
                k.put(c, x, deep, z, rng.choice(["minecraft:brown_carpet", "minecraft:moss_carpet", "minecraft:moss_carpet"]))
    ladder(c, p1 + 1, g - 3, g, 36, "east"), k.fill(c, p1, g + 1, 35, p1, g + 1, 37, BARS), k.put(c, p1, g + 1, 36, AIR)
    for i in range(3):                                   # walk-in steps at the shallow corner
        k.put(c, p2 - 1 - i, g if i == 0 else g - 1, q1 + 1, k.stair("minecraft:quartz_stairs", "east")) if i < 2 else None
    for x in (41, 44, 47, 50):
        k.put(c, x, g + 1, q1 - 1, "minecraft:quartz_block"), k.put(c, x + 1, g + 1, q1 - 1, k.slab("minecraft:smooth_quartz_slab")) if x < 50 else None
    k.fill(c, 46, g + 1, 41, 46, g + 4, 41, STEEL), k.fill(c, 46, g + 4, 37, 46, g + 4, 40, k.slab("minecraft:smooth_quartz_slab")), k.put(c, 46, g + 5, 41, BARS), ladder(c, 47, g + 1, g + 4, 41, "east")
    for z in (27, 31, 35):                               # sun loungers
        k.put(c, 54, g + 1, z, k.stair("minecraft:birch_stairs", "east")) if (54, g, z) in c.blocks else None
        k.put(c, 53, g + 1, z, k.slab("minecraft:birch_slab")) if (53, g, z) in c.blocks else None
    # --- scoreboard without text, on two legs, and four light masts
    for x in (17, 25):
        k.fill(c, x, g + 1, 42, x, g + 6, 42, STEEL)
    k.fill(c, 15, g + 5, 42, 27, g + 11, 42, DARK), k.fill(c, 16, g + 6, 41, 26, g + 10, 41, "minecraft:black_concrete"), k.fill(c, 14, g + 12, 41, 28, g + 12, 42, TEAL)
    for x in (17, 19, 23, 25):                           # dead lamp bars, no digits
        k.fill(c, x, g + 7, 41, x, g + 9, 41, S("minecraft:redstone_lamp", lit=False))
    k.put(c, 21, g + 7, 41, S("minecraft:redstone_lamp", lit=False)), k.put(c, 21, g + 9, 41, S("minecraft:redstone_lamp", lit=False)), eq(c, 22, g + 13, 42, SUN), eq(c, 20, g + 13, 42, SUN)
    for x, z in ((6, 22), (36, 41), (6, 41), (54, 22)):
        if (x, g, z) in c.blocks:
            k.put(c, x, g, z, CON), k.fill(c, x, g + 1, z, x, g + 14, z, DARK), k.fill(c, x - 1, g + 15, z, x + 1, g + 16, z, S("minecraft:redstone_lamp", lit=False)), k.fill(c, x - 1, g + 17, z, x + 1, g + 17, z, DARK)
            k.fill(c, x, g + 15, z, x, g + 16, z, DARK)
    # --- green edges
    for x, z, h in ((3, 33, 7), (56, 12, 7), (31, 43, 6), (54, 43, 6), (4, 13, 6)):
        if k.get(c, x, g, z) == "minecraft:grass_block" and k.is_air(c, x, g + 1, z):
            k.tree(c, x, g + 1, z, "birch", rng, h)
    for x in range(59):
        for z in range(47):
            if (x, g + 1, z) in c.blocks and k.is_air(c, x, g + 1, z) and k.get(c, x, g, z) == "minecraft:grass_block" and rng.random() < .28:
                k.put(c, x, g + 1, z, rng.choice(["minecraft:short_grass", "minecraft:short_grass", "minecraft:fern", "minecraft:oxeye_daisy", "minecraft:dandelion"]))
    k.bench(c, 36, g + 1, 26, "west", 2, "spruce") if k.is_air(c, 36, g + 1, 26) else None
    wash(c, rng, .1, (0, g + 1, 0, 58, 25, 46), .3), tidy(c)
    return c


# ---------------------------------------------------------------- 3. library and historical archive

LIBRARY_LOOT = {"p19_nexus_archive_library": table((4, [("paper", 5), ("book", 4), ("ink_sac", 3), ("feather", 3), ("map", 2), ("candle", 3)]),
                                                   (2, [("writable_book", 2), ("lapis_lazuli", 3), ("spyglass", 1), ("experience_bottle", 2), ("gold_ingot", 1), ("name_tag", 1)]))}


@natural("p19_nexus_archive_library", title="Biblioteca e Arquivo da Rotunda", category="cultura", function="Leitura, mapas e guarda de documentos", era=5,
         organization="Nexus", biomes=["minecraft:dark_forest", "minecraft:old_growth_birch_forest", "minecraft:cherry_grove", "minecraft:forest"],
         placement=place("land", 12, 128, 1, 64), loot=LIBRARY_LOOT, validation="visual",
         floors=[("Depósito técnico", 5, 11, 7), ("Rotunda, leitura e mapas", 12, 17, 14), ("Primeira galeria", 18, 22, 20), ("Segunda galeria", 23, 29, 25), ("Tambor e cúpula", 30, 44, 38)],
         manual=["A escada do bloco norte liga o depósito às duas galerias.", "O depósito tem estantes compactas, cofre de raros, digitalização e controle de umidade.",
                 "Uma coluna do pórtico rachou e está escorada. Os livros das estantes são blocos comuns."],
         recovery="Computadores, servidores, bomba, tanques e capacitores saem com picareta.")
def archive_library():
    rng = random.Random(1881)
    c = canvas(53, 46, 55)
    g, cx, cz = 12, 26, 26
    ground(c, g, "minecraft:grass_block", "minecraft:dirt", seed=207, margin=6), hollow(c, g - 3)
    WALL, BASE, PIL, TRIM = "minecraft:smooth_sandstone", "minecraft:stone_bricks", S("minecraft:quartz_pillar", axis="y"), "minecraft:smooth_quartz"
    COP, COP2, COPS = "minecraft:waxed_oxidized_cut_copper", "minecraft:waxed_weathered_cut_copper", "minecraft:waxed_oxidized_cut_copper_slab"
    OAK, SHELF, GLASS = "minecraft:dark_oak_planks", "minecraft:bookshelf", "minecraft:light_blue_stained_glass"
    F0, F1, F2 = g, g + 6, g + 11

    def lowroof(x1, z1, x2, z2, y, axis):
        """Duas águas baixas em cobre, meio bloco por passo, com tímpano claro."""
        for x in range(x1 - 1, x2 + 2):
            for z in range(z1 - 1, z2 + 2):
                a = min(x - x1 + 1, x2 + 1 - x) if axis == "z" else min(z - z1 + 1, z2 + 1 - z)
                h = y + a // 2
                k.put(c, x, h, z, COP if a % 2 else k.slab(COPS))
                if x1 <= x <= x2 and z1 <= z <= z2:
                    end = z in (z1, z2) if axis == "z" else x in (x1, x2)
                    k.fill(c, x, y, z, x, h - 1, z, WALL if end else AIR) if h > y else None

    def wing(x1, z1, x2, z2, top):
        k.fill(c, x1, g, z1, x2, g, z2, BASE), k.fill(c, x1, g + 1, z1, x2, top, z2, AIR)
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x in (x1, x2) or z in (z1, z2):
                    a = z - z1 if x in (x1, x2) else x - x1
                    n = (z2 - z1) if x in (x1, x2) else (x2 - x1)
                    pil = a % 4 == 0 or a == n
                    for y in range(g + 1, top + 1):
                        k.put(c, x, y, z, BASE if y == g + 1 else TRIM if y == top else PIL if pil else GLASS if a % 4 == 2 and (g + 3 <= y <= g + 5 or g + 7 <= y <= top - 2) else WALL)
        for x in range(x1 - 1, x2 + 2):                  # cornice
            for z in range(z1 - 1, z2 + 2):
                if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                    k.put(c, x, top, z, k.slab("minecraft:smooth_quartz_slab", "top"))

    wing(3, 17, 15, 35, g + 10), wing(37, 17, 49, 35, g + 10), wing(19, 4, 33, 16, g + 16), wing(18, 35, 34, 40, g + 10)
    lowroof(3, 17, 15, 35, g + 11, "z"), lowroof(37, 17, 49, 35, g + 11, "z"), lowroof(19, 4, 33, 16, g + 17, "x")
    # --- rotunda
    for x in range(cx - 14, cx + 15):
        for z in range(cz - 14, cz + 15):
            d, ang = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360
            axis = min(abs(x - cx), abs(z - cz)) <= 2
            if d <= 10.4:
                ray = abs((ang + 11.25) % 22.5 - 11.25) < 3.5
                k.put(c, x, g, z, "minecraft:polished_deepslate" if 5.6 < d <= 6.5 or d < 1.5 or ray and 3.2 < d < 5.6 else "minecraft:polished_diorite" if d <= 6.5 else OAK)
                k.fill(c, x, g + 1, z, x, g + 18, z, AIR)
                if d > 6.6:
                    for y in (F1, F2):
                        k.put(c, x, y, z, S("minecraft:stripped_dark_oak_log", axis="y") if d <= 7.5 else OAK)
                        k.put(c, x, y + 1, z, "minecraft:dark_oak_fence") if d <= 7.5 else None
                    if d > 9.4 and not axis:
                        for y, h in ((g, 5), (F1, 4), (F2, 3)):
                            for v in range(1, h + 1):
                                k.put(c, x, y + v, z, OAK if v == h or v == 1 and y == g else AIR if rng.random() < .03 else SHELF)
            elif d <= 11.5:
                k.put(c, x, g, z, BASE)
                for y in range(g + 1, g + 19):
                    win = abs((ang + 11.25) % 22.5 - 11.25) > 7 and g + 15 <= y <= g + 17
                    k.put(c, x, y, z, BASE if y < g + 3 else TRIM if y in (g + 12, g + 18) else GLASS if win else WALL)
            elif d <= 12.4:
                if z > cz + 9 or z < cz - 9 or abs(x - cx) > 10:
                    pass
                for y in (g + 12, g + 18):
                    k.put(c, x, y, z, k.slab("minecraft:smooth_quartz_slab", "top"), keep=True)
    for i in range(16):                                  # outer pilasters, inner columns
        a = math.radians(22.5 * i + 11.25)
        x, z = round(cx + 11.9 * math.cos(a)), round(cz + 11.9 * math.sin(a))
        for y in range(g, g + 18):
            if k.is_air(c, x, y, z) or y == g:
                k.put(c, x, y, z, BASE if y < g + 3 else PIL)
        if i % 2:
            a = math.radians(22.5 * i + 11.25 - 11.25)
            k.fill(c, round(cx + 7.4 * math.cos(a)), g + 1, round(cz + 7.4 * math.sin(a)), round(cx + 7.4 * math.cos(a)), F2 + 3, round(cz + 7.4 * math.sin(a)), PIL)
    dome(c, cx, g + 19, cz, 11, 9, COP, COP2, 8, AIR)
    disc(c, cx, g + 28, cz, 3, TRIM, 1.6), disc(c, cx, g + 28, cz, 1.5, GLASS), disc(c, cx, g + 27, cz, 1.5, AIR)
    for i in range(8):
        a = math.radians(45 * i)
        k.fill(c, round(cx + 2.2 * math.cos(a)), g + 29, round(cz + 2.2 * math.sin(a)), round(cx + 2.2 * math.cos(a)), g + 30, round(cz + 2.2 * math.sin(a)), PIL)
    disc(c, cx, g + 31, cz, 2.6, COP), disc(c, cx, g + 32, cz, 1.2, COP), k.put(c, cx, g + 33, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # Openings on the axes of the rotunda.
    for y, h in ((g, 4), (F1, 3)):
        for x in (15, 37):
            for w in range(-2, 3):
                for xx in range(x - 1, x + 2):
                    k.fill(c, xx, y + 1, cz + w, xx, y + h, cz + w, AIR if abs(w) < 2 else PIL if xx == x else AIR)
            k.fill(c, x, y + h + 1 if y == g else y + 4, cz - 1, x, y + h + 1 if y == g else y + 4, cz + 1, TRIM)
    for y, h in ((g, 4), (F1, 3), (F2, 3)):
        k.fill(c, cx - 1, y + 1, 14, cx + 1, y + h, 16, AIR), k.fill(c, cx - 1, y, 14, cx + 1, y, 17, OAK)
    k.fill(c, cx - 1, g + 1, 35, cx + 1, g + 4, 38, AIR), k.fill(c, cx - 1, g, 35, cx + 1, g, 38, "minecraft:polished_diorite")
    k.fill(c, 19, g + 1, 38, 33, g + 5, 39, AIR), k.fill(c, 19, g, 38, 33, g, 39, "minecraft:polished_diorite"), k.fill(c, 19, g + 6, 38, 33, g + 6, 39, WALL)
    # --- vestibule and portico
    for x in (25, 27):
        opening(c, x, g + 1, 40, "minecraft:dark_oak_door", "north", "left" if x == 25 else "right")
    k.fill(c, 26, g + 1, 40, 26, g + 3, 40, PIL), k.fill(c, 24, g + 3, 40, 28, g + 4, 40, GLASS), k.fill(c, 24, g + 5, 40, 28, g + 5, 40, TRIM)
    for x, f in ((20, "east"), (32, "west")):
        k.put(c, x, g + 1, 38, S("minecraft:lectern", facing=f, has_book=False, powered=False)), k.put(c, x, g + 1, 39, "minecraft:potted_fern")
    k.put(c, 23, g + 5, 39, LAMP), k.put(c, 29, g + 5, 39, LAMP)
    k.fill(c, 15, g, 41, 37, g, 46, "minecraft:polished_andesite"), k.fill(c, 15, g + 1, 41, 37, g + 1, 45, "minecraft:polished_andesite")
    for x in range(16, 37, 4):
        k.put(c, x, g + 2, 44, TRIM), k.fill(c, x, g + 3, 44, x, g + 9, 44, PIL), k.put(c, x, g + 10, 44, "minecraft:chiseled_quartz_block")
    k.fill(c, 15, g + 2, 41, 37, g + 10, 43, AIR), k.fill(c, 14, g + 11, 40, 38, g + 11, 45, TRIM)
    for x in range(14, 39):                              # pediment with a shallow field and a round light
        a = min(x - 13, 39 - x)
        for z in range(37, 46):
            h = g + 12 + a // 2
            k.put(c, x, h, z, COP if a % 2 else k.slab(COPS))
            k.fill(c, x, g + 12, z, x, h - 1, z, TRIM if z == 45 and h - g - 12 < 2 else WALL if z == 44 else AIR if z == 45 else WALL) if h > g + 12 else None
    k.fill(c, 25, g + 13, 44, 27, g + 15, 44, PIL), k.fill(c, 26, g + 13, 44, 26, g + 15, 44, GLASS), k.fill(c, 25, g + 14, 44, 27, g + 14, 44, GLASS)
    for i in range(2):                                   # broad steps, door level brought down inside
        for x in range(15, 38):
            k.put(c, x, g + 1 - i, 46 + i, k.stair("minecraft:stone_brick_stairs", "north")) if (x, g, 46 + i) in c.blocks or i == 0 else None
    for x in range(23, 30):
        k.fill(c, x, g + 1, 41, x, g + 1, 42, AIR), k.put(c, x, g + 1, 42, k.stair("minecraft:stone_brick_stairs", "south"))
    k.fill(c, 36, g + 6, 44, 36, g + 7, 44, "minecraft:cracked_stone_bricks"), k.fill(c, 36, g + 4, 44, 36, g + 4, 44, "minecraft:diorite")      # cracked column, shored
    for z, y1 in ((45, 9), (43, 9)):
        k.fill(c, 36, g + 2, z, 36, g + 10, z, S("minecraft:spruce_log", axis="y"))
    k.fill(c, 35, g + 2, 44, 35, g + 10, 44, S("minecraft:spruce_log", axis="y")), k.fill(c, 34, g + 6, 43, 37, g + 6, 43, S("minecraft:stripped_spruce_log", axis="x"))
    # --- rotunda furniture: ring desk, globe, catalogue
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            if 2.4 < math.hypot(x - cx, z - cz) <= 3.4 and not (x == cx and z > cz):
                k.put(c, x, g + 1, z, k.slab("minecraft:dark_oak_slab", "top"))
    k.put(c, cx, g + 1, cz, "minecraft:polished_deepslate"), k.put(c, cx, g + 2, cz, st("supplementaries:globe", facing="south"))
    eq(c, cx - 3, g + 2, cz, PC, facing="east", state="off"), eq(c, cx + 3, g + 2, cz, PC, facing="west", state="off"), k.put(c, cx, g + 2, cz - 3, S("minecraft:candle", candles=3, lit=False, waterlogged=False))
    k.fill(c, cx, g + 18, cz, cx, g + 26, cz, CHAIN), k.fill(c, cx - 2, g + 17, cz, cx + 2, g + 17, cz, "minecraft:dark_oak_fence"), k.fill(c, cx, g + 17, cz - 2, cx, g + 17, cz + 2, "minecraft:dark_oak_fence")
    k.put(c, cx, g + 27, cz, CHAIN)
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        k.put(c, cx + dx, g + 16, cz + dz, LAMP)
    for i in range(8):                                   # lamps under both galleries, reading spots
        a = math.radians(45 * i + 22.5)
        x, z = round(cx + 8.4 * math.cos(a)), round(cz + 8.4 * math.sin(a))
        k.put(c, x, F1 - 1, z, LAMP), k.put(c, x, F2 - 1, z, LAMP)
        if i % 2:
            k.put(c, x, F1 + 1, z, S("minecraft:lectern", facing="south" if z < cz else "north", has_book=False, powered=False))
        else:
            k.put(c, x, F2 + 1, z, k.stair("minecraft:dark_oak_stairs", "north" if z < cz else "south"))
    chest(c, cx + 9, F2 + 1, cz + 2, "p19_nexus_archive_library", "west")
    # --- west wing: double height reading room with a balcony
    k.fill(c, 4, g, 18, 14, g, 34, OAK), k.fill(c, 5, g, 20, 12, g, 32, "minecraft:red_terracotta")
    for z in (20, 23, 29, 32):
        k.fill(c, 6, g + 1, z, 11, g + 1, z, k.slab("minecraft:dark_oak_slab", "top"))
        for x in (6, 8, 10):
            k.put(c, x, g + 1, z - 1, k.stair("minecraft:dark_oak_stairs", "north")) if rng.random() < .85 else None
            k.put(c, x + 1, g + 1, z + 1, k.stair("minecraft:dark_oak_stairs", "south")) if z < 32 and rng.random() < .85 else None
        k.put(c, 8, g + 2, z, S("minecraft:lantern", hanging=False, waterlogged=False)), k.put(c, 6 + z % 5, g + 2, z, S("cluttered:book_open", facing="north", waterlogged=False)) if z % 5 != 2 else None
    for z in list(range(18, 24)) + list(range(29, 35)):
        k.fill(c, 14, g + 1, z, 14, g + 4, z, SHELF)
    k.fill(c, 11, F1, 18, 14, F1, 34, OAK), k.fill(c, 11, F1 + 1, 18, 11, F1 + 1, 34, "minecraft:dark_oak_fence")
    for z in list(range(18, 24)) + list(range(29, 35)):
        k.fill(c, 14, F1 + 1, z, 14, F1 + 3, z, SHELF)
    for z in (19, 26, 33):
        k.fill(c, 11, g + 1, z, 11, F1 - 1, z, S("minecraft:stripped_dark_oak_log", axis="y")), k.put(c, 12, F1 - 1, z, LAMP)
        k.fill(c, 4, g + 10, z, 14, g + 10, z, S("minecraft:stripped_dark_oak_log", axis="x")), k.fill(c, 7, g + 8, z, 7, g + 9, z, CHAIN), k.put(c, 7, g + 7, z, LAMP)
    k.put(c, 11, g + 1, 26, AIR), k.fill(c, 11, g + 1, 26, 11, F1 - 1, 26, AIR), k.put(c, 13, F1 + 1, 21, k.stair("minecraft:dark_oak_stairs", "east")), k.put(c, 13, F1 + 1, 31, k.stair("minecraft:dark_oak_stairs", "east"))
    # --- east wing: map room below, conservation and curator above
    k.fill(c, 38, g, 18, 48, g, 34, OAK), k.fill(c, 38, F1, 18, 48, F1, 34, OAK)
    for z in (20, 22, 30, 32):
        k.fill(c, 45, g + 1, z, 47, g + 1, z, S("minecraft:barrel", facing="south", open=False))
        k.fill(c, 45, g + 2, z, 47, g + 2, z, S("minecraft:barrel", facing="south", open=False)) if z % 4 == 2 else k.put(c, 46, g + 2, z, "minecraft:potted_fern")
    k.fill(c, 40, g + 1, 20, 42, g + 1, 23, k.slab("minecraft:dark_oak_slab", "top")), k.fill(c, 40, g + 2, 20, 42, g + 2, 22, "minecraft:white_carpet"), k.put(c, 41, g + 2, 23, S("minecraft:candle", candles=2, lit=False, waterlogged=False))
    k.fill(c, 40, g + 1, 29, 42, g + 1, 32, k.slab("minecraft:dark_oak_slab", "top")), k.put(c, 41, g + 2, 30, st("supplementaries:globe", facing="north")), k.fill(c, 40, g + 2, 31, 42, g + 2, 32, "minecraft:light_gray_carpet")
    k.put(c, 48, g + 1, 26, "minecraft:cartography_table"), k.put(c, 48, g + 1, 25, "minecraft:cartography_table"), k.put(c, 48, g + 1, 27, "minecraft:lodestone"), k.fill(c, 38, g + 1, 18, 38, g + 4, 23, SHELF), k.fill(c, 38, g + 1, 29, 38, g + 4, 34, SHELF)
    for z in (21, 26, 31):
        k.put(c, 43, F1 - 1, z, LAMP)
    k.fill(c, 38, F1 + 1, 24, 48, F1 + 4, 24, OAK)
    opening(c, 40, F1 + 1, 24, "minecraft:dark_oak_door", "north")
    k.fill(c, 40, F1 + 1, 19, 45, F1 + 1, 19, k.slab("minecraft:birch_slab", "top")), k.fill(c, 41, F1 + 1, 22, 44, F1 + 1, 22, k.slab("minecraft:birch_slab", "top")), k.put(c, 42, F1 + 2, 22, S("cluttered:book_open", facing="north", waterlogged=False)), k.put(c, 44, F1 + 2, 22, "minecraft:white_carpet")
    k.put(c, 46, F1 + 1, 19, S("minecraft:loom", facing="south")), k.put(c, 47, F1 + 1, 19, S("minecraft:grindstone", face="floor", facing="south")), k.put(c, 48, F1 + 1, 21, S("minecraft:water_cauldron", level=1)), k.put(c, 41, F1 + 2, 19, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)), k.put(c, 43, F1 + 1, 21, k.stair("minecraft:birch_stairs", "north"))
    k.fill(c, 43, F1 + 1, 30, 46, F1 + 1, 30, k.slab("minecraft:dark_oak_slab", "top")), eq(c, 44, F1 + 2, 30, PC, facing="south", state="off"), k.put(c, 44, F1 + 1, 31, k.stair("minecraft:dark_oak_stairs", "south")), k.put(c, 46, F1 + 2, 30, "minecraft:potted_fern"), k.fill(c, 40, F1 + 1, 34, 47, F1 + 3, 34, SHELF), k.fill(c, 42, F1 + 1, 32, 46, F1 + 1, 33, "minecraft:red_carpet")
    for x, f in ((43, "south"), (46, "south")):
        k.put(c, x, F1 + 1, 28, k.stair("minecraft:dark_oak_stairs", "north"))
    k.fill(c, 38, g + 11, 18, 48, g + 11, 34, AIR), chest(c, 48, F1 + 1, 33, "p19_nexus_archive_library", "west")
    for z in (21, 30):
        k.fill(c, 38, g + 10, z, 48, g + 10, z, S("minecraft:stripped_dark_oak_log", axis="x")), k.put(c, 43, g + 9, z, LAMP)
    # --- north block: stair from depot to both galleries
    k.fill(c, 20, g, 5, 32, g, 15, "minecraft:polished_andesite"), k.fill(c, 20, F1, 5, 32, F1, 15, OAK), k.fill(c, 20, F2, 5, 32, F2, 15, OAK)
    flight(c, 22, g + 1, 6, "east", 6, "minecraft:stone_brick_stairs", 1, None, BASE), flight(c, 31, F1 + 1, 9, "west", 5, "minecraft:dark_oak_stairs", 1, None, OAK)
    k.fill(c, 21, F1 + 1, 7, 26, F1 + 1, 7, "minecraft:dark_oak_fence"), k.put(c, 21, F1 + 1, 6, "minecraft:dark_oak_fence"), k.fill(c, 28, F2 + 1, 10, 32, F2 + 1, 10, "minecraft:dark_oak_fence"), k.fill(c, 28, F2 + 1, 8, 32, F2 + 1, 8, "minecraft:dark_oak_fence")
    # --- depot: shell under rotunda and north block
    X1, Z1, X2, Z2, B = 10, 4, 42, 37, g - 7
    k.fill(c, X1, B, Z1, X2, g - 1, Z2, BASE), k.fill(c, X1 + 1, B + 1, Z1 + 1, X2 - 1, g - 2, Z2 - 1, AIR), k.fill(c, X1 + 1, B, Z1 + 1, X2 - 1, B, Z2 - 1, "minecraft:polished_andesite")
    flight(c, 31, B + 1, 12, "west", 7, "minecraft:stone_brick_stairs", 1, None, BASE)
    k.fill(c, 26, g + 1, 11, 32, g + 1, 11, "minecraft:dark_oak_fence"), k.fill(c, 26, g + 1, 13, 32, g + 1, 13, "minecraft:dark_oak_fence"), k.put(c, 32, g + 1, 12, "minecraft:dark_oak_fence")
    for x in range(15, 40, 6):
        for z in (15, 22, 29):
            k.fill(c, x, B + 1, z, x, g - 2, z, "minecraft:light_gray_concrete") if x not in (27,) else None
    k.fill(c, 26, B + 1, 15, 26, g - 2, 36, "minecraft:light_gray_concrete"), k.fill(c, 27, B + 1, 15, 41, g - 2, 15, "minecraft:light_gray_concrete")
    opening(c, 26, B + 1, 18, "minecraft:dark_oak_door", "west"), opening(c, 34, B + 1, 15, "minecraft:dark_oak_door", "north")
    for i, x in enumerate((12, 13, 16, 17, 20, 21, 24)):  # compact shelving on floor rails
        for z in range(17, 36):
            if z not in (25, 26):
                k.fill(c, x, B + 1, z, x, B + 1, z, SHELF), k.fill(c, x, B + 2, z, x, B + 3, z, SHELF if rng.random() < .8 else S("minecraft:barrel", facing="west" if i % 2 == 0 else "east", open=False))
        k.fill(c, x, B + 4, 17, x, B + 4, 35, k.slab("minecraft:smooth_stone_slab"))
    for z in (17, 24, 27, 35):
        k.fill(c, 11, B, z, 25, B, z, STEEL)
    for x in (14, 18, 22):
        for z in (19, 26, 33):
            k.put(c, x, g - 2, z, STRIP)
    # rare-book vault
    k.fill(c, 28, B + 1, 27, 41, g - 2, 27, STEEL), k.fill(c, 34, B + 1, 28, 34, g - 2, 36, STEEL), k.fill(c, 30, B + 1, 27, 31, B + 3, 27, AIR), k.fill(c, 29, B + 1, 26, 29, B + 3, 26, "minecraft:gray_concrete"), k.fill(c, 29, B + 2, 25, 29, B + 2, 25, BARS)
    for z in (30, 32, 34):
        k.fill(c, 27, B + 1, z, 30, B + 2, z, SHELF) if z != 32 else k.fill(c, 28, B + 1, z, 30, B + 1, z, S("minecraft:chiseled_bookshelf", facing="north", slot_0_occupied=False, slot_1_occupied=False, slot_2_occupied=False, slot_3_occupied=False, slot_4_occupied=False, slot_5_occupied=False))
    chest(c, 33, B + 1, 35, "p19_nexus_archive_library", "west"), k.put(c, 33, B + 1, 33, S("minecraft:lectern", facing="west", has_book=False, powered=False)), k.put(c, 31, g - 2, 32, STRIP)
    # climate plant
    opening(c, 38, B + 1, 27, "minecraft:dark_oak_door", "north"), vessel(c, 39, B + 1, 34, 2, 3), eq(c, 38, B + 1, 34, "create:mechanical_pump", facing="east"), pipe(c, [(37, B + 1, 34), (36, B + 1, 34), (36, B + 3, 34), (36, B + 3, 29)], "create:fluid_pipe"), eq(c, 41, B + 1, 29, CAP), eq(c, 41, B + 2, 29, CAP), eq(c, 41, B + 1, 30, CAP), k.put(c, 38, g - 2, 31, STRIP), crate(c, 35, B + 1, 28)
    # digitising room
    for x in (30, 33, 36, 39):
        desk(c, x, B + 1, 24, "north", "birch")
    eq(c, 31, B + 2, 24, MODEM, facing="down", on=False), k.put(c, 31, B + 1, 24, k.slab("minecraft:birch_slab", "top")), k.put(c, 34, B + 1, 24, k.slab("minecraft:birch_slab", "top")), k.put(c, 34, B + 2, 24, S("cluttered:book_open", facing="north", waterlogged=False))
    for z in range(17, 22):
        k.put(c, 41, B + 1, z, STEEL), k.put(c, 41, B + 2, z, "minecraft:gray_concrete" if z % 2 else STEEL)
    eq(c, 41, B + 3, 18, PC, facing="west", state="off"), k.fill(c, 29, B + 1, 17, 32, B + 1, 17, S("minecraft:barrel", facing="south", open=False)), k.fill(c, 29, B + 2, 17, 30, B + 2, 17, S("minecraft:barrel", facing="south", open=False))
    for x in (31, 37):
        k.put(c, x, g - 2, 20, STRIP)
    crate(c, 12, B + 1, 6), crate(c, 12, B + 1, 7), crate(c, 13, B + 1, 6), k.fill(c, 16, B + 1, 6, 19, B + 1, 6, k.slab("minecraft:spruce_slab", "top")), k.put(c, 17, B + 2, 6, "minecraft:white_carpet"), k.put(c, 18, g - 2, 9, STRIP), k.put(c, 36, g - 2, 9, STRIP), k.fill(c, 38, B + 1, 6, 40, B + 2, 6, SHELF)
    for y in (F1, F2):                                   # periodicals and study carrels beside the stair
        k.fill(c, 20, y + 1, 11, 20, y + 3, 15, SHELF), k.fill(c, 32, y + 1, 12, 32, y + 3, 15, SHELF)
        k.fill(c, 22, y + 1, 13, 23, y + 1, 13, k.slab("minecraft:dark_oak_slab", "top")), k.fill(c, 29, y + 1, 13, 30, y + 1, 13, k.slab("minecraft:dark_oak_slab", "top"))
        k.put(c, 22, y + 1, 14, k.stair("minecraft:dark_oak_stairs", "south")), k.put(c, 29, y + 1, 14, k.stair("minecraft:dark_oak_stairs", "south")), k.put(c, 23, y + 2, 13, S("cluttered:book_open", facing="north", waterlogged=False)), k.put(c, 30, y + 2, 13, S("minecraft:lantern", hanging=False, waterlogged=False))
    k.fill(c, 20, F2 + 1, 5, 27, F2 + 2, 5, S("minecraft:barrel", facing="south", open=False)), k.put(c, 24, F2 + 1, 8, "minecraft:cartography_table"), k.put(c, 26, F2 - 1, 12, LAMP), k.put(c, 26, F1 - 1, 9, LAMP), k.put(c, 23, g + 1, 13, S("minecraft:decorated_pot", facing="south", cracked=False, waterlogged=False))
    # receiving and sorting, north end of the depot
    for x in range(12, 24):
        k.put(c, x, B + 1, 10, OAK if x % 4 == 0 else SHELF), k.put(c, x, B + 2, 10, OAK if x % 4 == 0 else S("minecraft:barrel", facing="south", open=False) if rng.random() < .7 else AIR), k.put(c, x, B + 3, 10, k.slab("minecraft:dark_oak_slab"))
        k.put(c, x, B + 1, 13, OAK if x % 4 == 0 else S("minecraft:barrel", facing="south", open=False)), k.put(c, x, B + 2, 13, OAK if x % 4 == 0 else SHELF if rng.random() < .7 else AIR), k.put(c, x, B + 3, 13, k.slab("minecraft:dark_oak_slab"))
    for x, b in ((35, "minecraft:chiseled_quartz_block"), (37, "minecraft:chiseled_sandstone"), (39, "minecraft:chiseled_stone_bricks")):
        k.put(c, x, B + 1, 10, "minecraft:spruce_planks"), k.put(c, x, B + 2, 10, b), k.put(c, x + 1, B + 1, 10, k.slab("minecraft:spruce_slab"))
    k.fill(c, 38, B + 1, 13, 41, B + 1, 13, k.slab("minecraft:dark_oak_slab", "top")), k.put(c, 39, B + 2, 13, S("cluttered:book_open", facing="north", waterlogged=False)), k.put(c, 41, B + 2, 13, "minecraft:light_gray_carpet"), k.put(c, 39, B + 1, 12, k.stair("minecraft:dark_oak_stairs", "north"))
    k.fill(c, 24, B + 1, 6, 28, B + 1, 6, k.slab("minecraft:spruce_slab", "top")), k.put(c, 25, B + 2, 6, "minecraft:brown_carpet"), k.put(c, 27, B + 2, 6, "minecraft:white_carpet"), crate(c, 32, B + 1, 6), crate(c, 33, B + 1, 6), crate(c, 33, B + 2, 6), k.put(c, 27, g - 2, 8, STRIP)
    # --- marks of use and age
    for x, y, z in ((22, g + 1, 20), (31, F1 + 1, 32), (20, F2 + 1, 24), (45, F1 + 1, 26), (9, g + 1, 26)):
        k.put(c, x, y, z, SHELF) if k.is_air(c, x, y, z) else None
    k.put(c, 30, g + 1, 22, "minecraft:cauldron"), k.put(c, 23, g + 1, 31, "minecraft:gray_carpet")
    for x, z in ((40, 49), (41, 49), (43, 50)):          # drums of an older column on the lawn
        k.put(c, x, g + 1, z, S("minecraft:quartz_pillar", axis="x")) if (x, g, z) in c.blocks else None
    for x in range(53):
        for z in range(55):
            if (x, g, z) not in c.blocks or k.get(c, x, g, z) != "minecraft:grass_block" or not k.is_air(c, x, g + 1, z):
                continue
            if 23 <= x <= 29 and z > 47:
                k.put(c, x, g, z, "minecraft:polished_andesite" if noise(189, x, z, 2) < .7 else "minecraft:mossy_cobblestone")
                continue
            near = any(k.get(c, x + a, g + 1, z + b) == BASE for a, b in VEC.values())
            if near and noise(190, x, z, 3) > .5:        # ivy mounds climb the plinth
                for v in range(1, 2 + int(noise(191, x, z, 2) * 5)):
                    k.put(c, x, g + v, z, k.leaves("minecraft:azalea_leaves" if v % 2 else "minecraft:oak_leaves"))
            elif rng.random() < .22:
                k.put(c, x, g + 1, z, rng.choice(["minecraft:short_grass", "minecraft:fern", "minecraft:short_grass", "minecraft:lily_of_the_valley"]))
    for x in (12, 40):
        k.fill(c, x, g + 1, 38, x + 1, g + 1, 44, k.leaves("minecraft:oak_leaves"))
    for x, z, h in ((6, 45, 9), (46, 45, 8), (9, 9, 9), (43, 9, 8)):
        if k.get(c, x, g, z) == "minecraft:grass_block":
            k.fill(c, x, g + 1, z, x, g + 2, z, AIR), k.tree(c, x, g + 1, z, "oak", rng, h)
    for x in (21, 31):
        k.street_lamp(c, x, g, 50, lit=False) if (x, g, 50) in c.blocks and k.is_air(c, x, g + 1, 50) else None
    for x, f in ((22, "east"), (30, "west")):
        k.bench(c, x, g + 1, 51, f, 2, "dark_oak") if (x, g, 52) in c.blocks and k.is_air(c, x, g + 1, 51) else None
    for (x, y, z), v in list(c.blocks.items()):          # weather: stained stone, younger copper patches, moss at the foot
        n = noise(192, x + y * .6, z - y * .3, 4)
        if v[0] == WALL and (n > .66 or y < g + 5 and n > .52):
            k.put(c, x, y, z, "minecraft:sandstone" if (x + y + z) % 3 else "minecraft:cut_sandstone")
        elif v[0] == COP and n > .7:
            k.put(c, x, y, z, COP2)
        elif v[0] == BASE and y > g - 1 and n > .5:
            k.put(c, x, y, z, "minecraft:mossy_stone_bricks" if n > .6 else "minecraft:cracked_stone_bricks")
    wash(c, rng, .14, (0, g, 0, 52, 24, 54), .3), tidy(c)
    return c

from .vilas import registrar

registrar("p19_city_sports_ground", sports_ground)
