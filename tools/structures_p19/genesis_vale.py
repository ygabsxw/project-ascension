"""Reserva do vale: posto de monitoramento sobre troncos, passarela elevada na mata e dois recintos amplos, sem animais."""
from structures_p19.genesis_comum import *

SLUG = "p19_genesis_valley_reserve"
G, DY = 4, 9                # terreno e deque
FY = DY + 1                 # nível dos pés na passarela
VALE = ["minecraft:jungle", "minecraft:sparse_jungle", "biomesoplenty:rocky_rainforest", "biomesoplenty:rainforest", "biomesoplenty:origin_valley"]
FENCE = S("minecraft:jungle_fence")
ROCKS = ("minecraft:stone", "minecraft:andesite", "minecraft:mossy_cobblestone", "minecraft:tuff")
WHITE = "minecraft:white_concrete"
LOOT = {SLUG: table((3, [("bread", 3), ("cooked_chicken", 2), ("leather", 3), ("lead", 3), ("jungle_planks", 3)]),
                    (1, [("spyglass", 1), ("compass", 2), ("map", 2), ("jurassicreborn:amber_aphid", 1)])),
        SLUG + "_vet": table((3, [("honey_bottle", 3), ("wheat", 4), ("hay_block", 2), ("glistering_melon_slice", 1), ("golden_carrot", 1)]),
                             (1, [("jurassicreborn:empty_vial", 4), ("jurassicreborn:amber_mosquito", 1), ("create:andesite_alloy", 3), ("copper_ingot", 3)]))}
REC = "Leve comedouros, câmeras, computador, tanque e gerador com picareta. Corte a passarela só depois de esvaziar os recintos."


# ----------------------------------------------------------------------------- passarela

def link(c, side, at, name, target, pool):
    """Encaixe da passarela na borda do modelo, no nível dos pés."""
    x, z = {"north": (at, 0), "south": (at, c.sz - 1), "west": (0, at), "east": (c.sx - 1, at)}[side]
    k.fill(c, x, FY, z, x, FY + 2, z, AIR)
    place_jigsaw(c, x, FY, z, f"{side}_up", "ascension:" + name, target if ":" in target else "ascension:" + target, pool if ":" in pool else "ascension:" + pool)
    k.protect(c, (x, FY, z))


def boardwalk(c, cells, y, every=6, legs=1, roof=False):
    """Deque sobre um conjunto de células de piso. A borda ganha viga, guarda-corpo e pilares com mão-francesa."""
    ring = {(x + a, z + e) for x, z in cells for a in (-1, 0, 1) for e in (-1, 0, 1)} - set(cells)
    ring = {p for p in ring if k.inb(c, p[0], y, p[1])}
    for x, z in cells:
        if k.inb(c, x, y, z):
            k.put(c, x, y, z, PLANK if (x * 3 + z) % 7 else "minecraft:stripped_jungle_wood")
            k.fill(c, x, y + 1, z, x, y + 3, z, AIR)
    for x, z in ring:
        k.put(c, x, y, z, S(LOG, axis="x" if (x + 1, z) in ring or (x - 1, z) in ring else "z"))
        k.fill(c, x, y + 2, z, x, y + 3, z, AIR)
        k.put(c, x, y + 1, z, FENCE)
        if (x * 5 + z * 3) % every == 0 and legs and (x + z) % 2 == 0:
            for v in range(y - 1, 0, -1):
                if not k.is_air(c, x, v, z) and k.get(c, x, v, z) not in (WATER,) and "leaves" not in k.get(c, x, v, z) and v <= G:
                    break
                k.put(c, x, v, z, POST)
    return ring


def stretch(pts, w=1):
    """Células de um traçado por pontos, com meia largura w."""
    out = set()
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(bz - az), 1)
        for i in range(n + 1):
            px, pz = round(ax + (bx - ax) * i / n), round(az + (bz - az) * i / n)
            out |= {(px + a, pz + e) for a in range(-w, w + 1) for e in range(-w, w + 1)}
    return out


def octo(cx, cz, r):
    return lambda x, z: max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) / 1.42) <= r


def cells_of(c, f):
    return {(x, z) for x in range(c.sx) for z in range(c.sz) if f(x, z)}


def octo_roof(c, cx, cz, r, y, r2=0, step=1.45):
    """Cobertura octogonal de palha em anéis, aberta por dentro. Para no raio r2."""
    i, rr = 0, float(r)
    while rr > max(r2, .7):
        a, b_, d = octo(cx, cz, rr), octo(cx, cz, rr - step - .5), octo(cx, cz, rr - .9)
        for x in range(cx - math.ceil(r) - 1, cx + math.ceil(r) + 2):
            for z in range(cz - math.ceil(r) - 1, cz + math.ceil(r) + 2):
                if a(x, z) and not b_(x, z):
                    k.put(c, x, y + i, z, THATCH_BLOCK if d(x, z) else flat(THATCH_CAP))
        rr -= step
        i += 1
    return y + i


def hut(c, cx, cz, r, y, h=4, tip="minecraft:lightning_rod"):
    """Quiosque de observação: esteios nos vértices e cone de palha."""
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
        k.fill(c, x, 1, z, x, y + h, z, POST)
    cone(c, cx, y + h, cz, r + 1.7, step=1.1, tip=tip)


def canopy(c, rng, g, spots, big=()):
    for x, z in big:
        gn.giant_tree(c, x, z, g, rng.randint(15, 18), rng)
    for x, z, kd in spots:
        if k.is_air(c, x, g + 1, z):
            k.tree(c, x, g + 1, z, kd, rng)


def close(c, g, rng, density=.45):
    gn.flora(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, density, .35)
    rehang(c)
    return done(c)


# ----------------------------------------------------------------------------- posto

@natural(SLUG, title="Reserva do vale Genesis", category="Genesis", function="monitoramento da reserva, garagem e início da passarela", era=5,
         organization="Genesis Corporation", biomes=VALE, placement=place("land", G, 60, 1, 88), loot=LOOT, pools={},
         floors=[("Garagem sob o deque", 4, 9, 7), ("Salão do posto", 9, 16, 12), ("Cabine de vigia", 17, 24, 20)],
         manual=["Suba pela escadaria sul. O salão tem triagem, estar e a escada em caracol da cabine de vigia.",
                 "A passarela sai do deque: norte para a mata, leste para o recinto do campo, oeste para o recinto da rocha.",
                 "Os recintos estão vazios. O fosso e o muro seguram o terreno, mas não há cerca elétrica montada.",
                 "Antes de soltar animais, monte cerca e energia. O módulo de cerca Genesis encaixa por dentro do muro."], recovery=REC, validation="visual")
