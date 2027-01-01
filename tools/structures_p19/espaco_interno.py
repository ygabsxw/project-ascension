"""Mundos do sistema interno e Glacio: casa-forte em Vênus, usina rastejante em Mercúrio e estação no gelo."""
from structures_p19.cidade_kit import *
from structures_p19.espaco_kit import (ALU, ALUSCAF, BLUE, CEIL, DARK, FOIL, IRON, PANEL, PLATE, WHITE, Hull, airlock, bunk, console, crater,
                                       crops, dish, hang, lattice, mast, ogive, pipe, rack, rover, sphere_tank, trim)
from structures_p19.espaco_kit import boulder as rock
from structures_p19.espaco_kit import room as pod

DOOR = "mcwdoors:metal_windowed_door"


def partition(c, cells, y1, y2, state, door=None, facing="north", block=DOOR):
    """Antepara só onde há ar, com porta em door=(x, z) e pés em y1."""
    for x, z in cells:
        for y in range(y1, y2 + 1):
            k.put(c, x, y, z, state, keep=True)
    if door:
        x, z = door
        dx, dz = VEC[facing]
        k.door(c, x, y1, z, block, facing)
        for s in (-1, 1):
            for v in (y1, y1 + 1):
                k.put(c, x + s * dx, v, z + s * dz, AIR)
                k.protect(c, (x + s * dx, v, z + s * dz))


# ----------------------------------------------------------------------------- Vênus

VSAND, VSTONE, VBRICK = "ad_astra:venus_sand", "ad_astra:venus_stone", "ad_astra:venus_stone_bricks"
CAL, CALP = "ad_astra:calorite_plating", S("ad_astra:calorite_pillar", axis="y")
VH, VP = "p19_space_venus_quarters", "p19_space_venus_works"
VG, VF = 14, 8


def funnel(c, land, cx, cz, top, r):
    """Coletor de névoa ácida: funil de cobre sobre coluna de calorita, com três escoras."""
    b = land.top(cx, cz)
    disc(c, cx, b, cz, 2.6, VBRICK), disc(c, cx, b + 1, cz, 1.8, VBRICK)
    k.fill(c, cx, b + 1, cz, cx, top, cz, CALP)
    for y in range(b + 2, top - 7):
        disc(c, cx, y, cz, 1, CAL if y % 6 == 0 else "minecraft:waxed_cut_copper" if y % 6 == 3 else "minecraft:waxed_exposed_copper", .5)
    for i in range(8):
        rr, nx = 1 + (r - 1) * (i / 7) ** .8, 1 + (r - 1) * (min(7, i + 1) / 7) ** .8
        disc(c, cx, top - 7 + i, cz, nx if i < 7 else rr, "minecraft:waxed_weathered_copper" if i in (3, 7) else "minecraft:waxed_oxidized_copper", rr - 1.1 if i else -1)
    disc(c, cx, top + 1, cz, r, "minecraft:iron_bars", r - .8)
    for a in range(3):
        t = a * math.tau / 3 + cx
        x, z = round(cx + 4.4 * math.cos(t)), round(cz + 4.4 * math.sin(t))
        y0 = land.top(x, z)
        k.fill(c, x, max(1, y0 - 2), z, x, y0 + 1, z, VBRICK)
        strut(c, (x, y0 + 1, z), (cx, min(top - 9, y0 + 11), cz), STEEL, True)


def ribs(c, cx, cy, cz, rx, ry, n, y1, state, skip=lambda x, z: False):
    """Nervuras externas de um domo, contínuas da base ao topo."""
    for a in range(n):
        t = a * math.tau / n + math.pi / n
        last = None
        for y in range(y1, cy + ry + 2):
            q = 1 - ((y - cy) / (ry + 1.1)) ** 2
            r = (rx + 1.1) * math.sqrt(max(0, q))
            for d in range(round(r), round(last if last is not None else r) + 1):
                x, z = round(cx + d * math.cos(t)), round(cz + d * math.sin(t))
                if not skip(x, z):
                    k.put(c, x, y, z, state)
            last = r


@natural("p19_space_venus_vault", title="Casa-forte de Vênus", category="espaço", function="Abrigo de pressão e coleta de ácido da névoa", era=8, organization="Aurora Space Agency",
         dimension="ad_astra:venus", biomes=["ad_astra:venus_wastelands", "ad_astra:infernal_venus_barrens"], placement=place("land", VG, 96, 1, 44), validation="visual",
         floors=[("Domos enterrados", VF, VF + 6, VF + 3), ("Superfície e coletores", VG, VG + 6, VG + 3)],
         loot={VH: table((3, [("bread", 4), ("cooked_beef", 3), ("paper", 3), ("glass_bottle", 3), "clock"]), (1, [("ad_astra:gas_tank", 2), ("golden_carrot", 3), "spyglass"])),
               VP: table((3, [("ad_astra:steel_plate", 3), ("copper_ingot", 5), ("ad_astra:steel_rod", 3), ("minecraft:gunpowder", 4)]), (2, [("ad_astra:raw_calorite", 1), ("mekanism:ingot_osmium", 3), ("ad_astra:steel_nugget", 5)]))},
         manual=["Os domos ficam enterrados: desça a rampa ao sul e passe pela eclusa.", "Traje térmico completo é obrigatório. O casco não retém ar sem distribuidor alimentado.", "Os funis de névoa são construção e não produzem ácido."],
         recovery="Máquinas vazias com picareta. Funis e nervuras são da estrutura.", compatibility="Ad Astra + Mekanism + Create")
