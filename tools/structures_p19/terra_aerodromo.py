"""Aeródromo rural: pista curta, hangar em arco, torre, sede sob asa e oficina."""
from structures_p19.terra_util import *

STEEL, IRON = "immersiveengineering:sheetmetal_steel", "immersiveengineering:sheetmetal_iron"
CONC, WHITE, RED = "immersiveengineering:concrete", "minecraft:white_concrete", "minecraft:red_concrete"
BARS, SKY = "minecraft:iron_bars", "minecraft:light_blue_stained_glass"
LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False)
STRIP = S("simplylight:illuminant_panel", facing="down")

LOOT = {
    "p19_terra_airfield_shop": table((3, [("iron_ingot", 4), ("copper_ingot", 3), ("create:andesite_alloy", 3), ("create:cogwheel", 2), ("leather", 2), ("string", 3)]),
                                     (1, [("create:propeller", 2), ("create:iron_sheet", 3), ("create:electron_tube", 1), ("create:super_glue", 1)])),
    "p19_terra_airfield_ops": table((2, [("paper", 4), ("map", 2), ("compass", 2), ("clock", 2), ("book", 2)]), (1, [("spyglass", 1), ("feather", 3), ("firework_rocket", 2)])),
    "p19_terra_airfield_bar": table((3, [("bread", 4), ("cooked_chicken", 2), ("apple", 3), ("cookie", 3), ("pumpkin_pie", 1), ("glass_bottle", 2)]))}


def plane(c, x, y, z, nose, body, trim, double=False, cowl=True):
    """Avião leve, 13 de envergadura e 12 de comprimento. double põe a segunda asa; cowl=False mostra o motor."""
    fx, fz = VEC[nose]
    rx, rz = VEC[CW[nose]]
    def P(l, v, w, s, keep=False):
        k.put(c, x + fx * l + rx * w, y + v, z + fz * l + rz * w, s, keep=keep)
    slab = lambda kind="bottom": k.slab(trim, kind)
    for l in range(-1, 4):
        for w in (-1, 0, 1):
            P(l, 1, w, body)
            P(l, 2, w, body if abs(w) == 1 and l < 0 or l == 3 else "minecraft:light_blue_stained_glass" if abs(w) == 1 or l == 2 else AIR)
    P(0, 2, 0, k.stair("minecraft:spruce_stairs", OPP[nose]))
    P(-1, 2, 0, body)
    for l in range(-6, -1):                      # tail boom, fin and stabiliser
        P(l, 2, 0, body)
        P(l, 1, 0, body) if l > -4 else None
    P(-6, 3, 0, body), P(-6, 4, 0, body), P(-5, 3, 0, k.slab(trim))
    for w in (-2, -1, 1, 2):
        P(-6, 2, w, slab("top")), P(-5, 2, w, slab("top")) if abs(w) == 1 else None
    for w in range(-6, 7):                       # wings
        for l in (0, 1, 2):
            if abs(w) == 6 and l == 0:
                continue
            P(l, 3, w, slab("bottom") if abs(w) < 6 else body)
            if double and abs(w) > 1:
                P(l, 1, w, slab("top"))
    for w in (-4, 4):
        P(1, 2, w, BARS), P(1, 1, w, BARS, True) if not double else None
    P(4, 1, 0, body if cowl else "create:andesite_casing"), P(4, 2, 0, body if cowl else st("create:cogwheel", axis="x" if fx else "z"))
    for v, w in ((1, 0), (0, 0), (2, 0), (1, -1), (1, 1)):
        P(5, v, w, "create:industrial_iron_block" if (v, w) == (1, 0) else BARS) if v or w else P(5, 0, 0, BARS)
    for w in (-2, 2) if not double else (-1, 1): # gear
        P(1, 0, w, "minecraft:black_concrete")
        P(1, 1, w, BARS) if abs(w) == 2 else None
    P(-6, 0, 0, "minecraft:black_concrete"), P(-6, 1, 0, BARS)


