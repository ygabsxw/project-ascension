"""Laboratório abissal modular: núcleo com moonpool e quatro alas em casco de pressão sobre pernas."""
from structures_p19.mar_comum import *

PRIS, SLATE, TILE = "minecraft:dark_prismarine", "minecraft:polished_deepslate", "minecraft:deepslate_tiles"
CLAY, GLASS = "minecraft:cyan_terracotta", "minecraft:cyan_stained_glass"
PIPE = "factory_blocks:large_pipes"
LAB = "p19_sea_abyssal_lab"
G, F = 4, 9            # leito e convés seco
CEIL = S("minecraft:sea_lantern")
LOOT = {LAB: table((3, [("prismarine_shard", 4), ("prismarine_crystals", 3), ("dried_kelp", 3), "nautilus_shell"]),
                   (1, [("create_submarine:phycological_membrane", 2), "heart_of_the_sea", ("lapis_lazuli", 3)])),
        LAB + "_store": table((3, [("bread", 3), ("cooked_salmon", 3), ("dried_kelp", 3), "honey_bottle"]),
                              (2, [("copper_ingot", 4), ("iron_ingot", 3), ("create:andesite_alloy", 3), ("redstone", 3)])),
        LAB + "_dock": table((2, [("create_submarine:steel_cable", 3), ("iron_ingot", 3), ("create:brass_ingot", 2)]),
                             (1, [("create_submarine:pressure_goggles", 1), ("create_submarine:diving_leggings", 1), ("turtle_helmet", 1), ("glowstone_dust", 4)]))}
REC = "Trabalhar com respiração garantida. Chave do Create em bombas e tanques; picareta de ferro no restante. Não quebrar a casca antes de esvaziar a ala."
DRY = "O interior fica seco enquanto a casca estiver fechada. Entrada pelo poço do núcleo ou da doca, subindo por baixo."


def legs(c, pts, y2, block="immersiveengineering:steel_scaffolding_standard", pad=1):
    for x, z in pts:
        k.fill(c, x, 0, z, x, y2, z, block)
        for a in range(-pad, pad + 1):
            for e in range(-pad, pad + 1):
                k.put(c, x + a, G, z + e, SLATE)
        k.put(c, x, y2, z, SLATE)


def shell(rib=5, base=0, axis="z", low=F):
    """Chapa em anéis: nervura de aço, prismarinho e fiada de vigias."""
    def f(x, y, z):
        i = (z if axis == "z" else x) - base
        if i % rib == 0:
            return STEEL
        if y < low:
            return SLATE
        return TILE if y == low + 1 else PRIS
    return f


def portholes(c, cells, r=1):
    """Vigias de vidro 3x2 com aro."""
    for x, y, z in cells:
        k.put(c, x, y, z, GLASS)


def strip(c, core, y, step=5, sel=lambda x, z: True):
    """Luz embutida no teto: troca forro por lanterna do mar e apaga parte dela."""
    for x, v, z in core:
        if v == y and x % step == 2 and z % step == 2 and sel(x, z):
            k.put(c, x, y, z, CEIL)


def life(c, seed, density=.35):
    """Vida de mar profundo: esponjas, vermes e coral morto, pouca coisa e sem kelp."""
    rng = random.Random(seed)
    reef(c, rng, (0, 0, 0, c.sx - 1, G + 3, c.sz - 1), density, CORALS_DEAD, kelp_p=0, pickle_p=.05, fan_p=.02, grass_p=0, coralize_p=.02, lichen_p=.05)
    for x in range(c.sx):
        for z in range(c.sz):
            if k.get(c, x, G, z).endswith(("sand", "gravel")) and (x, G + 1, z) not in c.blocks and rng.random() < .035:
                k.put(c, x, G + 1, z, rng.choice([S("hybrid_aquatic:glass_sponge", waterlogged=True), S("hybrid_aquatic:tube_sponge", waterlogged=True),
                                                  S("hybrid_aquatic:tube_worm", waterlogged=True, worms=rng.randint(1, 4))]))


def close(c, seed, slug, spots=(), mix=("minecraft:gravel", "minecraft:sand", "minecraft:clay", "minecraft:gravel"), r=6):
    apron(c, G, seed, r, 2, mix, "minecraft:stone", spots=spots)
    k.weather(c, random.Random(seed), .12, vegetation=False, roof_holes=False, glass_loss=0, debris=False, lights_off=0, cobwebs=False)
    k.finish(c)
    life(c, seed)
    soak(c)
    seal_report(c, slug)
    c.finished = True
    return c


@natural(LAB, title="Laboratório abissal modular", category="pesquisa", function="Estação de mergulho e controle com poço central",
         era=6, organization="Abyssal Research", biomes=TRENCH + DEEP, placement=place("seabed", G, 64, 3, 92),
         floors=[("Salão do poço", 9, 14, 12), ("Mezanino de controle", 15, 24, 18)], loot=LOOT,
         pools={}, manual=[DRY, "Os quatro túneis têm porta estanque dupla. Fechar as duas antes de abrir uma vigia.",
                           "Compressor, difusores e bombas estão parados. Ligar com energia do jogador, nunca antes de testar a vedação."],
         recovery=REC, validation="visual")
