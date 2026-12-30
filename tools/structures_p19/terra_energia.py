"""Usina de crista da Helios Energy: dois aerogeradores, mesas solares, casa de comando na encosta e subestação."""
from structures_p19.terra_util import *

WHITE, CONC, LEAD, ORANGE = "minecraft:white_concrete", "immersiveengineering:concrete", "immersiveengineering:concrete_leaded", "minecraft:orange_concrete"
STEEL, BARS, SKY = "immersiveengineering:sheetmetal_steel", "minecraft:iron_bars", "minecraft:light_blue_stained_glass"
POST = "immersiveengineering:steel_fence"
STRIP = S("simplylight:illuminant_panel", facing="down")

RIDGE_LOOT = {
    "p19_helios_ridge": table((3, [("copper_ingot", 4), ("iron_ingot", 3), ("redstone", 3), ("immersiveengineering:wirecoil_copper", 3), ("immersiveengineering:component_iron", 2)]),
                              (1, [("create:electron_tube", 2), ("immersiveengineering:component_electronic", 2), ("create:white_sail", 3)])),
    "p19_helios_ridge_crew": table((2, [("bread", 4), ("paper", 3), ("leather", 2), ("lantern", 2), ("string", 3)]), (1, [("spyglass", 1), ("compass", 2), ("clock", 1), ("lead", 2)]))}