@natural("p19_terra_rural_airfield", title="Aeródromo rural", category="aviacao", function="Pista curta com torre, hangar, oficina e sede", era=4,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna", "biomesoplenty:pasture", "biomesoplenty:grassland", "biomesoplenty:shrubland",
                 "regions_unexplored:prairie", "regions_unexplored:barley_fields"],
         placement=place("land", 4, 64, 1, 64), loot=LOOT, validation="pendente",
         floors=[("Pista, hangar e sede", 4, 9, 6), ("Meia altura da torre", 10, 19, 13), ("Cabine de controle", 20, 27, 21)],
         manual=["A pista tem 79 blocos, de borda a borda. Aplaine o terreno além das cabeceiras antes de pousar algo maior.",
                 "Os dois aviões são cenário e não voam. Hélices, prensa e serra da oficina são itens reais em bancada.",
                 "A biruta aponta para leste. As luzes de pista estão desligadas."],
         recovery="Máquinas da oficina, computadores e bomba saem com picareta ou chave do Create. Os aviões são de concreto e laje.")
def airfield():
    rng = random.Random(1927)
    c = canvas(79, 31, 57)
    g = 4
    ground(c, g, "minecraft:grass_block", seed=192, margin=7, patch=("minecraft:coarse_dirt", .86))
    def soil(x, z):
        return k.get(c, x, g, z) in ("minecraft:grass_block", "minecraft:coarse_dirt")
    # --- runway with patched asphalt, centre dashes, thresholds; taxiway and apron in slabs of concrete
    ra, rb = 41, 51
    asphalt = ("minecraft:gray_concrete", "minecraft:cyan_terracotta", "minecraft:gray_concrete", "minecraft:light_gray_concrete")
    for x in range(79):
        for z in range(57):
            if not soil(x, z):
                continue
            n, m = noise(61, x, z, 5), noise(7, x, z, 2)
            if ra <= z <= rb:
                s = asphalt[int(n * 3.2)] if m < .86 else "minecraft:coarse_dirt" if z in (ra, rb) else "minecraft:cyan_terracotta"
                if z == 46 and x % 9 in (2, 3, 4, 5) and m < .8:
                    s = WHITE
                if (3 <= x <= 7 or 71 <= x <= 75) and z % 2 == 0 and ra < z < rb and m < .85:
                    s = WHITE
                k.put(c, x, g, z, s)
                k.put(c, x, g - 1, z, "minecraft:gravel")
            elif (z in range(28, 36) and 4 <= x <= 76 - n * 3) or (33 <= x <= 39 or 17 <= x <= 22) and 35 <= z < ra:
                joint = x % 7 == 0 or z % 7 == 1
                k.put(c, x, g, z, "minecraft:light_gray_concrete" if not joint and m < .9 else CONC if m < .9 else "minecraft:gravel")
                if 33 <= x <= 39 and x == 36 or 17 <= x <= 22 and x == 20 or z == 32 and 8 < x < 70:
                    k.put(c, x, g, z, "minecraft:yellow_concrete") if m < .85 else None
    for x in range(3, 77, 8):
        for z in (ra - 1, rb + 1):
            if soil(x, z) or z == ra - 1:
                k.put(c, x, g + 1, z, S("createdeco:yellow_industrial_iron_lamp", facing="up", inverted=False, lit=False, waterlogged=False))

    # --- arched hangar, 23 wide, ribs outside, doors folded to both sides
    x1, x2, z1, z2 = 5, 27, 8, 27
    cx = 16
    k.fill(c, x1, g - 1, z1, x2, g, z2, CONC)
    vault(c, x1, z1, x2, z2, g + 1, "z", IRON, 12, STEEL, 5, "minecraft:bricks")
    for z in range(z1, z2 + 1):
        if (z - z1) % 5 == 0:                    # buttress feet
            for x, s in ((x1 - 1, "east"), (x2 + 1, "west")):
                k.fill(c, x, g, z, x, g + 2, z, CONC), k.put(c, x, g + 3, z, k.stair("immersiveengineering:stairs_concrete", s))
        elif (z - z1) % 5 in (2, 3):             # skylight band
            for x in range(cx - 4, cx + 5):
                for y in range(g + 11, g + 14):
                    if k.get(c, x, y, z) == IRON and abs(x - cx) in (3, 4):
                        k.put(c, x, y, z, "minecraft:light_gray_stained_glass")
    for x in range(x1 + 2, x2 - 1):              # south mouth
        for y in range(g + 1, g + 9):
            if k.get(c, x, y, z2) == "minecraft:bricks":
                k.put(c, x, y, z2, AIR)
    for y in range(g + 9, g + 13):
        for x in range(x1 + 1, x2):
            if k.get(c, x, y, z2) == "minecraft:bricks":
                k.put(c, x, y, z2, RED if y == g + 9 else WHITE if (x - cx) % 4 else STEEL)
    for i in range(4):                           # folded leaves
        for x in (x1 + 2 + i, x2 - 2 - i):
            zz = z2 + 1 + i % 2
            k.fill(c, x, g + 1, zz, x, g + (6 if i == 0 else 8), zz, IRON if i % 2 else STEEL)
            k.put(c, x, g + 5, zz, SKY)
    k.fill(c, x1 + 2, g + 9, z2 + 1, x2 - 2, g + 9, z2 + 2, STEEL)
    for x in range(cx - 6, cx + 7):              # north gable windows
        if abs(x - cx) % 4 in (1, 2):
            k.fill(c, x, g + 5, z1, x, g + 8, z1, "minecraft:glass_pane")
    k.fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:light_gray_concrete")
    for z in range(z1 + 2, z2):
        k.put(c, cx, g, z, "minecraft:yellow_concrete")
    for z in (13, 18, 23):                       # tie bars carry the lamps
        k.fill(c, x1 + 2, g + 9, z, x2 - 2, g + 9, z, STEEL)
        for x in (cx - 6, cx, cx + 6):
            k.put(c, x, g + 8, z, LAMP)
    plane(c, cx - 1, g + 1, 18, "south", RED, "minecraft:smooth_quartz_slab", cowl=False)
    for x in (cx - 3, cx + 1):                   # step stands at the open engine
        k.put(c, x, g + 1, 23, k.stair("minecraft:spruce_stairs", "east" if x < cx - 1 else "west"))
    k.fill(c, cx + 5, g + 1, 10, cx + 8, g + 1, 10, STEEL)
    k.put(c, cx + 5, g + 2, 10, st("create:propeller", facing="up") if "create:propeller" in states() else k.slab("minecraft:smooth_quartz_slab"))
    k.put(c, cx + 7, g + 2, 10, st("create:cogwheel", axis="y"))
    for x in (cx - 8, cx - 7):
        for v in (1, 2):
            k.put(c, x, g + v, 10, BARREL if (x + v) % 2 else st("supplementaries:sack", open=False))
    chest(c, cx - 5, g + 1, 10, "p19_terra_airfield_shop", "south")
    k.fill(c, cx - 2, g + 1, 9, cx + 1, g + 1, 9, "minecraft:spruce_planks")
    k.put(c, cx - 1, g + 2, 9, k.slab("minecraft:smooth_quartz_slab")), k.put(c, cx, g + 2, 9, S("minecraft:lantern", hanging=False, waterlogged=False))

    # --- engine shop, lean-to on the east side
    a1, a2, b1, b2 = 29, 37, 10, 24
    k.fill(c, a1 - 1, g, b1, a2, g, b2, CONC)
    k.walls(c, a1 - 1, g + 1, b1, a2, g + 6, b2, "minecraft:bricks")
    k.fill(c, a1, g + 1, b1 + 1, a2 - 1, g + 7, b2 - 1, AIR)
    for z in range(b1, b2 + 1):
        if z % 4 in (1, 2):
            k.fill(c, a2, g + 3, z, a2, g + 4, z, "minecraft:glass_pane")
        elif z % 4 == 3:
            k.fill(c, a2 + 1, g + 1, z, a2 + 1, g + 4, z, "minecraft:bricks"), k.put(c, a2 + 1, g + 5, z, k.stair("minecraft:brick_stairs", "west"))
    shed(c, a1 - 2, b1 - 1, a2 + 1, b2 + 1, g + 6, "west", IRON, "immersiveengineering:slab_sheetmetal_iron", 5, "minecraft:bricks")
    for z in range(b1, b2 + 1):                  # keep the hangar shell whole behind the roof
        for y in range(g + 1, g + 10):
            u = (x2 - cx) + .3
            if k.get(c, x2, y, z) == AIR and y < g + 5:
                k.put(c, x2, y, z, IRON)
    k.fill(c, x2 - 1, g + 1, 16, a1 - 1, g + 3, 17, AIR)
    k.fill(c, x2 - 1, g + 4, 16, a1 - 1, g + 4, 17, STEEL)
    k.fill(c, x2 - 1, g, 16, a1 - 1, g, 17, CONC)
    k.protect(c, *[(x, g + v, z) for x in range(x2 - 2, a1 + 1) for z in (16, 17) for v in (1, 2)])
    wide_door(c, 32, g + 1, b2, "mcwdoors:metal_warning_door", "north", 1, 0)
    room(c, a1, b1 + 1, a2 - 1, b1 + 4, g + 1, 5, "workshop", None, [(28, 16)], 8, "spruce", "yellow", loot="p19_terra_airfield_shop")
    for z, b, p in ((18, "create:mechanical_saw", dict(facing="up", axis_along_first=False, flipped=False)), (20, "create:deployer", dict(facing="down", axis_along_first=True)), (22, "create:mechanical_press", dict(facing="west"))):
        k.fill(c, a2 - 1, g + 1, z, a2 - 1, g + 1, z + 1, "create:andesite_casing")
        k.put(c, a2 - 2, g + 1, z, st("create:depot") if z > 18 else k.slab("minecraft:spruce_slab", "top"))
        eq(c, a2 - 2 if z > 18 else a2 - 1, g + 3 if z > 18 else g + 2, z, b, **p)
        if z > 18:
            k.fill(c, a2 - 1, g + 2, z, a2 - 1, g + 3, z, "create:andesite_casing")
    k.fill(c, a1, g + 1, 20, a1, g + 1, 22, "minecraft:spruce_planks")
    k.put(c, a1, g + 2, 20, st("create:cogwheel", axis="x")), k.put(c, a1, g + 2, 22, "create:andesite_casing")
    for z in (13, 19):
        k.fill(c, a1, g + 6, z, a2 - 1, g + 6, z, STEEL), k.put(c, 33, g + 5, z, LAMP)

    # --- control tower: brick foot, slim shaft with a helical stair, cab leaning outwards
    tx, tz = 45, 23
    k.fill(c, tx - 4, g, tz - 4, tx + 4, g, tz + 4, CONC)
    k.walls(c, tx - 4, g + 1, tz - 4, tx + 4, g + 5, tz + 4, "minecraft:bricks")
    k.fill(c, tx - 3, g + 1, tz - 3, tx + 3, g + 4, tz + 3, AIR)
    k.fill(c, tx - 5, g + 6, tz - 5, tx + 5, g + 6, tz + 5, k.slab("immersiveengineering:slab_concrete", "bottom"))
    k.fill(c, tx - 4, g + 5, tz - 4, tx + 4, g + 5, tz + 4, CONC)
    H = g + 16
    for y in range(g + 6, H):
        for x in range(tx - 2, tx + 3):
            for z in range(tz - 2, tz + 3):
                e = max(abs(x - tx), abs(z - tz)) == 2
                corner = abs(x - tx) == 2 and abs(z - tz) == 2
                k.put(c, x, y, z, STEEL if corner else (RED if (y - g) // 3 % 2 else WHITE) if e else AIR)
        if y % 4 == 1:
            for d in ("east", "south"):
                k.put(c, tx + VEC[d][0] * 2, y, tz + VEC[d][1] * 2, SKY), k.put(c, tx + VEC[d][0] * 2, y + 1, tz + VEC[d][1] * 2, SKY)
    for r, y in ((3, H - 2), (4, H - 1), (6, H)):
        k.fill(c, tx - r, y, tz - r, tx + r, y, tz + r, IRON if r == 6 else CONC)
    k.fill(c, tx - 4, H, tz - 4, tx + 4, H, tz + 4, "minecraft:spruce_planks")
    k.ring(c, tx - 6, H + 1, tz - 6, tx + 6, tz + 6, BARS)
    for v, r in ((1, 4), (2, 5), (3, 5), (4, 5)):
        for x in range(tx - r, tx + r + 1):
            for z in range(tz - r, tz + r + 1):
                e = max(abs(x - tx), abs(z - tz))
                if e == r:
                    k.put(c, x, H + v, z, STEEL if abs(x - tx) == abs(z - tz) else WHITE if v == 1 else RED if v == 4 else SKY)
                elif e < r:
                    k.put(c, x, H + v, z, AIR)
    k.fill(c, tx - 6, H + 5, tz - 6, tx + 6, H + 5, tz + 6, "minecraft:gray_concrete")
    k.fill(c, tx - 4, H + 6, tz - 4, tx + 4, H + 6, tz + 4, k.slab("minecraft:tuff_brick_slab"))
    mast(c, tx + 2, H + 6, H + 9, tz - 2)
    k.put(c, tx - 2, H + 6, tz + 2, "minecraft:redstone_lamp")
    for y in range(g, H + 1):
        k.fill(c, tx - 1, y, tz - 1, tx + 1, y, tz + 1, AIR)
    spiral(c, tx, tz, g, H, "minecraft:polished_andesite_stairs", STEEL, "minecraft:polished_andesite")
    k.put(c, tx, H + 1, tz, BARS), k.put(c, tx, H + 2, tz, AIR)
    for dx, dz in ((2, -1), (2, 0), (2, 1), (-1, -2), (0, -2), (1, -2), (0, 2), (1, 2)):
        k.put(c, tx + dx, H + 1, tz + dz, BARS)
    k.protect(c, *[(tx - i, H + v, tz) for i in (2, 3) for v in (1, 2)])
    # Foot of the tower: door south, switchgear along the walls.
    opening(c, tx - 3, g + 1, tz + 4, "mcwdoors:metal_windowed_door", "north")
    for x in (tx, tx + 2):
        k.fill(c, x, g + 2, tz + 4, x + 1, g + 3, tz + 4, "minecraft:glass_pane")
    for z in range(tz - 3, tz + 1):
        k.put(c, tx + 3, g + 1, z, STEEL), k.put(c, tx + 3, g + 2, z, "factory_blocks:circuit" if z % 2 else STEEL)
    eq(c, tx + 3, g + 1, tz + 2, "immersiveengineering:capacitor_lv")
    k.put(c, tx - 3, g + 1, tz - 3, BARREL)
    for a in range(-2, 3):                       # cab desks under the glass, south and east
        k.put(c, tx + a, H + 1, tz + 4, st("mcwfurnitures:spruce_modern_desk", facing="north", connection="single"))
        k.put(c, tx + 4, H + 1, tz + a, st("mcwfurnitures:spruce_modern_desk", facing="east", connection="single"))
    eq(c, tx, H + 2, tz + 4, "computercraft:computer_normal", facing="north", state="off")
    eq(c, tx + 4, H + 2, tz, "computercraft:computer_normal", facing="west", state="off")
    eq(c, tx - 2, H + 2, tz + 4, "computercraft:speaker", facing="north")
    k.put(c, tx + 2, H + 2, tz + 4, S("cluttered:book_open", facing="north", waterlogged=False))
    k.put(c, tx, H + 1, tz + 3, st("refurbished_furniture:spruce_chair", facing="south", tucked=False))
    chest(c, tx + 2, H + 1, tz - 3, "p19_terra_airfield_ops", "south")
    k.fill(c, tx - 3, H + 1, tz - 3, tx - 2, H + 1, tz - 3, "minecraft:bookshelf"), k.put(c, tx - 3, H + 2, tz - 3, "minecraft:potted_fern")
    for a, b in ((-3, 3), (3, -2), (-3, -1)):
        k.put(c, tx + a, H + 4, tz + b, STRIP)

    # --- club house under a wing: the roof is an aerofoil, thick at the front, a blade at the back
    x1, x2, z1, z2 = 54, 74, 10, 24
    k.fill(c, x1 - 1, g, z1 - 1, x2 + 1, g, z2 + 1, CONC)
    k.fill(c, x1, g, z2 + 1, x2, g, z2 + 4, "minecraft:spruce_planks")
    k.fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:spruce_planks")
    k.walls(c, x1, g + 1, z1, x2, g + 5, z2, "minecraft:bricks")
    k.fill(c, x1 + 1, g + 1, z1 + 1, x2 - 1, g + 5, z2 - 1, AIR)
    lead, trail = z2 + 6, z1 - 4
    for z in range(trail, lead + 1):
        t = (lead - z) / (lead - trail)
        th = 5.2 * (2.97 * math.sqrt(t) - 1.26 * t - 3.52 * t * t + 2.84 * t ** 3 - 1.02 * t ** 4)
        top = max(1, round(th * 2)) / 2
        for x in range(x1 - 3, x2 + 4):
            side = x in (x1 - 3, x2 + 3)
            for v in range(math.ceil(top)):
                half = v + 1 > top
                s = k.slab("immersiveengineering:slab_sheetmetal_iron") if half else (WHITE if not side else RED) if v < top - 1.01 or side else IRON
                k.put(c, x, g + 6 + v, z, s)
        if z == lead:
            k.fill(c, x1 - 3, g + 6, z, x2 + 3, g + 6, z, RED)
    for x in range(x1, x2 + 1, 5):               # V struts under the leading edge
        k.fill(c, x, g + 1, z2 + 4, x, g + 2, z2 + 4, STEEL)
        line(c, (x, g + 3, z2 + 4), (x - 1, g + 5, z2 + 5), STEEL), line(c, (x, g + 3, z2 + 4), (x + 1, g + 5, z2 + 3), STEEL)
    for x in range(x1 + 1, x2):                  # glazed front
        if (x - x1) % 5:
            k.fill(c, x, g + 1, z2, x, g + 1, z2, "minecraft:spruce_planks"), k.fill(c, x, g + 2, z2, x, g + 4, z2, "minecraft:glass_pane"), k.put(c, x, g + 5, z2, "minecraft:spruce_planks")
        else:
            k.fill(c, x, g + 1, z2, x, g + 5, z2, STEEL)
    for z in (13, 14, 20, 21):
        for x in (x1, x2):
            k.fill(c, x, g + 2, z, x, g + 3, z, "minecraft:glass_pane")
    for x in (56, 57, 62, 67, 68, 72):
        k.fill(c, x, g + 3, z1, x, g + 4, z1, "minecraft:glass_pane")
    k.fill(c, x1 + 1, g + 1, 16, x2 - 1, g + 5, 16, "minecraft:spruce_planks")
    k.fill(c, 65, g + 1, 17, 65, g + 5, z2 - 1, "minecraft:spruce_planks")
    for x in (60, 66):
        k.fill(c, x, g + 1, z1 + 1, x, g + 5, 15, "minecraft:spruce_planks")
    wide_door(c, 57, g + 1, z2, "mcwdoors:metal_windowed_door", "north", 1, 0)
    opening(c, 65, g + 1, 22, "minecraft:spruce_door", "east")
    opening(c, 58, g + 1, 16, "minecraft:spruce_door", "north"), opening(c, 63, g + 1, 16, "minecraft:spruce_door", "north"), opening(c, 70, g + 1, 16, "minecraft:spruce_door", "north")
    light = LAMP
    room(c, 55, 17, 64, 23, g + 1, 5, "cafe", light, [(57, 24), (58, 24), (58, 16), (63, 16), (65, 22)], 5, "spruce", "red")
    room(c, 66, 17, 73, 23, g + 1, 5, "office", light, [(65, 22), (70, 16)], 6, "spruce", "blue", loot="p19_terra_airfield_ops")
    room(c, 55, 11, 59, 15, g + 1, 5, "kitchen", light, [(58, 16)], 7, "spruce", loot="p19_terra_airfield_bar")
    room(c, 61, 11, 65, 15, g + 1, 5, "bathroom", light, [(63, 16)], 8, "spruce")
    room(c, 67, 11, 73, 15, g + 1, 5, "dorm", light, [(70, 16)], 9, "spruce", "blue")
    for x in (55, 61, 70):
        k.bench(c, x, g + 1, z2 + 1, "south", 2, "spruce")

    # --- field side: duster on the apron, fuel point, windsock, lot with pickup, hay
    plane(c, 62, g + 1, 34, "west", "minecraft:yellow_concrete", "minecraft:smooth_quartz_slab", True)
    for x in range(30, 41):                      # fuel tank on saddles beside the shop
        if 31 <= x <= 38:
            for dy, dz in ((1, 0), (2, 0), (3, 0), (2, -1), (2, 1), (1, -1), (1, 1), (3, -1), (3, 1)):
                k.put(c, x, g + 1 + dy, 5 + dz, WHITE if x not in (32, 37) else RED)
            if x in (32, 37):
                k.fill(c, x, g + 1, 4, x, g + 1, 6, CONC)
    for x in range(30, 40):
        for z in range(3, 8):
            k.put(c, x, g, z, CONC)
    pipe(c, [(39, g + 3, 5), (40, g + 3, 5), (40, g + 1, 5)], "create:fluid_pipe", ("west", "east"))
    k.put(c, 41, g, 5, CONC)
    eq(c, 41, g + 1, 5, "create:mechanical_pump", facing="east")
    k.put(c, 42, g, 5, CONC), k.put(c, 42, g + 1, 5, "create:andesite_casing"), k.put(c, 42, g + 2, 5, RED)
    wx, wz = 47, 38                              # windsock
    k.fill(c, wx, g + 1, wz, wx, g + 6, wz, BARS)
    for i in range(4):
        k.put(c, wx + 1 + i, g + 6, wz, "minecraft:orange_wool" if i % 2 == 0 else "minecraft:white_wool")
    for x, z in ((8, 5), (9, 5), (8, 4), (11, 4), (18, 4), (19, 4)):
        if soil(x, z):
            k.put(c, x, g + 1, z, S("minecraft:hay_block", axis="x" if x % 2 else "z"))
    k.car(c, 50, g, 14, "south", "blue", rng, wrecked=False)
    for x in range(47, 53):
        for z in range(6, 20):
            if soil(x, z):
                k.put(c, x, g, z, "minecraft:gravel" if noise(2, x, z, 2) > .18 else "minecraft:coarse_dirt")
    for x in range(2, 77, 1):                    # low fence, broken by the lanes
        if soil(x, 2) and x not in range(47, 53):
            k.put(c, x, g + 1, 2, "minecraft:spruce_fence")
    for x, z, t in ((75, 6, "oak"), (3, 32, "oak"), (44, 7, "birch"), (58, 5, "birch")):
        if soil(x, z):
            k.tree(c, x, g + 1, z, t, rng)
    k.scatter_plants(c, 1, 1, 77, 55, rng, .16, None, g + 1)
    wash(c, rng, .12)
    tidy(c)
    return c
