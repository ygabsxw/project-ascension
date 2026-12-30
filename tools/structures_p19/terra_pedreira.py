"""Pedreira escalonada: cava em três bancadas, britagem na borda, correias, guindaste e escritório."""
from structures_p19.terra_util import *

STEEL, IRON, YEL = "immersiveengineering:sheetmetal_steel", "immersiveengineering:sheetmetal_iron", "immersiveengineering:sheetmetal_colored_yellow"
CONC, BARS, YC = "immersiveengineering:concrete", "minecraft:iron_bars", "minecraft:yellow_concrete"
GRATE = "immersiveengineering:steel_scaffolding_grate_top"
LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False)
LOOT = {
    "p19_industry_quarry": table((3, [("flint", 4), ("iron_ingot", 3), ("raw_copper", 4), ("raw_iron", 4), ("coal", 4), ("torch", 4)]),
                                 (1, [("create:andesite_alloy", 4), ("create:cogwheel", 3), ("create:crushed_raw_iron", 3), ("create:zinc_ingot", 2)])),
    "p19_industry_quarry_office": table((2, [("paper", 4), ("bread", 4), ("leather", 2), ("clock", 1), ("map", 2)]), (1, [("iron_pickaxe", 1), ("lantern", 3), ("compass", 2)]))}
BEDS = [(4, "minecraft:tuff", "minecraft:deepslate"), (8, "minecraft:stone", "minecraft:andesite"), (11, "minecraft:calcite", "minecraft:diorite"),
        (15, "minecraft:stone", "minecraft:stone"), (17, "minecraft:andesite", "minecraft:stone"), (99, "minecraft:stone", "minecraft:gravel")]


def bed(x, y, z):
    """Camada geológica: faixas quase planas, com leve mergulho para leste."""
    v = y + x / 26 + noise(41, x, z, 9) * 1.4
    for top, a, b in BEDS:
        if v <= top:
            s = b if noise(43, x + y * 3, z - y * 2, 3) > .68 else a
            return "minecraft:stone" if s == "minecraft:gravel" else s


def heap(c, cx, y, cz, r, h, blocks, rng):
    """Pilha cônica apoiada no chão."""
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1):
            t = 1 - math.hypot(x - cx, z - cz) / (r + .4)
            for v in range(max(0, round(t * h + (noise(5, x, z, 2) - .5)))):
                if k.is_air(c, x, y + v, z):
                    k.put(c, x, y + v, z, rng.choice(blocks))


def belt(c, a, b, legs=5, ground_at=None, roof=False):
    """Correia inclinada ao longo de X ou Z: esteira, longarinas de aço, pés e tambor nas pontas."""
    (x1, y1, z1), (x2, y2, z2) = a, b
    along_x = x1 != x2
    n = abs(x2 - x1) if along_x else abs(z2 - z1)
    sx, sz = ((1 if x2 > x1 else -1), 0) if along_x else (0, 1 if z2 > z1 else -1)
    face = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[sx, sz]
    py = y1
    for i in range(n + 1):
        y = y1 + (y2 - y1) * i // n
        x, z = x1 + sx * i, z1 + sz * i
        nxt = y1 + (y2 - y1) * min(n, i + 1) // n
        k.put(c, x, y, z, S("industrialforegoing:conveyor", facing=face, type="up" if nxt > y else "flat", waterlogged=False))
        k.put(c, x, y - 1, z, STEEL)
        for s in (-1, 1):
            px, pz = x + (0 if along_x else s), z + (s if along_x else 0)
            k.put(c, px, y - 1, pz, YEL if i % 6 == 0 else STEEL)
            k.put(c, px, y, pz, k.slab("immersiveengineering:slab_sheetmetal_steel") if i % 3 else BARS)
            if i % 6 == 0:
                k.put(c, px, y, pz, BARS), k.put(c, px, y + 1, pz, BARS if roof else AIR, keep=True)
        if roof:
            for s in (-1, 0, 1):
                k.put(c, x + (0 if along_x else s), y + 2, z + (s if along_x else 0), k.slab("immersiveengineering:slab_sheetmetal_iron"))
        if legs and i % legs == legs // 2 and ground_at:
            for s in (-1, 1):
                px, pz = x + (0 if along_x else s), z + (s if along_x else 0)
                for v in range(ground_at(px, pz) + 1, y - 1):
                    k.put(c, px, v, pz, BARS if v % 4 else STEEL, keep=True)
    for (x, y, z) in (a, b):
        for s in (-1, 1):
            k.put(c, x + (0 if along_x else s), y, z + (s if along_x else 0), "create:andesite_casing")


