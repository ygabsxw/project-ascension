"""Assentamento de cúpulas: praça-jardim com poço de mergulho, bairro de casas, fazenda de algas e mercado."""
from structures_p19.mar_comum import *
from structures_p19.mar_abissal import G, F, legs, minisub

SLUG = "p19_sea_dome_settlement"
WHITE, PRIS, CLEAR = "minecraft:white_concrete", "minecraft:prismarine_bricks", "minecraft:light_blue_stained_glass"
BASE = "minecraft:dark_prismarine"
COPPER = "minecraft:waxed_cut_copper"
FLOOR = "minecraft:smooth_quartz"
WOOD = "minecraft:cherry_planks"
OCEANS_ = ["minecraft:deep_lukewarm_ocean", "minecraft:deep_ocean", "minecraft:lukewarm_ocean", "minecraft:deep_cold_ocean"]
Y = F + 1
RF = "refurbished_furniture:"
LOOT = {
    SLUG: table((3, [("dried_kelp", 4), ("bread", 3), ("glass_bottle", 2), ("prismarine_shard", 3), ("paper", 2)]),
                (1, [("nautilus_shell", 2), ("spyglass", 1), ("name_tag", 1), ("music_disc_wait", 1)])),
    SLUG + "_home": table((2, [("cooked_cod", 3), ("book", 3), ("white_wool", 2), ("candle", 3), ("sugar", 2)]),
                          (1, [("clock", 2), ("lead", 1), ("golden_carrot", 2)])),
    SLUG + "_farm": table((3, [("kelp", 5), ("dried_kelp_block", 2), ("bone_meal", 4), ("sea_pickle", 3)]),
                          (1, [("create:andesite_alloy", 3), ("shears", 2), ("create_submarine:phycological_membrane", 1)])),
    SLUG + "_market": table((3, [("emerald", 2), ("cooked_salmon", 3), ("honey_bottle", 2), ("copper_ingot", 4), ("cyan_dye", 2)]),
                            (1, [("create_submarine:pressure_goggles", 1), ("create:brass_ingot", 2), ("turtle_helmet", 1)]))}
DRY = "O interior fica seco enquanto a casca estiver inteira. Entre pelo poço da praça ou pelo poço de carga do mercado, subindo por baixo."
REC = "Bombas, tanques e compressores saem com chave do Create; o resto, com picareta de ferro. Antes de tirar vidro, feche a porta estanque da ala."


def ell(cx, cz, r, ry, wall=3):
    """pred de cúpula: parede reta de wall blocos e elipsoide por cima."""
    def f(x, y, z):
        d2 = (x - cx) ** 2 + (z - cz) ** 2
        if y <= F + wall:
            return y >= F - 1 and d2 <= (r + .35) ** 2
        return d2 / (r + .35) ** 2 + ((y - F - wall) / (ry + .35)) ** 2 <= 1
    return f


def ribs(cx, cz, r, ry, n, rings=(), twist=0, wall=3, frame=WHITE, node=LANT, panel=CLEAR):
    """Material da cúpula: n gomos e anéis nas elevações dadas (0 a 1), ou malha em losangos com twist."""
    arc = (r + ry) * math.pi / 4

    def f(x, y, z):
        rho = math.hypot(x - cx, z - cz)
        t = math.atan2(z - cz, x - cx) / math.tau * n
        el = math.asin(min(1, max(0, (y - F - wall) / ry))) / (math.pi / 2)
        near = lambda a: abs(a - round(a)) * math.tau / n * rho < .58
        a, b_ = (near(t + el * twist), near(t - el * twist)) if twist else (near(t), any(abs(el - q) * arc < .55 for q in rings))
        if a and b_ and rho > 2.5:
            return node
        return frame if a or b_ else panel
    return f


def ring_plate(cx, cz, top, band=COPPER, bay=30, wall=3):
    """Pé da cúpula: base escura, parede com janelas por vãos e anel de cobre; acima usa top."""
    def f(x, y, z):
        if y <= F:
            return BASE if y < F else "minecraft:prismarine"
        if y > F + wall:
            return top(x, y, z)
        a = math.degrees(math.atan2(z - cz, x - cx)) % bay
        if y == F + wall:
            return band
        return PRIS if min(a, bay - a) < bay / 6 or y == F + 1 else CLEAR
    return f


def port(c, side, at, name, target, pool, length):
    """Túnel de acoplamento claro com antepara e porta estanque."""
    x, y, z = neck(c, side, at, Y, length, PRIS, CLEAR)
    place_jigsaw(c, x, y, z, f"{side}_up", f"ascension:{name}", f"ascension:{target}" if ":" not in target else target, pool if ":" in pool else "ascension:" + pool)


def seal(c, seed, slug, spots=(), box=None):
    """Leito claro com recife vivo só do lado molhado; confere a vedação."""
    rng = random.Random(seed)
    apron(c, G, seed, 6, 2, ("minecraft:sand", "minecraft:sand", "minecraft:gravel", "minecraft:sand"), "minecraft:sandstone", spots=spots)
    k.weather(c, rng, .05, vegetation=False, roof_holes=False, glass_loss=0, debris=False, lights_off=.4, cobwebs=False)
    rehang(c)
    k.finish(c)
    reef(c, rng, (0, 0, 0, c.sx - 1, G + 2, c.sz - 1), .42, CORALS_WARM, kelp_p=.05, kelp_h=(4, 13), pickle_p=.05, grass_p=.2, coralize_p=0, lichen_p=0)
    soak(c)
    seal_report(c, slug)
    c.finished = True
    return c


def inward(dx, dz):
    return ("west" if dx > 0 else "east") if abs(dx) > abs(dz) else ("north" if dz > 0 else "south")