def core():
    c = canvas(37, 32, 37)
    m = 18
    rng = random.Random(610)
    body = drum(m, m, 11)

    def pred(x, y, z):
        if F - 1 <= y <= F + 9:
            return body(x, y, z)
        if y > F + 9:
            return ((x - m) ** 2 + (z - m) ** 2) / 11.35 ** 2 + ((y - F - 9) / 8.3) ** 2 <= 1
        return y >= F - 2 and drum(m, m, 9)(x, y, z)

    def plate(x, y, z):
        a = math.degrees(math.atan2(z - m, x - m)) % 45
        rib = min(a, 45 - a) * math.pi / 180 * max(1, math.hypot(x - m, z - m)) < .75
        if y <= F:
            return SLATE
        if rib:
            return STEEL
        if y > F + 9:
            return GLASS if y > F + 10 and (y - F) % 4 != 1 else PRIS
        return YELLOW if y == F + 6 else GLASS if y in (F + 8, F + 9) else TILE if y == F + 1 else PRIS
    inner = skin(c, (4, F - 2, 4, 32, F + 18, 32), pred, plate)
    pool = {(x, z) for x in range(m - 3, m + 4) for z in range(m - 2, m + 3)}
    below(c, inner, F, SLATE)
    level(c, inner, F, lambda x, z: "minecraft:polished_blackstone" if max(abs(x - m) - 4, abs(z - m) - 3) == 0 else
          "immersiveengineering:concrete_tile" if (x + z) % 5 else "minecraft:polished_andesite")
    for x in range(m - 4, m + 5):
        for z in range(m - 3, m + 4):
            if (x, z) in pool:
                k.fill(c, x, G + 1, z, x, F, z, WATER)
            else:
                k.fill(c, x, F - 3, z, x, F - 1, z, STEEL)
                k.put(c, x, F, z, "minecraft:yellow_concrete" if (x + z) % 2 else "minecraft:black_concrete")
    # Mezzanine ring with a wide void over the pool.
    void = {(x, z) for x in range(m - 6, m + 7) for z in range(m - 6, m + 7) if math.hypot(x - m, z - m) < 6.4}
    level(c, inner, F + 6, lambda x, z: "minecraft:polished_andesite" if (x + 2 * z) % 7 else GRATE, void)
    for x in range(m - 8, m + 9):
        for z in range(m - 8, m + 9):
            if (x, z) not in void and any((x + a, z + e) in void for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                k.put(c, x, F + 7, z, RAIL)
    # External fins, tie ring and warning lamps.
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        for y in range(G, F + 12):
            r = 12.4 if y > F else 12.4 + (F - y) * .45
            x, z = round(m + r * math.cos(a)), round(m + r * math.sin(a))
            k.put(c, x, y, z, STEEL if y % 5 else YELLOW, keep=True)
            if y in (F - 1, F + 5, F + 10):
                k.put(c, round(m + 11.6 * math.cos(a)), y, round(m + 11.6 * math.sin(a)), STEEL, keep=True)
        k.put(c, round(m + 12.4 * math.cos(a)), F + 12, round(m + 12.4 * math.sin(a)), CEIL)
    legs(c, [(round(m + 7 * math.cos(t)), round(m + 7 * math.sin(t))) for t in [j * math.pi / 3 + .3 for j in range(6)]], F - 3)
    for side, wing in (("north", "research"), ("east", "dorm"), ("west", "power"), ("south", "dock")):
        socket(c, side, m, F + 1, f"{LAB}_{wing}_out", f"{LAB}_{wing}_in", f"{LAB}_{wing}", 8)
        dx, dz = VEC[side]
        ax = "z" if dx == 0 else "x"
        bulkhead(c, m + dx * 15, F + 1, m + dz * 15, ax, facing=side)
        bulkhead(c, m + dx * 11, F + 1, m + dz * 11, ax, facing=side)
        k.put(c, m + dx * 9, F + 5, m + dz * 9, CEIL)
    # Stairs to the mezzanine along the south-west wall, clear of the tunnels.
    for i in range(6):
        x, z = [(m - 3, m + 7), (m - 4, m + 7), (m - 5, m + 7), (m - 6, m + 7), (m - 6, m + 6), (m - 6, m + 5)][i]
        k.put(c, x, F + 1 + i, z, k.stair("minecraft:polished_deepslate_stairs", "west" if i < 3 else "north"))
        for v in range(1, 4):
            k.put(c, x, F + 1 + i + v, z, AIR)
        for v in range(F + 1, F + 1 + i):
            k.put(c, x, v, z, STEEL)
        k.protect(c, *[(x, F + 1 + i + v, z) for v in range(4)])
    # Pool gantry with a bathysphere frame, dive lockers, compressor and decompression bench.
    for x in (m - 5, m + 5):
        k.fill(c, x, F + 1, m, x, F + 11, m, "immersiveengineering:steel_scaffolding_standard")
    k.fill(c, m - 5, F + 12, m, m + 5, F + 12, m, YELLOW)
    eq(c, m, F + 11, m, "create:rope_pulley", axis="x")
    for y in range(F + 6, F + 11):
        k.put(c, m, y, m, S("minecraft:chain", axis="y", waterlogged=False))
    for a in range(-1, 2):
        for e in range(-1, 2):
            for v in range(3):
                edge = abs(a) + abs(e) + (v != 1)
                if edge == 3:
                    continue
                k.put(c, m + a, F + 3 + v, m + e, GLASS if edge == 1 and v == 1 else YELLOW if edge else "minecraft:tinted_glass")
    for x, z in ((m + 7, m - 5), (m + 7, m - 4), (m + 8, m - 3)):
        eq(c, x, F + 1, z, "create:copper_backtank", facing="west")
    for x, z in ((m + 5, m - 8), (m + 4, m - 8), (m + 6, m - 7)):
        k.put(c, x, F + 1, z, S("mcwfurnitures:dark_oak_wardrobe", facing="south", hinge="left", connection="bottom"))
        k.put(c, x, F + 2, z, S("mcwfurnitures:dark_oak_wardrobe", facing="south", hinge="left", connection="top"))
    eq(c, m - 5, F + 1, m - 7, "create_submarine:decompression_chamber", facing="south")
    eq(c, m - 6, F + 1, m - 6, "create_submarine:iron_pressurizer")
    eq(c, m - 7, F + 1, m - 5, "pneumaticcraft:air_compressor")
    k.fill(c, m - 8, F + 1, m - 4, m - 8, F + 5, m - 4, "factory_blocks:large_pipes")
    chest(c, m + 6, F + 1, m + 6, LAB + "_dock", "west")
    k.put(c, m + 7, F + 1, m + 5, S("minecraft:barrel", facing="up", open=False))
    k.put(c, m + 5, F + 1, m + 7, S("cluttered:cardboard_box_open", facing="north", open_state="closed", waterlogged=False))
    k.put(c, m + 5, F + 1, m + 4, k.stair("minecraft:dark_oak_stairs", "south"))
    # Control mezzanine: consoles face the glass, chart table, archive.
    y = F + 7
    console(c, m - 2, m + 2, m - 9, y, "south")
    eq(c, m - 3, y, m - 9, "computercraft:computer_normal", facing="south")
    eq(c, m + 3, y, m - 9, "create_submarine:sonar", face="floor", facing="south")
    for a in (-1, 1):
        k.put(c, m + a, y, m - 7, S("refurbished_furniture:dark_oak_chair", facing="north", tucked=False))
    for z in (m - 2, m - 1, m + 1, m + 2):
        k.put(c, m + 9, y, z, "minecraft:bookshelf" if z % 2 else "factory_blocks:megacell")
        k.put(c, m + 9, y + 1, z, "minecraft:bookshelf" if z % 2 else "factory_blocks:gcircuit")
    eq(c, m + 8, y, m + 4, "create_submarine:barometer", facing="west")
    k.put(c, m - 9, y, m - 1, "minecraft:cartography_table")
    k.put(c, m - 9, y, m, S("mcwfurnitures:dark_oak_modern_desk", facing="east", connection="single"))
    k.put(c, m - 9, y + 1, m, S("cluttered:book_open", facing="east", waterlogged=False))
    chest(c, m - 9, y, m + 1, LAB, "east")
    for a in range(-1, 2):
        k.put(c, m + a, y, m + 9, S("another_furniture:gray_sofa", facing="north", type=("left", "middle", "right")[a + 1]))
    for t in range(8):
        x, z = round(m + 9 * math.cos(t * math.pi / 4 + .4)), round(m + 9 * math.sin(t * math.pi / 4 + .4))
        k.put(c, x, F + 6, z, CEIL)
    return close(c, 11, "núcleo", spots={(m + a, m + e) for a in range(-9, 10) for e in range(-9, 10)})


def tube_pred(cx, cy, r, z1, z2, cap=True):
    def f(x, y, z):
        dz = z1 + 2 - z if z < z1 + 2 else z - (z2 - 5) if cap and z > z2 - 5 else 0
        rr = r if not cap or z <= z2 - 5 else r * math.sqrt(max(0, 1 - (dz / (r + 1)) ** 2))
        if z < z1 or z > z2:
            return False
        if z < z1 + 2:
            rr = r - .8 * dz
        return (x - cx) ** 2 + (y - cy) ** 2 <= (rr + .35) ** 2
    return f


@piece(LAB + "_research", title="Laboratório abissal · pesquisa", category="pesquisa", function="Triagem, bancada molhada e observação",
       era=6, organization="Abyssal Research", biomes=TRENCH + DEEP, pool=[(LAB + "_research", 1)],
       floors=[("Bancadas", 9, 14, 12), ("Arquivo e sala seca", 15, 20, 17)], manual=[DRY], recovery=REC, validation="visual")
def research():
    c = canvas(31, 26, 42)
    m, cy = 15, F + 4
    rng = random.Random(611)
    pred0 = tube_pred(m, cy, 7, 5, 30, False)
    ball = lambda x, y, z: (x - m) ** 2 + (y - cy) ** 2 + (z - 32) ** 2 <= 8.35 ** 2
    pods = [(m - 8, 15), (m + 8, 22)]

    def pod(x, y, z):
        return any((x - a) ** 2 + (z - e) ** 2 <= 4.35 ** 2 and F - 1 <= y <= F + 6 - max(0, math.hypot(x - a, z - e) - 2.6) for a, e in pods)
    pred = lambda x, y, z: pred0(x, y, z) or ball(x, y, z) or pod(x, y, z)

    def plate(x, y, z):
        if ball(x, y, z) and z > 26:
            a = math.degrees(math.atan2(z - 32, x - m)) % 45
            return SLATE if y <= F else STEEL if min(a, 45 - a) < 5 or y in (cy + 4,) else GLASS
        if pod(x, y, z) and not pred0(x, y, z):
            return SLATE if y <= F else YELLOW if y == F + 5 else GLASS if y in (F + 2, F + 3) and (x + z) % 3 else CLAY
        if y in (F + 2, F + 3) and abs(x - m) > 5 and (z - 5) % 5 in (2, 3):
            return GLASS
        return shell(5, 5)(x, y, z)
    core_ = skin(c, (0, 0, 3, 30, 25, 41), pred, plate)
    below(c, core_, F, SLATE)
    level(c, core_, F, lambda x, z: "minecraft:smooth_quartz" if (x + z) % 6 else "minecraft:light_gray_concrete")
    level(c, core_, F + 6, lambda x, z: PRIS if z < 21 else None, {(x, z) for x in range(31) for z in range(20, 42)} | {(x, z) for x in range(m + 2, m + 4) for z in range(12, 19)})
    legs(c, [(m - 4, 9), (m + 4, 9), (m - 4, 19), (m + 4, 19), (m - 4, 28), (m + 4, 28), (m, 36), (m - 8, 15), (m + 8, 22)], F - 2)
    for z in (8, 13, 18, 23, 28):  # hull girdle feet
        for x in (m - 5, m + 5):
            k.put(c, x, F - 2, z, STEEL, keep=True)
    socket(c, "north", m, F + 1, LAB + "_research_in", LAB + "_research_out", EMPTY, 7)
    bulkhead(c, m, F + 1, 4, "z", facing="north")
    y = F + 1
    for z in (12, 21):  # partitions with doors
        for x, v, w in core_:
            if w == z and y <= v < F + 6:
                k.put(c, x, v, z, "minecraft:white_concrete" if v != y + 2 else GLASS)
        k.door(c, m, y, z, "mcwdoors:metal_windowed_door", "north")
    # Reception and suits, wet lab with a sample line, observation bubble.
    for x in (m - 5, m + 5):
        for z in (8, 9, 10):
            k.put(c, x, y, z, S("mcwfurnitures:dark_oak_wardrobe", facing="east" if x < m else "west", hinge="left", connection="bottom"))
            k.put(c, x, y + 1, z, S("mcwfurnitures:dark_oak_wardrobe", facing="east" if x < m else "west", hinge="left", connection="top"))
    for z in range(14, 20):
        k.put(c, m + 5, y, z, "minecraft:smooth_quartz")
    for z, bk in ((14, "jurassicreborn:fossil_cleaner"), (16, "mekanism:chemical_dissolution_chamber"), (18, "mekanism:chemical_crystallizer")):
        eqf(c, m + 5, y, z, bk, "west")
    for z in (15, 17, 19):
        k.put(c, m + 5, y + 1, z, rng.choice(["supplementaries:jar", "minecraft:brewing_stand"]))
    for z in range(15, 19):
        k.put(c, m - 1, y, z, "minecraft:smooth_quartz")
        k.put(c, m - 2, y, z, "minecraft:smooth_quartz")
    k.put(c, m - 1, y + 1, 15, S("refurbished_furniture:computer", facing="east", powered=False))
    k.put(c, m - 2, y + 1, 17, S("cluttered:assorted_glass_jars", facing="west", waterlogged=False))
    k.put(c, m - 1, y + 1, 18, "supplementaries:jar")
    for x, z in ((m, 16), (m - 3, 17)):
        k.put(c, x, y, z, "refurbished_furniture:light_blue_stool")
    # Pod west: pressurised specimen tanks. Pod east: isolation booth.
    for a, e in ((-2, 0), (-1, -2), (-1, 2)):
        x, z = m - 8 + a, 15 + e
        k.put(c, x, y, z, "minecraft:polished_blackstone")
        k.put(c, x, y + 1, z, GLASS)
        k.put(c, x, y + 2, z, GLASS)
        k.put(c, x, y + 3, z, "create:industrial_iron_block")
    chest(c, m - 8, y, 13, LAB, "south")
    eq(c, m + 10, y, 22, "mekanism:chemical_infuser", facing="west")
    eq(c, m + 9, y, 24, "create_submarine:oxygene_diffuser")
    eq(c, m + 9, y, 20, "ae2:drive", facing="west", spin=0)
    k.put(c, m + 7, y, 25, S("refurbished_furniture:white_basin", facing="north"))
    k.put(c, m - 8, F + 5, 15, CEIL)
    k.put(c, m + 8, F + 5, 22, CEIL)
    for x, z in ((m - 6, 15), (m - 5, 15), (m - 6, 16), (m - 5, 16), (m - 6, 14), (m - 5, 14)):
        k.clear(c, x, y, z, x, y + 1, z)
    k.clear(c, m + 5, y, 22, m + 6, y + 1, 23)
    # Tanques de espécimes vivos, com bancada de alimentação entre os dois.
    for x in (m - 3, m + 3):
        for a in (-1, 0, 1):
            for e in (-1, 0, 1):
                k.put(c, x + a, y, 26 + e, SLATE)
                for v in (1, 2):
                    k.put(c, x + a, y + v, 26 + e, WATER if not (a or e) else GLASS if a * e == 0 else STEEL)
                k.put(c, x + a, y + 3, 26 + e, k.slab("minecraft:dark_prismarine_slab"))
        k.put(c, x, y, 26, "minecraft:sand")
        k.put(c, x, y + 1, 26, S("hybrid_aquatic:tube_sponge", waterlogged=True) if x < m else S("hybrid_aquatic:glass_sponge", waterlogged=True))
    k.put(c, m + 3, y, 29, "minecraft:smooth_quartz")
    k.put(c, m + 4, y, 29, "minecraft:smooth_quartz")
    k.put(c, m + 4, y + 1, 29, S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
    k.put(c, m - 4, y, 29, S("minecraft:barrel", facing="up", open=False))
    # Observation: curved bench, chart table, sonar on a tripod, aquarium of the wall.
    for a in range(-2, 3):
        k.put(c, m + a, y, 36, k.stair("minecraft:dark_prismarine_stairs", "south"))
    eq(c, m - 4, y, 33, "create_submarine:sonar", face="floor", facing="north")
    eq(c, m + 4, y, 33, "computercraft:computer_advanced", facing="north")
    k.put(c, m + 5, y, 32, "factory_blocks:circuit")
    k.put(c, m, y, 32, "minecraft:cartography_table")
    k.put(c, m + 1, y, 32, S("mcwfurnitures:dark_oak_modern_desk", facing="north", connection="single"))
    k.put(c, m + 1, y + 1, 32, S("cluttered:book_open", facing="south", waterlogged=False))
    k.put(c, m, cy + 7, 32, CEIL)
    # Upper deck over the entrance: records and dry room.
    flight(c, m + 3, y, 18, "north", 6, "minecraft:polished_deepslate_stairs", support=None)
    for z in range(13, 20):
        k.put(c, m + 1, F + 7, z, RAIL)
    k.put(c, m + 2, F + 7, 19, RAIL)
    for x in range(m - 5, m + 2):
        if (x, F + 7, 19) in core_:
            k.put(c, x, F + 7, 19, RAIL)
    u = F + 7
    for z in (8, 9, 10, 11):
        k.put(c, m - 4, u, z, "minecraft:bookshelf")
        k.put(c, m - 4, u + 1, z, "minecraft:bookshelf")
    for x in (m - 1, m + 1):
        k.put(c, x, u, 8, S("mcwfurnitures:dark_oak_modern_desk", facing="north", connection="single"))
        k.put(c, x, u + 1, 8, S("refurbished_furniture:computer", facing="south", powered=False))
        k.put(c, x, u, 9, S("refurbished_furniture:dark_oak_chair", facing="north", tucked=False))
    chest(c, m - 4, u, 14, LAB + "_store", "east")
    k.put(c, m - 4, u, 16, S("mcwfurnitures:dark_oak_drawer", facing="east", connection="single"))
    for z in (10, 16):
        k.put(c, m, F + 6, z, CEIL)
    for z in (9, 16, 25):
        k.put(c, m, cy + 6, z, CEIL)
    k.put(c, m - 3, F + 6, 16, CEIL)
    return close(c, 12, "pesquisa")


@piece(LAB + "_dorm", title="Laboratório abissal · alojamento", category="habitação", function="Refeitório, cabines e sala de descanso",
       era=6, organization="Abyssal Research", biomes=TRENCH + DEEP, pool=[(LAB + "_dorm", 1)],
       floors=[("Refeitório", 9, 13, 12), ("Cabines", 14, 18, 16), ("Descanso", 19, 27, 21)], manual=[DRY], recovery=REC, validation="visual")
def dorm():
    c = canvas(25, 34, 29)
    m, n = 12, 16
    rng = random.Random(612)

    def pred(x, y, z):
        if F - 1 <= y <= F + 11:
            return drum(m, n, 9 if y < F + 10 else 8.4)(x, y, z)
        return y > F + 11 and ((x - m) ** 2 + (z - n) ** 2) / 8.6 ** 2 + ((y - F - 11) / 7.3) ** 2 <= 1

    def plate(x, y, z):
        a = math.degrees(math.atan2(z - n, x - m)) % 30
        rib = min(a, 30 - a) < 4.2
        if y <= F:
            return SLATE
        if y in (F + 5, F + 10):
            return STEEL
        if y > F + 11:
            return STEEL if rib else GLASS if y > F + 12 else PRIS
        if y in (F + 2, F + 3, F + 7, F + 8) and not rib:
            return GLASS
        return "minecraft:prismarine_bricks" if rib else PRIS
    inner = skin(c, (0, F - 1, 4, 24, F + 19, 28), pred, plate)
    hole = {(m, n)}
    below(c, inner, F, SLATE)
    level(c, inner, F, lambda x, z: "minecraft:dark_oak_planks" if math.hypot(x - m, z - n) < 5.5 else "minecraft:polished_andesite")
    level(c, inner, F + 5, "minecraft:dark_oak_planks", hole)
    level(c, inner, F + 10, lambda x, z: "minecraft:polished_andesite" if (x + z) % 4 else PRIS, hole)
    legs(c, [(m - 5, n - 5), (m + 5, n - 5), (m - 5, n + 5), (m + 5, n + 5), (m, n + 7)], F - 2)
    for i in range(12):  # girdle of ballast cylinders
        a = i * math.pi / 6 + math.pi / 12
        x, z = round(m + 10.2 * math.cos(a)), round(n + 10.2 * math.sin(a))
        if z > 6:
            k.fill(c, x, F - 1, z, x, F + 4, z, STEEL if i % 3 else YELLOW, keep=True)
            k.put(c, x, F + 5, z, k.slab("minecraft:dark_prismarine_slab"), keep=True)
    socket(c, "north", m, F + 1, LAB + "_dorm_in", LAB + "_dorm_out", EMPTY, 8)
    bulkhead(c, m, F + 1, 4, "z", facing="north")
    # Ladder core.
    for y in range(F + 1, F + 14):
        k.put(c, m, y, n + 1, STEEL if y % 5 else YELLOW)
    ladder(c, m, F + 1, F + 11, n, "north")
    k.clear(c, m, F + 12, n, m, F + 14, n)
    y = F + 1
    west = Room(c, m - 7, n - 3, m - 4, n + 4, y, 4, [], "kitchen", rng, "dark_oak", "cyan")
    wall_items(west, "west", [lambda f: [S("refurbished_furniture:light_fridge", facing=f, open=False), S("refurbished_furniture:light_freezer", facing=f, open=False)],
                              lambda f: S("refurbished_furniture:gray_kitchen_drawer", facing=f, open=False), lambda f: S("refurbished_furniture:gray_kitchen_sink", facing=f),
                              lambda f: S("refurbished_furniture:light_stove", facing=f, open=False), lambda f: S("refurbished_furniture:gray_kitchen_drawer", facing=f, open=False),
                              lambda f: S("minecraft:smoker", facing=f, lit=False), lambda f: S("minecraft:barrel", facing="up", open=False)])
    for z in (n - 4, n, n + 4):  # mess tables with benches
        for x in (m + 4, m + 5):
            k.put(c, x, y, z, S("refurbished_furniture:dark_oak_table", north=False, south=False, east=False, west=False))
            for e in (-1, 1):
                k.put(c, x, y, z + e, k.stair("minecraft:dark_oak_stairs", "south" if e > 0 else "north"))
        k.put(c, m + 4, y + 1, z, S("handcrafted:white_cup", facing="north", pieces="2", waterlogged=False))
    chest(c, m - 2, y, n + 7, LAB + "_store", "north")
    k.put(c, m, y, n + 7, S("minecraft:barrel", facing="up", open=False))
    k.put(c, m + 2, y, n + 7, S("supplementaries:sack", open=False))
    k.put(c, m - 1, y, n + 7, "minecraft:composter")
    # Cabins: four quarters, two doors each side of the landing.
    y = F + 6
    for x, v, z in inner:
        if y <= v < F + 10 and (z == n - 3 or z == n + 3) and abs(x - m) >= 0:
            k.put(c, x, v, z, CLAY if v == y else "minecraft:light_gray_concrete")
        elif y <= v < F + 10 and x == m and abs(z - n) > 3:
            k.put(c, x, v, z, "minecraft:light_gray_concrete")
    for sx in (-1, 1):
        for sz, f in ((-1, "north"), (1, "south")):
            k.door(c, m + 3 * sx, y, n + 3 * sz, "mcwdoors:dark_oak_classic_door", f)
            col = rng.choice(["blue", "cyan", "light_blue", "gray"])
            bx, bz = m + sx * 2, n + sz * 7
            rm = Room(c, m - 8, n - 8, m + 8, n + 8, y, 4, rng=rng)
            bed(rm, bx, n + sz * 6, "south" if sz > 0 else "north", col)
            k.put(c, m + sx * 1, y, bz, S("handcrafted:dark_oak_nightstand", facing=f if f == "south" else "south", color="none", waterlogged=False))
            k.put(c, m + sx * 5, y, n + sz * 5, S("mcwfurnitures:dark_oak_modern_desk", facing="north", connection="single"))
            k.put(c, m + sx * 5, y + 1, n + sz * 5, rng.choice([S("refurbished_furniture:computer", facing=OPP[f], powered=False), "supplementaries:book_pile"]))
            k.put(c, m + sx * 4, y, n + sz * 5, S("refurbished_furniture:dark_oak_chair", facing="east" if sx > 0 else "west", tucked=False))
            k.put(c, m + sx * 5, y, n + sz * 4, S("mcwfurnitures:dark_oak_drawer", facing=OPP[f], connection="single"))
            k.put(c, m + sx * 3, F + 10, n + sz * 5, CEIL)
    chest(c, m + 7, y, n, LAB, "west")
    k.put(c, m - 7, y, n, S("refurbished_furniture:white_basin", facing="east"))
    k.put(c, m - 7, y, n + 1, S("refurbished_furniture:white_toilet", facing="east"))
    # Lounge under the glass: sofas around a planter, bar, exercise corner.
    y = F + 11
    for a in range(-1, 2):
        k.put(c, m + a, y, n - 6, S("another_furniture:cyan_sofa", facing="south", type=("right", "middle", "left")[a + 1]))
        k.put(c, m - 6, y, n + a, S("another_furniture:cyan_sofa", facing="east", type=("left", "middle", "right")[a + 1]))
    k.put(c, m - 3, y, n - 3, S("mcwfurnitures:dark_oak_coffee_table", connection="with_leg"))
    for z in range(n - 2, n + 3):
        k.put(c, m + 6, y, z, S("mcwfurnitures:dark_oak_counter", facing="west"))
    k.put(c, m + 6, y + 1, n - 1, S("refurbished_furniture:light_microwave", facing="west", open=False))
    k.put(c, m + 4, y, n, "refurbished_furniture:light_blue_stool")
    k.put(c, m + 4, y, n + 2, "refurbished_furniture:light_blue_stool")
    for a in range(-2, 3):
        k.put(c, m + a, y, n + 5, "minecraft:moss_block")
        k.put(c, m + a, y + 1, n + 5, rng.choice(["minecraft:azalea", "minecraft:flowering_azalea", "minecraft:fern"]))
        k.put(c, m + a, y, n + 4, S("minecraft:dark_oak_trapdoor", facing="north", half="bottom", open=True, powered=False, waterlogged=False))
    for z in (n - 4, n + 4):
        for x in (m - 3, m + 3):
            k.put(c, x, F + 5, z, CEIL)
    k.put(c, m, F + 18, n, CEIL)
    return close(c, 13, "alojamento")


@piece(LAB + "_power", title="Laboratório abissal · energia e ar", category="energia", function="Baterias, eletrólise e bombas de pressão",
       era=6, organization="Abyssal Research", biomes=TRENCH + DEEP, pool=[(LAB + "_power", 1)],
       floors=[("Convés técnico", 9, 14, 12)], manual=[DRY, "Os cubos de energia estão vazios. A ligação à rede é sua."], recovery=REC, validation="visual")
def power():
    c = canvas(37, 24, 33)
    rng = random.Random(613)
    m = 18
    tubes = [(16, 5.4), (26, 5.4)]
    cy = F + 3

    def tube(x, y, z):
        for cz, r in tubes:
            q = max(0, 7 - x, x - 29)
            rr = r * math.sqrt(max(0, 1 - (q / 5.5) ** 2))
            if 2 <= x <= 34 and (z - cz) ** 2 + (y - cy) ** 2 <= (rr + .3) ** 2:
                return True
        return False
    hub = lambda x, y, z: abs(x - m) <= 5 and 5 <= z <= 24 and F - 1 <= y <= F + 6 - max(0, abs(x - m) - 3)
    pred = lambda x, y, z: tube(x, y, z) or hub(x, y, z)

    def plate(x, y, z):
        if y < F:
            return SLATE
        if hub(x, y, z) and z < 12:
            return STEEL if z % 4 == 1 else GLASS if y == F + 3 and abs(x - m) == 5 else PRIS
        if (x - 2) % 6 == 0:
            return STEEL
        if (x - 2) % 6 == 3 and y in (F + 3, F + 4):
            return "minecraft:orange_stained_glass" if z > 21 else GLASS
        return TILE if y in (F + 1, F) else YELLOW if y == cy + 4 and z < 21 else PRIS
    inner = skin(c, (0, F - 4, 4, 36, F + 10, 32), pred, plate)
    below(c, inner, F, SLATE)
    level(c, inner, F, lambda x, z: "immersiveengineering:concrete_tile" if (x + z) % 4 else GRATE)
    legs(c, [(8, 16), (28, 16), (8, 26), (28, 26), (m, 7), (m - 4, 21), (m + 4, 21)], F - 2)
    socket(c, "north", m, F + 1, LAB + "_power_in", LAB + "_power_out", EMPTY, 7)
    bulkhead(c, m, F + 1, 4, "z", facing="north")
    y = F + 1
    # Tube one: battery bank and switchboards. Tube two: electrolysis and air.
    for x in (6, 8, 10):
        eq(c, x, y, 19, "mekanism:basic_energy_cube", facing="north")
        eq(c, x, y, 13, "immersiveengineering:capacitor_lv")
        k.put(c, x + 1, y, 19, "factory_blocks:metalbox")
        k.put(c, x + 1, y + 1, 19, "factory_blocks:cables")
        k.put(c, x, y + 1, 13, "factory_blocks:wireframe")
        k.put(c, x + 1, y, 13, "immersiveengineering:radiator")
    for x in (24, 26, 28):
        eq(c, x, y, 13, "mekanismgenerators:heat_generator", facing="south")
        k.fill(c, x, y + 1, 13, x, y + 4, 13, "factory_blocks:exhaust")
        k.put(c, x + 1, y, 13, "factory_blocks:vent")
    for x in range(24, 30):
        k.put(c, x, y, 19, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:metalbox")
        k.put(c, x, y + 1, 19, "factory_blocks:circuit" if x % 3 else S("refurbished_furniture:television", facing="north", powered=False))
    for x in (7, 9, 11):
        eq(c, x, y, 29, "mekanism:electrolytic_separator", facing="north")
        k.put(c, x, y + 1, 29, "factory_blocks:small_pipes")
        eq(c, x, y, 23, "mekanism:basic_chemical_tank", facing="south")
        k.fill(c, x + 1, y + 1, 29, x + 1, y + 1, 29, "factory_blocks:small_pipes")
    k.fill(c, 7, y + 2, 29, 12, y + 2, 29, "factory_blocks:large_pipes")
    for x in (24, 27):
        for v in (0, 1, 2):
            eq(c, x, y + v, 29, "create:fluid_tank", shape="window" if v == 1 else "plain", bottom=v == 0, top=v == 2)
        eq(c, x + 1, y, 29, "create:mechanical_pump", facing="west")
    eq(c, 25, y, 23, "create_submarine:pump_controller", facing="south")
    eq(c, 27, y, 23, "create_submarine:oxygene_diffuser")
    eq(c, 29, y, 23, "create_submarine:electrolyzer", facing="south")
    chest(c, 5, y, 16, LAB + "_store", "east")
    chest(c, 31, y, 26, LAB, "west")
    # Eixo central: turbocompressor no primeiro tubo e coluna de secagem no segundo.
    for x in range(14, 23):
        for z in (15, 16, 17):
            if x in (14, 22) and z != 16:
                continue
            k.put(c, x, y, z, "create:industrial_iron_block" if x % 3 else STEEL)
            if 15 <= x <= 21:
                k.put(c, x, y + 1, z, "factory_blocks:gears" if x == 18 else "factory_blocks:large_plating" if z != 16 else PIPE)
        if 15 <= x <= 21:
            k.put(c, x, y + 2, 16, PIPE if x != 18 else YELLOW)
    k.fill(c, 18, y + 3, 16, 18, y + 4, 16, PIPE)
    for x in (16, 20):
        for v in range(4):
            for a, e in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.put(c, x + a, y + v, 26 + e, "minecraft:oxidized_cut_copper" if v in (0, 3) else IRON if a or e else PIPE)
        k.put(c, x, y + 4, 26, PIPE)
    k.fill(c, 17, y + 1, 26, 19, y + 1, 26, PIPE)
    # Antechamber: breaker wall, tools and a bench left in order.
    for z in (8, 9, 10):
        k.put(c, m - 4, y, z, "factory_blocks:metalbox")
        k.put(c, m - 4, y + 1, z, "factory_blocks:circuit")
    k.put(c, m + 4, y, 8, S("refurbished_furniture:workbench", facing="west", powered=False))
    k.put(c, m + 4, y, 9, S("minecraft:barrel", facing="up", open=False))
    k.put(c, m + 4, y, 10, "minecraft:smithing_table")
    for x, z in ((m, 9), (9, 16), (27, 16), (9, 26), (27, 26), (m, 20)):
        top = max(v for a, v, e in inner if (a, e) == (x, z))
        k.put(c, x, top, z, CEIL)
    # Outside: seawater heat exchangers and risers tied to the shell.
    for x in (12, 24):
        for z in range(9, 11):
            k.put(c, x, F - 2, z, STEEL)
        for y2 in range(G + 1, F + 6):
            k.put(c, x, y2, 9, "factory_blocks:large_pipes")
        k.fill(c, min(x, m - 5 if x < m else m + 5), F + 5, 9, max(x, m - 5 if x < m else m + 5), F + 5, 9, "factory_blocks:large_pipes")
        for v in range(4):
            k.fill(c, x - 2, F + v, 7, x + 1, F + v, 8, "immersiveengineering:radiator" if v % 2 else "minecraft:oxidized_cut_copper")
    for x in range(6, 31, 4):
        k.put(c, x, cy + 6, 26, CEIL if x % 8 == 6 else STEEL)
    return close(c, 14, "energia")


def minisub(c, x, y, z):
    """Submersível de dois lugares meio submerso no poço. Proa ao norte; interior seco e vedado."""
    pred = lambda a, v, e: ((a - x) / 2.6) ** 2 + ((v - y) / 2.6) ** 2 + (max(0, abs(e - z) - 3) / 3.2) ** 2 <= 1.02

    def plate(a, v, e):
        if e < z - 3:
            return GLASS
        return "minecraft:yellow_concrete" if v > y - 1 else "minecraft:white_concrete" if v == y - 1 else "minecraft:gray_concrete"
    skin(c, (x - 3, y - 3, z - 7, x + 3, y + 3, z + 7), pred, plate)
    k.fill(c, x, y + 3, z - 1, x, y + 3, z + 1, "minecraft:yellow_concrete")
    k.put(c, x, y + 2, z, S("minecraft:iron_trapdoor", facing="north", half="top", open=False, powered=False, waterlogged=False))
    k.put(c, x, y + 3, z, AIR)
    k.put(c, x, y - 1, z - 3, "factory_blocks:metalbox")
    k.put(c, x, y, z - 3, st("simulated:steering_wheel", facing="south", on_floor=True))
    k.put(c, x, y - 1, z - 1, k.stair("minecraft:dark_oak_stairs", "south"))
    for s in (-1, 1):
        k.put(c, x + 3 * s, y, z + 3, "minecraft:gray_concrete")
        k.put(c, x + 3 * s, y, z - 2, st("ad_astra:small_white_industrial_lamp", face="wall", facing="east" if s > 0 else "west"))
    eq(c, x, y, z + 7, "create_submarine:submarine_propeller", facing="south")
    k.put(c, x, y + 2, z + 5, "minecraft:yellow_concrete")
    k.put(c, x, y + 3, z + 5, k.slab("minecraft:smooth_stone_slab"))


@piece(LAB + "_dock", title="Laboratório abissal · doca", category="transporte", function="Poço de lançamento de submersível e oficina",
       era=6, organization="Abyssal Research", biomes=TRENCH + DEEP, pool=[(LAB + "_dock", 1)],
       floors=[("Doca", 9, 18, 13)], manual=[DRY, "O submersível é cenário de blocos. Para navegar, montar outro com as peças do Create e Deep Seas."], recovery=REC, validation="visual")
def dock():
    c = canvas(37, 27, 45)
    m = 18
    rng = random.Random(614)
    vault = lambda x, y, z: 5 <= z <= 39 and y >= F - 1 and abs(x - m) <= 10 and (max(0, abs(x - m) - 1) / 9.6) ** 2 + (max(0, y - F - 3) / 8.2) ** 2 <= 1.02
    booth = lambda x, y, z: 27 <= x <= 33 and 10 <= z <= 18 and F - 1 <= y <= F + 5
    pred = lambda x, y, z: vault(x, y, z) or booth(x, y, z)

    def plate(x, y, z):
        if y <= F:
            return SLATE
        if booth(x, y, z) and not vault(x, y, z):
            return GLASS if y in (F + 2, F + 3) and z not in (10, 18) and z % 4 else CLAY
        if (z - 5) % 6 in (0, 1):
            return STEEL
        if z in (5, 39):
            return YELLOW if y == F + 5 else PRIS
        if y > F + 7 and (z - 5) % 6 in (3, 4):
            return GLASS
        return TILE if y == F + 1 else CLAY if y in (F + 4,) else PRIS
    inner = skin(c, (7, F - 1, 5, 34, F + 13, 40), pred, plate)
    level(c, inner, F, lambda x, z: "immersiveengineering:concrete_tile" if (x + z) % 5 else "minecraft:polished_andesite")
    for x in range(m - 5, m + 6):
        for z in range(14, 36):
            rim = x in (m - 5, m + 5) or z in (14, 35)
            for v in range(F - 3 if rim else G + 1, F + 1):
                k.put(c, x, v, z, (STEEL if v < F else "minecraft:yellow_concrete" if (x + z) % 2 else "minecraft:black_concrete") if rim else WATER)
    legs(c, [(m - 8, z) for z in (8, 17, 26, 36)] + [(m + 8, z) for z in (8, 17, 26, 36)] + [(31, 14)], F - 2)
    # Guide piles below the pool give the diver a reference on the way up.
    for x, z in ((m - 5, 14), (m + 5, 14), (m - 5, 35), (m + 5, 35)):
        k.fill(c, x, G, z, x, F - 4, z, "immersiveengineering:steel_scaffolding_standard")
        k.put(c, x, F - 3, z, CEIL)
    socket(c, "north", m, F + 1, LAB + "_dock_in", LAB + "_dock_out", EMPTY, 7)
    bulkhead(c, m, F + 1, 4, "z", facing="north")
    y = F + 1
    minisub(c, m, F + 1, 25)
    # Travelling crane on side rails.
    for x in (m - 8, m + 8):
        k.fill(c, x, F + 7, 8, x, F + 7, 36, YELLOW) if (x, F + 7, 20) in inner else None
        for z in (12, 21, 30):
            k.fill(c, x, y, z, x, F + 6, z, "immersiveengineering:steel_scaffolding_standard")
    k.fill(c, m - 8, F + 8, 25, m + 8, F + 8, 25, YELLOW)
    for x in range(m - 7, m + 8):
        if x % 2:
            k.put(c, x, F + 9, 25, "immersiveengineering:steel_scaffolding_standard")
    eq(c, m, F + 7, 25, "create:rope_pulley", axis="x")
    for v in (F + 5, F + 6):
        k.put(c, m, v, 25, S("minecraft:chain", axis="y", waterlogged=False))
    # Workshop along the west wall and stores by the entrance.
    shop = Room(c, m - 9, 8, m - 7, 37, y, 4, [], rng=rng, wood="dark_oak")
    wall_items(shop, "west", [lambda f: S("refurbished_furniture:workbench", facing=f, powered=False), lambda f: S("minecraft:anvil", facing="north"),
                              lambda f: "minecraft:smithing_table", None, lambda f: S("minecraft:grindstone", face="floor", facing=f),
                              lambda f: S("minecraft:barrel", facing="up", open=False), None, lambda f: ["minecraft:crafting_table"]], start=2)
    eq(c, m - 9, y, 20, "create:mechanical_press", facing="east")
    eq(c, m - 9, y, 22, "mekanism:energized_smelter", facing="east")
    for i, z in enumerate((24, 25, 27, 28)):
        eq(c, m - 9, y, z, "create_submarine:ballast_tank" if i < 2 else "create_submarine:water_thruster", **(dict(bottom=True, top=True) if i < 2 else dict(facing="up")))
    for z in (31, 33):
        k.crate_stack(c, m - 9, y, z, rng, 2)
    chest(c, m - 9, y, 36, LAB + "_dock", "east")
    chest(c, m - 3, y, 7, LAB + "_store", "south")
    for x in (m + 3, m + 4, m + 5):
        k.crate_stack(c, x, y, 7, rng, 2)
    for z in range(20, 34, 3):
        k.put(c, m + 9, y, z, S("mcwfurnitures:dark_oak_wardrobe", facing="west", hinge="left", connection="bottom"))
        k.put(c, m + 9, y + 1, z, S("mcwfurnitures:dark_oak_wardrobe", facing="west", hinge="left", connection="top"))
        k.put(c, m + 9, y, z + 1, k.stair("minecraft:dark_oak_stairs", "east"))
    # Control booth looking at the pool.
    k.clear(c, 27, y, 12, 28, y + 2, 16)
    for z in range(11, 18):
        k.fill(c, 27, y, z, 27, F + 5, z, "minecraft:light_gray_concrete")
        k.put(c, 27, y + 1, z, GLASS)
        k.put(c, 27, y + 2, z, GLASS)
    k.door(c, 27, y, 14, "mcwdoors:metal_windowed_door", "east")
    for z in (11, 12, 16, 17):
        k.put(c, 28, y, z, "factory_blocks:pgcircuit" if z % 2 else "factory_blocks:metalbox")
    k.put(c, 28, y + 1, 12, S("refurbished_furniture:television", facing="east", powered=False))
    eq(c, 28, y + 1, 16, "computercraft:computer_normal", facing="east")
    k.put(c, 29, y, 12, S("refurbished_furniture:dark_oak_chair", facing="west", tucked=False))
    eq(c, 32, y, 12, "create_submarine:sonar", face="floor", facing="west")
    eq(c, 32, y, 16, "create_submarine:pump_controller", facing="west")
    chest(c, 32, y, 14, LAB, "west")
    k.put(c, 30, F + 5, 14, CEIL)
    for z in (9, 18, 32, 37):
        for x in (m - 4, m + 4):
            tops = [v for a, v, e in inner if (a, e) == (x, z)]
            k.put(c, x, max(tops), z, CEIL)
    # Outer thrust ring and mooring arm at the seaward end.
    for x in (m - 6, m + 6):
        for z in range(40, 44):
            k.put(c, x, F + 2, z, STEEL if z % 2 else YELLOW)
        k.fill(c, x, G, 43, x, F + 2, 43, "immersiveengineering:steel_scaffolding_standard")
        k.put(c, x, F + 3, 43, CEIL)
    k.fill(c, m - 6, F + 2, 43, m + 6, F + 2, 43, YELLOW)
    eq(c, m, F + 3, 43, "simulated:docking_connector", facing="up")
    return close(c, 15, "doca", spots={(x, z) for x in range(m - 5, m + 6) for z in range(13, 37)})