@natural("p19_industry_quarry", title="Pedreira escalonada", category="mineracao", function="Extração de pedra com britagem e pilhas de agregado", era=3, organization="Ascension Industries",
         biomes=["minecraft:stony_peaks", "minecraft:windswept_hills", "minecraft:windswept_gravelly_hills", "minecraft:savanna_plateau", "minecraft:plains",
                 "biomesoplenty:rocky_shrubland", "biomesoplenty:highland", "regions_unexplored:rocky_meadow"],
         placement=place("land", 18, 64, 1, 64), loot=LOOT, validation="pendente",
         floors=[("Fundo da cava", 2, 7, 5), ("Segunda bancada", 8, 12, 10), ("Primeira bancada", 13, 17, 15), ("Pátio, britagem e escritório", 18, 23, 20), ("Peneiras e correias altas", 24, 39, 26)],
         manual=["A estrada desce as três bancadas por rampas de meio bloco. O fundo tem um poço de água: leve bomba para drenar.",
                 "Rodas de britagem, prensa e peneira são reais, sem rotação. As correias estão paradas e vazias.",
                 "As paredes mostram as camadas do subsolo e podem ser mineradas. Não há minério escondido."],
         recovery="Rodas de britagem, engrenagens, computador e furadeira saem com picareta ou chave do Create. Correias podem ser recolhidas à mão.")