def post():
    """Posto octogonal sobre troncos: garagem embaixo, salão no deque, cabine de vigia envidraçada no topo."""
    rng, g = random.Random(1930), G
    c = canvas(45, 36, 45)
    cx = cz = 22
    ground(c, g, "minecraft:grass_block", seed=191, margin=6, patch=("minecraft:podzol", .62))
    track(c, [(22, 44), (22, 39), (14, 34), (11, 26), (14, 19), (22, 17)], g, 2)
    pit = octo(cx, cz, 9.5)
    for x, z in cells_of(c, pit):
        k.put(c, x, g, z, RSTONE if (x + z) % 6 else "minecraft:gravel")
    canopy(c, rng, g, [(5, 9, "palm"), (39, 8, "ginkgo"), (38, 37, "palm"), (6, 38, "araucaria"), (33, 40, "palm")], [(7, 14), (36, 32)])
    f, wall_ = octo(cx, cz, 12), octo(cx, cz, 8.4)
    walk = cells_of(c, octo(cx, cz, 11)) | stretch([(22, 0), (22, 12)]) | stretch([(44, 22), (32, 22)]) | stretch([(0, 22), (12, 22)]) | stretch([(22, 33), (22, 34)])
    boardwalk(c, walk, DY, 6)
    for i in range(8):  # troncos dos vértices, do solo ao beiral
        a = i * math.pi / 4 + math.pi / 8
        for r, top in ((12, DY), (8.7, FY + 4)):
            x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            k.fill(c, x, 1, z, x, top, z, S(LOG, axis="y"))
        x, z = cx + 12 * math.cos(a), cz + 12 * math.sin(a)
        line(c, (round(x), DY - 4, round(z)), (round(cx + 9 * math.cos(a)), DY - 1, round(cz + 9 * math.sin(a))), POST, keep=True)
    # Salão: paredes alternadas, portas nos quatro lados
    for x, z in cells_of(c, wall_):
        edge = not all(wall_(x + a, z + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        k.put(c, x, DY, z, PLANK if (x + 2 * z) % 9 else S(TIMBER, axis="x"))
        if not edge:
            k.fill(c, x, FY, z, x, FY + 7, z, AIR)
            continue
        i = x if abs(z - cz) >= abs(x - cx) else z
        diag = abs(abs(x - cx) - abs(z - cz)) < 5 and abs(x - cx) < 8 and abs(z - cz) < 8
        for v in range(5):
            s_ = RSTONE if v == 0 else S(LOG, axis="x" if abs(z - cz) > abs(x - cx) else "z") if v == 4 else (WHITE if v == 3 else GLASS_BLOCK) if diag else (POST if i % 4 == 0 else PLANK if v in (1, 3) or i % 4 != 2 else GLASS)
            k.put(c, x, FY + v, z, s_)
    for dx, dz, fc in ((0, 8, "north"), (0, -8, "south"), (8, 0, "west"), (-8, 0, "east")):
        for w in ((0,) if dz != 8 else (0, 1)):
            x, z = cx + dx + (w if dz else 0), cz + dz
            k.door(c, x, FY, z, "mcwdoors:jungle_tropical_door", fc, "left" if w == 0 else "right")
            k.put(c, x, FY + 2, z, S(LOG, axis="x" if dz else "z"))
    # Saia de palha, laje e cabine de vigia
    y2 = DY + 8
    octo_roof(c, cx, cz, 11.4, FY + 5, 4.9, 1.5)
    top = octo(cx, cz, 4.6)
    for x, z in cells_of(c, top):
        edge = not all(top(x + a, z + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        k.put(c, x, y2, z, PLANK)
        if edge:
            k.fill(c, x, y2, z, x, y2 + 1, z, PLANK)
            k.fill(c, x, y2 + 2, z, x, y2 + 4, z, GLASS_BLOCK)
        else:
            k.fill(c, x, y2 + 1, z, x, y2 + 5, z, AIR)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        x, z = round(cx + 4.6 * math.cos(a)), round(cz + 4.6 * math.sin(a))
        k.fill(c, x, y2, z, x, y2 + 5, z, POST)
    octo_roof(c, cx, cz, 6.8, y2 + 5, 0, 1.25)
    k.fill(c, cx, y2 + 8, cz, cx, 34, cz, S("immersiveengineering:steel_post"))
    for d in ("east", "west"):
        k.put(c, cx + VEC[d][0], 32, cz, S("minecraft:iron_bars"))
    k.put(c, cx, 34, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    spiral(c, cx, cz, FY, y2, rng, cage=False)
    salon(c, cx, cz, rng)
    vigil(c, cx, cz, y2 + 1)
    garage(c, cx, cz, g, rng)
    # Escadaria sul
    flight(c, cx - 1, g + 1, 40, "north", 5, PLANK_STAIRS, 3, support=RSTONE)
    k.fill(c, cx - 1, DY, 35, cx + 1, DY, 35, PLANK)
    for x in (cx - 1, cx, cx + 1):
        k.put(c, x, FY, 35, AIR)
        for z in (34, 35):
            k.fill(c, x, FY, z, x, FY + 2, z, AIR)
    for i in range(5):
        for x in (cx - 2, cx + 2):
            k.fill(c, x, g + 1, 40 - i, x, g + 1 + i, 40 - i, RSTONE)
            k.put(c, x, g + 2 + i, 40 - i, FENCE)
    gn.emblem(c, cx - 2, FY + 5, cz + 10, "x")
    for side, wing in (("north", "walk"), ("east", "field"), ("west", "rock")):
        link(c, side, 22, f"{SLUG}_{wing}_out", f"{SLUG}_{wing}_in", f"{SLUG}_{wing}")
    return close(c, g, rng)


def salon(c, cx, cz, rng):
    """Salão: parede de monitores ao norte, triagem a oeste, estar e copa a leste, armários junto à entrada."""
    y = FY
    for x in (cx - 4, cx - 3, cx - 2, cx + 2, cx + 3, cx + 4):
        k.put(c, x, y, cz - 7, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:metalbox")
        k.put(c, x, y + 1, cz - 7, S("refurbished_furniture:television", facing="south", powered=False) if x % 2 else S("refurbished_furniture:computer", facing="south", powered=False))
    eqf(c, cx - 2, y + 2, cz - 7, "computercraft:monitor_normal", "south")
    for x in (cx - 3, cx + 3):
        k.put(c, x, y, cz - 5, S("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    for z in (cz - 3, cz - 2):  # mesa de triagem
        k.put(c, cx - 5, y, z, "minecraft:smooth_quartz")
        k.put(c, cx - 4, y, z, "minecraft:smooth_quartz")
    k.put(c, cx - 5, y + 1, cz - 3, "supplementaries:jar")
    k.put(c, cx - 7, y, cz + 2, S("refurbished_furniture:light_fridge", facing="east", open=False))
    k.put(c, cx - 7, y, cz + 3, S("refurbished_furniture:white_basin", facing="east"))
    chest(c, cx - 7, y, cz - 2, SLUG + "_vet", "east")
    k.put(c, cx - 7, y, cz - 3, S("refurbished_furniture:birch_storage_cabinet", facing="east", hinge="left", open=False))
    for i, t in enumerate(("left", "middle", "right")):
        k.put(c, cx + 4 + i, y, cz + 4 - i // 2, S("another_furniture:green_sofa", facing="north", type="single" if i == 2 else t)) if i < 2 else None
    k.put(c, cx + 5, y, cz + 2, S("mcwfurnitures:jungle_coffee_table", connection="with_leg"))
    for z, b_ in ((cz - 4, "jungle_kitchen_drawer"), (cz - 3, "jungle_kitchen_sink"), (cz - 2, "light_stove")):
        p = dict(facing="west")
        if "open" in states()["refurbished_furniture:" + b_]:
            p["open"] = False
        k.put(c, cx + 7, y, z, S("refurbished_furniture:" + b_, **p))
    k.put(c, cx + 5, y, cz - 3, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
    k.put(c, cx + 4, y, cz - 3, S("refurbished_furniture:jungle_chair", facing="east", tucked=False))
    for x in (cx - 4, cx - 3):
        k.put(c, x, y, cz + 7, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="bottom"))
        k.put(c, x, y + 1, cz + 7, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="top"))
    chest(c, cx + 4, y, cz + 7, SLUG, "north")
    k.put(c, cx + 3, y, cz + 7, "minecraft:cartography_table")
    for i, x in enumerate(range(cx - 5, cx - 2)):  # maquete do vale sobre mesa e tapete de trilha
        for j, z in enumerate(range(cz + 3, cz + 6)):
            k.put(c, x, y, z, PLANK)
            k.put(c, x, y + 1, z, ("minecraft:green_carpet", "minecraft:lime_carpet", "minecraft:light_blue_carpet", "minecraft:gray_carpet")[(i * 2 + j * j) % 4])
    for x in range(cx - 1, cx + 3):
        for z in range(cz + 3, cz + 8):
            k.put(c, x, y, z, "minecraft:green_carpet" if x in (cx - 1, cx + 2) else "minecraft:white_carpet", keep=True)
    for x, z in ((cx - 6, cz + 5), (cx + 7, cz - 1), (cx - 1, cz - 7)):
        k.put(c, x, y, z, "minecraft:potted_fern", keep=True)
    for z in (cz + 1, cz + 2):
        k.put(c, cx + 7, y, z, "minecraft:bookshelf")
        k.put(c, cx + 7, y + 1, z, "minecraft:bookshelf")
    for x, z in ((cx - 5, cz), (cx + 5, cz), (cx, cz + 5)):
        hang(c, x, y + 3, z, k.lantern(True))


def vigil(c, cx, cz, y):
    """Cabine: consoles em volta, luneta e câmeras nos cantos externos."""
    for dx, dz, fc in ((-2, -3, "south"), (0, -3, "south"), (2, -3, "south"), (-3, 0, "east"), (3, 0, "west"), (-1, 3, "north"), (1, 3, "north")):
        k.put(c, cx + dx, y, cz + dz, "factory_blocks:metalbox" if dx % 2 else "factory_blocks:pgcircuit")
        k.put(c, cx + dx, y + 1, cz + dz, S("refurbished_furniture:computer", facing=fc, powered=False)) if dx % 2 == 0 else None
    eqf(c, cx + 3, y + 1, cz, "computercraft:computer_normal", "west")
    for dx, dz, fc in ((-5, -2, "west"), (5, -2, "east"), (-5, 2, "west"), (5, 2, "east")):
        eqf(c, cx + dx, y + 1, cz + dz, JR + "white_security_camera", fc)


def garage(c, cx, cz, g, rng):
    """Garagem aberta entre os troncos: jipe, gerador, tanque, bancada e depósito gradeado."""
    y = g + 1
    jeep(c, cx - 5, g, cz + 1, "south", rng, color="green", stripe="white")
    for z in range(cz - 4, cz + 4):
        for x in (cx + 2, cx + 7):
            k.put(c, x, y, z, RSTONE)
            k.fill(c, x, y + 1, z, x, y + 3, z, S(STEEL_BARS) if z % 4 else STEEL_BLOCK)
    for x in range(cx + 2, cx + 8):
        for z in (cz - 4, cz + 4):
            k.put(c, x, y, z, RSTONE)
            k.fill(c, x, y + 1, z, x, y + 3, z, CORR)
    k.fill(c, cx + 2, y, cz, cx + 2, y + 1, cz, AIR)
    k.door(c, cx + 2, y, cz, "mcwdoors:metal_warning_door", "east")
    eqf(c, cx + 6, y, cz - 3, "immersiveengineering:capacitor_lv")
    eqf(c, cx + 5, y, cz - 3, "powah:energy_cell_basic")
    for v in (0, 1):
        eq(c, cx + 3, y + v, cz - 3, "mekanism:basic_fluid_tank")
    for x, z in ((cx + 6, cz + 3), (cx + 5, cz + 3), (cx + 6, cz + 1)):
        k.put(c, x, y, z, S(JR + "paleo_bale_fern", axis="x"))
    k.put(c, cx + 6, y + 1, cz + 3, S(JR + "paleo_bale_cycad", axis="z"))
    chest(c, cx + 6, y, cz - 1, SLUG, "west", barrel=True)
    k.put(c, cx - 1, y, cz - 6, S("refurbished_furniture:workbench", facing="south", powered=False))
    k.put(c, cx - 2, y, cz - 6, "minecraft:smithing_table")
    k.crate_stack(c, cx - 4, y, cz - 6, rng, 2)
    for x, z in ((cx - 7, cz - 3), (cx - 7, cz - 2)):
        k.put(c, x, y, z, "minecraft:black_concrete")
    for x, z in ((cx - 4, cz - 3), (cx + 4, cz)):
        hang(c, x, y + 3, z, k.lantern(True), chain=False)


# ----------------------------------------------------------------------------- passarela da mata

@piece(SLUG + "_walk", title="Reserva do vale · passarela da mata", category="Genesis", function="passarela elevada, plataforma na árvore e mirante", era=5,
       organization="Genesis Corporation", biomes=VALE, pool=[(SLUG + "_walk", 1)], recovery=REC,
       manual=["A ponte pênsil desce um bloco no meio. Do anel da árvore sai a escada da plataforma alta."],
       floors=[("Passarela", 8, 14, 11), ("Plataforma alta", 14, 20, 17)], validation="visual")
def walk():
    """Da borda sul a um anel em volta da árvore, ponte pênsil sobre o riacho e mirante no lago."""
    rng, g = random.Random(1931), G
    c = canvas(43, 36, 49)
    ground(c, g, "minecraft:grass_block", seed=193, margin=6, patch=("minecraft:podzol", .55))
    creek(c, [(0, 30), (9, 25), (17, 15), (26, 11), (36, 13)], g)
    water = pond(c, 33, 12, 6, 6, g, 5, 2)
    tx, tz = 22, 30
    for dx in range(3):  # tronco 3x3 com sapopemas
        for dz in range(3):
            k.fill(c, tx + dx - 1, 1, tz + dz - 1, tx + dx - 1, 25, tz + dz - 1, S("minecraft:jungle_log", axis="y"))
    for a, e, h in ((-2, 0, 4), (2, 1, 5), (0, -2, 3), (1, 2, 4), (-3, 0, 2), (3, 1, 2), (0, -3, 1), (-2, -1, 2), (2, 2, 2)):
        k.fill(c, tx + a, g, tz + e, tx + a, g + h, tz + e, S("minecraft:jungle_log", axis="y"))
    for y, r in ((20, 5), (24, 8), (27, 6), (29, 3)):  # copa em camadas
        for x in range(tx - r - 1, tx + r + 2):
            for z in range(tz - r - 1, tz + r + 2):
                q = math.hypot(x - tx, z - tz)
                if q <= r + noise(y, x, z, 2) - .3 and (y > 21 or q > 2.5):
                    k.put(c, x, y, z, k.leaves("minecraft:jungle_leaves"), keep=True)
                    k.put(c, x, y + 1, z, k.leaves("minecraft:jungle_leaves"), keep=True) if q < r - 1.2 else None
        for d in H4:
            dx, dz = VEC[d]
            for i in range(2, max(3, r - 1)):
                k.put(c, tx + dx * i, y - 1, tz + dz * i, S("minecraft:jungle_log", axis="x" if dx else "z"))
    ring = {(x, z) for x in range(tx - 7, tx + 8) for z in range(tz - 7, tz + 8) if 1.9 < math.hypot(x - tx, z - tz) <= 4.8}
    ring = {p for p in ring if max(abs(p[0] - tx), abs(p[1] - tz)) > 1}
    cx, cz = 33, 11
    look = {(x, z) for x in range(cx - 5, cx + 6) for z in range(cz - 5, cz + 6) if math.hypot(x - cx, z - cz) <= 4.4}
    land = {(x, z) for x in range(7, 14) for z in range(9, 16) if math.hypot(x - 10, z - 12) <= 3.3}
    boardwalk(c, ring | stretch([(21, 48), (21, 40), (22, 34)]), DY, 5)
    boardwalk(c, look | land | stretch([(13, 11), (20, 7), (27, 8), (30, 10)]), DY, 5)
    for p in [(x, z) for x in range(tx - 1, tx + 2) for z in range(tz - 1, tz + 2)]:
        k.fill(c, p[0], DY, p[1], p[0], DY + 3, p[1], S("minecraft:jungle_log", axis="y"))
    bridge(c, (18, 27), (12, 14))
    hut(c, cx, cz, 4, FY, 3)
    k.put(c, cx + 3, FY, cz, S("refurbished_furniture:jungle_chair", facing="east", tucked=False))
    k.put(c, cx + 2, FY, cz + 3, st(JR + "park_bench", facing="north", part="left"))
    k.put(c, cx + 1, FY, cz + 3, st(JR + "park_bench", facing="north", part="right")) if False else k.put(c, cx + 2, FY, cz + 3, AIR)
    k.put(c, cx, FY, cz - 3, "minecraft:cartography_table")
    chest(c, cx - 1, FY, cz - 3, SLUG, "south", barrel=True)
    eqf(c, cx + 2, FY + 2, cz - 3, JR + "white_security_camera", "north") if not k.is_air(c, cx + 2, FY + 2, cz - 2) else None
    # Escada e plataforma alta, presa ao tronco
    hi = {(x, z) for x in range(tx - 5, tx + 6) for z in range(tz - 5, tz + 6) if math.hypot(x - tx, z - tz) <= 3.9 and z >= tz - 2 and max(abs(x - tx), abs(z - tz)) > 1}
    boardwalk(c, hi, 15, 5, legs=0)
    for a, e in ((-3, 2), (3, 2), (0, 3), (3, -1), (-3, -1)):
        line(c, (tx + a, 15 - 1, tz + e), (tx + (a > 0) - (a < 0), 12, tz + (e > 0) - (e < 0)), POST, keep=True)
    flight(c, tx + 3, FY, tz + 2, "north", 5, PLANK_STAIRS)
    for i, z in enumerate(range(tz + 2, tz - 3, -1)):
        for v in range(FY, FY + i):
            k.put(c, tx + 3, v, z, FENCE)
    k.put(c, tx + 3, 15, tz - 3, PLANK)
    for v in (16, 17, 18):
        k.put(c, tx + 3, v, tz - 3, AIR)
        k.put(c, tx + 3, v, tz - 2, AIR)
    k.put(c, tx + 2, 15, tz - 3, PLANK)
    k.put(c, tx + 2, 16, tz - 3, AIR)
    k.fill(c, tx + 2, 15, tz - 2, tx + 2, 15, tz - 2, PLANK)
    k.fill(c, tx + 2, 16, tz - 2, tx + 2, 18, tz - 2, AIR)
    for x, z in ((tx + 4, tz - 3), (tx + 3, tz - 4), (tx + 2, tz - 4), (tx + 1, tz - 3), (tx + 4, tz - 2)):
        k.put(c, x, 15, z, S(LOG, axis="x"))
        k.put(c, x, 16, z, FENCE)
    for x, z in ((tx - 2, tz + 2), (tx - 3, tz + 1), (tx - 3, tz)):
        k.put(c, x, 16, z, S("minecraft:hay_block", axis="y"))
    k.put(c, tx, 16, tz + 3, S("minecraft:barrel", facing="up", open=False))
    chest(c, tx + 1, 16, tz + 2, SLUG + "_vet", "south", barrel=True) if k.is_air(c, tx + 1, 16, tz + 2) else None
    canopy(c, rng, g, [(6, 6, "palm"), (38, 27, "araucaria"), (35, 41, "ginkgo"), (8, 38, "palm"), (15, 43, "palm"), (39, 21, "palm"), (20, 4, "palm"), (5, 20, "jungle")], [(33, 33)])
    link(c, "south", 21, f"{SLUG}_walk_in", f"{SLUG}_walk_out", EMPTY)
    return close(c, g, rng, .6)


def creek(c, pts, g):
    """Riacho raso com pedras nas margens."""
    for x, z in stretch(pts, 2):
        if not k.inb(c, x, g, z) or k.get(c, x, g, z) not in gn.SOILS:
            continue
        k.put(c, x, g - 1, z, "minecraft:gravel" if noise(3, x, z, 2) > .5 else "minecraft:clay")
        k.put(c, x, g, z, WATER)
    for x, z in stretch(pts, 3) - stretch(pts, 2):
        if k.inb(c, x, g, z) and k.get(c, x, g, z) in gn.SOILS:
            k.put(c, x, g, z, "minecraft:mossy_cobblestone" if noise(5, x, z, 1.6) > .6 else "minecraft:mud")


def bridge(c, a, b_):
    """Ponte pênsil: tábuas com barriga de um bloco, cabos de corrente e quatro mastros."""
    n = max(abs(b_[0] - a[0]), abs(b_[1] - a[1]))
    for i in range(n + 1):
        x, z = round(a[0] + (b_[0] - a[0]) * i / n), round(a[1] + (b_[1] - a[1]) * i / n)
        s = math.sin(math.pi * i / n)
        for w in (-1, 0, 1):
            k.fill(c, x + w, DY - 1, z, x + w, DY + 4, z, AIR)
            if s < .35:
                k.put(c, x + w, DY, z, PLANK)
            elif s < .8:
                k.put(c, x + w, DY, z, flat(PLANK_SLAB))
            else:
                k.put(c, x + w, DY - 1, z, PLANK)
        for w in (-2, 2):
            v = DY if s < .8 else DY - 1
            k.put(c, x + w, v, z, FENCE)
            k.put(c, x + w, v + 1, z, FENCE)
    for (x, z), out in ((a, 0), (b_, 0)):
        for w in (-2, 2):
            k.fill(c, x + w, 1, z, x + w, DY + 4, z, POST)
            k.put(c, x + w, DY + 5, z, k.lantern())


# ----------------------------------------------------------------------------- recintos

def enclosure(c, f, H, rng, seed, high=4, wall=RBRICK):
    """Muro de contenção curvo com fosso seco por dentro. H guarda a altura do solo. Devolve o miolo útil."""
    cells = cells_of(c, f)
    d = distance(c, {(x, z) for x in range(c.sx) for z in range(c.sz) if (x, z) not in cells})
    inner = set()
    for x, z in cells:
        q = d[(x, z)]
        if q <= 1.3:
            t = G + high
            k.fill(c, x, 0, z, x, t - 1, z, wall if (x + z) % 7 else RTILES)
            k.put(c, x, G + 2, z, TEAL)
            k.put(c, x, t, z, flat(RSTONE_SLAB))
            k.fill(c, x, t + 1, z, x, c.sy - 1, z, AIR)
        elif q <= 4:
            k.put(c, x, 1, z, "minecraft:gravel" if noise(seed, x, z, 2) > .45 else "minecraft:coarse_dirt")
            k.put(c, x, 0, z, "minecraft:dirt")
            k.fill(c, x, 2, z, x, c.sy - 1, z, AIR)
        else:
            h = H(x, z) if q > 6 else min(H(x, z), G)
            k.fill(c, x, 0, z, x, h - 1, z, "minecraft:dirt" if h < G + 4 else "minecraft:stone")
            k.put(c, x, h, z, "minecraft:grass_block" if noise(seed + 3, x, z, 4) < .7 else "minecraft:coarse_dirt")
            if q <= 5:
                k.fill(c, x, 0, z, x, h, z, ROCKS[int(noise(seed + 4, x, z, 1.8) * 3.99)])
            k.fill(c, x, h + 1, z, x, c.sy - 1, z, AIR)
            inner.add((x, z))
    return inner, d


@piece(SLUG + "_field", title="Reserva do vale · recinto do campo", category="Genesis", function="recinto aberto com abrigo, bebedouro e casa do tratador", era=5,
       organization="Genesis Corporation", biomes=VALE, pool=[(SLUG + "_field", 1)], recovery=REC,
       manual=["O tratador entra pela casa ao sul: duas portas de aço e uma ponte sobre o fosso.",
               "Ponha comida no jurassicreborn:feeder do abrigo. O bebedouro já tem água."],
       floors=[("Casa do tratador e campo", 4, 9, 7), ("Mirante", 9, 14, 12)], validation="visual")
def field():
    """Campo de 40 blocos em leve encosta, cercado por muro curvo e fosso, com mirante de palha sobre a borda."""
    rng, g = random.Random(1932), G
    c = canvas(59, 27, 55)
    ground(c, g, "minecraft:grass_block", seed=195, margin=5, patch=("minecraft:podzol", .7))
    cx, cz = 35, 26
    f = lambda x, z: ((x - cx) / 21.5) ** 2 + ((z - cz) / 24) ** 2 + (noise(61, x, z, 11) - .5) * .28 <= 1 and x > 11
    H = lambda x, z: G + round(4.5 * max(0, min(1, (x - 34) / 16)) * (.35 + noise(62, x, z, 9)))
    inner, d = enclosure(c, f, H, rng, 63)
    water = pond(c, 30, 20, 6, 5, g, 7, 2)
    for x, z, r in ((40, 12, 2), (42, 13, 1), (48, 31, 3), (45, 34, 1), (24, 33, 2)):
        if (x, z) in inner:
            boulder(c, x, H(x, z), z, r, rng, ("minecraft:stone", "minecraft:andesite", "minecraft:mossy_cobblestone", "minecraft:stone"))
    for x, z, kd in ((26, 12, "palm"), (45, 20, "ginkgo"), (38, 40, "araucaria"), (47, 40, "palm"), (28, 40, "palm"), (36, 9, "palm")):
        if (x, z) in inner:
            h = max(v for v in range(c.sy) if k.get(c, x, v, z) in gn.SOILS + ROCKS) if (x, z) not in water else 0
            k.tree(c, x, h + 1, z, kd, rng) if h else None
    # Abrigo de palha com comedouro
    ax, az = 40, 27
    for x in range(ax - 5, ax + 6):
        for z in range(az - 4, az + 5):
            k.fill(c, x, g + 1, z, x, g + 9, z, AIR)
            k.fill(c, x, 0, z, x, g - 1, z, "minecraft:dirt")
            k.put(c, x, g, z, "minecraft:packed_mud" if noise(8, x, z, 2) > .45 else "minecraft:hay_block")
    for x in (ax - 4, ax, ax + 4):
        for z in (az - 3, az + 3):
            k.fill(c, x, g + 1, z, x, g + 5, z, S(LOG, axis="y"))
    for z in (az - 3, az + 3):
        k.fill(c, ax - 4, g + 5, z, ax + 4, g + 5, z, S(LOG, axis="x"))
    hip(c, ax - 4, az - 3, ax + 4, az + 3, g + 5, 2)
    for z in range(az - 2, az + 3):
        k.put(c, ax + 4, g + 1, z, RSTONE)
        k.put(c, ax + 4, g + 2, z, PLANK)
    eqf(c, ax + 1, g + 1, az, JR + "feeder", "west")
    k.put(c, ax - 3, g + 1, az - 2, S("minecraft:hay_block", axis="x"))
    k.put(c, ax - 3, g + 1, az - 1, S(JR + "paleo_bale_fern", axis="z"))
    # Mirante sobre o muro, ligado à passarela
    hx, hz = 15, 26
    look = {(x, z) for x in range(hx - 6, hx + 7) for z in range(hz - 6, hz + 7) if math.hypot(x - hx, z - hz) <= 5.4}
    boardwalk(c, look | stretch([(0, 26), (hx - 5, 26)]), DY, 5)
    hut(c, hx, hz, 5, FY, 4)
    for z in (hz - 3, hz + 2):
        k.put(c, hx + 2, FY, z, st(JR + "park_bench", facing="west", part="left"))
        k.put(c, hx + 2, FY, z + 1, st(JR + "park_bench", facing="west", part="right"))
        k.clear(c, hx + 2, FY, z, hx + 2, FY, z + 1)
        k.put(c, hx + 3, FY, z, S("refurbished_furniture:jungle_chair", facing="east", tucked=False))
    k.put(c, hx - 1, FY, hz - 4, "minecraft:cartography_table")
    chest(c, hx, FY, hz - 4, SLUG, "south", barrel=True)
    keeper(c, g, rng, f)
    # Descida do mirante à casa do tratador
    for x in range(8, 11):
        k.put(c, x, FY, 31, AIR)
    boardwalk(c, {(x, z) for x in (8, 9) for z in range(29, 33)}, DY, 5)
    k.fill(c, 8, FY, 28, 11, FY, 29, AIR)
    flight(c, 8, g + 1, 37, "north", 5, PLANK_STAIRS, 2, support=RSTONE)
    k.fill(c, 8, FY, 33, 9, FY + 2, 33, AIR)
    k.fill(c, 8, DY, 32, 9, DY, 32, PLANK)
    canopy(c, rng, g, [(5, 8, "palm"), (6, 17, "jungle"), (12, 5, "ginkgo"), (4, 49, "palm"), (22, 52, "palm")], [])
    link(c, "west", 26, f"{SLUG}_field_in", f"{SLUG}_field_out", EMPTY)
    return close(c, g, rng, .5)


def keeper(c, g, rng, f):
    """Casa do tratador: preparo de comida e eclusa para o campo."""
    x1, z1, x2, z2 = 4, 38, 15, 48
    y = g + 1
    k.fill(c, x1, g, z1, x2, g, z2, RSTONE)
    k.fill(c, x1, 1, z1, x2, g - 1, z2, "minecraft:dirt")
    k.fill(c, x1 + 1, y, z1 + 1, x2 - 1, y + 9, z2 - 1, AIR)
    panel_wall(c, x1, z1, x2, z2, y, 5, PLANK, top=S(LOG, axis="x"), every=5, glass=GLASS, win=(2, 3))
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            k.put(c, x, g, z, "immersiveengineering:concrete" if (x + z) % 6 else RTILES)
    roofs(c, [(x1, z1, x2, z2, "x")], y + 4, STEEL_STAIRS, STEEL_SLAB, lambda x, v, z: PLANK if (z - 43) % 3 else POST, over=1)
    for x in (8, 9):
        k.fill(c, x, y, z1, x, y + 1, z1, AIR)
        k.door(c, x, y, z1, "mcwdoors:jungle_tropical_door", "south", "left" if x == 9 else "right")
        k.put(c, x, y + 2, z1, S(LOG, axis="x"))
        k.fill(c, x, y, z1 - 1, x, y + 2, z1 - 1, AIR)
    # Eclusa: porta interna, corredor gradeado e porta externa no fosso
    ez = 43
    far = 15
    while far < 30 and not (f(far + 5, ez) and f(far + 4, ez) and f(far + 3, ez) and f(far + 2, ez)):
        far += 1
    for x in range(x2, far + 8):
        k.fill(c, x, 0, ez - 1, x, g, ez + 1, RSTONE)
        k.put(c, x, g, ez, GRATE)
        for z in (ez - 1, ez + 1):
            k.fill(c, x, y, z, x, y + 2, z, S(STEEL_BARS) if (x - x2) % 4 else STEEL_BLOCK)
        k.fill(c, x, y, ez, x, y + 2, ez, AIR)
        for z in (ez - 1, ez, ez + 1):
            k.put(c, x, y + 3, z, flat(STEEL_SLAB))
    for x in (x2, far + 7):
        k.put(c, x, y + 2, ez, STEEL_BLOCK)
        k.put(c, x, y + 3, ez, STEEL_BLOCK)
        k.door(c, x, y, ez, "mcwdoors:metal_reinforced_door", "east")
    # Preparo, estoque e mesa
    for z in range(40, 47):
        k.put(c, x1 + 1, y, z, S("mcwfurnitures:jungle_counter", facing="east") if z not in (42, 45) else "minecraft:smooth_quartz")
    k.put(c, x1 + 1, y + 1, 42, S("refurbished_furniture:jungle_cutting_board", facing="east"))
    k.put(c, x1 + 1, y + 1, 45, "supplementaries:jar")
    for x, b_ in ((6, "light_freezer"), (7, "light_freezer"), (8, "light_fridge")):
        eqf(c, x, y, z2 - 1, "refurbished_furniture:" + b_, "north")
    eqf(c, 10, y, z2 - 1, "create:millstone")
    eqf(c, 11, y, z2 - 1, "create:basin")
    for x, z in ((13, 47), (14, 47), (14, 46)):
        k.put(c, x, y, z, S(JR + "paleo_bale_fern", axis="x"))
    k.put(c, 14, y + 1, 47, S(JR + "paleo_bale_cycad", axis="z"))
    k.put(c, 14, y, 40, JR + "food_crate_herbivore")
    k.put(c, 14, y, 39, JR + "food_crate_omnivore")
    chest(c, 12, y, 39, SLUG + "_vet", "south")
    k.put(c, 9, y, 43, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
    k.put(c, 10, y, 43, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
    k.put(c, 9, y, 42, S("refurbished_furniture:jungle_chair", facing="south", tucked=False))
    k.put(c, 10, y, 44, S("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    for x, z in ((7, 41), (11, 41), (9, 45)):
        hang(c, x, y + 3, z, k.lantern(True))


@piece(SLUG + "_rock", title="Reserva do vale · recinto da rocha", category="Genesis", function="recinto rochoso com tocas, cascata e galeria de vidro", era=5,
       organization="Genesis Corporation", biomes=VALE, pool=[(SLUG + "_rock", 1)], recovery=REC,
       manual=["Do mirante, desça a escada até a galeria. O vidro olha para a poça e para as duas tocas.",
               "A porta de aço no fim da galeria dá no recinto. Mantenha fechada."],
       floors=[("Galeria e recinto", 4, 9, 7), ("Mirante", 9, 15, 12)], validation="visual")
def rock():
    """Anfiteatro de rocha: paredão curvo com tocas e cascata, poça ao centro e galeria de vidro sob o mirante."""
    rng, g = random.Random(1933), G
    c = canvas(55, 34, 51)
    ground(c, g, "minecraft:grass_block", seed=197, margin=5, patch=("minecraft:podzol", .6))
    cx, cz = 23, 25
    q = lambda x, z: math.hypot((x - cx) / 20.5, (z - cz) / 22.5) + (noise(71, x, z, 8) - .5) * .22
    for x in range(c.sx):  # paredão em estratos, mais alto a oeste
        for z in range(c.sz):
            v = q(x, z)
            if not .62 < v <= 1.03 or x > 40:
                continue
            up = 3 + 13 * max(0, min(1, (30 - x) / 22)) * (.55 + .7 * noise(72, x, z, 6))
            t = max(0, min(1, (v - .62) / .16)) * max(0, min(1, (1.03 - v) / .1))
            h = g + round(up * min(1, t * 1.15))
            for y in range(1, h + 1):
                k.put(c, x, y, z, ROCKS[int((y // 2 + noise(73, x, z, 6) * 5) % 4)])
            if h > g:
                k.put(c, x, h, z, "minecraft:moss_block" if noise(74, x, z, 3) < .6 else "minecraft:grass_block")
                k.fill(c, x, h + 1, z, x, c.sy - 1, z, AIR)
            if h > g + 6 and rng.random() < .1:
                k.put(c, x, h + 1, z, "minecraft:fern")
    floor_ = {(x, z) for x in range(c.sx) for z in range(c.sz) if q(x, z) <= .66 and x <= 40}
    for x, z in floor_:
        if k.is_air(c, x, g + 1, z):
            k.put(c, x, g, z, "minecraft:coarse_dirt" if noise(75, x, z, 4) > .5 else "minecraft:podzol" if noise(76, x, z, 3) > .6 else "minecraft:grass_block")
    # Tocas a oeste, com laje de pedra e cama de folhas
    for z0, w in ((17, 2), (31, 3)):
        for x in range(3, 14):
            for z in range(z0 - w, z0 + w + 1):
                h = 3 if abs(z - z0) < w else 2
                if q(x, z) < .97 and x > 5:
                    k.fill(c, x, g + 1, z, x, g + h, z, AIR)
                    k.put(c, x, g, z, "minecraft:podzol" if noise(77, x, z, 2) > .4 else "minecraft:hay_block")
        k.put(c, 6, g + 3, z0, LANT)
        k.put(c, 7, g + 1, z0 + 1, S("minecraft:bone_block", axis="x"))
    # Cascata do paredão norte até a poça
    fall = 21
    ys = [y for y in range(c.sy) if (fall, y, 9) in c.blocks and c.blocks[(fall, y, 9)][0] not in HOLLOW]
    top = max(max(ys), g + 6)
    for z in range(6, 11):
        k.fill(c, fall - 2, g, z, fall + 2, top - 1, z, "minecraft:stone")
        k.fill(c, fall - 2, top, z, fall + 2, top, z, "minecraft:mossy_cobblestone")
    k.fill(c, fall, g, 9, fall, top - 1, 10, AIR)
    k.fill(c, fall, g, 10, fall, top, 10, WATER)
    k.put(c, fall, top, 9, WATER)
    for x in (fall - 1, fall + 1):
        k.fill(c, x, g + 1, 10, x, top + 1, 10, ROCKS[2])
    k.fill(c, fall, g, 9, fall, top - 1, 9, "minecraft:stone")
    pond(c, 24, 17, 7, 6, g, 9, 2, "minecraft:mud")
    k.fill(c, fall, g, 11, fall, g, 13, WATER)
    for x, z, r in ((29, 31, 2), (27, 33, 1), (16, 24, 2), (33, 21, 1), (20, 35, 2)):
        boulder(c, x, g, z, r, rng, ("minecraft:stone", "minecraft:andesite", "minecraft:mossy_cobblestone", "minecraft:stone"))
    k.fill(c, 26, g + 1, 27, 31, g + 1, 27, S("minecraft:jungle_log", axis="x"))
    k.put(c, 31, g + 2, 27, S("minecraft:jungle_log", axis="x"))
    eqf(c, 24, g + 1, 29, JR + "feeder", "north")
    k.tree(c, 17, g + 1, 29, "palm", rng)
    k.tree(c, 30, g + 1, 14, "palm", rng)
    gallery(c, g, rng)
    canopy(c, rng, g, [(50, 8, "palm"), (47, 43, "ginkgo"), (44, 6, "araucaria"), (51, 36, "palm")], [])
    link(c, "east", 25, f"{SLUG}_rock_in", f"{SLUG}_rock_out", EMPTY)
    for x in range(c.sx):  # samambaia só fica onde a rocha tem musgo
        for z in range(c.sz):
            for v in range(1, c.sy):
                if k.get(c, x, v, z).startswith("minecraft:fern") and "cobble" in k.get(c, x, v - 1, z):
                    k.put(c, x, v, z, AIR)
    return close(c, g, rng, .5)


def gallery(c, g, rng):
    """Galeria semienterrada com vitrine curva, mirante de palha por cima e escada entre os dois."""
    y = g + 1
    for z in range(13, 39):
        for x in range(37, 47):
            bow = 38 + round(((z - 25.5) / 13) ** 2 * 3)
            if x < bow:
                continue
            wall_ = x == bow or x == 46 or z in (13, 38)
            k.fill(c, x, 1, z, x, g, z, RSTONE)
            if wall_:
                view = x == bow and 15 < z < 36
                for v in range(y, y + 4):
                    k.put(c, x, v, z, (GLASS_BLOCK if z % 5 else STEEL_BLOCK) if view and y < v < y + 3 or view and v == y and False else RSTONE if v == y else RBRICK)
            else:
                k.fill(c, x, y, z, x, y + 3, z, AIR)
                k.put(c, x, g, z, "minecraft:polished_deepslate" if x % 3 else TEAL)
            k.put(c, x, y + 4, z, PLANK if 18 <= z <= 32 else RSTONE)
            if not 17 <= z <= 33:
                k.put(c, x, y + 5, z, "minecraft:moss_block")
                if rng.random() < .5:
                    k.put(c, x, y + 6, z, "minecraft:fern")
    hx, hz = 42, 25
    look = {(x, z) for x in range(hx - 6, hx + 7) for z in range(hz - 7, hz + 8) if math.hypot(x - hx, (z - hz) * .85) <= 5.4}
    boardwalk(c, look | stretch([(54, 25), (hx + 5, 25)]), DY, 5, legs=0)
    for x in (48, 52):
        for z in (23, 27):
            k.fill(c, x, 1, z, x, DY - 1, z, POST)
    hut(c, hx, hz, 5, FY, 4)
    for i in range(8):  # os esteios param no deque: a galeria fica livre
        a = i * math.pi / 4 + math.pi / 8
        x, z = round(hx + 5 * math.cos(a)), round(hz + 5 * math.sin(a))
        for v in range(y, y + 4):
            if 39 < x < 46:
                k.put(c, x, v, z, AIR)
    # Escada interna junto à parede leste
    for i in range(5):
        k.fill(c, 45, y + i, 30 - i, 45, y + i, 30 - i, k.stair(PLANK_STAIRS, "north"))
        k.fill(c, 45, y + i + 1, 30 - i, 45, y + i + 4, 30 - i, AIR)
        k.fill(c, 45, y, 30 - i, 45, y + i - 1, 30 - i, RSTONE) if i else None
    k.put(c, 45, DY, 25, PLANK)
    k.fill(c, 45, FY, 25, 45, FY + 2, 25, AIR)
    for z in range(27, 31):
        k.put(c, 44, FY, z, FENCE)
    k.put(c, 45, FY, 31, FENCE)
    # Vitrines, bancos, painel do tratador e porta para o recinto
    for z in (18, 22, 29, 33):
        k.put(c, 42, y, z, st(JR + "park_bench", facing="west", part="left"))
        k.put(c, 42, y, z + 1, AIR)
        k.put(c, 42, y, z, k.stair("minecraft:jungle_stairs", "east"))
        k.put(c, 42, y, z + 1, k.stair("minecraft:jungle_stairs", "east"))
    for z in (15, 16, 17):
        k.put(c, 45, y, z, "factory_blocks:metalbox" if z % 2 else "factory_blocks:pgcircuit")
        k.put(c, 45, y + 1, z, S("refurbished_furniture:television", facing="west", powered=False) if z != 16 else S("refurbished_furniture:computer", facing="west", powered=False))
    for z in (20, 22):
        k.put(c, 45, y, z, RSTONE)
        k.put(c, 45, y + 1, z, S("minecraft:bone_block", axis="y") if z == 20 else JR + "amber_block")
        k.put(c, 45, y + 2, z, GLASS_BLOCK)
    chest(c, 44, y, 14, SLUG + "_vet", "south")
    chest(c, 44, y, 37, SLUG, "north")
    k.put(c, 43, y, 14, S("refurbished_furniture:birch_storage_cabinet", facing="south", hinge="left", open=False))
    x = 41
    while k.is_air(c, x, y, 36) and x > 36:
        x -= 1
    k.fill(c, x, y, 36, x, y + 1, 36, AIR)
    k.door(c, x, y, 36, "mcwdoors:metal_reinforced_door", "west")
    for a in range(33, x):
        k.fill(c, a, y, 36, a, y + 2, 36, AIR)
        k.put(c, a, g, 36, RSTONE)
    for z in (16, 21, 26, 34):
        k.put(c, 43, y + 4, z, LANT) if z in (16, 34) else hang(c, 43, y + 3, z, k.lantern(True), chain=False)
    eqf(c, 41, FY + 2, 21, JR + "white_security_camera", "west") if not k.is_air(c, 42, FY + 2, 21) else None
