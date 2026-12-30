"""Bunker secreto Genesis: boca de concreto num morro de selva e complexo subterrâneo em torno do átrio da hélice."""
from structures_p19.genesis_comum import *

SLUG = "p19_genesis_secret_bunker"
JUNGLE = ["minecraft:jungle", "minecraft:sparse_jungle", "minecraft:bamboo_jungle", "biomesoplenty:rainforest", "biomesoplenty:rocky_rainforest",
          "regions_unexplored:rainforest"]
G, F = 21, 7  # terreno e nível dos pés no subsolo
CONC, DARK, WHITE = "immersiveengineering:concrete", "minecraft:polished_deepslate", "minecraft:white_concrete"
FLOOR, QUARTZ = "minecraft:smooth_stone", "minecraft:smooth_quartz"
LOOT = {
    SLUG: table((3, [("bread", 3), ("golden_carrot", 1), ("glass_bottle", 3), ("paper", 4), ("iron_ingot", 3)]),
                (1, [("name_tag", 2), ("compass", 2), ("spyglass", 1), ("experience_bottle", 3)])),
    SLUG + "_gene": table((2, [("jurassicreborn:empty_vial", 4), ("jurassicreborn:empty_syringe", 3), ("jurassicreborn:amber_mosquito", 3), ("jurassicreborn:amber_aphid", 2)]),
                          (1, [("jurassicreborn:frozen_leech", 2), ("diamond", 1), ("create:precision_mechanism", 2)])),
    SLUG + "_data": table((2, [("redstone", 5), ("gold_ingot", 3), ("quartz", 4), ("create:electron_tube", 3)]),
                          (1, [("create:precision_mechanism", 2), ("computercraft:disk", 3), ("diamond", 1)]))}


def vault(c, x1, y1, z1, x2, y2, z2, wall=CONC, floor=FLOOR, ceil=CONC, band=None):
    """Sala escavada: miolo de ar com casca de uma camada, rodapé escuro e nervuras a cada 4 blocos."""
    for x in range(x1 - 1, x2 + 2):
        for y in range(y1 - 1, y2 + 2):
            for z in range(z1 - 1, z2 + 2):
                inn = x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2
                if inn:
                    k.put(c, x, y, z, AIR)
                    continue
                side = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
                i = x - x1 if z in (z1 - 1, z2 + 1) else z - z1
                k.put(c, x, y, z, floor if y == y1 - 1 else ceil if y == y2 + 1 else DARK if y == y1 or i % 4 == 3 and side else band if band and y == y1 + 3 else wall)
    for z in range(z1, z2 + 1):  # nervuras do teto
        if (z - z1) % 4 == 3:
            k.put(c, x1, y2, z, k.stair("minecraft:polished_deepslate_stairs", "west", "top"))
            k.put(c, x2, y2, z, k.stair("minecraft:polished_deepslate_stairs", "east", "top"))


def gate(c, x, y, z, axis, door="mcwdoors:metal_reinforced_door", w=1):
    """Vão blindado com moldura amarela; w=1 porta dupla, w=0 passagem livre de 3."""
    for a in range(-2, 3):
        for v in range(-1, 4):
            p = (x + a, y + v, z) if axis == "x" else (x, y + v, z + a)
            k.put(c, *p, (YELLOW if (a + v) % 2 else "minecraft:black_concrete") if abs(a) == 2 or v == 3 else FLOOR if v < 0 else AIR)
            if v >= 0 and abs(a) < 2:
                k.protect(c, p)
    if w:
        for a in (-1, 0, 1):
            p = (x + a, y, z) if axis == "x" else (x, y, z + a)
            if a == 0:
                k.door(c, *p, door, "south" if axis == "x" else "east")
            else:
                k.fill(c, *p, p[0], y + 2, p[2], STEEL)
        p = (x, y + 2, z)
        k.put(c, *p, STEEL)