def quarry():
    rng = random.Random(1889)
    c = canvas(75, 41, 67)
    g, cx, cz, rx, rz = 18, 46, 33, 23.5, 26
    T = (1, .79, .575)                           # bench limits, as a fraction of the pit radius
    def rho(x, z):
        return math.hypot((x - cx) / rx, (z - cz) / rz) + (noise(51, x, z, 7) - .5) * .13
    ramps = ((-2.75, 1.0), (-.6, 1.2), (1.35, 1.75))   # start angle and sweep of each descent
    height, half = {}, set()
    for x in range(75):
        for z in range(67):
            d = min(x, z, 74 - x, 66 - z)
            if d < 7 and noise(189, x, z, 5) * 7 > d + .8:
                continue
            p = rho(x, z)
            lvl = 0 if p > T[0] else 1 if p > T[1] else 2 if p > T[2] else 3
            h = g - 5 * lvl
            if lvl == 0:
                h += round((noise(52, x, z, 9) - .35) * 1.4) if 1.05 < p and x > 24 and z < 58 and d > 6 else 0
            for i, (a0, sweep) in enumerate(ramps):
                if lvl != i + 1:
                    continue
                wall = (T[i] - p) * (rx + rz) / 2
                a = (math.atan2(z - cz, x - cx) - a0) % math.tau
                if wall < 3.7 and a < sweep:
                    f = h + 5 * (1 - a / sweep)
                    h = int(f)
                    if f - h >= .5:
                        half.add((x, z))
            height[x, z] = h
    for (x, z), h in height.items():
        low = min(height.get((x + a, z + b), h) for a in (-2, 0, 2) for b in (-2, 0, 2))
        in_pit = rho(x, z) <= 1
        for y in range(max(0, low - 3), h + 1):
            k.put(c, x, y, z, bed(x, y, z))
        if not in_pit:
            n = noise(53, x, z, 4)
            k.put(c, x, h, z, "minecraft:grass_block" if n < .62 and x > 25 else "minecraft:coarse_dirt" if n < .74 else "minecraft:gravel")
            k.put(c, x, h - 1, z, "minecraft:dirt"), k.put(c, x, h - 2, z, "minecraft:dirt")
        elif noise(54, x, z, 3) > .45:
            k.put(c, x, h, z, "minecraft:gravel" if noise(55, x, z, 2) > .5 else "minecraft:coarse_dirt")
        if (x, z) in half:
            k.put(c, x, h + 1, z, k.slab("minecraft:cobblestone_slab"))
        for y in range(h + 1 + ((x, z) in half), 41):
            k.put(c, x, y, z, AIR)
    H = lambda x, z: height.get((x, z), g)
    # Fresh faces: drill holes, loose blocks at the foot of the walls.
    for (x, z), h in list(height.items()):
        if rho(x, z) < 1 and (x, z) not in half and noise(57, x, z, 2) > .83 and any(height.get((x + a, z + b), h) >= h + 4 for a, b in VEC.values()):
            for v in range(rng.randint(1, 2)):
                k.put(c, x, h + 1 + v, z, bed(x, h + 3, z))
    # Sump in the lowest corner.
    for x in range(cx + 2, cx + 14):
        for z in range(cz - 12, cz - 2):
            if math.hypot((x - cx - 7) / 1.3, z - cz + 7) + noise(58, x, z, 3) < 4.3 and H(x, z) == 3 and (x, z) not in half:
                k.put(c, x, 3, z, "minecraft:water"), k.put(c, x, 2, z, "minecraft:water"), k.put(c, x, 1, z, "minecraft:gravel"), k.put(c, x, 0, z, "minecraft:stone")
                k.put(c, x, 4, z, AIR), k.put(c, x, 5, z, AIR)
                for a, b in VEC.values():
                    for y in (2, 3):
                        k.put(c, x + a, y, z + b, "minecraft:stone", keep=(x + a, y, z + b) in c.blocks and k.get(c, x + a, y, z + b) != AIR)
    eq(c, cx + 2, 4, cz - 7, "create:mechanical_pump", facing="west")
    pipe(c, [(cx + 3, 4, cz - 7), (cx + 5, 4, cz - 7), (cx + 5, 3, cz - 7)], "create:fluid_pipe", ("west",))

    # --- primary belt out of the pit
    fx = cx - 9
    hop = (fx, 5, cz)
    belt(c, hop, (17, 28, cz), 5, H, True)
    k.fill(c, fx + 1, 4, cz - 2, fx + 4, 5, cz + 2, STEEL)   # feed hopper, open at the top
    for i in range(3):
        k.ring(c, fx + 1 - (i > 1), 6 + i, cz - 2 - (i > 0), fx + 4 + (i > 0), cz + 2 + (i > 0), YEL if i == 2 else IRON)
    k.fill(c, fx + 2, 5, cz - 1, fx + 3, 6, cz + 1, AIR), k.fill(c, fx + 2, 5, cz - 1, fx + 3, 5, cz + 1, "minecraft:cobblestone")
    k.fill(c, fx + 1, 6, cz, fx + 1, 6, cz, AIR), k.fill(c, fx, 6, cz, fx, 6, cz, AIR)

    # --- crusher house on the rim: concrete legs, three steel floors, lorries pass beneath
    x1, x2, z1, z2 = 7, 17, 28, 38
    for x in range(x1 - 2, x2 + 4):
        for z in range(z1 - 3, z2 + 4):
            k.fill(c, x, g + 1, z, x, g + 3, z, AIR) if (x, z) in height and H(x, z) >= g else None
            if (x, z) in height and rho(x, z) > 1:
                k.put(c, x, g, z, CONC if (x + z) % 5 else "minecraft:gravel")
    for x in (x1, x2):
        for z in (z1, 33, z2):
            k.fill(c, x, g + 1, z, x, g + 14, z, CONC)
            k.fill(c, x, g + 1, z, x, g + 5, z, CONC)
    f1, f2 = g + 6, g + 11
    for y in (f1, f2):
        k.fill(c, x1, y, z1, x2, y, z2, STEEL)
        k.fill(c, x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, GRATE)
    for y in range(f1 + 1, g + 16):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                e = x in (x1, x2) or z in (z1, z2)
                post = (x in (x1, x2) and z in (z1, 33, z2)) or (z in (z1, z2) and x == 12)
                if not e:
                    k.put(c, x, y, z, AIR if y != f2 else k.get(c, x, y, z) and GRATE)
                else:
                    k.put(c, x, y, z, CONC if post else YEL if y == f2 else "minecraft:light_gray_stained_glass" if y in (g + 13, g + 14) and (x + z) % 3 else IRON if (x + z) % 2 else STEEL)
    shed(c, x1 - 1, z1 - 1, x2 + 1, z2 + 1, g + 16, "east", IRON, "immersiveengineering:slab_sheetmetal_iron", 6, IRON)
    k.fill(c, x2, 27, cz - 1, x2, 29, cz + 1, AIR), k.ring(c, x2, 30, cz - 2, x2, cz + 2, STEEL)
    # Chute from the belt head, crushing wheels, screen, bins over the lorry lane.
    k.fill(c, 13, f2 + 1, cz - 1, 15, f2 + 3, cz + 1, STEEL), k.fill(c, 14, f2 + 1, cz, 14, f2 + 3, cz, AIR)
    k.fill(c, 13, f2 + 4, cz - 1, 16, f2 + 4, cz + 1, YEL), k.fill(c, 14, f2 + 4, cz, 15, f2 + 4, cz, AIR)
    for z in (cz - 1, cz + 1):
        eq(c, 14, f1 + 3, z, "create:crushing_wheel", axis="x")
    k.fill(c, 13, f1 + 1, cz - 2, 13, f1 + 4, cz + 2, STEEL), k.fill(c, 15, f1 + 1, cz - 2, 15, f1 + 4, cz + 2, STEEL)
    k.fill(c, 14, f1 + 4, cz, 14, f1 + 4, cz, st("create:chute", facing="down", shape="normal")), k.put(c, 14, f1 + 1, cz, st("create:chute", facing="down", shape="normal"))
    k.put(c, 16, f1 + 3, cz - 1, st("create:shaft", axis="x")), k.put(c, 16, f1 + 3, cz + 1, st("create:shaft", axis="x"))
    eq(c, 12, f1 + 3, cz + 1, "create:gearbox", axis="z"), k.put(c, 12, f1 + 2, cz + 1, STEEL), k.put(c, 12, f1 + 1, cz + 1, STEEL)
    k.fill(c, 9, f1 + 1, z1 + 2, 11, f1 + 1, z1 + 5, "create:andesite_casing")
    k.fill(c, 9, f1 + 2, z1 + 2, 11, f1 + 2, z1 + 5, "minecraft:copper_grate" if "minecraft:copper_grate" in states() else BARS)
    eq(c, 9, f2 + 1, z1 + 2, "create:millstone"), eq(c, 9, f2 + 1, z1 + 4, "create:millstone")
    eq(c, 9, f2 + 1, z2 - 2, "create:encased_fan", facing="east")
    chest(c, 11, f2 + 1, z2 - 1, "p19_industry_quarry", "north")
    k.put(c, 9, f1 + 1, z2 - 1, BARREL), k.put(c, 10, f1 + 1, z2 - 1, BARREL)
    for x, z in ((10, 31), (10, 36)):            # bins with gates over the lane
        for i in range(2):
            k.ring(c, x - 1, f1 - 1 - i, z - 1, x + 1, z + 1, YEL if i else STEEL)
        k.put(c, x, f1 - 2, z, S("minecraft:iron_trapdoor", facing="north", half="top", open=False, powered=False, waterlogged=False))
    for z in (31, 35):
        k.put(c, 14, f1 - 1, z, LAMP), k.put(c, 11, g + 15, z, LAMP)
    k.fill(c, 11, g + 16, z1 + 1, 11, g + 16, z2 - 1, STEEL)
    # Outside stair in two runs along the west wall.
    flight(c, 5, g + 1, z2, "north", 6, "immersiveengineering:stairs_steel_scaffolding_grate_top", 1, BARS)
    k.fill(c, 5, f1, z2 - 8, 6, f1, z2 - 6, GRATE), k.fill(c, 4, f1 + 1, z2 - 8, 4, f1 + 1, z2 - 6, BARS)
    k.fill(c, 6, f1, z2 - 5, 6, f1, z2, GRATE), k.fill(c, 4, f1 + 1, z2 - 9, 6, f1 + 1, z2 - 9, BARS)
    opening(c, x1, f1 + 1, z2 - 7, "mcwdoors:metal_warning_door", "east")
    ladder(c, 8, f1 + 1, f2, z2 - 1, "north")
    k.protect(c, (8, f2 + 1, z2 - 1), (8, f2 + 2, z2 - 1))
    k.truck(c, 10, g, 41, "south", "yellow", rng, "minecraft:gravel")
    k.fill(c, 4, g, 39, 4, g, 39, CONC)

    # --- secondary belts and heaps: gravel to the north, pale stone to the south
    belt(c, (12, f1 + 1, z1 - 1), (12, g + 15, 11), 5, lambda x, z: g, True)
    heap(c, 12, g + 1, 9, 7, 11, ["minecraft:gravel"], rng)
    k.fill(c, 12, f1 + 1, z1, 12, f1 + 2, z1, AIR)
    belt(c, (9, f1 + 1, z2 + 1), (9, g + 10, 52), 5, lambda x, z: g, True)
    heap(c, 9, g + 1, 54, 6, 7, ["minecraft:calcite", "minecraft:calcite", "minecraft:diorite"], rng)
    k.fill(c, 9, f1 + 1, z2, 9, f1 + 2, z2, AIR)
    for y in range(g + 1, g + 5):                # retaining bay
        k.fill(c, 20, y, 5, 20, y, 13, "minecraft:stone_bricks" if y < g + 4 else k.slab("minecraft:stone_brick_slab"))

    # --- derrick on the north-east rim: mast, boom over the pit, two stiff legs, one cut block in the air
    dx, dz = 63, 11
    base = H(dx, dz)
    k.fill(c, dx - 2, base, dz - 2, dx + 2, base, dz + 2, CONC)
    wood = S("minecraft:stripped_spruce_log", axis="y")
    k.fill(c, dx, base + 1, dz, dx, base + 17, dz, wood)
    tip = (dx - 13, base + 14, dz + 13)
    line(c, (dx, base + 3, dz), tip, wood)
    line(c, (dx, base + 17, dz), tip, BARS)
    for a, b in ((7, -2), (1, -8)):
        line(c, (dx, base + 16, dz), (min(73, dx + a), base + 1, max(2, dz + b)), wood)
        k.fill(c, min(73, dx + a) - 1, base, max(2, dz + b) - 1, min(74, dx + a + 1), base, max(2, dz + b) + 1, CONC)
    k.fill(c, tip[0], tip[1] - 8, tip[2], tip[0], tip[1] - 1, tip[2], S("minecraft:chain", axis="y", waterlogged=False))
    k.fill(c, tip[0], tip[1] - 10, tip[2], tip[0] + 1, tip[1] - 9, tip[2] + 1, "minecraft:calcite")
    k.fill(c, dx + 1, base + 1, dz + 1, dx + 3, base + 1, dz + 2, "create:andesite_casing"), k.put(c, dx + 2, base + 2, dz + 1, st("create:large_cogwheel", axis="z"))
    eq(c, dx + 3, base + 2, dz + 2, "create:hand_crank", facing="up")
    for i, (x, z) in enumerate(((55, 4), (58, 4), (52, 5))):     # sawn blocks waiting for a lorry
        k.fill(c, x, H(x, z) + 1, z, x + 1, H(x, z) + 1 + i % 2, z + 1, "minecraft:polished_diorite" if i % 2 else "minecraft:calcite")

    # --- machines: excavator at the face, dump lorry, drill on the second bench
    excavator(c, cx + 4, 4, cz + 8)
    k.truck(c, cx - 2, 3, cz + 5, "north", "yellow", rng, "minecraft:cobblestone")
    bx, bz = next((x, z) for z in range(cz + 10, cz - 24, -1) for x in range(cx + 6, cx + 24) if all(height.get((x + a, z + b)) == 8 and (x + a, z + b) not in half for a in (0, 2) for b in (0, 2, 4)))
    k.fill(c, bx, 9, bz, bx + 2, 9, bz + 3, "minecraft:black_concrete"), k.fill(c, bx, 10, bz, bx + 2, 10, bz + 2, YC)
    k.fill(c, bx + 1, 10, bz + 4, bx + 1, 17, bz + 4, YEL), eq(c, bx + 1, 9, bz + 4, "create:mechanical_drill", facing="down")
    k.put(c, bx, 11, bz, STEEL), k.fill(c, bx + 2, 11, bz, bx + 2, 12, bz, BARS)
    chest(c, cx - 5, 4, cz + 12, "p19_industry_quarry", "east", barrel=True) if height.get((cx - 5, cz + 12)) == 3 else None
    chest(c, cx - 4, 4, cz - 8, "p19_industry_quarry", "south", barrel=True)

    # --- office: built from the quarry's own offcuts, deep porch, tool store behind
    a1, a2, b1, b2 = 56, 68, 55, 62
    for x in range(a1 - 2, a2 + 3):
        for z in range(b1 - 4, b2 + 3):
            if (x, z) in height and rho(x, z) > 1:
                k.fill(c, x, g + 1, z, x, g + 8, z, AIR)
                k.put(c, x, g, z, "minecraft:cobblestone" if noise(3, x, z, 2) > .4 else "minecraft:gravel"), k.put(c, x, g - 1, z, "minecraft:dirt"), k.put(c, x, g - 2, z, "minecraft:dirt")
    for y in range(g, g + 6):
        for x in range(a1, a2 + 1):
            for z in range(b1, b2 + 1):
                e = x in (a1, a2) or z in (b1, b2)
                k.put(c, x, y, z, ("minecraft:stone_bricks" if y in (g, g + 1, g + 5) or x in (a1, a2) and z in (b1, b2) or (x + z + y) % 7 == 0 else "minecraft:calcite" if y != g + 3 or (x + z) % 3 else "minecraft:diorite") if e else AIR if y > g else "minecraft:spruce_planks")
    k.fill(c, 63, g + 1, b1 + 1, 63, g + 5, b2 - 1, "minecraft:stone_bricks")
    k.fill(c, a1 - 1, g + 6, b1 - 4, a2 + 1, g + 6, b2 + 1, "minecraft:spruce_planks")
    k.fill(c, a1 - 1, g + 7, b1 - 4, a2 + 1, g + 7, b2 + 1, k.slab("minecraft:stone_brick_slab"))
    k.fill(c, a1 + 1, g + 7, b1, a2 - 1, g + 7, b2 - 1, "minecraft:gravel")
    for x in range(a1 - 1, a2 + 2):              # veranda deck, on props where the pit cuts in
        for z in range(b1 - 4, b1):
            k.put(c, x, g, z, "minecraft:spruce_planks")
            if (x - a1) % 4 == 0 and z == b1 - 4:
                for v in range(H(x, z) + 1, g):
                    k.put(c, x, v, z, S("minecraft:stripped_spruce_log", axis="y"))
        k.put(c, x, g + 1, b1 - 4, "minecraft:spruce_fence")
    for x in (a1 - 3, a1 - 2, a1 - 1):           # side walk back to the lane
        for z in range(b1 - 4, b2 + 2):
            if k.is_air(c, x, g, z) or (x, z) not in height:
                k.put(c, x, g, z, "minecraft:spruce_planks")
            k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
        k.put(c, x, g + 1, b1 - 4, "minecraft:spruce_fence")
    k.fill(c, a1 - 3, g + 1, b1 - 4, a1 - 3, g + 1, b1, "minecraft:spruce_fence")
    for x in range(a1, a2 + 1, 4):
        k.fill(c, x, g + 1, b1 - 3, x, g + 5, b1 - 3, S("minecraft:stripped_spruce_log", axis="y"))
    for x in (57, 58, 65, 67):
        k.fill(c, x, g + 2, b1, x, g + 3, b1, "minecraft:glass_pane")
    for x in (58, 60, 65):
        k.fill(c, x, g + 2, b2, x, g + 3, b2, "minecraft:glass_pane")
    opening(c, 60, g + 1, b1, "minecraft:spruce_door", "south")
    opening(c, 63, g + 1, 58, "minecraft:spruce_door", "east")
    room(c, a1 + 1, b1 + 1, 62, b2 - 1, g + 1, 5, "office", k.lantern(True), [(60, b1), (63, 58)], 4, "spruce", "yellow", loot="p19_industry_quarry_office")
    room(c, 64, b1 + 1, a2 - 1, b2 - 1, g + 1, 5, "locker", k.lantern(True), [(63, 58)], 5, "spruce", "yellow")
    k.bench(c, 57, g + 1, b1 - 1, "north", 2, "spruce")
    # Lane to the edge, lamps on the rim, warning rail where the road starts.
    path(c, [(4, 45), (18, 47), (24, 58), (54, 60)], 4, rng, ["minecraft:gravel", "minecraft:coarse_dirt", "minecraft:gravel"], g)
    for x, z in ((21, 26), (24, 50), (40, 5), (69, 40)):
        if (x, z) in height and rho(x, z) > 1:
            y = H(x, z)
            k.fill(c, x, y + 1, z, x, y + 5, z, BARS), k.put(c, x, y + 6, z, S("createdeco:yellow_industrial_iron_lamp", facing="up", inverted=False, lit=False, waterlogged=False))
    for (x, z), h in height.items():
        p = rho(x, z)
        a = (math.atan2(z - cz, x - cx) + 2.75) % math.tau
        if 1 < p < 1.045 and not a < .5 and (x + z) % 2 == 0 and k.is_air(c, x, h + 1, z) and x > 20 and not (x > 52 and z > 49):
            k.put(c, x, h + 1, z, "minecraft:cobblestone_wall")
    for x, z in ((33, 4), (28, 62), (72, 24), (72, 47), (46, 63)):
        if k.get(c, x, H(x, z), z) == "minecraft:grass_block":
            k.tree(c, x, H(x, z) + 1, z, "spruce", rng, 8)
    k.scatter_plants(c, 1, 1, 73, 65, rng, .12, ["minecraft:short_grass", "minecraft:fern", "minecraft:dead_bush", "minecraft:short_grass", "minecraft:dandelion"])
    wash(c, rng, .3)
    tidy(c)
    return c


