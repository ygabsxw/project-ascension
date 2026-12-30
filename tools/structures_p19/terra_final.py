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
         placement=place("land", 5, 96, 1, 56), loot=SPORT_LOOT, validation="pendente",
         floors=[("Quadra, piscina e vestiários", 1, 9, 8), ("Degraus e cabine", 10, 14, 11), ("Cobertura dobrada", 15, 23, 18)],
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