@natural(SLUG, title="Bunker de genética Genesis", category="Genesis", function="pesquisa sigilosa, dados e contenção", era=7,
         organization="Genesis Corporation", biomes=JUNGLE,
         manual=["Procure a boca de concreto no morro. O portão blindado ficou entreaberto.",
                 "A escada desce até o átrio da hélice. Oeste é laboratório, leste é data center, sul é contenção.",
                 "A saída de emergência sobe por escada de mão da casa de força até as pedras a sudeste.",
                 "O laboratório segue a ordem atual das máquinas. Leve água e insumos; não há energia nem fluido nos tanques.",
                 "As celas foram esvaziadas na evacuação. Nada vivo ficou no complexo."],
         recovery="Leve a linha genética, os computadores, os cubos de energia, os tanques e as câmeras. Retire vazio e confira no Jade.",
         floors=[("Complexo", F - 1, F + 7, F + 2), ("Superfície", G, G + 8, G + 4)],
         placement=place("land", G, 80, 1, 42), loot=LOOT, validation="visual")
def bunker():
    """Terreno de selva com morro, portal e respiros; átrio octogonal com hélice, laboratório, dados, contenção e força."""
    rng = random.Random(1907)
    c = canvas(74, 46, 70)
    cx, cz, y = 37, 35, F
    surface(c, cx, rng)
    # Salas em volta do átrio
    vault(c, 10, y, 25, 25, y + 5, 40, WHITE, QUARTZ, WHITE, TEAL)           # laboratório a oeste
    vault(c, 49, y, 25, 65, y + 5, 41, CONC, DARK, CONC, "minecraft:gray_concrete")  # data center a leste
    vault(c, 25, y, 49, 49, y + 7, 64, CONC, FLOOR, CONC, ORANGE)            # contenção ao sul
    vault(c, 54, y, 47, 65, y + 5, 58, CONC, FLOOR, CONC)                    # casa de força
    vault(c, 11, y, 46, 21, y + 3, 57, "minecraft:birch_planks", PLANK, WHITE)  # alojamento
    atrium(c, cx, cz, y, rng)
    tunnel(c, cx, y, rng)
    for x1, z1, x2, z2 in ((26, 34, 28, 36), (46, 34, 48, 36), (36, 44, 38, 48), (59, 42, 61, 46), (16, 41, 18, 45)):
        vault(c, x1, y, z1, x2, y + 2, z2, CONC, FLOOR, CONC)
        a, b_, d, e2 = (x1, z1 - 1, x2, z2 + 1) if (x1, z1) in ((36, 44), (59, 42), (16, 41)) else (x1 - 1, z1, x2 + 1, z2)
        k.fill(c, a, y, b_, d, y + 2, e2, AIR)
        k.fill(c, a, y - 1, b_, d, y - 1, e2, FLOOR)
    for x, z, ax, w in ((26, 35, "z", 1), (48, 35, "z", 1), (37, 48, "x", 1), (60, 46, "x", 1), (17, 45, "x", 1), (17, 41, "x", 0), (60, 42, "x", 0)):
        gate(c, x, y, z, ax, w=w)
    lab(c, y, rng)
    data(c, y, rng)
    contain(c, y, rng)
    power(c, y, rng)
    quarters(c, y, rng)
    forest(c, cx, rng)
    k.weather(c, rng, .3, box=(0, 0, 0, 73, G - 1, 69), vegetation=False, roof_holes=False, glass_loss=.02, debris=False, lights_off=1)
    return done(c)