def excavator(c, x, y, z):
    """Escavadeira parada: esteiras, cabine, lança em arco e caçamba no chão, virada para leste."""
    for s in (-2, 2):
        k.fill(c, x - 2, y, z + s, x + 2, y, z + s, "minecraft:black_concrete")
        k.fill(c, x - 1, y + 1, z + s, x + 1, y + 1, z + s, k.slab("minecraft:polished_deepslate_slab"))
    k.fill(c, x - 1, y, z - 1, x + 1, y + 1, z + 1, STEEL)
    k.fill(c, x - 3, y + 2, z - 1, x + 1, y + 3, z + 1, YC), k.fill(c, x - 3, y + 2, z - 1, x - 3, y + 3, z + 1, STEEL)
    k.fill(c, x, y + 3, z + 1, x + 1, y + 4, z + 1, "minecraft:light_blue_stained_glass"), k.put(c, x, y + 5, z + 1, k.slab("minecraft:smooth_stone_slab")), k.put(c, x + 1, y + 5, z + 1, k.slab("minecraft:smooth_stone_slab"))
    k.put(c, x - 2, y + 4, z - 1, "factory_blocks:exhaust")
    line(c, (x + 1, y + 4, z), (x + 5, y + 7, z), YC), line(c, (x + 5, y + 7, z), (x + 8, y + 2, z), YC)
    k.fill(c, x + 7, y, z - 1, x + 8, y + 1, z + 1, STEEL), k.put(c, x + 7, y + 1, z, AIR)
