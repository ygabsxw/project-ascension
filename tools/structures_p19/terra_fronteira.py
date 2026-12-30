"""Postos de fronteira: relé de basalto no Nether, haste avançada no End e oásis de pesquisa hídrica no deserto."""
from structures_p19.terra_util import *

STEEL, BARS = "immersiveengineering:sheetmetal_steel", "minecraft:iron_bars"
STRIP = S("simplylight:illuminant_panel", facing="down")
BASALT = S("minecraft:basalt", axis="y")


def chain(axis="y"):
    return S("minecraft:chain", axis=axis, waterlogged=False)


def soul(c, x, y, z, hanging=False):
    k.put(c, x, y, z, S("minecraft:soul_lantern", hanging=hanging, waterlogged=False))


# ---------------------------------------------------------------- Nether: suspension crossing between two basalt causeways

RELAY_LOOT = {"p19_nether_basalt_relay": table((3, [("bread", 4), ("quartz", 3), ("string", 3), ("map", 2), ("glowstone_dust", 2), ("obsidian", 1)]),
                                               (1, [("fire_charge", 3), ("spyglass", 1), ("compass", 2), ("golden_carrot", 2), ("ender_pearl", 1)]))}


# Y absoluto: índice 0 em Y=31, no mar de lava; o piso dos dois maciços (índice 17) fica em Y=48.
@natural("p19_nether_basalt_relay", title="Relé da Travessia de Basalto", category="comunicação", function="Refúgio, ponte pênsil e torre de sinais sobre a lava",
         era=5, organization="Atlas Corporation", dimension="minecraft:the_nether", biomes=["minecraft:basalt_deltas", "minecraft:nether_wastes", "minecraft:warped_forest"],
         placement=place("fixed", 31, 48, 1, 40), loot=RELAY_LOOT, validation="visual",
         floors=[("Colunas e lava", 0, 16, 9), ("Refúgio, ponte e pé da torre", 17, 23, 19), ("Sala de sinais", 33, 38, 35)],
         manual=["Altura fixa: piso em Y=48, com o índice 0 em Y=31.", "O refúgio não tem camas: elas explodem no Nether. Há sofás e fogareiro para a pausa.",
                 "Os braços no mastro são um telégrafo óptico parado. A moldura de obsidiana está incompleta."],
         recovery="Computadores, modem e capacitores saem com picareta. A obsidiana exige picareta de diamante.",
         compatibility="Core · sem alimentação · altura fixa pelo modo fixed do catálogo")