def surface(c, cx, rng):
    """Selva sobre o complexo: chão irregular, morro ao norte e clareira pequena na boca."""
    top = {}
    for x in range(c.sx):
        for z in range(c.sz):
            e = min(x, z, c.sx - 1 - x, c.sz - 1 - z)
            if e < 6 and noise(61, x, z, 5) * 6 > e + .8:
                continue
            m = math.hypot((x - cx) / 13, (z - 13) / 9)
            h = G + round(max(0, 1 - m * m) * 9 + (noise(62, x, z, 4) - .45) * (3 if m < 1.1 else 1.2 if e > 5 else 0))
            h = max(G, h) if e > 3 else G
            for v in range(G - 3, h):
                k.put(c, x, v, z, "minecraft:dirt" if v > h - 3 else "minecraft:stone")
            k.put(c, x, h, z, "minecraft:moss_block" if noise(63, x, z, 3) > .7 else "minecraft:podzol" if noise(64, x, z, 4) > .62 else "minecraft:grass_block")
            for v in range(h + 1, min(c.sy, h + 6 + e)):
                k.put(c, x, v, z, AIR)
            top[(x, z)] = h
    c.top = top


def forest(c, cx, rng):
    """Mata fechada, com respiros camuflados e uma antena presa a uma emergente."""
    for x, z in ((14, 50), (56, 22), (18, 20), (52, 58), (30, 62)):
        h = c.top.get((x, z), G)
        gn.giant_tree(c, x, z, h, rng.randint(13, 17), rng)
    for x, z in ((8, 34), (24, 38), (46, 44), (64, 40), (9, 60), (40, 55), (62, 10), (10, 9), (48, 8), (27, 6), (34, 46), (66, 30), (24, 52)):
        h = c.top.get((x, z))
        if h and k.get(c, x, h, z) in gn.SOILS and all(k.is_air(c, x, h + i, z) for i in range(1, 7)):
            k.put(c, x, h, z, "minecraft:grass_block")
            k.tree(c, x, h + 1, z, rng.choice(("jungle", "palm", "jungle", "araucaria")), rng)
    for x, z in ((32, 29), (55, 34), (18, 30)):  # respiros do ar-condicionado sob musgo
        h = c.top.get((x, z), G)
        for a in (-1, 0, 1):
            for b_ in (-1, 0, 1):
                k.fill(c, x + a, h, z + b_, x + a, h + 1, z + b_, CONC if a or b_ else "factory_blocks:vent")
                k.put(c, x + a, h + 2, z + b_, k.slab("minecraft:mossy_stone_brick_slab"))
        for a, b_ in ((2, 0), (0, 2), (-2, 1)):
            k.put(c, x + a, h + 1, z + b_, S("minecraft:jungle_leaves", persistent=True, distance=7, waterlogged=False), keep=True)
    h = c.top.get((58, 22), G)
    k.fill(c, 58, h + 1, 23, 58, h + 15, 23, S("immersiveengineering:steel_post"))
    k.put(c, 58, h + 16, 23, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for (x, z), h in c.top.items():
        if k.get(c, x, h, z) not in gn.SOILS or not k.is_air(c, x, h + 1, z) or (x, h + 1, z) in k.protected(c) or rng.random() > .5:
            continue
        if rng.random() < .25:
            gn.plant_tall(c, x, h + 1, z, rng.choice(gn.PREHISTORIC_TALL))
        elif rng.random() < .1:
            k.shrub(c, x, h + 1, z, rng, "minecraft:jungle_leaves", 1)
        else:
            k.plant(c, x, h + 1, z, rng.choice(gn.PREHISTORIC + ["minecraft:fern", "minecraft:short_grass"]))


def tunnel(c, cx, y, rng):
    """Portal chanfrado no morro, folha blindada entreaberta e escadaria larga até o átrio."""
    n = G + 1 - y
    z0 = 10
    for z in range(3, z0 + 1):  # recorte do acesso
        for x in range(cx - 4, cx + 5):
            wall = abs(x - cx) == 4
            hi = G + 6 if z > 6 else G + 2 + (z - 3)
            for v in range(G + 1, G + 12):
                if not wall or v > hi:
                    if z < 8 or v <= G + 6:
                        k.put(c, x, v, z, AIR) if not (z >= 8 and v > G + 5) else None
            if wall:
                k.fill(c, x, G - 1, z, x, hi, z, CONC if z % 3 else DARK)
            else:
                k.put(c, x, G, z, FLOOR if z > 5 else "minecraft:gravel")
                k.protect(c, (x, G + 1, z))
    for z in range(8, z0 + 2):
        for x in range(cx - 4, cx + 5):
            k.fill(c, x, G + 6, z, x, G + 7, z, CONC)
    for a in range(-5, 6):  # frontão com emblema gasto
        for v in range(6, 10):
            if abs(a) + (v - 6) <= 6:
                k.put(c, cx + a, G + v, 7, CONC if abs(a) + (v - 6) < 6 else DARK)
    for a in range(-1, 2):
        k.put(c, cx + a, G + 7, 6, TEAL if a else ORANGE)
    for a in (-3, 3):
        k.fill(c, cx + a, G + 1, 8, cx + a, G + 5, 8, YELLOW)
    for a in (-3, -2, 1, 2):  # folhas de aço recuadas, meio abertas
        k.fill(c, cx + a, G + 1, 9, cx + a, G + 4, 9, STEEL_BLOCK if abs(a) < 3 else STEEL)
    k.fill(c, cx - 2, G + 5, 9, cx + 2, G + 5, 9, YELLOW)
    for i in range(n):  # lance contínuo de 5 de largura
        v, z = G - i, z0 + 1 + i
        for x in range(cx - 3, cx + 4):
            if abs(x - cx) == 3:
                k.fill(c, x, v - 1, z, x, v + 6, z, CONC if i % 4 else DARK)
                if i % 4 == 2:
                    k.put(c, x, v + 3, z, "minecraft:sea_lantern" if rng.random() < .4 else "minecraft:gray_stained_glass")
            else:
                k.put(c, x, v, z, k.stair("minecraft:polished_andesite_stairs", "north"))
                k.put(c, x, v - 1, z, CONC)
                k.fill(c, x, v + 1, z, x, v + 5, z, AIR)
                k.put(c, x, v + 6, z, CONC)
                k.protect(c, (x, v, z), (x, v + 1, z), (x, v + 2, z))
    for x in range(cx - 1, cx + 2):
        for z in range(z0 + n, 28):
            k.fill(c, x, y, z, x, y + 3, z, AIR)
            k.put(c, x, y - 1, z, FLOOR)


def atrium(c, cx, cz, y, rng):
    """Átrio octogonal com mezanino, cúpula de concreto e escultura de dupla hélice."""
    oct_ = lambda x, z, r: max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) / 1.42) <= r
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            for v in range(y - 1, y + 12):
                lv = max(0, v - (y + 7))
                if not oct_(x, z, 9 - lv * 1.3):
                    continue
                inner = oct_(x, z, 8 - lv * 1.3) and y <= v <= y + 10
                ang = round(math.degrees(math.atan2(z - cz, x - cx))) % 45
                k.put(c, x, v, z, AIR if inner else (TEAL if max(abs(x - cx), abs(z - cz)) in (4, 5) else GTILES) if v == y - 1 else DARK if v == y or ang < 6 else ORANGE if v == y + 4 else CONC)
    for i in range(20):  # dupla hélice
        a = i / 20 * math.tau * 1.25
        v = y + i // 2
        for s, blk in ((0, "minecraft:cyan_stained_glass"), (math.pi, "minecraft:orange_stained_glass")):
            k.put(c, cx + round(2.2 * math.cos(a + s)), v, cz + round(2.2 * math.sin(a + s)), blk)
        if i % 4 == 0:
            for t in (-1, 0, 1):
                k.put(c, cx + round(t * math.cos(a)), v, cz + round(t * math.sin(a)), "minecraft:white_stained_glass")
    k.fill(c, cx, y, cz, cx, y + 10, cz, S("minecraft:end_rod", facing="up"))
    disc(c, cx, y - 1, cz, 3, DARK)
    for dx, dz in ((-6, -5), (6, -5), (-6, 5), (6, 5)):
        k.fill(c, cx + dx, y, cz + dz, cx + dx, y + 7, cz + dz, STEEL_BLOCK)
        k.put(c, cx + dx + (1 if dx < 0 else -1), y, cz + dz, "minecraft:potted_fern")
    for x in range(cx - 7, cx - 3):
        k.put(c, x, y, cz - 6, S("mcwfurnitures:jungle_counter", facing="south"), keep=True)
    eqf(c, cx - 4, y + 1, cz - 6, "computercraft:computer_normal", "south")
    eqf(c, cx + 5, y + 5, cz - 6, JR + "security_camera", "south")
    for dx in (3, 4, 5):
        k.put(c, cx + dx, y, cz - 6, S("another_furniture:green_sofa", facing="south", type={3: "right", 4: "middle", 5: "left"}[dx]))