def venus_vault():
    rng = random.Random(9101)
    c = canvas(64, 44, 62)
    G, F = VG, VF
    land = Land(c, G, 311, [(2, 6, 61, 70, 16), (8, 2, 52, 40, 14)], lambda x, z: 6 * noise(5, x, z, 9) - 2.2, [(28, 44, 38, 58, G, 4), (25, 23, 41, 39, G - 1, 6), (9, 14, 21, 26, G - 1, 6), (44, 12, 56, 24, G - 1, 6)],
                mix(12, (VSTONE, .74), ("ad_astra:venus_cobblestone", .8), VSAND), "ad_astra:venus_sandstone", VSTONE, amp=8, clear=10)
    H = Hull(c)
    domes = [(33, 31, 12, 12), (15, 20, 9, 11), (50, 18, 8, 9)]
    for x, z, r, h in domes:
        H.ball(x, F, z, r, h, r, ymin=F - 1)
    H.box(20, F - 1, 23, 27, F + 5, 27).box(39, F - 1, 20, 46, F + 5, 24)
    H.shell(lambda x, y, z: VBRICK if y <= G - 2 else "minecraft:smooth_quartz" if (x + z) % 7 == 0 or y == G + 1 else "minecraft:calcite")
    H.deck(F, "minecraft:polished_andesite")
    for x, z, r, h in domes:  # armour ribs, crown vent and amber skylights
        ribs(c, x, F, z, r, h, 8 if r > 8 else 6, G - 3, CAL)
        disc(c, x, F + h + 1, z, 2.4, CAL), disc(c, x, F + h + 2, z, 1.2, STEEL)
        for a in range(8 if r > 8 else 6):
            t = a * math.tau / (8 if r > 8 else 6)
            for y in (F + h - 2, F + h - 1):
                d = r * math.sqrt(max(0, 1 - ((y - F) / (h + .35)) ** 2))
                for q in (0, -1):
                    p = (round(x + (d + q) * math.cos(t)), y, round(z + (d + q) * math.sin(t)))
                    if p in H.skin:
                        k.put(c, *p, "minecraft:orange_stained_glass")
    # South ramp and airlock.
    k.fill(c, 31, F + 1, 44, 35, G + 8, 54, AIR), k.fill(c, 31, F, 44, 35, F, 54, VBRICK)
    for z in range(44, 55):
        for x in (30, 36):
            k.fill(c, x, F, z, x, max(land.top(x, z), G) + 1, z, VBRICK), k.put(c, x, max(land.top(x, z), G) + 2, z, k.slab("ad_astra:venus_stone_brick_slab"))
    airlock(c, 33, F + 1, 43, "south", 4, 2, 3, WHITE, PLATE, None, BLUE)
    for i in range(6):
        for x in range(31, 36):
            k.fill(c, x, F, 49 + i, x, F + i, 49 + i, VBRICK), k.put(c, x, F + 1 + i, 49 + i, k.stair("ad_astra:venus_stone_brick_stairs", "south"))
    for x in range(30, 37):  # portal lintel
        k.put(c, x, G + 1, 47, CAL), k.put(c, x, G + 2, 47, CAL if x % 2 else STEEL)
    # Main dome: heat exchanger in the middle, two pods to the south, open laboratory to the north.
    for y in range(F + 1, F + 12):
        disc(c, 33, y, 31, .9, "minecraft:waxed_cut_copper" if y % 3 else CAL)
    for y in range(F + 3, F + 9, 3):
        for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            k.put(c, 33 + a, y, 31 + b, "create:industrial_iron_block")
    for x1, x2, d, kind, col in ((24, 31, 31, "dorm", "orange"), (35, 42, 35, "control", "cyan")):
        ringp = [(x, z) for x in range(x1, x2 + 1) for z in range(33, 41) if x in (x1, x2) or z in (33, 40)]
        partition(c, ringp, F + 1, F + 4, PANEL, (d, 37), "west" if d == 31 else "east")
        for x in range(x1, x2 + 1):
            for z in range(33, 41):
                k.put(c, x, F + 5, z, k.slab("ad_astra:iron_plating_slab"), keep=True)
        pod(c, kind, x1 + 1, 34, x2 - 1, 39, F + 1, 4, [(d, 37)], rng, col)
        for z in (35, 36):
            k.put(c, d, F + 2, z, "minecraft:glass_pane")
    chest(c, 28, F + 1, 34, VH, "south")
    for x in range(28, 39):  # laboratory arc
        z = 31 - round(math.sqrt(max(0, 9.6 ** 2 - (x - 33) ** 2)))
        if x not in (33,):
            k.put(c, x, F + 1, z, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single"), keep=True)
            if x % 3 == 0:
                k.put(c, x, F + 2, z, S("refurbished_furniture:computer", facing="south", powered=False), keep=True)
            elif x % 3 == 1:
                k.put(c, x, F + 2, z, S("cluttered:assorted_glass_jars", facing="south", waterlogged=False), keep=True)
    for x, z in ((29, 25), (37, 25), (33, 24)):
        k.put(c, x, F + 1, z, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    k.fill(c, 41, F + 1, 28, 43, F + 1, 28, S("mcwfurnitures:birch_counter", facing="south")), k.put(c, 43, F + 2, 28, S("minecraft:smoker", facing="south", lit=False), keep=True)
    hang(c, 25, 23, 41, 30, F + 1, CEIL, 5)
    # Acid works: two settling tanks, separator, vault of flasks.
    partition(c, [(23, z) for z in range(22, 29)], F + 1, F + 5, PANEL, (23, 25), "east")
    for z in (15, 23):
        stack(c, 11, z, F + 1, F + 4, 1.8, 1.8, "minecraft:waxed_oxidized_copper", CAL, 3, bottom=STEEL), disc(c, 11, F + 5, z, 1.8, STEEL)
        k.put(c, 11, F + 3, z + 2, "minecraft:lime_stained_glass"), k.put(c, 13, F + 3, z, "minecraft:lime_stained_glass")
    eq(c, 16, F + 1, 13, "mekanism:electrolytic_separator", facing="south"), eq(c, 18, F + 1, 13, "mekanism:basic_fluid_tank"), eq(c, 14, F + 1, 13, "mekanism:electric_pump", facing="south")
    eq(c, 20, F + 1, 16, "ad_astra:etrionic_blast_furnace", facing="west")
    for z in (18, 20, 22):
        k.put(c, 15, F + 1, z, S("mcwfurnitures:birch_modern_desk", facing="east", connection="single")), k.put(c, 15, F + 2, z, S("cluttered:assorted_glass_jars", facing="east", waterlogged=False))
    chest(c, 17, F + 1, 26, VP, "north")
    pipe(c, [(11, F + 6, 15), (11, F + 6, 23)])
    hang(c, 12, 14, 20, 26, F + 1, CEIL, 5)
    # Power and air dome.
    partition(c, [(43, z) for z in range(20, 25)], F + 1, F + 5, PANEL, (43, 22), "east")
    for z in (13, 15, 17):
        rack(c, 55, F + 1, z, "west")
    eq(c, 50, F + 1, 12, "ad_astra:oxygen_distributor"), eq(c, 48, F + 1, 12, "ad_astra:energizer"), eq(c, 52, F + 1, 12, "ad_astra:oxygen_loader", facing="south"), eq(c, 46, F + 1, 14, "ad_astra:water_pump", facing="east")
    k.fill(c, 49, F + 1, 18, 51, F + 2, 19, STEEL), k.fill(c, 49, F + 3, 18, 51, F + 3, 19, "factory_blocks:fan")
    for x in (49, 51):
        k.fill(c, x, F + 4, 18, x, F + 6, 18, STEEL)
    k.put(c, 53, F + 1, 22, BARREL), k.put(c, 52, F + 1, 23, BARREL)
    hang(c, 46, 14, 54, 22, F + 1, CEIL, 4)
    # Fog collectors, manifold and acid sphere.
    for x, z, top, r in ((9, 40, G + 24, 6), (21, 49, G + 17, 5), (32, 10, G + 20, 5)):
        funnel(c, land, x, z, top, r)
    def main(*pts):
        for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
            n = max(abs(x2 - x1), abs(z2 - z1))
            for i in range(n + 1):
                x, z = round(x1 + (x2 - x1) * i / n), round(z1 + (z2 - z1) * i / n)
                y = max(land.top(x, z), G) + 1
                k.put(c, x, y, z, "minecraft:waxed_oxidized_copper", keep=True), k.put(c, x, y - 1, z, VBRICK if i % 4 == 0 else VSTONE)
    main((9, 38), (9, 29), (12, 28)), main((21, 47), (21, 30), (18, 29)), main((30, 10), (24, 12), (23, 14))
    sphere_tank(c, 51, 40, land.top(51, 40), 4, 3, "minecraft:calcite", CAL)
    main((50, 34), (46, 28), (43, 26))
    rover(c, 43, max(land.top(43, 52), G) + 1, 52, "west", CAL)
    for x, z, r in ((55, 30, 2), (6, 14, 2), (44, 8, 1), (56, 50, 2), (12, 54, 1)):
        rock(c, x, land.top(x, z), z, r, [VSTONE, "ad_astra:venus_cobblestone"], rng)
    for x, z in ((29, 56), (37, 56)):
        mast(c, x, land.top(x, z) + 1, z, 5, IRON, "minecraft:orange_stained_glass")
    return trim(c)


# ----------------------------------------------------------------------------- Mercúrio

MS, MB, MC = "ad_astra:mercury_stone", "ad_astra:mercury_stone_bricks", "ad_astra:mercury_cobblestone"
MH, MW = "p19_space_mercury_cabin", "p19_space_mercury_deck"
MG = 5


@natural("p19_space_mercury_crawler", title="Usina Terminador", category="espaço", function="Usina solar rastejante que segue a linha do amanhecer", era=8, organization="Aurora Space Agency",
         dimension="ad_astra:mercury", biomes=["ad_astra:mercury_deltas"], placement=place("land", MG, 96, 1, 44), validation="visual",
         floors=[("Esteiras e trilho", MG, MG + 6, MG + 3), ("Convés e habitáculo", MG + 9, MG + 17, MG + 14)],
         loot={MH: table((3, [("bread", 4), ("dried_kelp", 4), ("paper", 3), ("cooked_chicken", 3), "clock"]), (1, [("ad_astra:gas_tank", 2), "spyglass", ("golden_carrot", 2)])),
               MW: table((3, [("ad_astra:steel_plate", 3), ("immersiveengineering:wire_copper", 4), ("iron_ingot", 4), ("quartz", 5)]), (1, [("ad_astra:desh_plate", 2), ("mekanism:ingot_osmium", 3)]))},
         manual=["A usina está parada: esteiras, espelhos e tubo receptor são construção.", "Suba pela escada ao sul e entre pela eclusa a oeste do habitáculo.", "De dia o calor exige traje. Os consoles não têm energia."],
         recovery="Máquinas vazias com picareta. Espelhos e esteiras são da estrutura.", compatibility="Ad Astra + Immersive Engineering + Mekanism")
def mercury_crawler():
    rng = random.Random(9102)
    c = canvas(66, 40, 54)
    G, D = MG, MG + 9
    land = Land(c, G, 321, [(-8, 8, 73, 44, 14), (10, 3, 50, 51, 15)], lambda x, z: 4 * noise(6, x, z, 8) - 1.4, [(0, 13, 65, 37, G, 5), (14, 38, 22, 50, G, 3)],
                mix(13, (MC, .72), MS), MS, MS, amp=8, clear=8)
    crater(c, 47, 45, G, 5, 2, MS, MS)
    # Endless guideway: stone sleepers and steel plates, half buried at both ends.
    for x in range(0, 66):
        for zc in (17, 33):
            for z in range(zc - 3, zc + 4):
                if (x, z) in land.h:
                    k.put(c, x, G, z, MB if (x // 2) % 3 or abs(z - zc) == 3 else "minecraft:polished_deepslate")
                    if abs(z - zc) == 1 or z == zc:
                        k.put(c, x, G + 1, z, k.slab("immersiveengineering:slab_sheetmetal_steel"), keep=True)
    # Four tread bogies with visible wheels.
    for x1, x2 in ((11, 23), (41, 53)):
        for zc in (17, 33):
            for x in range(x1, x2 + 1):
                for y in range(5):
                    q = max(x1 + 2 - x, 0, x - (x2 - 2))
                    d = math.hypot(q, y - 2)
                    if d > 2.4:
                        continue
                    edge = d > 1.5
                    for z in range(zc - 2, zc + 3):
                        side = abs(z - zc) == 2
                        if edge:
                            k.put(c, x, G + 2 + y, z, "minecraft:black_concrete" if (x + y) % 2 else "minecraft:polished_deepslate")
                        else:
                            k.put(c, x, G + 2 + y, z, ("create:industrial_iron_block" if (x - x1) % 3 == 2 and y == 2 else STEEL) if side else DARK)
            m = (x1 + x2) // 2
            k.fill(c, m - 2, G + 6, zc - 1, m + 2, D - 1, zc + 1, STEEL)
            for x in (m - 2, m + 2):
                k.fill(c, x, G + 7, zc - 1, x, D - 2, zc + 1, "factory_blocks:hazard")
            for s in (-1, 1):
                strut(c, (m + s * 3, G + 7, zc), (m + s * 6, D - 1, zc), STEEL)
    # Chassis: deck over crossed girders.
    deck = rect(8, 13, 56, 38, 3)
    for x, z in deck:
        rim = any((x + a, z + b) not in deck for a, b in N8)
        k.put(c, x, D, z, DARK if rim else GRATE if 23 <= z <= 24 else PLATE if (x + z) % 9 else PANEL)
        if rim or x % 8 == 0 or z in (17, 33):
            k.put(c, x, D - 1, z, STEEL)
        if rim and not (17 <= x <= 18 and z == 38):
            k.put(c, x, D + 1, z, GUARD)
    # Parabolic trough in three lengths, tipped to the horizon, with the receiver pipe at the focus.
    a = math.radians(33)
    az, ay, tz, ty = -math.sin(a), math.cos(a), math.cos(a), math.sin(a)
    z0, y0 = 18, D + 4
    P = lambda u, w=0: (round(z0 + u * tz + (u * u / 26 + w) * az), round(y0 + u * ty + (u * u / 26 + w) * ay))  # noqa: E731
    for s1 in (9, 25, 41):
        for x in range(s1, s1 + 15):
            for i in range(-42, 43):
                u = i / 4
                z, y = P(u, -1)
                k.put(c, x, y, z, STEEL if (x - s1) % 7 == 0 else ALU)
            for i in range(-42, 43):
                z, y = P(i / 4)
                k.put(c, x, y, z, "minecraft:smooth_quartz" if abs(i) >= 40 or x in (s1, s1 + 14) else "minecraft:light_blue_stained_glass" if (x + i // 6) % 9 == 0 else "immersiveengineering:sheetmetal_silver")
        for x in (s1, s1 + 7, s1 + 14):
            for u in (-6, 0, 6):
                z, y = P(u, -2)
                k.fill(c, x, D + 1, z, x, y, z, STEEL)
            (z1, y1), (z2, y2) = P(0, 1), P(0, 7)
            strut(c, (x, y1, z1), (x, y2, z2), ALUSCAF)
    z2, y2 = P(0, 7)
    for x in range(8, 57):
        k.put(c, x, y2, z2, "minecraft:orange_stained_glass" if x % 8 else "minecraft:waxed_copper_block"), k.put(c, x, y2 - 1, z2, "minecraft:waxed_cut_copper")
    k.fill(c, 57, D + 1, z2, 57, y2, z2, "minecraft:waxed_cut_copper"), k.fill(c, 56, D, z2, 57, D, z2, DARK)
    # Pressurised cabin: foil-wrapped cylinder on saddles.
    zc, yc = 31, D + 6
    H = Hull(c).tube("x", 20, 46, yc, zc, 5).tube("x", 19, 17, yc, zc, 5, curve=lambda t: 1 - .28 * t).tube("x", 47, 49, yc, zc, 5, curve=lambda t: 1 - .3 * t)
    H.shell(lambda x, y, z: DARK if x in (20, 27, 34, 41, 46) else FOIL if y > yc + 2 or y < yc - 2 else WHITE)
    H.deck(yc - 3, PLATE)
    H.glaze(lambda x, y, z: z > zc + 3 and y in (yc, yc + 1) and x % 7 not in (6, 0) and 20 < x < 46, "minecraft:light_blue_stained_glass")
    for x in (22, 30, 38, 45):
        for z in range(zc - 3, zc + 4):
            k.fill(c, x, D + 1, z, x, D + (3 if abs(z - zc) == 3 else 1), z, STEEL, keep=True)
    f = yc - 2
    for x, col in ((27, 0), (34, 0), (41, 0)):
        partition(c, [(x, z) for z in range(zc - 5, zc + 6)], f, yc + 4, PANEL, (x, zc), "west")
    k.fill(c, 17, f, zc - 1, 17, f + 2, zc + 1, WHITE)
    airlock(c, 17, f, zc, "west", 4, 2, 3, WHITE, PLATE, None, BLUE)
    k.fill(c, 13, D + 1, zc - 2, 16, f - 2, zc + 2, STEEL)
    # minecraft:delta roda depois da construção e troca piso fechado por lava; só estes 4 do caminho são fechados, e ele não toca o tijolo do Nether.
    for x in (14, 15, 16, 18):
        k.put(c, x, f - 1, zc, "minecraft:nether_bricks")
    for i in range(f - D - 1):
        for z in range(zc - 1, zc + 2):
            k.fill(c, 12 - i, D + 1, z, 12 - i, f - 2 - i, z, STEEL), k.put(c, 12 - i, f - 1 - i, z, k.stair("minecraft:polished_deepslate_stairs", "east"))
    pod(c, "locker", 19, zc - 3, 26, zc + 3, f, 4, [(17, zc), (27, zc)], rng, "orange")
    console(c, 30, f, zc + 3, "north", 5), console(c, 30, f, zc - 3, "south", 3)
    for z in (zc - 2, zc + 2):
        k.put(c, 30, f, z, S("refurbished_furniture:birch_chair", facing="south" if z > zc else "north", tucked=False))
    eq(c, 33, f, zc - 3, "ad_astra:oxygen_distributor"), rack(c, 28, f, zc - 3, "south")
    pod(c, "kitchen", 35, zc - 3, 40, zc + 3, f, 4, [(34, zc), (41, zc)], rng, "orange")
    for x, z in ((43, zc - 3), (45, zc - 3), (43, zc + 3), (45, zc + 3)):
        bunk(c, x, f, z, "south" if z < zc else "north", "orange")
    chest(c, 47, f, zc, MH, "west")
    hang(c, 21, zc - 1, 46, zc + 1, f, CEIL, 5)
    # Estas chapas ficam em cima das luminárias: virando lava, ela derruba a luminária e desce no corredor até o baú do fundo.
    for x in (21, 26, 31, 36, 46):
        k.put(c, x, yc + 5, zc, "minecraft:nether_bricks")
    k.put(c, 16, D, 28, "minecraft:nether_bricks")  # e esta, do convés, fechava o caminho do baú de peças
    # Radiator fins and power skid to the east, spares to the west, dish on the cabin.
    for z in (26, 28, 34, 36):
        k.fill(c, 51, D + 1, z, 54, D + 1, z, STEEL)
        k.fill(c, 51, D + 2, z, 54, D + 9, z, "minecraft:black_concrete")
        for y in (D + 2, D + 9):
            k.fill(c, 51, y, z, 54, y, z, "minecraft:waxed_cut_copper")
    for x in (28, 31, 34):
        eq(c, x, D + 1, 25, "immersiveengineering:capacitor_mv")
        k.put(c, x + 1, D + 1, 25, "factory_blocks:circuit")
    eq(c, 38, D + 1, 25, "ad_astra:energizer")
    for x in (17, 18, 20):
        k.put(c, x, D + 1, 25, BARREL), k.put(c, x, D + 2, 25, BARREL if x == 17 else AIR)
    chest(c, 22, D + 1, 25, MW, "north")
    k.fill(c, 37, yc + 6, zc, 37, yc + 8, zc, STEEL), dish(c, 37, yc + 9, zc, 4, 2, feed=False), k.fill(c, 37, yc + 10, zc, 37, yc + 13, zc, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    mast(c, 23, yc + 6, zc, 8, IRON)
    # Boarding stair on the south side.
    for i in range(D - G):
        for x in (17, 18):
            y, z = D - i, 39 + i
            k.put(c, x, y, z, k.stair("minecraft:polished_deepslate_stairs", "north"))
            k.put(c, x, y - 1, z, STEELSCAF, keep=True)
            k.fill(c, x, y + 1, z, x, min(c.sy - 1, y + 3), z, AIR)
        for x in (16, 19):
            k.put(c, x, D - i, 39 + i, STEEL), k.put(c, x, D - i + 1, 39 + i, GUARD)
    for z in (42, 46):
        for x in (16, 19):
            k.fill(c, x, G - 1, z, x, D - (z - 39), z, STEEL)
    # Shed mirror, tracks of rubble, survey rover.
    for i in range(7):
        for w in range(4):
            k.put(c, 29 + i, land.top(29 + i, 44 + w) + 1 + (w == 0), 44 + w, "immersiveengineering:sheetmetal_silver" if (i + w) % 5 else ALU)
    rover(c, 25, land.top(25, 47) + 1, 47, "east", FOIL)
    for x, z, r in ((6, 8, 2), (58, 10, 2), (40, 6, 1), (60, 40, 2), (20, 49, 1)):
        rock(c, x, land.top(x, z), z, r, [MS, MC], rng)
    # Dois acessos independentes. O último piso fica na base do molde,
    # um abaixo da pista. O delta do bioma poupa tijolos e escadas do Nether.
    tijolo = "minecraft:nether_bricks"
    for x in (17, 18):
        for z in range(48, 54):
            y = G if z < 51 else G - 1
            k.fill(c, x, G - 1, z, x, y, z, tijolo)
            k.fill(c, x, y + 1, z, x, G + 3, z, AIR)
        k.put(c, x, G, 50, k.stair("minecraft:nether_brick_stairs", "north"))
    # A escada de serviço a oeste desembarca no corredor do convés.
    for z in (23, 24):
        for x in range(8):
            y = G if x >= 2 else G - 1
            k.fill(c, x, G - 1, z, x, y, z, tijolo)
            k.fill(c, x, y + 1, z, x, G + 3, z, AIR)
        k.put(c, 2, G, z, k.stair("minecraft:nether_brick_stairs", "east"))
        k.fill(c, 8, G + 1, z, 8, D - 1, z, STEEL)
        k.fill(c, 7, G + 1, z, 7, D, z, S("minecraft:ladder", facing="west", waterlogged=False))
        k.put(c, 8, D + 1, z, AIR)
    return trim(c)


# ----------------------------------------------------------------------------- Glacio

ICE, BICE, SNOW, PF = "minecraft:packed_ice", "minecraft:blue_ice", "minecraft:snow_block", "ad_astra:permafrost_bricks"
GH, GW = "p19_space_glacio_quarters", "p19_space_glacio_works"
GG = 22


@natural("p19_space_glacio_shaft", title="Poço Aurora Branca", category="espaço", function="Estação dentro do gelo com poço de extração", era=9, organization="Aurora Space Agency",
         dimension="ad_astra:glacio", biomes=["ad_astra:glacio_snowy_barrens", "ad_astra:glacio_ice_peaks"], placement=place("land", GG, 96, 1, 44), validation="visual",
         floors=[("Câmara do veio", 3, 10, 7), ("Usina de derretimento", 13, 19, 16), ("Alojamento e laboratório", GG, GG + 6, GG + 3), ("Sala de comando", 30, 36, 33)],
         loot={GH: table((3, [("bread", 4), ("cooked_cod", 4), ("paper", 3), ("white_wool", 3), "map"]), (1, [("golden_carrot", 3), ("ad_astra:gas_tank", 2), "spyglass"])),
               GW: table((3, [("ad_astra:ice_shard", 5), ("ad_astra:steel_plate", 3), ("iron_ingot", 4), ("ad_astra:steel_rod", 3)]), (2, [("diamond", 1), ("mekanism:ingot_osmium", 3), ("ad_astra:ostrum_nugget", 2)]))},
         manual=["Entrada pelo portal ao sul. Uma escada de mão liga os quatro níveis do poço.", "O gelo cobre a estação: se quebrar o casco, o ar se perde.", "Guincho, balde e broca são construção e não se movem."],
         recovery="Máquinas vazias com picareta. O veio azul da câmara pode ser minerado.", compatibility="Ad Astra + Mekanism + Immersive Engineering")
def glacio_shaft():
    rng = random.Random(9103)
    c = canvas(62, 64, 58)
    G, cx, cz = GG, 31, 22
    peaks = [(31, 20, 17, 17), (14, 20, 27, 13), (49, 15, 32, 14), (44, 28, 13, 10), (22, 9, 20, 10)]
    def hill(x, z):
        h = max(p * max(0, 1 - math.hypot(x - a, z - b) / r) ** .85 for a, b, p, r in peaks)
        return h + (noise(7, x, z, 4) - .5) * min(6, h * .6) + 2 * noise(4, x, z, 9) - .6
    land = Land(c, G, 331, [(2, 3, 59, 40, 13), (12, 20, 52, 66, 14)], hill, [(24, 36, 38, 52, G, 6)], mix(14, (ICE, .8), SNOW), ICE, ICE, amp=8, ease=5, steep=ICE, clear=16)
    for (x, z), y in land.h.items():  # blue seams and firn on the ledges
        for v in range(max(0, y - 14), y):
            if k.get(c, x, v, z) == ICE and math.sin(v * .55 + x * .16 + z * .08) > .82:
                k.put(c, x, v, z, BICE)
    H = Hull(c)
    H.tube("y", 6, 40, cx, cz, 6)
    H.ball(cx, 7, cz, 12, 6, 11, ymin=3)
    H.box(9, 13, 16, 26, 20, 29).box(36, 13, 16, 50, 20, 29)
    H.box(10, G, 18, 26, G + 6, 31).box(36, G, 18, 51, G + 6, 31)
    H.box(28, G, 27, 34, G + 5, 40)
    H.box(20, 30, 26, 42, 36, 35)
    def skin(x, y, z):
        if y < 13:
            return BICE if noise(9, x + y, z, 3) > .62 else "ad_astra:glacio_stone" if noise(11, x, z + y, 4) > .5 else ICE
        if y >= 30 and z > 30:
            return "minecraft:orange_concrete" if y in (30, 36) else WHITE
        if z >= 29 and y >= G:
            return "minecraft:orange_concrete" if y in (G, G + 6) or z == 40 and y == G + 5 else WHITE
        return PF if (x + y + z) % 5 else "ad_astra:permafrost_tiles"
    H.shell(skin)
    for y, s in ((4, "ad_astra:glacio_cobblestone"), (13, PLATE), (G, PLATE), (30, PLATE)):
        H.deck(y, s, where=lambda x, z, y=y: math.hypot(x - cx, z - cz) > 3.3 or y == 4)
    H.glaze(lambda x, y, z: z == 35 and y in (32, 33, 34) and x % 5 and 20 < x < 42 or x in (20, 42) and y in (32, 33) and 31 < z < 34, "minecraft:light_blue_stained_glass")
    H.glaze(lambda x, y, z: z == 31 and y in (G + 2, G + 3, G + 4) and x % 4 and (11 < x < 25 or 37 < x < 50), "minecraft:light_blue_stained_glass")
    for x1, x2, y1, y2, z in ((10, 26, G - 1, G + 7, 32), (36, 51, G - 1, G + 7, 32), (20, 42, 29, 37, 36)):  # ice cut back in front of the glass
        for x in range(x1, x2 + 1):
            for q in range(z, z + 7):
                for y in range(G + 1 if y1 < 29 else y1, y2 + 6):
                    if k.get(c, x, y, q) in (ICE, BICE, SNOW):
                        k.put(c, x, y, q, AIR)
    for x in (12, 18, 24, 38, 44, 50):  # feet and brackets of the outer bays
        k.fill(c, x, G - 3, 31, x, G - 1, 32, PF)
    for x in (22, 28, 34, 40):
        strut(c, (x, 29, 35), (x, 25 if 27 < x < 35 else 28, 32 if x in (22, 40) else 33), STEEL, True)
    # Shaft: ring galleries, ladder, cable and ore skip.
    for y in (13, G, 30):
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                d = math.hypot(x - cx, z - cz)
                if 3.3 < d <= 5.3:
                    k.put(c, x, y, z, GRATE)
                    if d <= 4.3 and x > cx - 5:
                        k.put(c, x, y + 1, z, GUARD)
                elif d <= 3.3:
                    k.put(c, x, y, z, AIR)
    k.fill(c, cx - 6, 5, cz, cx - 6, 31, cz, STEEL)
    ladder(c, cx - 5, 5, 30, cz, "east")
    for y in range(12, 39, 6):
        for a_, b_ in ((5, 3), (-4, 4), (-3, -5), (4, -4)):
            p = (cx + a_, y, cz + b_)
            if p in H.skin or p in H.void and k.is_air(c, *p) and not k.is_air(c, p[0] + (1 if a_ > 0 else -1), y, p[2]):
                k.put(c, *p, "minecraft:sea_lantern")
    k.fill(c, cx, 19, cz, cx, 54, cz, S("minecraft:chain", axis="y", waterlogged=False))
    for y in (15, 16, 17):
        disc(c, cx, y, cz, 1.5, "immersiveengineering:sheetmetal_colored_orange", .9)
    disc(c, cx, 15, cz, 1.5, STEEL), k.put(c, cx, 16, cz, BICE), k.fill(c, cx - 1, 18, cz, cx + 1, 18, cz, STEEL)
    # Bottom chamber: blue vein, cutter head, loading chute.
    for x, z, h in ((24, 17, 4), (22, 22, 3), (26, 28, 5), (38, 27, 4), (40, 21, 5), (36, 15, 3), (31, 13, 4)):
        for i in range(h):
            disc(c, x, 5 + i, z, max(.2, 1.5 - i * .4), BICE if i % 2 == 0 else "minecraft:light_blue_stained_glass")
    disc(c, cx, 5, cz, 2.4, DARK), disc(c, cx, 6, cz, 1.4, "factory_blocks:hazard"), k.fill(c, cx, 7, cz, cx, 10, cz, STEEL)
    for a_ in range(6):
        t = a_ * math.tau / 6
        k.put(c, round(cx + 3 * math.cos(t)), 5, round(cz + 3 * math.sin(t)), "ad_astra:steel_block")
    chest(c, 27, 5, 24, GW, "east"), k.put(c, 27, 5, 20, BARREL), k.put(c, 28, 5, 19, BARREL)
    for x, z in ((26, 21), (35, 24), (31, 28)):
        k.put(c, x, 5, z, S("minecraft:lantern", hanging=False, waterlogged=False), keep=True)
    # Melt works at y=13: boilers west, pumps and freezers east.
    for x, d, f in ((25, 19, "east"), (37, 19, "west")):
        for y0 in (14, G + 1):
            partition(c, [(x, z) for z in range(17, 31)], y0, y0 + 5, PANEL, (x, d), f)
    for x in (13, 19):
        stack(c, x, 25, 14, 18, 1.8, 1.8, ALU, "minecraft:orange_concrete", 3, bottom=STEEL), disc(c, x, 19, 25, 1.8, STEEL)
        eq(c, x, 14, 22, "mekanism:electric_pump", facing="north"), k.put(c, x, 14, 23, "minecraft:waxed_copper_block")
    for x in (11, 13, 15):
        eq(c, x, 14, 17, "immersiveengineering:furnace_heater", facing="south") if x != 13 else k.put(c, x, 14, 17, S("minecraft:blast_furnace", facing="south", lit=False))
    k.fill(c, 19, 14, 17, 23, 14, 17, BICE), k.put(c, 20, 15, 17, ICE), k.put(c, 22, 15, 17, BICE)
    for z in (18, 21, 24):
        eq(c, 48, 14, z, "ad_astra:cryo_freezer", facing="west"), k.put(c, 48, 14, z + 1, STEEL), k.put(c, 48, 15, z + 1, STEEL)
    for x in (40, 42, 44):
        rack(c, x, 14, 27, "north")
    eq(c, 40, 14, 17, "ad_astra:energizer"), eq(c, 42, 14, 17, "mekanism:basic_energy_cube", facing="south"), eq(c, 44, 14, 17, "mekanism:basic_fluid_tank")
    hang(c, 11, 18, 23, 28, 14, CEIL, 5), hang(c, 39, 18, 48, 28, 14, CEIL, 5)
    # Living level: lounge and dormitory west, laboratory and seed room east.
    partition(c, [(18, z) for z in range(19, 31)], G + 1, G + 5, PANEL, (18, 25), "east")
    partition(c, [(44, z) for z in range(19, 31)], G + 1, G + 5, PANEL, (44, 25), "west")
    pod(c, "kitchen", 19, 19, 24, 30, G + 1, 5, [(25, 19), (18, 25)], rng, "orange")
    pod(c, "dorm", 11, 19, 17, 30, G + 1, 5, [(18, 25)], rng, "orange")
    pod(c, "lab", 38, 19, 43, 30, G + 1, 5, [(37, 19), (44, 25)], rng, "cyan")
    crops(c, 46, G + 1, 20, 49, 29, rng)
    chest(c, 11, G + 1, 24, GH, "east")
    # South tunnel and portal.
    partition(c, [(x, 28) for x in range(29, 34)], G + 1, G + 4, PANEL, (31, 28), "south")
    k.fill(c, 30, G + 1, 40, 32, G + 3, 40, WHITE)
    airlock(c, 31, G + 1, 40, "south", 4, 2, 3, WHITE, PLATE, None, BLUE)
    for x in (29, 33):
        for z in (31, 34, 37):
            k.put(c, x, G + 1, z, BARREL if z != 34 else "factory_blocks:metalbox")
    hang(c, 31, 30, 31, 38, G + 1, CEIL, 4)
    for x in range(29, 34):
        for z in range(45, 53):
            k.put(c, x, G, z, "ad_astra:glacio_stone_bricks" if (x + z) % 4 else SNOW)
    # Control room.
    console(c, 25, 31, 33, "south", 5), console(c, 31, 31, 33, "south", 5), console(c, 37, 31, 33, "south", 5)
    for x in (25, 31, 37):
        k.put(c, x, 31, 32, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    for x in (22, 40):
        rack(c, x, 31, 28, "south")
    k.fill(c, 24, 31, 27, 25, 31, 27, "minecraft:bookshelf"), eq(c, 38, 31, 28, "ad_astra:oxygen_distributor")
    hang(c, 22, 28, 40, 33, 31, CEIL, 5)
    # Headframe in the saddle between the peaks.
    disc(c, cx, 40, cz, 7.5, DARK), disc(c, cx, 40, cz, 1.2, AIR), disc(c, cx, 41, cz, 7.5, GUARD, 6.8)
    for a_ in range(8):
        t = a_ * math.tau / 8
        x, z = round(cx + 7 * math.cos(t)), round(cz + 7 * math.sin(t))
        k.fill(c, x, min(39, max(G, land.top(x, z))), z, x, 39, z, STEEL)
    lattice(c, cx, cz, 41, 55, 5, 2)
    k.fill(c, cx - 3, 55, cz - 3, cx + 3, 55, cz + 3, GRATE), k.fill(c, cx, 55, cz, cx, 58, cz, S("minecraft:chain", axis="y", waterlogged=False))
    for dz in (-1, 1):  # twin sheaves
        for u in range(-3, 4):
            for v in range(-3, 4):
                d = math.hypot(u, v)
                if d <= 3.3:
                    k.put(c, cx + u, 59 + v, cz + dz, "minecraft:orange_concrete" if d > 2.4 else STEEL if u == 0 or v == 0 else AIR)
    for s in (-1, 1):
        k.fill(c, cx, 56, cz + 2 * s, cx, 59, cz + 2 * s, STEEL)
        strut(c, (cx + 2 * s, 55, cz + 3), (cx + 6 * s, 41, cz + 7), STEELSCAF)
    k.put(c, cx, 59, cz, STEEL)
    k.fill(c, cx - 6, 41, cz - 3, cx - 4, 44, cz + 2, WHITE), k.fill(c, cx - 6, 43, cz - 1, cx - 6, 43, cz + 1, "minecraft:light_blue_stained_glass"), k.fill(c, cx - 6, 45, cz - 3, cx - 4, 45, cz + 2, k.slab("minecraft:smooth_quartz_slab"))
    # Surface kit: tank, rover and markers along the path.
    sphere_tank(c, 49, 43, land.top(49, 43), 3, 2, WHITE, "minecraft:orange_concrete") if (49, 43) in land.h else None
    rover(c, 39, land.top(39, 48) + 1, 48, "west", "minecraft:orange_concrete")
    for x, z in ((28, 52), (34, 52), (28, 46), (34, 46)):
        mast(c, x, land.top(x, z) + 1, z, 4, IRON, "minecraft:orange_stained_glass")
    for x, z, r in ((14, 42, 2), (20, 50, 1), (45, 52, 1), (54, 36, 2)):
        rock(c, x, land.top(x, z), z, r, [ICE, BICE, SNOW], rng)
    return trim(c)