def basalt_relay():
    rng = random.Random(1794)
    c = canvas(57, 47, 35)
    D = 17
    BLACK, TEAL, WALLB = "minecraft:polished_blackstone_bricks", "minecraft:warped_planks", "minecraft:polished_blackstone_brick_wall"
    for x in range(57):                          # own air, never a box
        for y in range(4, 47):
            for z in range(35):
                if ((x - 28) / 30) ** 2 + ((z - 17) / 19) ** 2 + ((y - 23) / 25) ** 2 + noise(4, x, z + y, 6) * .22 < 1.05:
                    k.put(c, x, y, z, AIR)

    def cell(x, z):
        """Célula hexagonal de três blocos: devolve o centro."""
        best = None
        for j in range(int(z / 2.6) - 1, int(z / 2.6) + 3):
            for i in range(int(x / 3) - 1, int(x / 3) + 3):
                px, pz = i * 3 + (j % 2) * 1.5, j * 2.6
                d = (x - px) ** 2 + (z - pz) ** 2
                if best is None or d < best[0]:
                    best = (d, px, pz)
        return best[1:]
    for x in range(57):
        for z in range(35):
            px, pz = cell(x, z)
            west, east = math.hypot((px - 11) / 1.05, pz - 17), math.hypot(px - 46, (pz - 17) / 1.1)
            r, R = (west, 14.5) if west < east else (east, 9.8)
            n = noise(13, px * 3, pz * 3, 2)
            road = abs(pz - 18) < 2.7 and (px < 6 or px > 50)      # the causeway runs on past both ends
            if r > R + n * 1.5 and not road:
                continue
            h = D if r < R - 2.6 else D - 2 - int((r - R + 2.6) * 3.2 + n * 5)
            if west < east and pz < 6 or west < east and px < 3.5:          # organ pipes behind the refuge
                h = D + 3 + int(n * 9)
            rim = min(px, pz)
            if rim < 2.4:                        # the box edge breaks into low stubs
                h = min(h, 3 + int(n * 11 + rim * 2))
            h = D if road else max(3, h)
            for y in range(0, h):
                k.put(c, x, y, z, BASALT if noise(6, px * 5, pz * 5 + y // 6, 2) < .8 else "minecraft:smooth_basalt")
            k.put(c, x, h, z, "minecraft:smooth_basalt" if h != D else S("minecraft:polished_basalt", axis="y") if n < .6 else "minecraft:smooth_basalt")
    # --- refuge: half set into the pipes, warped roof with deep eaves
    x1, z1, x2, z2 = 4, 6, 19, 14
    k.fill(c, x1, D, z1, x2, D, z2, BLACK), k.fill(c, x1 + 1, D, z1 + 1, x2 - 1, D, z2 - 1, TEAL)
    k.fill(c, x1, D + 1, z1, x2, D + 9, z2, AIR)
    for v in range(1, 6):
        k.walls(c, x1, D + v, z1, x2, D + v, z2, BLACK if v < 5 else "minecraft:chiseled_polished_blackstone")
    for x in (x1, 9, 14, x2):
        for z in (z1, z2):
            k.fill(c, x, D + 1, z, x, D + 5, z, S("minecraft:warped_stem", axis="y"))
    for i in range(6):                           # gable along X
        for x in range(x1 - 1, x2 + 2):
            for z, f in ((z1 - 1 + i, "south"), (z2 + 1 - i, "north")):
                k.put(c, x, D + 5 + i, z, k.stair("minecraft:warped_stairs", f) if z1 - 1 + i != z2 + 1 - i else TEAL)
        for x in (x1, x2):
            if i:
                k.fill(c, x, D + 5 + i, z1 - 1 + i + 1, x, D + 5 + i, z2 - i, BLACK) if z1 + i <= z2 - i else None
    k.fill(c, x1 - 1, D + 10, 10, x2 + 1, D + 10, 10, S("minecraft:warped_stem", axis="x"))
    for x in (6, 11, 16):
        k.fill(c, x, D + 2, z2, x + 1, D + 3, z2, "minecraft:purple_stained_glass")
    k.fill(c, x2, D + 2, 9, x2, D + 3, 11, "minecraft:purple_stained_glass")
    k.fill(c, 12, D + 1, z1 + 1, 12, D + 5, z2 - 1, TEAL)
    opening(c, 9, D + 1, z2, "minecraft:warped_door", "north"), opening(c, 12, D + 1, 11, "minecraft:warped_door", "east")
    for x in (7, 16):
        k.fill(c, x, D + 5, z1 + 1, x, D + 5, z2 - 1, S("minecraft:warped_stem", axis="z")), soul(c, x, D + 4, 10, True)
    for z in (8, 9, 12):                         # lounge, no beds here
        k.put(c, 5, D + 1, z, st("another_furniture:cyan_sofa", facing="east", type="single"))
    k.put(c, 7, D + 1, 9, k.slab("minecraft:warped_slab", "top")), k.put(c, 7, D + 1, 8, k.slab("minecraft:warped_slab", "top")), k.put(c, 7, D + 2, 8, S("minecraft:candle", candles=2, lit=False, waterlogged=False))
    for x, b in ((8, S("minecraft:barrel", facing="up", open=False)), (9, S("minecraft:smoker", facing="south", lit=False)), (10, S("minecraft:crafting_table"))):
        k.put(c, x, D + 1, 7, b)
    k.put(c, 11, D + 1, 7, "minecraft:cauldron"), chest(c, 11, D + 1, 13, "p19_nether_basalt_relay", "west")
    k.fill(c, 5, D + 3, 7, 11, D + 3, 7, k.slab("minecraft:warped_slab")), k.put(c, 6, D + 4, 7, S("minecraft:decorated_pot", facing="south", cracked=False, waterlogged=False)), k.put(c, 9, D + 4, 7, "minecraft:potted_warped_fungus")
    for x in range(13, 19):                      # map and radio room
        k.put(c, x, D + 1, 7, st("mcwfurnitures:warped_modern_desk", facing="north", connection="single") if x != 15 else "minecraft:cartography_table")
    eq(c, 13, D + 2, 7, "computercraft:computer_normal", facing="south", state="off"), eq(c, 17, D + 2, 7, "computercraft:computer_normal", facing="south", state="off")
    eq(c, 18, D + 2, 7, "computercraft:wireless_modem_advanced", facing="down", on=False)
    for x in (13, 17):
        k.put(c, x, D + 1, 8, st("refurbished_furniture:warped_chair", facing="north", tucked=False))
    k.fill(c, 18, D + 1, 12, 18, D + 3, 13, "minecraft:bookshelf"), k.put(c, 15, D + 1, 12, "minecraft:lodestone"), chest(c, 13, D + 1, 13, "p19_nether_basalt_relay", "north")
    eq(c, 16, D + 1, 13, "immersiveengineering:capacitor_lv"), eq(c, 17, D + 1, 13, "immersiveengineering:capacitor_lv")
    k.fill(c, 6, D + 6, 9, 7, D + 13, 10, "minecraft:blackstone"), k.fill(c, 6, D + 14, 9, 7, D + 14, 10, k.slab("minecraft:polished_blackstone_slab"))
    # --- terrace: broken frame, camp ring, stores, soul lamps along the way
    k.fill(c, 6, D, 25, 11, D, 25, BLACK)
    for x, y in ((7, 0), (8, 0), (9, 0), (10, 0), (7, 1), (7, 2), (7, 3), (7, 4), (8, 4), (10, 1), (10, 2)):
        k.put(c, x, D + 1 + y, 25, "minecraft:crying_obsidian" if (x + y) % 3 == 0 else "minecraft:obsidian")
    k.put(c, 11, D + 1, 26, "minecraft:obsidian", keep=True)
    k.put(c, 14, D + 1, 22, S("minecraft:campfire", facing="south", lit=False, signal_fire=False, waterlogged=False))
    for x, z, f in ((12, 22, "west"), (16, 22, "east"), (14, 24, "south")):
        k.put(c, x, D + 1, z, k.stair("minecraft:polished_blackstone_stairs", f))
    k.put(c, 18, D + 1, 24, S("minecraft:barrel", facing="up", open=False)), k.put(c, 19, D + 1, 24, S("minecraft:barrel", facing="south", open=False)), k.put(c, 18, D + 2, 24, S("minecraft:barrel", facing="up", open=False))
    for x in range(4, 23):
        for z in (17, 18, 19):
            if k.get(c, x, D, z) != AIR and noise(21, x, z, 2) < .75 and x > 7:
                k.put(c, x, D, z, BLACK if noise(22, x, z, 2) < .6 else "minecraft:cracked_polished_blackstone_bricks")
    for x, z in ((8, 20), (15, 16), (21, 21), (40, 21)):
        k.fill(c, x, D + 1, z, x, D + 2, z, WALLB), soul(c, x, D + 3, z)
    # --- suspension bridge
    a, b = 23, 37
    for x in (a, b):                             # pylons with a lintel, anchored in the columns
        for z in (15, 21):
            k.fill(c, x, D - 6, z, x, D + 9, z, BLACK), k.put(c, x, D + 10, z, "minecraft:chiseled_polished_blackstone"), soul(c, x, D + 11, z)
        k.fill(c, x, D + 7, 15, x, D + 7, 21, TEAL), k.fill(c, x, D - 2, 15, x, D - 1, 21, BLACK)
        k.fill(c, x, D, 16, x, D, 20, BLACK)
        for z in range(16, 21):
            k.fill(c, x, D + 1, z, x, D + 5, z, AIR)
    for x in range(a + 1, b):
        t = (x - (a + b) / 2) / ((b - a) / 2)
        y2 = round((D - 1.6 * (1 - t * t)) * 2)  # half blocks
        y, top = y2 // 2, y2 % 2 == 0
        for z in range(17, 20):
            k.put(c, x, y if top else y + 1, z, k.slab("minecraft:warped_slab" if (x + z) % 5 else "minecraft:crimson_slab", "top" if top else "bottom"))
        cable = round(D + 2.4 + 7 * t * t)
        for z in (16, 20):
            k.put(c, x, y if top else y + 1, z, S("minecraft:warped_stem", axis="x")), k.put(c, x, (y if top else y + 1) + 1, z, "minecraft:warped_fence")
            k.fill(c, x, (y if top else y + 1) + 2, z, x, cable - 1, z, chain()) if x % 2 and cable - 1 >= (y if top else y + 1) + 2 else None
            k.put(c, x, cable, z, WALLB)
            nxt = round(D + 2.4 + 7 * ((x + 1 - (a + b) / 2) / ((b - a) / 2)) ** 2)
            k.fill(c, x, min(cable, nxt), z, x, max(cable, nxt), z, WALLB) if x + 1 < b else None
    for x0, s in ((a, -1), (b, 1)):              # backstays down to the rock
        for z in (15, 21):
            line(c, (x0 + s, D + 9, z), (x0 + s * 7, D + 1, z), WALLB, keep=True)
    # --- signal tower: ribbed shaft, corbelled room, optical telegraph
    tx, tz, T = 46, 15, D + 16
    disc(c, tx, D, tz, 5, BLACK)
    for y in range(D + 1, T + 1):
        r = 4.4 if y < D + 4 else 3.5
        for x in range(tx - 5, tx + 6):
            for z in range(tz - 5, tz + 6):
                d = math.hypot(x - tx, z - tz)
                if d <= r + .3:
                    rib = min(abs(x - tx), abs(z - tz)) == 0 or abs(abs(x - tx) - abs(z - tz)) == 0
                    k.put(c, x, y, z, AIR if d <= 2.4 else BASALT if rib else BLACK if y % 6 else "minecraft:chiseled_polished_blackstone")
        if y % 6 in (2, 3) and y > D + 4:
            for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                k.put(c, tx + dx, y, tz + dz, "minecraft:purple_stained_glass")
    for i, r in enumerate((4.2, 5, 5.8)):
        disc(c, tx, T - 2 + i, tz, r, BLACK if i != 1 else TEAL, 2.4)
    disc(c, tx, T, tz, 5.8, TEAL), disc(c, tx, T, tz, 5.8, BLACK, 4.8)
    for y in range(T + 1, T + 5):
        disc(c, tx, y, tz, 4.3, AIR)
        for x in range(tx - 6, tx + 7):
            for z in range(tz - 6, tz + 7):
                if 4.3 < math.hypot(x - tx, z - tz) <= 5.3:
                    post = min(abs(x - tx), abs(z - tz)) in (3,) or y in (T + 1, T + 4)
                    k.put(c, x, y, z, BLACK if post else "minecraft:purple_stained_glass")
    for i, r in enumerate((6.4, 5.2, 4, 2.6, 1.3)):
        disc(c, tx, T + 5 + i, tz, r, TEAL if i % 2 == 0 else "minecraft:warped_wart_block")
    disc(c, tx, T + 5, tz, 4.2, "minecraft:shroomlight", 3.6)
    for y in range(D, T + 1):
        k.fill(c, tx - 1, y, tz - 1, tx + 1, y, tz + 1, AIR)
    k.fill(c, tx - 1, D, tz - 1, tx + 1, D, tz + 1, BLACK)
    spiral(c, tx, tz, D, T, "minecraft:polished_blackstone_stairs", BASALT, TEAL)
    opening(c, tx, D + 1, tz + 4, "minecraft:warped_door", "north"), k.fill(c, tx, D + 1, tz + 3, tx, D + 2, tz + 3, AIR), k.fill(c, tx, D, tz + 2, tx, D, tz + 5, BLACK)
    for dx, dz, f in ((-1, -4, "south"), (0, -4, "south"), (1, -4, "south"), (4, -1, "west"), (4, 1, "west")):
        k.put(c, tx + dx, T + 1, tz + dz, st("mcwfurnitures:warped_modern_desk", facing="north" if dz == -4 else "east", connection="single"))
    eq(c, tx, T + 2, tz - 4, "computercraft:computer_normal", facing="south", state="off"), eq(c, tx + 1, T + 2, tz - 4, "computercraft:wireless_modem_advanced", facing="down", on=False)
    k.put(c, tx + 4, T + 2, tz + 1, st("supplementaries:globe", facing="west")), chest(c, tx - 3, T + 1, tz + 3, "p19_nether_basalt_relay", "east")
    k.put(c, tx, T + 1, tz - 3, st("refurbished_furniture:warped_chair", facing="north", tucked=False)), k.put(c, tx + 3, T + 1, tz + 3, st("another_furniture:cyan_sofa", facing="west", type="single"))
    mast(c, tx, T + 10, T + 12, tz, STEEL, False)
    k.put(c, tx, T + 11, tz + 1, STEEL)
    for s, (ex, ey) in ((-1, (-6, 1)), (1, (5, -3))):
        line(c, (tx, T + 11, tz + 1), (tx + ex, T + 11 + ey, tz + 1), "minecraft:red_concrete")
        for q in range(2):
            k.put(c, tx + ex + s * q, T + 11 + ey, tz + 1, "minecraft:white_concrete"), k.put(c, tx + ex, T + 10 + ey + 2 * q, tz + 1, "minecraft:white_concrete")
    # Way from bridge to tower; magma glows in the cracks.
    for x in range(37, 46):
        for z in (18, 19, 20):
            if k.get(c, x, D, z) != AIR:
                k.put(c, x, D, z, BLACK if noise(23, x, z, 2) < .7 else "minecraft:cracked_polished_blackstone_bricks")
    k.fill(c, 45, D, 20, 47, D, 20, BLACK)
    for x, z in ((49, 21), (42, 24), (3, 22)):
        if k.get(c, x, D, z) != AIR and k.is_air(c, x, D + 1, z):
            k.put(c, x, D + 1, z, "minecraft:magma_block")
    k.put(c, 48, D + 1, 22, S("minecraft:barrel", facing="up", open=False)) if k.get(c, 48, D, 22) != AIR else None
    tidy(c)
    return c


# ---------------------------------------------------------------- End: a stem with three hanging pods and sails

OUTPOST_LOOT = {"p19_end_outpost": table((3, [("chorus_fruit", 4), ("ender_pearl", 2), ("bread", 3), ("paper", 3), ("glass_bottle", 2)]),
                                         (1, [("spyglass", 2), ("amethyst_shard", 3), ("popped_chorus_fruit", 3), ("end_rod", 2), ("quartz", 3)]))}


@natural("p19_end_outpost", title="Posto Avançado Haste Pálida", category="exploração", function="Observação do vazio e coleta de amostras", era=8,
         organization="Aether Institute", dimension="minecraft:the_end", biomes=["minecraft:end_highlands", "minecraft:end_midlands", "minecraft:end_barrens"],
         placement=place("land", 7, 72, 1, 44), loot=OUTPOST_LOOT, validation="visual",
         floors=[("Pés da haste e depósito", 7, 13, 9), ("Cápsula de estar", 15, 20, 17), ("Cápsula de laboratório", 23, 28, 25), ("Cápsula de observação", 31, 36, 33), ("Convés das velas", 39, 53, 40)],
         manual=["A escada da haste para em cada cápsula. O vão é aberto: use o guarda-corpo.", "Não há camas: elas explodem no End.",
                 "As velas são painéis de cena; os painéis solares reais ficam no convés mais alto."],
         recovery="Computadores, painéis solares e capacitor saem com picareta.")
def end_outpost():
    rng = random.Random(2061)
    c = canvas(41, 60, 41)
    g, cx, cz = 7, 20, 20
    WHITE, PUR, PILLAR, BRICK = "minecraft:smooth_quartz", "minecraft:purpur_block", S("minecraft:purpur_pillar", axis="y"), "minecraft:end_stone_bricks"
    GLASS, DECK, LINE = "minecraft:cyan_stained_glass", "minecraft:birch_planks", "minecraft:smooth_quartz"
    # Small shelf of end stone: thin at the rim.
    for x in range(41):
        for z in range(41):
            r = math.hypot(x - cx, z - cz) + noise(61, x, z, 5) * 6 - 3
            if r < 19.5:
                h = g + (1 if noise(62, x, z, 4) > .72 and math.hypot(x - cx, z - cz) > 9 else 0)
                k.fill(c, x, max(0, int(g - 6 + (r / 19.5) ** 2 * 5)), z, x, h, z, "minecraft:end_stone")
                for y in range(h + 1, g + 7):
                    k.put(c, x, y, z, AIR)
    # Stem: three raking legs join a slender open cage around the helix.
    for i in range(3):
        a = math.radians(90 + 120 * i + 60)
        fx, fz = cx + math.cos(a) * 12, cz + math.sin(a) * 12
        for o in (0, 1):
            line(c, (round(fx), g + 1, round(fz)), (round(cx + math.cos(a) * 3), g + 13 + o, round(cz + math.sin(a) * 3)), PUR)
        disc(c, round(fx), g, round(fz), 2.3, BRICK), disc(c, round(fx), g + 1, round(fz), 1.2, PUR)
    disc(c, cx, g, cz, 6, BRICK), disc(c, cx, g, cz, 4, PUR, 3.2)
    TOP = g + 32
    for y in range(g + 1, TOP + 1):              # cage: four ribs and hoops
        for dx, dz in ((-2, -3), (2, -3), (-2, 3), (2, 3)):
            k.put(c, cx + dx, y, cz + dz, PILLAR)
        if (y - g) % 8 == 5:
            disc(c, cx, y, cz, 3.4, k.slab("minecraft:smooth_quartz_slab"), 2.7, keep=True)

    def pod(y, deg, r, tint):
        """Cápsula em gota: tigela, faixa de vidro e domo baixo, ligada à haste por um colo."""
        a = math.radians(deg)
        px, pz = round(cx + math.cos(a) * 9), round(cz + math.sin(a) * 9)
        for i, rr in enumerate((r * .45, r * .75, r * .95)):
            disc(c, px, y - 3 + i, pz, rr, (tint, PUR, WHITE)[i])
        disc(c, px, y, pz, r + .3, WHITE), disc(c, px, y, pz, r - .8, DECK)
        for v in range(1, 4):
            for x in range(px - 6, px + 7):
                for z in range(pz - 6, pz + 7):
                    d = math.hypot(x - px, z - pz)
                    if d <= r - .7:
                        k.put(c, x, y + v, z, AIR)
                    elif d <= r + .3:
                        w = int((math.degrees(math.atan2(z - pz, x - px)) % 60) > 11)
                        k.put(c, x, y + v, z, GLASS if w else PUR)
        disc(c, px, y + 4, pz, r + .3, PUR, r - .7), dome(c, px, y + 4, pz, r - .6, 3, WHITE, WHITE, 6, AIR), disc(c, px, y + 7, pz, 1.2, tint)
        k.put(c, px, y + 6, pz, STRIP)
        k.put(c, px, y + 8, pz, S("minecraft:end_rod", facing="up"))
        # neck: a floor from stem to pod, with the pod skin opened
        for q in range(20, 80):
            qx, qz = cx + math.cos(a) * q / 10, cz + math.sin(a) * q / 10
            for w in (-1, 0, 1):
                x, z = round(qx - math.sin(a) * w), round(qz + math.cos(a) * w)
                if max(abs(x - cx), abs(z - cz)) < 2:
                    continue
                k.put(c, x, y, z, DECK if math.hypot(x - px, z - pz) <= r - .8 + .35 else WHITE)
                for v in (1, 2, 3):
                    k.put(c, x, y + v, z, AIR)
                k.protect(c, (x, y + 1, z), (x, y + 2, z))
        line(c, (px - round(math.cos(a) * 1), y - 4, pz - round(math.sin(a) * 1)), (round(cx + math.cos(a) * 3), y - 8, round(cz + math.sin(a) * 3)), PUR, keep=True)
        return px, pz

    for n in range(1, 5):                        # landings all round the stem
        y = g + 8 * n
        disc(c, cx, y, cz, 4.4, WHITE), disc(c, cx, y + 1, cz, 4.4, BARS, 3.7)
        for dx, dz in ((-2, -3), (2, -3), (-2, 3), (2, 3)):
            k.put(c, cx + dx, y, cz + dz, PUR)
            if n == 4:
                k.put(c, cx + dx, y + 1, cz + dz, PUR), k.put(c, cx + dx, y + 2, cz + dz, S("minecraft:end_rod", facing="up"))
    p1, p2, p3 = pod(g + 8, 20, 5.6, "minecraft:purple_concrete"), pod(g + 16, 150, 5.0, "minecraft:cyan_concrete"), pod(g + 24, 268, 4.6, "minecraft:magenta_concrete")
    for y in range(g + 1, TOP + 1):
        k.fill(c, cx - 1, y, cz - 1, cx + 1, y, cz + 1, AIR)
    spiral(c, cx, cz, g, TOP, "minecraft:quartz_stairs", PILLAR, WHITE)
    # Living pod.
    y, (px, pz) = g + 9, p1
    for z in (-1, 0, 1):
        k.put(c, px + 4, y, pz + z, st("another_furniture:magenta_sofa", facing="west", type="single"))
    k.put(c, px + 2, y, pz, k.slab("minecraft:birch_slab", "top")), k.put(c, px + 2, y + 1, pz, S("minecraft:candle", candles=3, lit=False, waterlogged=False))
    for x, b in ((-1, S("minecraft:barrel", facing="up", open=False)), (0, S("minecraft:smoker", facing="south", lit=False)), (1, "minecraft:crafting_table"), (2, st("candlelight:quartz_counter", facing="south"))):
        k.put(c, px + x, y, pz - 4, b)
    k.put(c, px + 1, y, pz + 4, "minecraft:bookshelf"), k.put(c, px, y, pz + 4, "minecraft:bookshelf"), k.put(c, px, y + 1, pz + 4, "minecraft:potted_azure_bluet"), chest(c, px + 2, y, pz + 4, "p19_end_outpost", "north")
    for x in range(-2, 2):
        for z in (-1, 0, 1):
            k.put(c, px + x, y, pz + z, "minecraft:light_gray_carpet" if abs(z) == 1 or x in (-2, 1) else "minecraft:purple_carpet")
    # Laboratory pod.
    y, (px, pz) = g + 17, p2
    for i, z in enumerate((-2, -1, 0, 1, 2)):
        x = px - 4 if abs(z) < 2 else px - 3
        k.put(c, x, y, pz + z, k.slab("minecraft:smooth_quartz_slab", "top") if i % 2 else STEEL)
        if i in (1, 3):
            eq(c, x, y + 1, pz + z, "computercraft:computer_normal", facing="east", state="off")
        elif i == 2:
            k.put(c, x, y + 1, pz + z, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False))
    for x in (-1, 0, 1):                         # chorus under glass
        k.put(c, px + x, y, pz + 3, "minecraft:end_stone"), k.put(c, px + x, y + 1, pz + 3, S("minecraft:chorus_flower", age=5) if x == 0 else "minecraft:amethyst_block")
    chest(c, px + 1, y, pz - 3, "p19_end_outpost", "south"), eq(c, px, y, pz - 3, "immersiveengineering:capacitor_lv")
    # Observation pod: map table and telescope on a swivel, facing out.
    y, (px, pz) = g + 25, p3
    k.put(c, px - 3, y, pz, "minecraft:cartography_table"), k.put(c, px + 3, y, pz, st("mcwfurnitures:birch_modern_desk", facing="east", connection="single")), k.put(c, px + 3, y + 1, pz, st("supplementaries:globe", facing="west"))
    k.put(c, px - 2, y, pz + 2, "minecraft:bookshelf"), k.put(c, px - 2, y + 1, pz + 2, "minecraft:potted_azure_bluet"), k.put(c, px + 2, y, pz + 2, S("minecraft:barrel", facing="up", open=False))
    k.put(c, px, y, pz - 1, PILLAR)
    tube(c, (px, y + 1, pz), (px, y + 3, pz - 6), .5, "minecraft:waxed_cut_copper", None, None), k.put(c, px, y + 3, pz - 6, "minecraft:gold_block")
    for x in (-1, 1):
        k.put(c, px + x, y, pz + 1, st("refurbished_furniture:birch_chair", facing="north", tucked=False))
    # Sails and mast.
    k.fill(c, cx, TOP + 1, cz, cx, TOP + 13, cz, PILLAR), k.put(c, cx, TOP + 14, cz, S("minecraft:end_rod", facing="up"))
    for i in range(3):
        a, last = math.radians(200 + 120 * i), (cx, cz)
        for q in range(1, 11):
            x, z = round(cx + math.cos(a) * q), round(cz + math.sin(a) * q)
            for h in range(11):
                reach = 10 - abs(h - 3) * (.9 if h > 3 else 2.6)
                if q <= reach:
                    b = PUR if q + 1 > reach or h == 3 else LINE if h == 7 else "minecraft:light_blue_stained_glass"
                    k.put(c, x, TOP + 4 + h, z, b), k.put(c, last[0], TOP + 4 + h, z, b, keep=True)
            last = (x, z)
    for x, z in ((3, 0), (0, 3), (0, -3)):
        eq(c, cx + x, TOP + 1, cz + z, "extended_industrialization:lv_solar_panel")
    # Ground: stores under a sail cloth, sample crates, chorus, marked path.
    for x in range(8, 14):
        for z in range(12, 18):
            if (x, g, z) in c.blocks:
                k.put(c, x, g, z, BRICK), k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
                k.put(c, x, g + 4 - abs(x - 10) // 2, z, "minecraft:purple_wool" if z % 2 else "minecraft:white_wool")
    for x, z in ((8, 12), (13, 12), (8, 17), (13, 17)):
        k.fill(c, x, g + 1, z, x, g + 3 - abs(x - 10) // 2, z, "minecraft:end_stone_brick_wall")
    for x, z, h in ((9, 13, 2), (10, 13, 1), (12, 14, 1), (9, 16, 1)):
        for v in range(h):
            k.put(c, x, g + 1 + v, z, S("minecraft:barrel", facing="up", open=False))
    chest(c, 11, g + 1, 16, "p19_end_outpost", "north")
    for x, z, h in ((33, 28, 4), (5, 22, 5), (32, 11, 6), (26, 35, 3), (24, 5, 4), (12, 33, 5), (36, 20, 3)):
        yy = next((v for v in range(g + 2, g - 2, -1) if k.get(c, x, v, z) == "minecraft:end_stone"), None)
        if yy:
            for v in range(1, h):
                k.put(c, x, yy + v, z, S("minecraft:chorus_plant", up=True, down=True, north=v == h - 2, south=False, east=False, west=False))
            k.put(c, x, yy + h, z, S("minecraft:chorus_flower", age=5)), k.put(c, x, yy + h - 2, z - 1, S("minecraft:chorus_flower", age=5)) if h > 2 else None
    for x, z in ((14, 5), (30, 34), (35, 24), (6, 28)):    # ring of sensor posts
        yy = g + (k.get(c, x, g + 1, z) == "minecraft:end_stone")
        if k.get(c, x, yy, z) == "minecraft:end_stone":
            disc(c, x, yy, z, 1, BRICK), k.put(c, x, yy + 1, z, "minecraft:end_stone_brick_wall"), k.put(c, x, yy + 2, z, "minecraft:amethyst_block"), k.put(c, x, yy + 3, z, S("minecraft:end_rod", facing="up"))
    for i in range(6):
        x, z = 20 + (i % 2), 27 + i * 2
        if k.get(c, x, g, z) == "minecraft:end_stone":
            k.put(c, x, g, z, BRICK)
    tidy(c)
    return c


# ---------------------------------------------------------------- desert: water research around a spring

OASIS_LOOT = {"p19_desert_oasis": table((3, [("bread", 3), ("glass_bottle", 4), ("sugar_cane", 3), ("string", 3), ("cactus", 2), ("clay_ball", 3)]),
                                        (1, [("bucket", 2), ("map", 3), ("lapis_lazuli", 3), ("copper_ingot", 4), ("name_tag", 1)]))}


@natural("p19_desert_oasis", title="Oásis de Pesquisa Hídrica", category="ciência", function="Estudo de aquífero, jardim e parada de caravana", era=4,
         organization="Genesis Corporation", biomes=["minecraft:desert", "biomesoplenty:dryland", "biomesoplenty:lush_desert", "regions_unexplored:joshua_desert"],
         placement=place("land", 5, 56, 1, 52), loot=OASIS_LOOT, validation="visual",
         floors=[("Jardim, laboratório e alojamento", 5, 10, 7), ("Terraços e domos", 11, 17, 13), ("Boca da torre de vento", 18, 29, 21)],
         manual=["A torre de vento leva ar à cisterna: é o jeito antigo de esfriar a água, sem energia.", "O canal raso leva a água da cisterna à lagoa.",
                 "Bomba, tanque e painéis esperam ligação do jogador."],
         recovery="Bomba, tanques, computadores e painéis solares saem com picareta. As plantas rendem mudas.")
def desert_oasis():
    rng = random.Random(1340)
    c = canvas(63, 34, 55)
    g = 5
    MUD, SAND, CUT, TILE = "minecraft:mud_bricks", "minecraft:smooth_sandstone", "minecraft:cut_sandstone", "minecraft:prismarine_bricks"
    BLUE, WOOD, PLAIN = "minecraft:waxed_oxidized_cut_copper", "minecraft:acacia_planks", "minecraft:calcite"
    WATER = S("minecraft:water", level=0)
    ground(c, g, "minecraft:sand", "minecraft:sandstone", seed=133, margin=6)
    # --- lagoon, green belt
    lx, lz = 33, 33
    def lag(x, z):
        return math.hypot((x - lx) / 1.35, z - lz) + noise(41, x, z, 4) * 3 - 1.5
    for x in range(63):
        for z in range(55):
            if (x, g, z) not in c.blocks:
                continue
            d = lag(x, z)
            if d < 7:
                depth = 2 if d < 4.6 else 1
                k.fill(c, x, g - 3, z, x, g - depth - 1, z, "minecraft:sandstone"), k.put(c, x, g - depth - 1, z, "minecraft:clay" if noise(42, x, z, 2) > .5 else "minecraft:sandstone")
                k.fill(c, x, g - depth, z, x, g - 1, z, WATER), k.put(c, x, g, z, WATER)
            elif d < 11.5 + noise(43, x, z, 3) * 2:
                k.put(c, x, g, z, "minecraft:grass_block"), k.put(c, x, g - 1, z, "minecraft:dirt")
            elif d < 14 and noise(44, x, z, 3) > .5:
                k.put(c, x, g, z, "minecraft:coarse_dirt")
    pave = lambda x1, z1, x2, z2: [k.put(c, x, g, z, CUT if noise(45, x, z, 2) < .7 else SAND) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if (x, g, z) in c.blocks and k.get(c, x, g, z) != "minecraft:water"]
    pave(7, 20, 53, 22), pave(14, 20, 17, 47), pave(46, 20, 48, 41)

    def block(x1, z1, x2, z2, h):
        """Volume de adobe: base de pedra, cantos arredondados, platibanda com dentes e água-furtada de madeira."""
        k.fill(c, x1, g, z1, x2, g, z2, CUT), k.fill(c, x1, g + 1, z1, x2, g + h + 1, z2, AIR)
        for v in range(1, h + 2):
            for x in range(x1, x2 + 1):
                for z in range(z1, z2 + 1):
                    if (x in (x1, x2) or z in (z1, z2)) and not (x in (x1, x2) and z in (z1, z2) and v > h - 1):
                        k.put(c, x, g + v, z, MUD if v < 2 else SAND if v < h else "minecraft:packed_mud" if v == h else SAND if (x + z) % 2 == 0 else k.slab("minecraft:smooth_sandstone_slab"))
        k.fill(c, x1 + 1, g + h, z1 + 1, x2 - 1, g + h, z2 - 1, SAND)
        for x in range(x1 + 2, x2 - 1, 3):       # roof beams poke through the facade
            for z, q in ((z1 - 1, 1), (z2 + 1, -1)):
                k.put(c, x, g + h - 1, z, S("minecraft:stripped_acacia_log", axis="z"))

    def arch(x, y, z, axis="x", glass="minecraft:light_blue_stained_glass"):
        for a, hh in ((-1, 2), (0, 3), (1, 2)):
            for v in range(hh):
                k.put(c, x + (a if axis == "x" else 0), y + v, z + (a if axis == "z" else 0), glass)

    # Laboratory with two domes.
    block(8, 8, 26, 18, 6)
    for x in (12, 22):
        cylinder(c, x, g + 6, g + 6, 13, 4.2, PLAIN, AIR)
        disc(c, x, g + 6, 13, 3.2, AIR)
        dome(c, x, g + 7, 13, 4.2, 4, BLUE, BLUE, 8, AIR), k.put(c, x, g + 12, 13, "minecraft:waxed_copper_block"), k.put(c, x, g + 13, 13, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        k.fill(c, x, g + 9, 13, x, g + 10, 13, chain()), k.put(c, x, g + 8, 13, S("minecraft:lantern", hanging=True, waterlogged=False))
    k.fill(c, 17, g + 1, 9, 17, g + 5, 17, SAND), k.fill(c, 17, g + 1, 12, 17, g + 3, 14, AIR), k.put(c, 17, g + 4, 13, AIR)
    for x in (11, 21):
        arch(x, g + 2, 18)
    for x in (12, 22):
        arch(x, g + 2, 8)
    arch(8, g + 2, 13, "z")
    k.fill(c, 15, g + 1, 18, 17, g + 4, 18, AIR), k.fill(c, 14, g + 1, 19, 14, g + 5, 19, TILE), k.fill(c, 18, g + 1, 19, 18, g + 5, 19, TILE), k.fill(c, 14, g + 5, 19, 18, g + 5, 19, TILE)
    k.fill(c, 17, g + 1, 16, 17, g + 5, 17, AIR), k.fill(c, 15, g + 4, 18, 17, g + 4, 18, SAND)
    for x in range(9, 17):                       # water bench: samples, pumps, terminal
        if x in (9, 10, 11, 13, 14, 15):
            k.put(c, x, g + 1, 9, k.slab("minecraft:smooth_sandstone_slab", "top") if x % 2 else CUT)
    eq(c, 10, g + 2, 9, "computercraft:computer_normal", facing="south", state="off"), eq(c, 14, g + 2, 9, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, 9, g + 2, 9, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)), k.put(c, 15, g + 2, 9, S("minecraft:decorated_pot", facing="south", cracked=False, waterlogged=False))
    for z in (11, 12, 15):
        k.put(c, 9, g + 1, z, S("minecraft:water_cauldron", level=1 + z % 3))
    for x in range(11, 14):
        for z in (12, 13):
            k.put(c, x, g + 1, z, k.slab("minecraft:acacia_slab", "top"))
    k.put(c, 12, g + 2, 12, st("supplementaries:globe", facing="south")), k.put(c, 11, g + 2, 13, S("cluttered:book_open", facing="north", waterlogged=False))
    chest(c, 9, g + 1, 17, "p19_desert_oasis", "east"), k.fill(c, 10, g + 1, 17, 12, g + 1, 17, "minecraft:bookshelf")
    vessel(c, 23, g + 1, 9, 2, 3), k.put(c, 22, g + 1, 9, st("create:fluid_pipe", east=True, west=True)), eq(c, 21, g + 1, 9, "create:mechanical_pump", facing="east"), k.put(c, 20, g + 1, 9, st("create:fluid_pipe", east=True, west=True, north=False, south=False, up=False, down=False))
    k.put(c, 19, g + 1, 9, S("minecraft:barrel", facing="up", open=False))
    for x in range(20, 25):                      # planting table under the second dome
        k.put(c, x, g + 1, 13, "minecraft:mud_bricks"), k.put(c, x, g + 2, 13, rng.choice(["minecraft:potted_cactus", "minecraft:potted_fern", "minecraft:potted_dead_bush", "minecraft:potted_acacia_sapling"]))
    k.put(c, 25, g + 1, 17, "minecraft:composter"), k.put(c, 24, g + 1, 17, S("minecraft:barrel", facing="up", open=False)), k.put(c, 19, g + 1, 17, "minecraft:crafting_table")
    # Wind tower over a cistern: four-way louvres, ribs, vane; a duct of air down to the water.
    tx, tz = 34, 12
    k.fill(c, tx - 5, g, tz - 5, tx + 5, g, tz + 5, CUT)
    block(tx - 5, tz - 5, tx + 5, tz + 5, 6)
    k.fill(c, tx - 3, g - 2, tz - 3, tx + 3, g, tz + 3, "minecraft:sandstone"), k.fill(c, tx - 2, g - 1, tz - 2, tx + 2, g, tz + 2, WATER)
    H = g + 23
    for y in range(g + 6, H + 1):
        for x in range(tx - 3, tx + 4):
            for z in range(tz - 3, tz + 4):
                ax, bz = abs(x - tx), abs(z - tz)
                e = max(ax, bz) == 3
                corner = ax == 3 and bz == 3
                vent = H - 8 < y < H and e and not corner and min(ax, bz) % 2 == 0
                k.put(c, x, y, z, AIR if not e and (ax or bz) and y < H else AIR if vent else MUD if corner else BLUE if e and y in (H - 8, H) else SAND if e else CUT)
        if y < H - 8 and y % 4 == 1:
            for s in (-1, 1):
                k.put(c, tx + s * 4, y, tz, S("minecraft:stripped_acacia_log", axis="x")), k.put(c, tx, y, tz + s * 4, S("minecraft:stripped_acacia_log", axis="z"))
    k.fill(c, tx - 2, H - 7, tz, tx + 2, H - 1, tz, SAND), k.fill(c, tx, H - 7, tz - 2, tx, H - 1, tz + 2, SAND)
    k.fill(c, tx, g + 6, tz, tx, H - 8, tz, AIR)
    k.fill(c, tx - 4, H + 1, tz - 4, tx + 4, H + 1, tz + 4, k.slab("minecraft:smooth_sandstone_slab")), k.fill(c, tx - 2, H + 1, tz - 2, tx + 2, H + 1, tz + 2, SAND), k.fill(c, tx - 1, H + 2, tz - 1, tx + 1, H + 2, tz + 1, k.slab("minecraft:smooth_sandstone_slab"))
    k.put(c, tx, H + 2, tz, BARS), k.put(c, tx, H + 3, tz, st("supplementaries:wind_vane", wind_strength="0", waterlogged=False))
    k.fill(c, tx - 1, g + 1, tz + 5, tx + 1, g + 3, tz + 5, AIR), k.put(c, tx, g + 4, tz + 5, AIR)
    k.fill(c, tx - 5, g + 1, 11, tx - 5, g + 3, 13, AIR), k.fill(c, 27, g, 11, 28, g, 13, CUT)
    for x, z in ((tx - 2, tz + 6), (tx + 2, tz + 6)):
        k.fill(c, x, g + 1, z, x, g + 4, z, TILE)
    for x, z, f in ((tx - 4, tz - 4, "south"), (tx + 4, tz - 4, "south"), (tx + 4, tz + 4, "north")):
        k.put(c, x, g + 1, z, S("minecraft:decorated_pot", facing=f, cracked=False, waterlogged=False))
    for z in (-2, 0, 2):
        k.put(c, tx + 4, g + 1, tz + z, k.stair("minecraft:acacia_stairs", "east"))
    for dx, dz in ((-4, 0), (0, -4), (4, 0)):
        k.put(c, tx + dx, g + 5, tz + dz, STRIP)
    for dz in (-3, 3):
        k.put(c, tx + 4, g + 1, tz + dz, "minecraft:potted_fern")
    for z in range(tz + 3, 28):                  # runnel to the lagoon, crossed by slabs
        if lag(tx, z) < 7:
            break
        for x in (tx - 1, tx + 1):
            k.put(c, x, g, z, CUT)
        k.put(c, tx, g - 1, z, "minecraft:sandstone"), k.put(c, tx, g, z, WATER if z not in (17, 21) else S("minecraft:smooth_sandstone_slab", type="top", waterlogged=True))
    # Lodging east, shaded gallery to the garden.
    block(44, 7, 56, 18, 5)
    k.fill(c, 50, g + 1, 8, 50, g + 4, 17, SAND), opening(c, 47, g + 1, 18, "minecraft:acacia_door", "north"), opening(c, 50, g + 1, 13, "minecraft:acacia_door", "east")
    room(c, 45, 8, 49, 17, g + 1, 4, "kitchen", STRIP, [(47, 18), (50, 13)], 3, "acacia", "cyan", loot="p19_desert_oasis")
    room(c, 51, 8, 55, 17, g + 1, 4, "dorm", STRIP, [(50, 13)], 4, "acacia", "cyan")
    arch(53, g + 2, 18), arch(47, g + 2, 7), arch(53, g + 2, 7), arch(56, g + 2, 12, "z")
    for x in range(43, 58):
        k.put(c, x, g + 5, 21, S("minecraft:stripped_acacia_log", axis="x"))
        for z in range(19, 23):
            k.put(c, x, g + 5 if z != 21 else g + 6, z, k.slab("minecraft:acacia_slab")) if (x + z) % 2 == 0 else None
        if x % 4 == 1 and (x, g, 21) in c.blocks:
            k.fill(c, x, g + 1, 21, x, g + 4, 21, S("minecraft:stripped_acacia_log", axis="y"))
    flight(c, 57, g + 1, 17, "north", 5, "minecraft:smooth_sandstone_stairs", 1, None, SAND), k.fill(c, 56, g + 6, 12, 56, g + 7, 12, AIR), k.put(c, 57, g + 5, 12, SAND), k.fill(c, 57, g + 1, 12, 57, g + 4, 12, SAND)
    for x, z in ((52, 9), (54, 9), (52, 12), (54, 12)):
        k.put(c, x, g + 6, z, STEEL), eq(c, x, g + 7, z, "extended_industrialization:lv_solar_panel")
    # Caravan yard: striped tents, hitching rail, trough, fire ring.
    def tent(x0, z0, w, d, a, b):
        for z in range(z0, z0 + d):
            for i in range(w // 2 + 1):
                for x in (x0 + i, x0 + w - 1 - i):
                    k.put(c, x, g + 1 + i, z, a if z % 2 else b)
                    if z == z0 and i:
                        k.fill(c, x, g + 1, z, x, g + i, z, b)
        k.fill(c, x0 + 1, g, z0 + 1, x0 + w - 2, g, z0 + d - 1, WOOD)
        k.put(c, x0 + w // 2, g + 1, z0 + 1, S("minecraft:barrel", facing="up", open=False))
        for x in (x0 + 2, x0 + w - 3):
            k.put(c, x, g + 1, z0 + 2, st("minecraft:" + ("cyan" if "cyan" in a else "orange") + "_bed", facing="north", part="head", occupied=False)), k.put(c, x, g + 1, z0 + 3, st("minecraft:" + ("cyan" if "cyan" in a else "orange") + "_bed", facing="north", part="foot", occupied=False))
    tent(5, 26, 7, 6, "minecraft:cyan_wool", "minecraft:white_wool"), tent(5, 38, 7, 6, "minecraft:orange_wool", "minecraft:white_wool")
    k.put(c, 11, g + 1, 35, S("minecraft:campfire", facing="south", lit=False, signal_fire=False, waterlogged=False))
    for x, z, f in ((9, 35, "west"), (13, 35, "east")):
        k.put(c, x, g + 1, z, S("minecraft:stripped_acacia_log", axis="z"))
    for z in range(42, 48):
        if (20, g, z) in c.blocks:
            k.put(c, 20, g + 1, z, "minecraft:acacia_fence")
    for x in (22, 23, 24):
        k.put(c, x, g + 1, 46, S("minecraft:water_cauldron", level=3))
    k.put(c, 22, g + 1, 43, S("minecraft:hay_block", axis="x")), k.put(c, 23, g + 1, 43, S("minecraft:hay_block", axis="x")), k.put(c, 22, g + 2, 43, S("minecraft:hay_block", axis="z"))
    # Test well: tripod, string of rods, core boxes.
    wx, wz = 50, 43
    disc(c, wx, g, wz, 3, CUT), k.fill(c, wx, g - 3, wz, wx, g, wz, "minecraft:cauldron")
    for dx, dz in ((-4, 2), (4, 2), (0, -4)):
        line(c, (wx + dx, g + 1, wz + dz), (wx, g + 10, wz), S("minecraft:stripped_acacia_log", axis="y"))
    k.fill(c, wx, g + 1, wz, wx, g + 9, wz, chain()), k.put(c, wx, g + 10, wz, STEEL), k.put(c, wx, g + 1, wz, BARS)
    for x in range(51, 57):                      # lean-to with the pumping test set
        for z in range(35, 39):
            k.put(c, x, g + 4, z, k.slab("minecraft:acacia_slab", "top" if z < 37 else "bottom"))
        if x in (51, 56):
            k.fill(c, x, g + 1, 35, x, g + 3, 35, "minecraft:acacia_fence"), k.fill(c, x, g + 1, 38, x, g + 3, 38, "minecraft:acacia_fence")
    k.fill(c, 51, g, 35, 56, g, 38, CUT), k.fill(c, 52, g + 1, 35, 55, g + 3, 35, SAND)
    for v in (1, 2):
        eq(c, 55, g + v, 36, "create:fluid_tank")
    eq(c, 54, g + 1, 36, "create:mechanical_pump", facing="east"), k.put(c, 53, g + 1, 36, st("create:fluid_pipe", east=True, west=True, north=False, south=False, up=False, down=False))
    k.put(c, 52, g + 1, 36, S("minecraft:water_cauldron", level=2)), k.put(c, 53, g + 3, 37, S("minecraft:lantern", hanging=True, waterlogged=False)), k.put(c, 53, g + 4, 37, k.slab("minecraft:acacia_slab", "top"))
    for x, y, z in ((45, 1, 46), (46, 1, 46), (45, 2, 46), (55, 1, 42)):
        k.put(c, x, g + y, z, S("minecraft:barrel", facing="east", open=False))
    # Planting: palms on the shore, reeds, lilies, kitchen garden in beds.
    for x, z, h in ((21, 28, 8), (24, 38, 7), (33, 43, 9), (43, 39, 7), (45, 28, 8), (27, 25, 6), (38, 25, 7), (40, 43, 6)):
        if k.get(c, x, g, z) in ("minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:sand") and k.is_air(c, x, g + 1, z):
            k.tree(c, x, g + 1, z, "palm", rng, h)
    for x in range(63):
        for z in range(55):
            if not k.is_air(c, x, g + 1, z):
                continue
            s = k.get(c, x, g, z)
            if s == "minecraft:grass_block":
                near = any(k.get(c, x + a, g, z + b) == "minecraft:water" for a, b in VEC.values())
                if near and noise(47, x, z, 3) > .6:
                    for v in range(rng.randint(2, 3)):
                        k.put(c, x, g + 1 + v, z, S("minecraft:sugar_cane", age=0))
                elif rng.random() < .3:
                    k.put(c, x, g + 1, z, rng.choice(["minecraft:short_grass", "minecraft:fern", "minecraft:short_grass", "minecraft:allium", "minecraft:orange_tulip", "minecraft:azure_bluet"]))
            elif s == "minecraft:water" and lag(x, z) < 6 and rng.random() < .07:
                k.put(c, x, g + 1, z, "minecraft:lily_pad")
            elif s == "minecraft:sand" and rng.random() < .025:
                k.put(c, x, g + 1, z, "minecraft:dead_bush")
    for x, z in ((18, 24), (30, 23), (41, 23)):
        k.street_lamp(c, x, g, z, lit=False) if k.is_air(c, x, g + 1, z) else None
    k.bench(c, 28, g + 1, 23, "south", 2, "acacia") if k.is_air(c, 28, g + 1, 23) else None
    tidy(c)
    return c