def turbine(c, x, y, z, h, r, turn, blades=(0, 1, 2)):
    """Aerogerador: torre oca que afina, nacele e pás em cruz de três. A torre tem escada até a nacele."""
    disc(c, x, y - 1, z, 4, CONC)
    disc(c, x, y, z, 3, CONC, 2.4)
    top, low = y + h, int(h * .4)
    for v in range(h):
        disc(c, x, y + v, z, 2 if v < low else 1, ORANGE if v in (h - 5, h - 4) else CONC if v < 1 else WHITE)
        if v < low - 1:
            disc(c, x, y + v, z, 1, AIR)
        k.put(c, x, y + v, z - 1, WHITE)
    # Slim nacelle; the ladder comes out through a hatch in its roof.
    k.fill(c, x - 1, top, z - 5, x + 1, top + 2, z + 3, WHITE)
    for a in (-1, 1):
        k.fill(c, x + a, top + 1, z - 5, x + a, top + 1, z + 3, ORANGE)
        for b in range(z - 5, z + 4):
            k.put(c, x + a, top + 2, b, k.slab("minecraft:smooth_quartz_slab"))
            k.put(c, x + a, top, b, k.slab("minecraft:smooth_quartz_slab", "top")) if abs(b - z) > 1 else None
    k.put(c, x, top + 3, z - 4, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.put(c, x, top + 3, z - 3, BARS)
    eq(c, x, top + 1, z - 5, "createaddition:alternator", facing="north")
    ladder(c, x, y, top + 2, z, "south")
    k.put(c, x, top + 2, z - 1, WHITE)
    # Hub and blades in the plane z + 5.
    disc3 = [(a, b) for a in range(-2, 3) for b in range(-2, 3) if math.hypot(a, b) <= 1.9]
    hy, hz = top + 1, z + 5
    for a, b in disc3:
        k.put(c, x + a, hy + b, hz - 1, WHITE), k.put(c, x + a, hy + b, hz, ORANGE if (a, b) == (0, 0) or abs(a) + abs(b) == 1 else WHITE)
    k.put(c, x, hy, hz + 1, WHITE)
    for i in blades:
        ang = math.radians(turn + i * 120)
        ux, uy = math.cos(ang), math.sin(ang)
        for t in range(2, r * 2 + 1):
            d = t / 2
            wide = 1.5 if d < r * .3 else 1 if d < r * .7 else .5
            for w in range(-2, 3):
                s = w * .5
                if -.5 <= s <= wide:
                    px, py = round(x + ux * d - uy * s), round(hy + uy * d + ux * s)
                    k.put(c, px, py, hz, ORANGE if r - 2.2 < d < r - .8 else WHITE)
    k.fill(c, x, y - 1, z + 2, x, y - 1, z + 4, CONC)
    k.fill(c, x, y, z + 3, x, y + 1, z + 3, AIR)
    k.door(c, x, y, z + 2, "mcwdoors:metal_windowed_door", "north")
    k.protect(c, (x, y, z + 1), (x, y + 1, z + 1), (x, y, z + 3), (x, y + 1, z + 3))


@natural("p19_helios_wind_ridge", title="Usina de crista Helios", category="energia", function="Geração eólica e solar com subestação",
         era=4, organization="Helios Energy", biomes=["minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:meadow", "minecraft:savanna_plateau",
                                                      "biomesoplenty:highland", "biomesoplenty:moor", "regions_unexplored:highland_fields", "regions_unexplored:rocky_meadow"],
         placement=place("land", 5, 60, 1, 60), loot=RIDGE_LOOT, validation="pendente",
         floors=[("Subestação e sopé", 5, 9, 7), ("Casa de comando", 10, 15, 11), ("Crista e torres", 15, 36, 18), ("Naceles", 37, 53, 38)],
         manual=["Cada torre tem escada interna até a nacele. As pás são cenário e não giram.",
                 "As mesas solares funcionam depois de ligadas a cabo. A subestação está sem fiação: use bobina de alta e média tensão.",
                 "A pá no berço, ao lado da oficina, é a terceira pá da torre leste, retirada para reparo."],
         recovery="Painéis, alternadores, transformador e capacitores saem com picareta ou martelo. Torres e pás são de concreto.")
def wind_ridge():
    rng = random.Random(1700)
    c = canvas(63, 54, 51)
    g = 5
    T1, T2 = (13, 20), (49, 17)
    F = g + 5                                    # control house floor
    def crest(x):
        return 20 + 3.5 * math.sin(x / 11)
    def height(x, z):
        if 18 <= x <= 43 and 25 <= z <= 36:
            return F - g
        if 43 <= x <= 58 and 34 <= z <= 46:
            return 1
        for tx, tz in (T1, T2):
            if math.hypot(x - tx, z - tz) < 5.2:
                return 10
        d = z - crest(x)
        base = 10.4 * math.exp(-(d / (12 if d > 0 else 9)) ** 2)
        ends = min(1, (x + 2) / 12, (64 - x) / 12)
        v = base * ends + (noise(17, x, z, 5) - .5) * 1.6
        if x > 40 and z > 28:
            v = min(v, 1 + max(0, 34 - z) * 1.2)
        return v
    def skin(x, h, z):
        steep = noise(8, x, z, 4)
        return "minecraft:grass_block" if steep < .72 else "minecraft:coarse_dirt" if steep < .84 else "minecraft:stone"
    tops = relief(c, g, height, skin, "minecraft:dirt", "minecraft:stone", 170, 6)
    for (x, z), h in list(tops.items()):         # rock outcrops on the windward face
        if z < crest(x) - 4 and noise(23, x, z, 4) > .55:
            for y in range(max(0, h - 2), h + 1):
                k.put(c, x, y, z, rng.choice(("minecraft:stone", "minecraft:andesite", "minecraft:stone", "minecraft:tuff")))

    # --- solar tables step down the south slope, west side
    n = 0
    for x0, z0 in ((5, 31), (6, 37), (17, 41)):
        base = max(tops.get((x, z), g) for x in range(x0, x0 + 7) for z in (z0, z0 + 1, z0 + 2)) + 2
        for x in range(x0, x0 + 7):
            for i, z in enumerate((z0 + 1, z0)):
                k.put(c, x, base + i, z, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"))
                eq(c, x, base + i + 1, z, "powah:solar_panel_starter")
                n += 1
            if (x - x0) % 3 == 0:
                for i, z in enumerate((z0 + 1, z0)):
                    k.fill(c, x, tops.get((x, z), g) + 1, z, x, base + i - 1, z, POST)
        eq(c, x0 + 6, tops.get((x0 + 6, z0 - 1), g) + 1, z0 - 1, "immersiveengineering:capacitor_lv")

    # --- control house: cut in the slope, one long glass front, turf over the roof
    x1, x2, z1, z2 = 19, 42, 26, 32
    k.fill(c, x1, F - 1, z1, x2, F, z2, CONC)
    k.fill(c, x1, F + 1, z1, x2, F + 5, z2, CONC)
    k.fill(c, x1 + 1, F + 1, z1 + 1, x2 - 1, F + 4, z2 - 1, AIR)
    k.fill(c, x1 + 1, F, z1 + 1, x2 - 1, F, z2 - 1, "minecraft:birch_planks")
    for x in range(x1 - 1, x2 + 2):              # turf roof tied to the ridge behind it
        for z in range(z1 - 4, z2 + 1):
            for y in range(tops.get((x, z), g), F + 7 - (1 if z > z2 - 1 else 0)):
                if y > F + 5 or not (x1 <= x <= x2 and z >= z1):
                    k.put(c, x, y, z, "minecraft:dirt")
            if not (z > z2 - 1):
                k.put(c, x, F + 6, z, "minecraft:grass_block")
                k.fill(c, x, F + 7, z, x, F + 9, z, AIR)
    for x in range(x1 - 1, x2 + 2):              # canopy and orange sun line
        for z in (z2 + 1, z2 + 2):
            k.put(c, x, F + 5, z, WHITE if z == z2 + 1 else k.slab("minecraft:smooth_quartz_slab", "top"))
        k.put(c, x, F + 6, z2, k.slab("minecraft:smooth_quartz_slab"))
        k.put(c, x, F + 5, z2, ORANGE)
    for x in range(x1, x2 + 1):
        fin = (x - x1) % 4 == 0 or x == x2
        k.fill(c, x, F + 1, z2, x, F + 4, z2, WHITE if fin else SKY)
        if fin:
            k.fill(c, x, F + 1, z2 + 1, x, F + 4, z2 + 1, WHITE)
        else:
            k.put(c, x, F + 1, z2, CONC)
    for x in (x1 - 1, x2 + 1):                   # side walls hold the slope
        for i, z in enumerate(range(z2 - 2, z2 + 5)):
            k.fill(c, x, F - 2, z, x, F + 6 - i, z, WHITE)
            k.put(c, x, F + 7 - i, z, k.slab("minecraft:smooth_quartz_slab"))
    for x in (27, 35):                           # partitions
        k.fill(c, x, F + 1, z1 + 1, x, F + 4, z2 - 1, WHITE)
        person_door(c, x, F + 1, z2 - 2, "mcwdoors:metal_windowed_door", "east")
    wide_door(c, 30, F + 1, z2, "mcwdoors:metal_windowed_door", "north", 1, 0)
    room(c, x1 + 1, z1 + 1, 26, z2 - 1, F + 1, 4, "workshop", None, [(27, z2 - 2)], 3, "birch", "orange", loot="p19_helios_ridge")
    for i, x in enumerate(range(28, 35)):        # control desk under the back wall, facing the valley
        if x in (28, 34):
            k.put(c, x, F + 1, z1 + 1, STEEL), k.put(c, x, F + 2, z1 + 1, "factory_blocks:circuit")
        else:
            k.put(c, x, F + 1, z1 + 1, st("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
    eq(c, 30, F + 2, z1 + 1, "computercraft:computer_normal", facing="south", state="off")
    eq(c, 32, F + 2, z1 + 1, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, 31, F + 2, z1 + 1, "minecraft:potted_fern")
    for x in (30, 32):
        k.put(c, x, F + 1, z1 + 2, st("refurbished_furniture:birch_chair", facing="north", tucked=False))
    k.put(c, 34, F + 1, z2 - 3, st("another_furniture:orange_sofa", facing="west", type="single")) if k.is_air(c, 34, F + 1, z2 - 3) else None
    chest(c, 28, F + 1, z1 + 3, "p19_helios_ridge_crew", "east")
    for x in range(36, 42):                      # battery room
        if x % 2 == 0:
            k.fill(c, x, F + 1, z1 + 1, x, F + 3, z1 + 1, STEEL)
        else:
            eq(c, x, F + 1, z1 + 1, "immersiveengineering:capacitor_mv")
            eq(c, x, F + 2, z1 + 1, "immersiveengineering:capacitor_mv")
            k.put(c, x, F + 3, z1 + 1, "factory_blocks:cables")
    k.fill(c, 41, F + 1, z1 + 2, 41, F + 1, z2 - 2, STEEL), k.fill(c, 41, F + 2, z1 + 2, 41, F + 2, z2 - 3, "factory_blocks:circuit")
    chest(c, 41, F + 1, z2 - 1, "p19_helios_ridge", "west")
    for x in (23, 31, 38):
        k.put(c, x, F + 4, 29, STRIP)
    k.fill(c, 30, F + 5, 28, 31, F + 6, 29, AIR)  # rooflight
    k.fill(c, 29, F + 5, 27, 32, F + 7, 30, CONC)
    k.fill(c, 30, F + 5, 28, 31, F + 7, 29, AIR)
    k.fill(c, 30, F + 7, 28, 31, F + 7, 29, SKY)
    k.fill(c, 29, F + 8, 27, 32, F + 8, 30, AIR)
    # Terrace with the unshipped blade on cradles.
    for x in range(18, 44):
        for z in range(z2 + 1, 37):
            if (x, z) in tops:
                k.put(c, x, F, z, CONC if (x + z) % 7 else "minecraft:light_gray_concrete")
                k.put(c, x, F - 1, z, CONC)
    for x in (19, 24, 29):
        k.put(c, x, F + 1, 36, STEEL) if x < 27 else None
    for i in range(10):
        k.put(c, 18 + i, F + 2, 36, ORANGE if i in (1, 2) else WHITE)
    k.fill(c, 24, F + 2, 35, 27, F + 2, 35, WHITE), k.fill(c, 27, F + 1, 35, 27, F + 1, 35, STEEL)
    for x in range(33, 44):
        k.put(c, x, F + 1, 36, BARS)
    # --- steps: valley to terrace, terrace to the crest and to both towers
    for i in range(7):
        z = 37 + i
        y = F - i
        if y <= g:
            break
        for x in (30, 31):
            k.fill(c, x, max(0, y - 3), z, x, y - 1, z, CONC)
            k.put(c, x, y, z, k.stair("immersiveengineering:stairs_concrete", "north"))
            k.fill(c, x, y + 1, z, x, y + 3, z, AIR)
        for x in (29, 32):
            k.fill(c, x, max(0, y - 3), z, x, y, z, CONC), k.put(c, x, y + 1, z, POST)
    pts = [(30, 43), (31, 47), (30, 50)]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        for i in range(12):
            px, pz = ax + (bx - ax) * i / 11, az + (bz - az) * i / 11
            for x in range(round(px) - 1, round(px) + 2):
                y = tops.get((x, round(pz)))
                if y:
                    k.put(c, x, y, round(pz), "minecraft:gravel")
    for i in range(8):                           # stair up the east cheek of the house
        for x in (44, 45):
            z = 34 - i
            y = F + 1 + i if i < 6 else F + 6
            k.fill(c, x, g, z, x, y - 1, z, CONC)
            k.put(c, x, y, z, k.stair("immersiveengineering:stairs_concrete", "north") if i < 6 else CONC)
            k.fill(c, x, y + 1, z, x, y + 3, z, AIR)
    k.fill(c, 43, F + 1, 34, 45, F + 3, 35, AIR), k.fill(c, 43, F - 1, 34, 45, F, 36, CONC)
    k.fill(c, 43, F + 1, 33, 43, F + 3, 33, WHITE)

    turbine(c, T1[0], g + 11, T1[1], 21, 14, 90)
    turbine(c, T2[0], g + 11, T2[1], 21, 14, 30, (1, 2))
    path2 = [(T1[0], T1[1] + 4), (22, 23), (33, 22), (42, 22), (T2[0], T2[1] + 4)]
    for (ax, az), (bx, bz) in zip(path2, path2[1:]):
        m = max(abs(bx - ax), abs(bz - az)) * 2
        for i in range(m + 1):
            px, pz = round(ax + (bx - ax) * i / m), round(az + (bz - az) * i / m)
            for z in (pz, pz + 1):
                for y in range(F + 8, g, -1):
                    if k.get(c, px, y, z) in k.SOIL + ("minecraft:stone", "minecraft:gravel"):
                        k.put(c, px, y, z, "minecraft:gravel" if noise(3, px, z, 2) > .2 else "minecraft:coarse_dirt")
                        break
    # --- substation on the east bench
    sx1, sz1, sx2, sz2, y = 45, 36, 57, 45, g + 1
    for x in range(sx1 - 1, sx2 + 2):
        for z in range(sz1 - 1, sz2 + 2):
            if (x, z) in tops:
                k.fill(c, x, y + 1, z, x, y + 9, z, AIR)
                k.put(c, x, y, z, "minecraft:gravel" if noise(9, x, z, 3) > .25 else "minecraft:andesite")
                k.put(c, x, y - 1, z, "minecraft:dirt")
    for x in range(sx1, sx2 + 1):
        for z in range(sz1, sz2 + 1):
            if x in (sx1, sx2) or z in (sz1, sz2):
                k.put(c, x, y, z, CONC)
                k.put(c, x, y + 1, z, POST if (x + z) % 3 else STEEL), k.put(c, x, y + 2, z, POST if (x + z) % 3 else k.slab("immersiveengineering:slab_sheetmetal_steel"))
    k.fill(c, sx1, y + 1, 40, sx1, y + 2, 41, AIR)
    for x in (47, 51, 55):                       # portal gantries with insulators
        for z in (38, 43):
            k.fill(c, x, y + 1, z, x, y + 7, z, STEEL)
        k.fill(c, x, y + 7, 37, x, y + 7, 44, STEEL)
        for z in (39, 41, 42):
            k.put(c, x, y + 6, z, S("immersiveengineering:connector_hv_relay", facing="up"))
    for z in (38, 43):
        k.fill(c, 47, y + 7, z, 55, y + 7, z, BARS)
    for x in (49, 53):
        k.fill(c, x, y, 40, x + 1, y, 42, CONC)
        k.fill(c, x, y + 1, 40, x + 1, y + 2, 42, "create:industrial_iron_block")
        for z in (40, 42):
            eq(c, x, y + 3, z, "immersiveengineering:coil_hv")
        k.fill(c, x + 2, y + 1, 40, x + 2, y + 2, 42, BARS)
        k.put(c, x + 1, y + 3, 41, S("immersiveengineering:connector_hv", facing="down"))
    k.fill(c, 47, y + 1, 44, 48, y + 2, 44, WHITE), k.put(c, 47, y + 2, 44, ORANGE)
    # Line tower: the first of a line nobody carried further.
    lattice(c, 53, 24, tops.get((54, 25), g) + 1, tops.get((54, 25), g) + 17, 5, STEEL, BARS, 6, 5)
    ty = tops.get((54, 25), g) + 14
    k.fill(c, 49, ty, 26, 61, ty, 26, STEEL)
    for x in (49, 52, 58, 61):
        k.put(c, x, ty - 1, 26, S("immersiveengineering:connector_hv", facing="up"))
    for px, pz in ((53, 24), (57, 24), (53, 28), (57, 28)):
        for v in range(tops.get((54, 25), g), 0, -1):
            if k.get(c, px, v, pz) in ("minecraft:stone", "minecraft:dirt", "minecraft:grass_block"):
                break
            k.put(c, px, v, pz, STEEL)
    for x, z in ((8, 45), (24, 46), (39, 46), (4, 24)):
        if (x, z) in tops:
            k.tree(c, x, tops[x, z] + 1, z, "spruce", rng)
    k.scatter_plants(c, 1, 1, 61, 49, rng, .14)
    wash(c, rng, .08)
    tidy(c)
    return c