def lab(c, y, rng):
    """Laboratório branco: linha genética completa em U, ilha central e câmara fria."""
    spots = [((11 + i * 2), 25) for i in range(7)]
    for (x, z), n in zip(spots, GENE_LINE[:7]):
        eqf(c, x, y, z, JR + n, "south")
        k.put(c, x + 1, y, z, QUARTZ)
        k.put(c, x + 1, y + 1, z, rng.choice(["supplementaries:jar", S("cluttered:assorted_glass_jars", facing="south", waterlogged=False), "minecraft:brewing_stand"]))
        k.put(c, x, y + 3, z, "factory_blocks:large_pipes")
        k.put(c, x + 1, y + 3, z, "factory_blocks:large_pipes")
    for z in (30, 32, 34):
        eqf(c, 10, y, z, JR + "incubator", "east")
        k.put(c, 10, y, z + 1, k.slab("minecraft:smooth_quartz_slab", "top"))
    for x in range(14, 21):
        for z in (30, 31):
            k.put(c, x, y, z, QUARTZ)
            if (x + z) % 3 == 0:
                k.put(c, x, y + 1, z, rng.choice(["supplementaries:jar", "minecraft:brewing_stand", S("cluttered:book_open", facing="north", waterlogged=False)]))
    for x in (15, 19):
        k.put(c, x, y + 1, 30, S("refurbished_furniture:computer", facing="north", powered=False))
        k.put(c, x, y, 29, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    for x in range(10, 26):  # câmara fria envidraçada ao sul
        if x != 17:
            k.put(c, x, y, 37, DARK)
            k.fill(c, x, y + 1, 37, x, y + 4, 37, "minecraft:light_blue_stained_glass" if x % 5 else STEEL_BLOCK)
            k.put(c, x, y + 5, 37, WHITE)
    k.fill(c, 17, y + 2, 37, 17, y + 5, 37, WHITE)
    k.door(c, 17, y, 37, "mcwdoors:metal_windowed_door", "north")
    for x in (10, 12, 14, 20, 22, 24):
        eqf(c, x, y, 40, "refurbished_furniture:light_freezer" if x % 4 else "refurbished_furniture:light_fridge", "north") if x not in (14, 20) else None
        k.put(c, x + 1, y, 40, "minecraft:packed_ice" if x != 14 else QUARTZ)
    for z in (38, 39, 40):
        k.put(c, 17, y, z, AIR)
        k.protect(c, (17, y, z))
    chest(c, 13, y, 40, SLUG + "_gene", "north") if k.is_air(c, 13, y, 40) else chest(c, 10, y, 38, SLUG + "_gene", "east")
    for x in (12, 17, 22):
        for z in (28, 34):
            k.put(c, x, y + 5, z, CEIL)
    # Cilindros de espécimes na parede leste e segunda ilha com carrinhos de amostra
    for z in (28, 34):
        for v, b_ in enumerate((RTILES, GLASS_BLOCK, GLASS_BLOCK, "create:industrial_iron_block")):
            k.put(c, 24, y + v, z, b_)
            k.put(c, 25, y + v, z, b_) if v in (0, 3) else None
        k.put(c, 24, y + 4, z, "factory_blocks:large_pipes")
    for x in range(14, 21):
        k.put(c, x, y, 34, QUARTZ if x != 17 else TEAL)
    k.put(c, 14, y + 1, 34, S("refurbished_furniture:computer", facing="south", powered=False))
    k.put(c, 16, y + 1, 34, S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
    k.put(c, 19, y + 1, 34, "supplementaries:jar")
    k.put(c, 14, y, 35, S("refurbished_furniture:birch_chair", facing="north", tucked=False))


def data(c, y, rng):
    """Data center: corredores frio e quente, dutos no teto e sala de operação elevada."""
    for z in range(27, 37, 3):
        for x in range(52, 63):
            if x == 57:
                continue
            k.put(c, x, y, z, "factory_blocks:megacell")
            k.put(c, x, y + 1, z, ("factory_blocks:circuit", "factory_blocks:bcircuit", "factory_blocks:gcircuit", "factory_blocks:pgcircuit")[(x * 7 + z) % 4])
            k.put(c, x, y + 2, z, "factory_blocks:megacell")
            k.put(c, x, y + 3, z, "factory_blocks:cables")
        k.fill(c, 57, y + 3, z, 57, y + 3, z, "factory_blocks:cables")
    for x in (51, 63):
        k.fill(c, x, y + 4, 25, x, y + 4, 38, "factory_blocks:large_pipes")
    for z in (28, 31, 34):
        k.fill(c, 52, y - 1, z, 62, y - 1, z, GRATE)
    for z in range(26, 38, 3):
        k.put(c, 65, y + 3, z, S("factory_blocks:fan", facing="west", on=False))
    for x in range(50, 65):
        k.put(c, x, y, 39, "minecraft:gray_concrete") if x != 57 else None
        k.put(c, x, y + 1, 39, GLASS) if x != 57 else None
    for x in range(52, 63):
        k.put(c, x, y, 41, "factory_blocks:metalbox" if x % 2 else "factory_blocks:pgcircuit")
        if x % 2 == 0:
            eqf(c, x, y + 1, 41, "computercraft:monitor_advanced", "north")
            k.put(c, x, y + 2, 41, "factory_blocks:bwireframe")
    for x in (54, 60):
        k.put(c, x, y, 40, S("refurbished_furniture:jungle_chair", facing="south", tucked=False))
    eqf(c, 57, y + 1, 41, "computercraft:computer_advanced", "north")
    eqf(c, 59, y + 1, 41, "computercraft:disk_drive", "north")
    k.fill(c, 59, y, 39, 61, y + 5, 40, AIR)
    k.fill(c, 59, y, 41, 61, y + 5, 41, AIR)
    chest(c, 50, y, 26, SLUG + "_data", "east")
    for x in (52, 57, 62):
        for z in (29, 35):
            k.put(c, x, y + 5, z, S("createdeco:blue_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))


def contain(c, y, rng):
    """Contenção: galeria alta de observação sobre três celas de vidro blindado vazias."""
    for i, x1 in enumerate((25, 34, 43)):
        x2 = x1 + 6
        for x in range(x1, x2 + 1):
            for z in range(56, 65):
                k.put(c, x, y - 1, z, ("minecraft:coarse_dirt" if noise(5, x, z, 2) > .5 else "minecraft:moss_block") if x1 < x < x2 and z > 56 else DARK)
            for v in range(y, y + 6):
                k.put(c, x, v, 56, STEEL_BLOCK if x in (x1, x2) or v == y + 5 else GLASS_BLOCK)
        k.fill(c, x1, y + 6, 56, x2, y + 7, 56, CONC)
        for z in range(57, 65):
            for x in (x1 - 1, x2 + 1):
                if 25 <= x <= 49:
                    k.fill(c, x, y, z, x, y + 7, z, CONC if z % 4 else DARK)
        m = x1 + 3
        for v in range(3):
            for a in (-1, 0, 1):
                k.put(c, m + a, y + v, 56, S(STEEL_BARS) if a else AIR)
        k.door(c, m, y, 56, "mcwdoors:metal_reinforced_door", "north")
        k.put(c, m, y + 2, 56, STEEL_BLOCK)
        k.put(c, m, y - 1, 60, WATER if i != 1 else "minecraft:hay_block")
        k.put(c, m + 2, y, 63, S("minecraft:hay_block", axis="x"))
        if i != 1:
            k.put(c, m - 2, y, 62, S("minecraft:jungle_leaves", persistent=True, distance=7, waterlogged=False))
        eqf(c, m, y + 4, 55, JR + "security_camera", "north")
        for v in range(1, 5):  # riscos de garra na parede de fundo
            if i == 1:
                k.put(c, m - 2 + v, y + v, 65, "minecraft:cracked_deepslate_tiles")
        k.put(c, m, y + 7, 60, S("createdeco:red_industrial_iron_lamp", facing="down", inverted=False, lit=i == 1, waterlogged=False))
    for x in range(25, 50):  # galeria de observação sobre a entrada
        for z in (49, 50, 51):
            if not (x < 29 and z == 49):
                k.put(c, x, y + 3, z, GRATE)
        k.put(c, x, y + 4, 51, RAIL)
    for x in (31, 37, 43):
        k.fill(c, x, y, 51, x, y + 2, 51, STEEL_BLOCK)
        k.put(c, x, y + 4, 50, "factory_blocks:pgcircuit")
        eqf(c, x, y + 5, 50, "computercraft:monitor_normal", "north") if x != 37 else k.put(c, x, y + 5, 50, "factory_blocks:circuit")
    k.fill(c, 25, y + 3, 49, 28, y + 3, 49, AIR)
    for i in range(3):
        k.put(c, 28 - i - 0, y + i, 49, k.stair("minecraft:polished_deepslate_stairs", "west"))
        k.fill(c, 28 - i, y + i + 1, 49, 28 - i, y + i + 4, 49, AIR)
    k.put(c, 25, y + 3, 49, GRATE)
    k.fill(c, 26, y, 49, 26, y + 1, 49, CONC)
    k.fill(c, 25, y, 49, 25, y + 2, 49, CONC)
    k.put(c, 27, y, 49, CONC)
    chest(c, 47, y + 4, 49, SLUG + "_gene", "south")
    for x in (27, 48):
        k.put(c, x, y, 53, "minecraft:orange_concrete")
        k.put(c, x, y + 1, 53, k.slab("minecraft:smooth_stone_slab"))


def power(c, y, rng):
    """Casa de força com cubos, tanques e saída de emergência em escada de mão."""
    for z in (49, 51, 53):
        eqf(c, 65, y, z, "mekanism:basic_energy_cube", "west")
        k.put(c, 65, y + 1, z, "factory_blocks:circuit")
        k.put(c, 65, y + 2, z, "factory_blocks:cables")
    for x in (56, 58):
        for v in (0, 1):
            eq(c, x, y + v, 58, "mekanism:basic_fluid_tank")
        k.fill(c, x, y + 2, 58, x, y + 5, 58, "factory_blocks:large_pipes")
    for x in range(55, 58):
        for z in (51, 52, 53):
            k.put(c, x, y, z, "create:industrial_iron_block")
            k.put(c, x, y + 1, z, "factory_blocks:large_plating" if z != 52 else "factory_blocks:gears")
        k.put(c, x, y + 2, 52, "factory_blocks:exhaust" if x == 56 else GRATE)
    k.fill(c, 56, y + 3, 52, 56, y + 5, 52, "factory_blocks:large_pipes")
    for z in (51, 52, 53):  # segundo grupo gerador e passadiço de serviço
        k.fill(c, 61, y, z, 62, y, z, "create:industrial_iron_block")
        k.put(c, 61, y + 1, z, "factory_blocks:gears" if z == 52 else "factory_blocks:large_plating")
        k.put(c, 62, y + 1, z, "factory_blocks:large_plating")
    k.fill(c, 61, y + 2, 52, 61, y + 5, 52, "factory_blocks:large_pipes")
    for x in range(57, 62):
        k.put(c, x, y + 4, 52, "factory_blocks:large_pipes")
    for x in (58, 59, 60):
        for z in (50, 51, 52, 53, 54):
            k.put(c, x, y - 1, z, "minecraft:yellow_concrete" if x != 59 and z % 2 == 0 else GRATE)
    for x in (56, 57, 58):
        k.put(c, x, y, 48, "factory_blocks:metalbox" if x % 2 else "factory_blocks:pgcircuit")
        k.put(c, x, y + 1, 48, "factory_blocks:circuit" if x != 57 else S("refurbished_furniture:television", facing="south", powered=False))
    k.crate_stack(c, 60, y, 57, rng, 2)
    eqf(c, 54, y, 57, "immersiveengineering:capacitor_mv")
    chest(c, 62, y, 58, SLUG, "north", barrel=True)
    top = max(c.top.get((66, 56), G), c.top.get((65, 56), G))
    vault(c, 65, y + 6, 56, 65, top, 56, CONC, AIR, AIR)
    ladder(c, 65, y, top, 56, "west")
    k.fill(c, 66, y, 56, 66, top, 56, CONC)
    k.put(c, 65, y - 1, 56, FLOOR)
    k.put(c, 65, top + 1, 56, S("minecraft:iron_trapdoor", facing="west", half="bottom", open=True, powered=False, waterlogged=False))
    for x, z, r in ((68, 58, 2), (68, 54, 1), (64, 59, 1)):
        boulder(c, x, top, z, r, rng, ("minecraft:mossy_cobblestone", "minecraft:stone", "minecraft:andesite", "minecraft:stone"))


def quarters(c, y, rng):
    """Alojamento da equipe com beliches, copa e armários."""
    for x in (11, 21):
        for z in range(48, 57, 3):
            r = Room(c, 11, 46, 21, 57, y, 4, rng=rng)
            bed(r, x, z, "north", "green" if x == 11 else "cyan")
            k.put(c, x, y, z + 1, S("handcrafted:jungle_nightstand", facing="east" if x == 11 else "west", color="none", waterlogged=False))
    for x in (14, 15):
        k.put(c, x, y, 57, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="bottom"))
        k.put(c, x, y + 1, 57, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="top"))
    eqf(c, 17, y, 57, "refurbished_furniture:light_stove", "north")
    eqf(c, 18, y, 57, "refurbished_furniture:light_fridge", "north")
    k.put(c, 16, y, 52, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
    for d in ("north", "south", "west"):
        k.put(c, 16 + VEC[d][0], y, 52 + VEC[d][1], S("refurbished_furniture:jungle_chair", facing=OPP[d], tucked=False))
    chest(c, 12, y, 57, SLUG, "north")
    for x in range(14, 19):
        for z in range(50, 55):
            if (x, z) != (16, 52) and k.is_air(c, x, y, z):
                k.put(c, x, y, z, "minecraft:green_carpet" if max(abs(x - 16), abs(z - 52)) == 2 else "minecraft:white_carpet")
    for x, t in ((17, "right"), (18, "middle"), (19, "left")):
        k.put(c, x, y, 47, S("another_furniture:green_sofa", facing="south", type=t), keep=True)
    k.put(c, 13, y, 47, "minecraft:bookshelf")
    k.put(c, 13, y + 1, 47, "minecraft:bookshelf")
    for z in (49, 54):
        k.put(c, 16, y + 3, z, CEIL)