def rim(core, y, cx, cz, sel=lambda dx, dz: True):
    """Células do piso y encostadas na casca, em ordem de ângulo."""
    out = [(x, z) for x, v, z in core if v == y and sel(x - cx, z - cz) and any((x + a, y, z + e) not in core for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    return sorted(out, key=lambda p: math.atan2(p[1] - cz, p[0] - cx))


def line_up(c, cells, y, cx, cz, items):
    """Distribui móveis pela parede curva, todos virados para o centro. None deixa vão."""
    for i, (x, z) in enumerate(cells):
        it = items[i % len(items)]
        if it is None or not k.is_air(c, x, y, z):
            continue
        low, high = it if isinstance(it, tuple) else (it, None)
        for v, b_ in ((y, low), (y + 1, high)):
            if b_ is None:
                continue
            if b_.startswith("!"):
                eqf(c, x, v, z, b_[1:], inward(x - cx, z - cz))
                continue
            known = states().get(b_, {})
            kw = {"facing": inward(x - cx, z - cz)} if "facing" in known and inward(x - cx, z - cz) in known["facing"] else {}
            if b_.endswith("barrel"):
                kw = {"facing": "up", "open": False}
            k.put(c, x, v, z, st(b_, **kw))


def lawn(c, x, z, y, rng, flowers=.5):
    """Canteiro: solo sobre a laje e planta baixa."""
    k.put(c, x, y, z, "minecraft:grass_block" if rng.random() < .75 else "minecraft:moss_block")
    if rng.random() < flowers:
        k.put(c, x, y + 1, z, rng.choice(["minecraft:azalea", "minecraft:flowering_azalea", "minecraft:fern", "minecraft:pink_tulip", "minecraft:blue_orchid",
                                          "minecraft:allium", "minecraft:short_grass", "minecraft:oxeye_daisy", "minecraft:lily_of_the_valley"]), keep=True)


def cherry(c, x, y, z, h, rng, r=2.6):
    """Cerejeira de copa larga em duas camadas, com galho lateral."""
    k.fill(c, x, y, z, x, y + h, z, S("minecraft:cherry_log", axis="y"))
    dx, dz = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
    k.put(c, x + dx, y + h - 1, z + dz, S("minecraft:cherry_log", axis="x" if dx else "z"))
    for a in range(-4, 5):
        for e in range(-4, 5):
            for v in range(-1, 3):
                q = math.hypot((a - dx * .5) / (r + .6), (e - dz * .5) / (r + .6)) ** 2 + ((v - .3) / 2) ** 2
                if q < 1 - .3 * noise(x + v, a + 9, e + 9, 1.5):
                    k.put(c, x + a, y + h + v, z + e, S("minecraft:cherry_leaves", persistent=True, distance=1, waterlogged=False), keep=True)


@natural(SLUG, title="Assentamento das cúpulas", category="cidade submersa", function="praça central, respiro e poço de mergulho", era=6,
         organization="Abyssal Research", biomes=OCEANS_, placement=place("seabed", G, 72, 3, 100),
         floors=[("Praça e salas", F, F + 5, F + 3), ("Galeria alta", F + 5, F + 17, F + 8)], loot=LOOT, pools={},
         manual=[DRY, "A praça tem quatro túneis: casas ao norte e ao sul, fazenda a leste e mercado a oeste. Cada um tem duas portas estanques.",
                 "As quatro salas sob a galeria são clínica, escola, café e administração. Duas escadas sobem às hortas da galeria."],
         recovery=REC, validation="visual")
def plaza():
    """Cúpula em doze gomos de 35 blocos: lago-poço no centro, cerejeiras, quatro salas e galeria de hortas."""
    c = canvas(47, 32, 47)
    m, R = 23, 17
    rng = random.Random(1960)
    pred = ell(m, m, R, 13)
    core = skin(c, (4, F - 1, 4, 42, F + 18, 42), pred, ring_plate(m, m, ribs(m, m, R, 13, 12, (.33, .66)), bay=15))
    below(c, core, F, BASE)
    hyp = lambda x, z: math.hypot(x - m, z - m)

    def paving(x, z):
        d = hyp(x, z)
        if d > 10.4:
            return WOOD if min(abs(x - m), abs(z - m)) > 3 else FLOOR
        if d > 9.3 or min(abs(x - m), abs(z - m)) == 0:
            return "minecraft:prismarine"
        return FLOOR if (x + z) % 2 else "minecraft:polished_diorite"
    level(c, core, F, paving)
    # Lago-poço: água do piso ao leito, com borda de cobre
    for x in range(m - 5, m + 6):
        for z in range(m - 5, m + 6):
            d = hyp(x, z)
            if d <= 3.3:
                k.fill(c, x, G + 1, z, x, F, z, WATER)
            elif d <= 4.4:
                k.fill(c, x, F - 2, z, x, F - 1, z, STEEL)
                k.put(c, x, F, z, COPPER)
                if not (x == m or z == m) and d > 3.6:
                    k.put(c, x, Y, z, k.slab("minecraft:waxed_cut_copper_slab"))
    # Jardins em quatro arcos com cerejeiras e bancos
    for x in range(m - 9, m + 10):
        for z in range(m - 9, m + 10):
            if 5.2 < hyp(x, z) <= 8.3 and min(abs(x - m), abs(z - m)) > 2:
                lawn(c, x, z, F, rng, .55)
    for a, e, h in ((-1, -1, 7), (1, 1, 6), (1, -1, 5), (-1, 1, 5)):
        k.fill(c, m + a * 5, Y, m + e * 5, m + a * 5, Y, m + e * 5, AIR)
        cherry(c, m + a * 5, Y, m + e * 5, h, rng, 2.8 if h > 5 else 2.1)
    for a in (-1, 1):
        for e in (-1, 1):
            k.put(c, m + a * 3, Y, m + e * 8, S("another_furniture:cherry_bench", facing="north" if e > 0 else "south", back=True, horizontal_1="single", horizontal_2="single", waterlogged=False))
            k.put(c, m + a * 8, Y, m + e * 3, S("another_furniture:cherry_bench", facing="west" if a > 0 else "east", back=True, horizontal_1="single", horizontal_2="single", waterlogged=False))
    # Galeria: anel elevado com guarda-corpo e pilares
    for x, v, z in core:
        d = hyp(x, z)
        if v == F + 5 and d > 10.4:
            k.put(c, x, v, z, WOOD if d > 11.4 else COPPER)
        if v == F + 6 and 10.4 < d <= 11.4:
            k.put(c, x, v, z, RAIL)
    for i in range(16):
        a = i * math.pi / 8 + math.pi / 16
        x, z = round(m + 10.9 * math.cos(a)), round(m + 10.9 * math.sin(a))
        if min(abs(x - m), abs(z - m)) > 3:
            k.fill(c, x, Y, z, x, F + 4, z, "minecraft:quartz_pillar")
    rooms_(c, core, m, rng)
    for sx in (-1, 1):  # escadas curtas junto aos jardins
        flight(c, m + 2 * sx, Y, m + 9 * sx, "east" if sx > 0 else "west", 5, "minecraft:cherry_stairs", 1, support=WOOD)
        flight(c, m + 2 * sx, Y, m + 8 * sx, "east" if sx > 0 else "west", 5, "minecraft:cherry_stairs", 1, support=WOOD)
        for q in (7, 8):
            for z in (8, 9):
                k.put(c, m + q * sx, F + 6, m + z * sx, AIR)
    # Hortas da galeria
    cells = rim(core, F + 6, m, m)
    line_up(c, cells, F + 6, m, m, [("minecraft:composter", "minecraft:flowering_azalea"), "minecraft:rooted_dirt", "minecraft:rooted_dirt", None, "another_furniture:cyan_sofa", None,
                                    "minecraft:rooted_dirt", "minecraft:rooted_dirt", "minecraft:barrel", None, "minecraft:bookshelf", None])
    for x, z in cells:
        if k.get(c, x, F + 6, z) == "minecraft:rooted_dirt":
            k.put(c, x, F + 6, z, "minecraft:moss_block")
            k.put(c, x, F + 7, z, rng.choice(["minecraft:sweet_berry_bush", "minecraft:fern", "minecraft:azalea", "minecraft:potted_fern"]).replace("minecraft:potted_fern", "minecraft:flowering_azalea"), keep=True)
    eq(c, m + 13, F + 6, m, "create_submarine:sonar", face="floor", facing="west")
    # Lustre de cobre pendurado do nó central
    for v in range(F + 11, F + 16):
        k.put(c, m, v, m, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
    for a, e in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
        k.put(c, m + a, F + 10, m + e, COPPER if abs(a) + abs(e) < 2 else LANT)
    # Contrafortes externos, lanterna de topo e pernas
    for i in range(12):
        a = i * math.pi / 6 + math.pi / 12
        for v in range(G, F + 6):
            r = R + 1.2 + max(0, F + 2 - v) * .5
            k.put(c, round(m + r * math.cos(a)), v, round(m + r * math.sin(a)), COPPER if v % 4 else WHITE, keep=True)
        k.put(c, round(m + (R + 1.2) * math.cos(a)), F + 6, round(m + (R + 1.2) * math.sin(a)), LANT, keep=True)
    disc(c, m, F + 17, m, 2, COPPER)
    k.fill(c, m, F + 18, m, m, F + 21, m, "create:industrial_iron_block")
    k.put(c, m, F + 22, m, LANT)
    legs(c, [(round(m + r * math.cos(t)), round(m + r * math.sin(t))) for r, n in ((8, 6), (14, 10)) for t in [j * math.tau / n + .3 for j in range(n)]], F - 2)
    for side, wing, pool in (("north", "homes", "homes"), ("south", "homes", "homes"), ("east", "farm", "farm"), ("west", "market", "market")):
        port(c, side, m, f"{SLUG}_{wing}_out", f"{SLUG}_{wing}_in", f"{SLUG}_{pool}", 8)
        dx, dz = VEC[side]
        for q in (17, 20):
            bulkhead(c, m + dx * q, Y, m + dz * q, "z" if dx == 0 else "x", WHITE, facing=side)
        hang(c, m + dx * 13, F + 4, m + dz * 13, "minecraft:sea_lantern", chain=False)
        for q in (12, 13, 14):  # floreiras e banco encostados nas paredes do corredor
            for s_ in (-3, 3):
                x, z = m + dx * q + abs(dz) * s_, m + dz * q + abs(dx) * s_
                k.put(c, x, Y, z, S("minecraft:cherry_slab", type="top", waterlogged=False) if q == 13 else "minecraft:moss_block", keep=True)
                if q != 13:
                    k.put(c, x, Y + 1, z, "minecraft:flowering_azalea" if q == 12 else "minecraft:fern", keep=True)
    return seal(c, 1961, SLUG, {(m + a, m + e) for a in range(-13, 14) for e in range(-13, 14)})


def rooms_(c, core, m, rng):
    """Quatro salas em leque sob a galeria, com frente envidraçada e porta-arco na diagonal."""
    kits = {(1, -1): ([("minecraft:smooth_quartz", "minecraft:brewing_stand"), "minecraft:smooth_quartz", RF + "light_fridge", None, ("minecraft:smooth_quartz", "supplementaries:jar"), "minecraft:cauldron", "minecraft:barrel"], "minecraft:light_blue_concrete"),
            (1, 1): (["minecraft:bookshelf", ("minecraft:bookshelf", "minecraft:bookshelf"), ("minecraft:bookshelf", "minecraft:bookshelf"), "minecraft:lectern", ("minecraft:chiseled_bookshelf", "minecraft:potted_fern")], "minecraft:yellow_concrete"),
            (-1, 1): ([(RF + "light_stove", None), ("minecraft:smooth_quartz", "supplementaries:jar"), "minecraft:barrel", ("minecraft:smooth_quartz", "minecraft:potted_flowering_azalea_bush"), RF + "light_fridge"], "minecraft:orange_concrete"),
            (-1, -1): ([("factory_blocks:metalbox", "factory_blocks:circuit"), ("factory_blocks:pgcircuit", "computercraft:monitor_normal"), ("factory_blocks:metalbox", RF + "computer"), "minecraft:bookshelf", ("minecraft:barrel", "minecraft:potted_fern")], "minecraft:cyan_concrete")}
    for (sx, sz), (items, color) in kits.items():
        sel = lambda dx, dz: dx * sx > 3 and dz * sz > 3 and math.hypot(dx, dz) > 10.4
        for x, v, z in core:
            dx, dz = x - m, z - m
            d = math.hypot(dx, dz)
            if not Y <= v <= F + 4 or not sel(dx, dz):
                continue
            wall = abs(dx) == 4 or abs(dz) == 4
            front = d <= 11.4
            if front and abs(abs(dx) - abs(dz)) <= 1 and v < F + 4:
                k.put(c, x, v, z, AIR)
            elif front or wall:
                k.put(c, x, v, z, color if v == F + 4 else WHITE if wall or v == Y or (dx + dz) % 4 == 0 else CLEAR)
        cells = rim(core, Y, m, m, lambda dx, dz: sel(dx, dz) and abs(dx) > 4 and abs(dz) > 4)
        line_up(c, cells, Y, m, m, items)
        hang(c, m + 9 * sx, F + 4, m + 9 * sz, "minecraft:sea_lantern", chain=False)
        hang(c, m + 11 * sx, F + 4, m + 7 * sz, "minecraft:sea_lantern", chain=False)
        px, pz = m + 9 * sx, m + 9 * sz
        if (sx, sz) == (1, -1):  # clínica: dois leitos e mesa de exame
            for x, z in ((m + 12, m - 6), (m + 6, m - 12)):
                r = Room(c, x - 1, z - 1, x + 1, z + 1, Y, 4, rng=rng)
                bed(r, x, z, "south" if x > m + 8 else "north", "white")
            k.put(c, px, Y, pz, FLOOR)
            k.put(c, px, Y + 1, pz, "supplementaries:jar")
        elif (sx, sz) == (1, 1):  # escola: carteiras e quadro
            for x, z in ((m + 7, m + 10), (m + 10, m + 7), (m + 9, m + 10), (m + 10, m + 9)):
                k.put(c, x, Y, z, RF + "cherry_table", keep=True)
            for x, z in ((m + 7, m + 9), (m + 11, m + 8)):
                k.put(c, x, Y, z, S(RF + "cherry_chair", facing="south", tucked=False), keep=True)
            k.put(c, m + 12, Y, m + 6, "supplementaries:globe")
        elif (sx, sz) == (-1, 1):  # café: mesinhas
            for x, z in ((m - 7, m + 10), (m - 10, m + 7)):
                k.put(c, x, Y, z, RF + "cherry_table")
                k.put(c, x - 1, Y, z, S(RF + "cherry_chair", facing="east", tucked=False), keep=True)
                k.put(c, x, Y, z + 1, S(RF + "cherry_chair", facing="north", tucked=False), keep=True)
        else:  # administração: ar, água e reserva
            for i, b_ in enumerate(("create_submarine:iron_pressurizer", "pneumaticcraft:air_compressor", "mekanism:basic_fluid_tank")):
                eqf(c, m - 7 - i * 2, Y, m - 10 + i, b_, "south")
            k.put(c, m - 10, Y, m - 6, "minecraft:cartography_table")
            chest(c, m - 12, Y, m - 6, SLUG, "east")


@piece(SLUG + "_homes", title="Assentamento das cúpulas · casas", category="moradia", function="Quatro casas em cúpula e jardim de inverno",
       era=6, organization="Abyssal Research", biomes=OCEANS_, pool=[(SLUG + "_homes", 1)],
       floors=[("Térreo das casas", F, F + 4, F + 3), ("Quartos no jirau", F + 5, F + 11, F + 7)],
       manual=[DRY, "Cada casa tem cozinha e sala embaixo e cama no jirau, com escada de marinheiro. As cores da base distinguem as famílias."], recovery=REC, validation="visual")
def homes():
    """Cacho de sete cúpulas: dois vestíbulos, quatro casas coloridas e um jardim de inverno ao fundo."""
    c = canvas(43, 24, 43)
    rng = random.Random(1962)
    hubs = [(21, 12, 5, 5), (21, 23, 5, 5), (21, 34, 5, 6)]
    fam = [(10, 12, "orange", "blue", 1), (32, 12, "cyan", "yellow", -1), (11, 26, "yellow", "red", 1), (31, 26, "pink", "purple", -1)]
    preds = [ell(x, z, r, ry) for x, z, r, ry in hubs] + [ell(x, z, 6, 6) for x, z, *_ in fam]
    pred = lambda x, y, z: any(p(x, y, z) for p in preds)
    looks = [ring_plate(x, z, ribs(x, z, r, ry, 6, (.5,), panel="minecraft:cyan_stained_glass"), bay=36) for x, z, r, ry in hubs]
    looks += [ring_plate(x, z, ribs(x, z, 6, 6, 8, (.45,)), f"minecraft:{col}_concrete", 45) for x, z, col, *_ in fam]
    centers = [(h[0], h[1], h[2]) for h in hubs] + [(f[0], f[1], 6) for f in fam]

    def plate(x, y, z):
        i = min((j for j in range(7) if preds[j](x, y, z)), key=lambda j: -math.hypot(x - centers[j][0], z - centers[j][1]) / centers[j][2])
        return looks[i](x, y, z)
    core = skin(c, (2, F - 1, 4, 40, F + 11, 41), pred, plate)
    below(c, core, F, BASE)
    inside = lambda i, x, y, z: preds[i](x, y, z)
    level(c, core, F, lambda x, z: WOOD if any(inside(j, x, F, z) for j in range(3, 7)) else FLOOR if (x + z) % 2 else "minecraft:prismarine")
    for i, (hx, hz, col, bedc, s) in enumerate(fam, 3):
        p = preds[i]
        wall = {(x, y, z) for x, y, z in core if p(x, y, z) and not all(p(x + a, y + d, z + e) for a, d, e in N6)}
        for x, y, z in wall:
            if y > F:
                k.put(c, x, y, z, WHITE if y != F + 3 else f"minecraft:{col}_concrete")
        dz = hz if hz == 12 else 24
        door = [x for x, y, z in wall if y == Y and z == dz]
        for x in door:
            k.fill(c, x, Y, dz, x, Y + 1, dz, AIR)
        x = door[0]
        k.door(c, x, Y, dz, "mcwdoors:cherry_glass_door" if "mcwdoors:cherry_glass_door" in states() else "minecraft:cherry_door", "east" if s > 0 else "west")
        house_(c, core, p, hx, hz, s, col, bedc, dz, rng)
    # Vestíbulos: bancos, plantas e luz; jardim de inverno no fundo
    for x, z in ((21, 12), (21, 23)):
        hang(c, x, F + 5, z, LANT)
    for x, z in ((18, 9), (24, 9), (18, 15), (24, 15), (18, 20), (24, 20)):
        k.put(c, x, Y, z, "minecraft:potted_flowering_azalea_bush", keep=True)
    for x in (17, 25):
        k.put(c, x, Y, 22, "minecraft:barrel", keep=True)
    for x, v, z in core:
        if v == F and (x - 21) ** 2 + (z - 34) ** 2 <= 20 and abs(x - 21) > 1 or v == F and z > 36 and abs(x - 21) <= 3 and (x - 21) ** 2 + (z - 34) ** 2 <= 20:
            lawn(c, x, z, F, rng, .6)
    k.put(c, 18, Y, 35, AIR)
    cherry(c, 18, Y, 35, 4, rng, 1.8)
    k.put(c, 21, Y, 36, S("another_furniture:cherry_bench", facing="north", back=True, horizontal_1="single", horizontal_2="single", waterlogged=False))
    chest(c, 24, Y, 32, SLUG + "_home", "west")
    legs(c, [(x + a, z + e) for x, z, r in centers for a, e in ((-3, 0), (3, 0), (0, 3))], F - 2)
    for x, z, r in centers:  # fecho de cobre
        ry = 6 if r == 6 or z == 34 else 5
        k.put(c, x, F + 4 + ry, z, COPPER, keep=True)
        k.put(c, x, F + 5 + ry, z, S("minecraft:waxed_lightning_rod") if "minecraft:waxed_lightning_rod" in states() else COPPER, keep=True)
    port(c, "north", 21, SLUG + "_homes_in", SLUG + "_homes_out", EMPTY, 8)
    bulkhead(c, 21, Y, 5, "z", WHITE, facing="north")
    return seal(c, 1963, SLUG + "_homes", {(x + a, z + e) for x, z, r in centers for a in range(-3, 4) for e in range(-3, 4)})


def house_(c, core, p, hx, hz, s, col, bedc, dz, rng):
    """Casa de 11 blocos: cozinha no arco dos fundos, mesa, sofá e jirau com cama. s = lado da porta."""
    air = lambda x, y, z: (x, y, z) in core and k.is_air(c, x, y, z)
    # Jirau na metade oposta à porta
    for x, y, z in core:
        if y == F + 5 and p(x, y, z) and k.is_air(c, x, y, z) and (hx - x) * s >= 0:
            k.put(c, x, y, z, WOOD)
            if x == hx:
                k.put(c, x, F + 6, z, S("minecraft:cherry_fence"))
    ladder(c, hx + s, Y, F + 5, hz - 4, "south")
    k.put(c, hx + s, F + 5, hz - 4, S("minecraft:ladder", facing="south", waterlogged=False))
    for v in range(Y, F + 6):
        k.put(c, hx + s, v, hz - 5, WOOD) if k.is_air(c, hx + s, v, hz - 5) else None
    k.put(c, hx, F + 6, hz - 4, AIR)
    if k.is_air(c, hx, F + 5, hz - 4):
        k.put(c, hx, F + 5, hz - 4, WOOD)
    # Cozinha e estante na parede curva
    back = rim(core, Y, hx, hz, lambda dx, dz_: p(hx + dx, Y, hz + dz_) and dx * -s > 1)
    line_up(c, [q for q in back if k.is_air(c, q[0], Y, q[1])], Y, hx, hz,
            [("minecraft:smooth_quartz", "supplementaries:jar"), RF + "light_stove", ("minecraft:smooth_quartz", None), "minecraft:cauldron", RF + "light_fridge", ("minecraft:bookshelf", "minecraft:potted_fern"), "minecraft:barrel"])
    front = rim(core, Y, hx, hz, lambda dx, dz_: p(hx + dx, Y, hz + dz_) and dx * s > 1 and abs(hz + dz_ - dz) > 1)
    front += [(x, z) for x, y, z in core if y == Y and (x - hx) * s > 1 and abs(z - dz) > 1 and p(x, y, z) and (x, z) not in front
              and any(k.get(c, x + a, Y, z + e) == WHITE for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    line_up(c, [q for q in front if k.is_air(c, q[0], Y, q[1])], Y, hx, hz,
            [("minecraft:bookshelf", "minecraft:potted_blue_orchid"), None, ("minecraft:cherry_planks", RF + "computer"), None, ("minecraft:bookshelf", "minecraft:bookshelf"), "minecraft:barrel", None])
    k.put(c, hx - s, Y, hz + 1, RF + "cherry_table")
    k.put(c, hx - s, Y + 1, hz + 1, S("minecraft:white_candle", candles=2, lit=False, waterlogged=False))
    k.put(c, hx - 2 * s, Y, hz + 1, S(RF + "cherry_chair", facing="east" if s > 0 else "west", tucked=False), keep=True)
    k.put(c, hx - s, Y, hz, S(RF + "cherry_chair", facing="south", tucked=False), keep=True)
    for i in range(2):
        k.put(c, hx + s * (1 + i), Y, hz + 4, S(f"another_furniture:{col}_sofa", facing="north", type=("left", "right")[i if s > 0 else 1 - i], waterlogged=False), keep=True)
    for x in range(min(hx, hx + 3 * s), max(hx, hx + 3 * s) + 1):
        for z in (hz + 2, hz + 3):
            k.put(c, x, Y, z, f"minecraft:{col}_carpet", keep=True)
    # Quarto: cama, cabeceira, guarda-roupa e luz
    bx = hx - 3 * s
    for part, z in (("foot", hz), ("head", hz + 1)):
        k.put(c, bx, F + 6, z, S(f"minecraft:{bedc}_bed", facing="south", part=part, occupied=False))
    k.put(c, bx, F + 6, hz + 2, "minecraft:bookshelf", keep=True)
    k.put(c, bx, F + 6, hz - 1, S(RF + "cherry_drawer", facing="east" if s > 0 else "west", open=False), keep=True)
    k.put(c, hx - 2 * s, F + 6, hz + 3, "minecraft:barrel", keep=True)
    k.put(c, hx - s, F + 6, hz + 3, "minecraft:potted_flowering_azalea_bush", keep=True)
    k.put(c, hx - 2 * s, F + 6, hz, f"minecraft:{bedc}_carpet", keep=True)
    hang(c, hx - s, F + 4, hz, S("minecraft:lantern", hanging=True, waterlogged=False), chain=False)
    hang(c, hx + 2 * s, F + 5, hz + 1, S("minecraft:lantern", hanging=True, waterlogged=False))


@piece(SLUG + "_farm", title="Assentamento das cúpulas · fazenda de algas", category="agricultura", function="Cultivo de kelp em tanques e secagem",
       era=6, organization="Abyssal Research", biomes=OCEANS_, pool=[(SLUG + "_farm", 1)],
       floors=[("Tanques e beneficiamento", F, F + 5, F + 2), ("Passarela de colheita", F + 5, F + 12, F + 7)],
       manual=[DRY, "Seis tanques de vidro cultivam kelp dentro da estufa. Do lado de fora há mais seis linhas no leito.",
               "O fundo da estufa lava, seca e enfarda. As máquinas estão paradas e sem ligação."], recovery=REC, validation="visual")
def farm():
    """Estufa em abóbada de 38 blocos com arcos brancos; tanques altos dos dois lados e linhas de kelp lá fora."""
    c = canvas(35, 26, 50)
    m, z1, z2 = 17, 6, 46
    rng = random.Random(1964)

    def pred(x, y, z):
        e = min(z - z1, z2 - z)
        if e < 0:
            return False
        w = 9.35 * math.sqrt(1 - max(0, 1 - (e + 1.5) / 7) ** 2) if e < 5.5 else 9.35
        if y <= F + 3:
            return y >= F - 1 and abs(x - m) <= w
        return ((x - m) / w) ** 2 + ((y - F - 3) / (w * .92)) ** 2 <= 1

    def plate(x, y, z):
        if y <= F:
            return BASE if y < F else "minecraft:prismarine"
        if (z - z1) % 6 == 5 or abs(x - m) < 1:
            return WHITE if y != F + 3 else COPPER
        if y == F + 3 or z in (z1, z2) and y < F + 3:
            return COPPER if y == F + 3 else PRIS
        if y == Y:
            return PRIS
        return WHITE if (y - F) % 5 == 2 and y > F + 4 else CLEAR
    core = skin(c, (6, F - 1, z1, 28, F + 13, z2), pred, plate)
    below(c, core, F, BASE)
    level(c, core, F, lambda x, z: GRATE if abs(x - m) == 2 else FLOOR if (x + z) % 2 else "minecraft:polished_diorite")
    for a, b_ in ((11, 17), (19, 25), (27, 33)):  # tanques
        for s in (-1, 1):
            for x in range(m + 3, m + 8):
                for z in range(a, b_ + 1):
                    q = m + (x - m) * s
                    edge = x in (m + 3, m + 7) or z in (a, b_)
                    k.put(c, q, F, z, "minecraft:sand")
                    for v in range(Y, F + 6):
                        k.put(c, q, v, z, (WHITE if v in (Y, F + 5) or x in (m + 3, m + 7) and z in (a, b_) else "minecraft:glass") if edge else WATER)
                    if not edge and (z + x) % 2 == 0:
                        h = rng.randint(2, 4)
                        k.fill(c, q, Y, z, q, Y + h - 2, z, "minecraft:kelp_plant")
                        k.put(c, q, Y + h - 1, z, S("minecraft:kelp", age=20))
                    elif not edge and rng.random() < .5:
                        k.put(c, q, Y, z, S("minecraft:sea_pickle", pickles=3, waterlogged=True))
            for z in range(a, b_ + 1):  # passarela de colheita sobre a borda
                k.put(c, m + 3 * s, F + 6, z, RAIL) if z not in (a, b_) else None
    for z in (18, 26):  # escadas até a borda dos tanques e pontes
        for s in (-1, 1):
            ladder(c, m + 4 * s, Y, F + 5, z, "north")
        for x in range(m - 7, m + 8):
            if abs(x - m) != 4:
                k.put(c, x, F + 5, z, GRATE)
        for x in range(m - 2, m + 3):
            k.put(c, x, F + 6, z - 1, RAIL)
            k.put(c, x, F + 6, z + 1, RAIL)
    # Trilho de luz e guincho de colheita
    for z in range(10, 42):
        k.put(c, m, F + 9, z, "create:industrial_iron_block" if z % 4 else LANT)
        if z % 8 == 2:
            k.put(c, m, F + 10, z, S("minecraft:chain", axis="y", waterlogged=False))
    # Recepção: botas, ferramentas e muda
    for s in (-1, 1):
        k.put(c, m + 5 * s, Y, 9, "minecraft:barrel", keep=True)
        k.put(c, m + 4 * s, Y, 9, "minecraft:composter" if s > 0 else FLOOR, keep=True)
        k.put(c, m + 6 * s, Y, 10, FLOOR, keep=True)
        k.put(c, m + 6 * s, Y + 1, 10, "supplementaries:jar", keep=True)
    # Beneficiamento: lavagem, prensa, varais e fardos
    for z, b_ in ((36, "create:basin"), (38, "create:millstone"), (40, "create:depot")):
        eqf(c, m - 6, Y, z, b_)
        k.put(c, m - 6, Y, z + 1, FLOOR)
    eqf(c, m - 6, Y + 2, 36, "create:mechanical_mixer")
    eqf(c, m - 6, Y + 2, 40, "create:mechanical_press", "east")
    for z in range(35, 42):
        k.put(c, m - 6, Y + 3, z, st("create:shaft", axis="z"))
    for z in (35, 42):
        k.fill(c, m - 6, Y, z, m - 6, Y + 2, z, WHITE)
        k.put(c, m - 6, Y + 3, z, WHITE)
    for z in (36, 38, 40):  # varais de secagem
        for x in (m + 3, m + 6):
            k.fill(c, x, Y, z, x, Y + 2, z, S("minecraft:cherry_fence"))
        k.fill(c, m + 3, Y + 3, z, m + 6, Y + 3, z, S("minecraft:stripped_cherry_log", axis="x"))
        for x in (m + 4, m + 5):
            k.put(c, x, Y + 2, z, "minecraft:dried_kelp_block")
    for x, z, h in ((m - 3, 43, 2), (m - 2, 43, 3), (m - 1, 44, 1), (m + 3, 43, 1)):
        for v in range(h):
            k.put(c, x, Y + v, z, "minecraft:dried_kelp_block", keep=True)
    eqf(c, m + 1, Y, 44, "mekanism:electric_pump", "north")
    eq(c, m + 2, Y, 44, "mekanism:basic_fluid_tank")
    chest(c, m + 4, Y, 42, SLUG + "_farm", "north")
    k.put(c, m, Y, 38, RF + "cherry_table")
    k.put(c, m, Y, 39, RF + "cherry_table")
    k.put(c, m, Y + 1, 38, S(RF + "computer", facing="north", powered=False))
    # Leito cultivado: linhas de âncora, boia e kelp
    for x in (2, 4, 30, 32):
        for z in range(9, 44):
            k.put(c, x, G, z, "minecraft:sand")
            k.fill(c, x, G - 2, z, x, G - 1, z, "minecraft:sandstone")
            if z in (9, 26, 43):
                k.fill(c, x, G + 1, z, x, G + 9, z, S("minecraft:chain", axis="y", waterlogged=True))
                k.put(c, x, G + 10, z, "minecraft:orange_concrete")
            elif z % 2:
                h = 5 + round(5 * noise(7, x * 3, z, 4))
                k.fill(c, x, G + 1, z, x, G + h - 1, z, "minecraft:kelp_plant")
                k.put(c, x, G + h, z, S("minecraft:kelp", age=20))
    legs(c, [(m + a, z) for a in (-6, 6) for z in (10, 18, 26, 34, 42)], F - 2)
    port(c, "north", m, SLUG + "_farm_in", SLUG + "_farm_out", EMPTY, 8)
    bulkhead(c, m, Y, 5, "z", WHITE, facing="north")
    return seal(c, 1965, SLUG + "_farm", {(x, z) for x in range(1, 34) for z in range(8, 45) if 3 < x < 31 or noise(5, x, z, 4) > .3})


@piece(SLUG + "_market", title="Assentamento das cúpulas · mercado", category="comércio", function="Bancas, cozinha e poço de carga",
       era=6, organization="Abyssal Research", biomes=OCEANS_, pool=[(SLUG + "_market", 1)],
       floors=[("Bancas e poço de carga", F, F + 14, F + 2)],
       manual=[DRY, "A cúpula do fundo é o poço de carga. O submersível parado nele é cenário: para navegar, monte o seu com as peças do Deep Seas.",
               "O quiosque central serve comida; as bancas são de peixe, tecido, plantas, ferragens, livros e louça."], recovery=REC, validation="visual")
def market():
    """Cúpula de bancas com toldos listrados em volta de um quiosque; atrás, a doca de carga."""
    c = canvas(43, 28, 51)
    rng = random.Random(1966)
    a_, b_ = ell(21, 19, 13, 11), ell(21, 36, 8, 8)
    pred = lambda x, y, z: a_(x, y, z) or b_(x, y, z)
    la = ring_plate(21, 19, ribs(21, 19, 13, 11, 10, (.36, .7)), "minecraft:orange_concrete", 22.5)
    lb = ring_plate(21, 36, ribs(21, 36, 8, 8, 8, (.4,), panel="minecraft:cyan_stained_glass"), COPPER, 30)
    core = skin(c, (6, F - 1, 4, 36, F + 15, 45), pred, lambda x, y, z: la(x, y, z) if a_(x, y, z) and not (b_(x, y, z) and math.hypot(x - 21, z - 19) < 12.4) else lb(x, y, z))
    below(c, core, F, BASE)
    level(c, core, F, lambda x, z: "minecraft:polished_diorite" if z > 31 and (x + z) % 2 else FLOOR if z > 31 else
          "minecraft:orange_terracotta" if round(math.hypot(x - 21, z - 19)) in (5, 11) else "minecraft:white_terracotta" if (x + z) % 2 else FLOOR)
    # Antepara entre mercado e doca
    for x, y, z in core:
        if z == 30 and y > F and a_(x, y, z) and b_(x, y, z):
            k.put(c, x, y, z, AIR if abs(x - 21) <= 1 and y < F + 4 else COPPER if y == F + 4 or abs(x - 21) == 2 and y < F + 4 else CLEAR if y > F + 4 else PRIS)
    # Quiosque
    disc(c, 21, Y, 19, 2, "minecraft:cherry_planks", 1.4)
    disc(c, 21, Y + 1, 19, 2, k.slab("minecraft:cherry_slab"), 1.4)
    k.put(c, 21, Y, 17, AIR)
    k.put(c, 21, Y + 1, 17, AIR)
    k.put(c, 21, Y, 18, AIR)
    k.put(c, 20, Y, 19, S(RF + "light_stove", facing="east", open=False))
    k.put(c, 22, Y, 19, "minecraft:cauldron")
    k.put(c, 21, Y, 20, "minecraft:barrel")
    for x, z in ((19, 18), (23, 18), (19, 20), (23, 20)):
        k.fill(c, x, Y, z, x, Y + 3, z, S("minecraft:stripped_cherry_log", axis="y"))
    for r, v, w in ((3, 4, "orange"), (2, 5, "white"), (1, 6, "orange")):
        disc(c, 21, F + v, 19, r, f"minecraft:{w}_wool")
    k.put(c, 21, F + 4, 19, LANT)
    for x, z in ((21, 22), (18, 19), (24, 19)):
        k.put(c, x, Y, z, "another_furniture:orange_tall_stool")
    # Bancas
    goods = [("blue", ["minecraft:barrel", "minecraft:packed_ice", "minecraft:barrel"], ["minecraft:tube_coral_block", "minecraft:wet_sponge", None]),
             ("red", ["minecraft:loom", "minecraft:red_wool", "minecraft:cyan_wool"], [None, "minecraft:yellow_carpet", "minecraft:white_wool"]),
             ("lime", ["minecraft:composter", "minecraft:moss_block", "minecraft:moss_block"], ["minecraft:flowering_azalea", "minecraft:azalea", "minecraft:potted_fern"]),
             ("gray", ["minecraft:smithing_table", "factory_blocks:metalbox", "minecraft:barrel"], ["factory_blocks:gears", "minecraft:lantern", "factory_blocks:small_pipes"]),
             ("purple", ["minecraft:bookshelf", "minecraft:lectern", "minecraft:bookshelf"], ["minecraft:bookshelf", None, "supplementaries:globe"]),
             ("yellow", ["minecraft:cherry_planks", "minecraft:cherry_planks", "minecraft:barrel"], ["minecraft:decorated_pot", "supplementaries:jar", "minecraft:flower_pot"])]
    for (dx, dz, side), (col, low, high) in zip(((-9, -4, -1), (-9, 4, -1), (9, -4, 1), (9, 4, 1), (-5, -8, 0), (5, -8, 0)), goods):
        stall(c, 21 + dx, 19 + dz, side, col, low, high)
    # Mesas da praça de alimentação
    for x, z in ((16, 23), (26, 23), (18, 27), (24, 27)):
        k.put(c, x, Y, z, RF + "cherry_table", keep=True)
        for a, f in ((-1, "east"), (1, "west")):
            k.put(c, x + a, Y, z, S(RF + "cherry_chair", facing=f, tucked=False), keep=True)
    # Estandartes e lanternas do vão alto
    for i in range(8):
        t = i * math.pi / 4 + .39
        x, z = round(21 + 7 * math.cos(t)), round(19 + 7 * math.sin(t))
        hang(c, x, F + 7 + i % 2, z, LANT if i % 2 else f"minecraft:{('orange', 'cyan', 'yellow', 'pink')[i // 2]}_wool")
    dock_(c, core, rng)
    for i in range(10):
        t = i * math.tau / 10 + .1
        for v in range(G, F + 5):
            r = 14.2 + max(0, F + 1 - v) * .5
            x, z = round(21 + r * math.cos(t)), round(19 + r * math.sin(t))
            if math.hypot(x - 21, z - 36) > 9.5:
                k.put(c, x, v, z, "minecraft:orange_concrete" if v == F + 2 else COPPER, keep=True)
    disc(c, 21, F + 15, 19, 1, COPPER)
    k.fill(c, 21, F + 16, 19, 21, F + 17, 19, "minecraft:orange_concrete")
    legs(c, [(21 + a, 19 + e) for a, e in ((-9, -4), (9, -4), (-9, 5), (9, 5), (0, -9), (-4, 0), (4, 0))] + [(15, 33), (27, 33), (15, 40), (27, 40)], F - 2)
    port(c, "north", 21, SLUG + "_market_in", SLUG + "_market_out", EMPTY, 8)
    bulkhead(c, 21, Y, 5, "z", WHITE, facing="north")
    return seal(c, 1967, SLUG + "_market", {(x, z) for x in range(12, 31) for z in range(8, 45)})


def stall(c, x, z, side, col, low, high):
    """Banca 4x3 com quatro postes, balcão e toldo listrado inclinado para o cliente."""
    ax = side == 0
    for i in range(-1, 2):
        a, e = (x + i, z) if ax else (x, z + i)
        b_ = low[i + 1]
        k.put(c, a, Y, e, S(b_, facing="up", open=False) if b_.endswith("barrel") else st(b_, **({"facing": "south" if ax else "west" if side > 0 else "east"} if "facing" in states().get(b_, {}) else {})))
        if high[i + 1]:
            k.put(c, a, Y + 1, e, high[i + 1])
    dx, dz = (0, 1) if ax else (-side, 0)   # rumo do cliente
    px, pz = (1, 0) if ax else (0, 1)
    for i in (-2, 2):
        for q in (0, -1):
            a, e = x + px * i + dx * q, z + pz * i + dz * q
            if k.is_air(c, a, Y, e):
                k.fill(c, a, Y, e, a, Y + 2, e, S("minecraft:cherry_fence"))
    for i in range(-2, 3):
        wool = f"minecraft:{col}_wool" if i % 2 == 0 else "minecraft:white_wool"
        for q, v in ((1, 2), (0, 3), (-1, 3)):
            a, e = x + px * i + dx * q, z + pz * i + dz * q
            if k.is_air(c, a, Y + v, e):
                k.put(c, a, Y + v, e, wool)


def dock_(c, core, rng):
    """Doca de carga: poço 7x9 com submersível, talha e caixas numeradas."""
    for x in range(17, 26):
        for z in range(32, 43):
            if 18 <= x <= 24 and 33 <= z <= 41:
                k.fill(c, x, G + 1, z, x, F, z, WATER)
            elif (x, F, z) in core or not k.is_air(c, x, F, z):
                k.fill(c, x, F - 2, z, x, F - 1, z, STEEL)
                k.put(c, x, F, z, "minecraft:yellow_concrete" if (x + z) % 2 else "minecraft:black_concrete")
    minisub(c, 21, F, 37)
    for x in (16, 26):
        k.fill(c, x, Y, 37, x, F + 6, 37, "create:industrial_iron_block")
    k.fill(c, 16, F + 7, 37, 26, F + 7, 37, YELLOW)
    eq(c, 21, F + 6, 37, "create:rope_pulley", axis="x")
    for x, z, h in ((15, 34, 2), (15, 35, 1), (27, 34, 2), (27, 35, 2), (27, 39, 1)):
        for v in range(h):
            k.put(c, x, Y + v, z, "minecraft:barrel" if (x + z + v) % 2 else "factory_blocks:metalbox", keep=True)
    eq(c, 15, Y, 38, "create:copper_backtank", facing="east")
    eq(c, 15, Y, 39, "create:copper_backtank", facing="east")
    chest(c, 27, Y, 38, SLUG + "_market", "west")
