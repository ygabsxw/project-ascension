"""Plantas Genesis de recinto: módulo de cerca elétrica repetível, laguna marinha e cúpula de aviário com berçário."""
from structures_p19.genesis_comum import *

WHITE, QUARTZ = "minecraft:white_concrete", "minecraft:smooth_quartz"
CONC = "immersiveengineering:concrete"
ROCKS = ("minecraft:stone", "minecraft:andesite", "minecraft:mossy_cobblestone", "minecraft:tuff")


@plan("p19_genesis_plan_paddock_module", title="Módulo de cerca de recinto Genesis", category="Genesis", function="trecho repetível de 16 blocos com cerca elétrica e galeria",
      era=5, organization="Genesis Corporation",
      manual=["O módulo tem 16 blocos de frente e emenda leste com oeste sem sobra. Alinhe pela borda de um chunk.",
              "Imprima lado a lado para fechar o recinto. Nos cantos, gire o módulo 90 graus e una as bases da cerca.",
              "A cerca usa base, polo e fio high_security_fence do Jurassic Reborn. O fio só liga a polo do mesmo tipo na mesma altura.",
              "A cerca sai da impressão desligada. A base precisa de sinal de redstone: leve o sinal da alavanca da galeria até uma base sob um polo.",
              "Confira se os polos acenderam antes de soltar qualquer animal.",
              "Entre no recinto só pela eclusa de duas portas. Feche a primeira antes de abrir a segunda.",
              "A cerca tem cinco fios de altura sobre o muro. Para subir mais, empilhe polos e fios do mesmo tipo."],
      recovery="Cerca, comedouro e câmera saem com picareta. Desligue a alavanca antes de desmontar.",
      floors=[("Galeria e fosso", 4, 9, 7)], loot={}, validation="visual")
def paddock():
    """Corte completo: estrada de serviço, galeria coberta, passarela, cerca eletrificada, fosso seco e habitat."""
    rng, g = random.Random(1917), 4
    y = g + 1
    c = canvas(16, 20, 27)
    for x in range(16):
        for z in range(27):
            k.fill(c, x, 0, z, x, g - 1, z, "minecraft:dirt")
            k.put(c, x, g, z, "minecraft:grass_block" if z > 3 else "minecraft:packed_mud" if z in (1, 2) else "minecraft:gravel")
            k.fill(c, x, y, z, x, 19, z, AIR)
    # Galeria de concreto e madeira sob a passarela
    k.fill(c, 0, g, 5, 15, g, 11, CONC)
    for x in range(16):
        k.put(c, x, y, 5, RSTONE)
        post = x % 4 == 0
        k.fill(c, x, y + 1, 5, x, y + 3, 5, POST if post else AIR)
        if not post:
            k.put(c, x, y + 3, 5, S(LOG, axis="x"))
            if x % 4 == 2:
                k.fill(c, x, y, 5, x, y + 2, 5, AIR) if x == 6 else None
        k.put(c, x, y, 11, RSTONE)
        k.fill(c, x, y + 1, 11, x, y + 3, 11, RTILES if post else RBRICK)
        if x % 4 == 2:
            k.fill(c, x, y + 2, 11, x, y + 2, 11, GLASS_BLOCK)
        for z in range(4, 12):
            k.put(c, x, y + 4, z, S(LOG, axis="x") if z == 4 else PLANK if z % 3 else S(TIMBER, axis="x"))
        k.put(c, x, y + 5, 4, S("minecraft:jungle_fence"))
        for z in (6, 9):
            k.put(c, x, y + 3, z, "factory_blocks:small_pipes") if z == 9 else None
        # Cobertura leve da passarela
        if post:
            k.fill(c, x, y + 5, 5, x, y + 9, 5, POST)
            line(c, (x, y + 9, 5), (x, y + 10, 10), S(LOG, axis="z"))
        for i, z in enumerate(range(3, 11)):
            k.put(c, x, y + 9 + i // 4, z, flat(STEEL_SLAB, "bottom" if (i // 2) % 2 == 0 else "top"), keep=not post)
    # Muro alto e cerca elétrica
    k.fill(c, 0, y + 4, 12, 15, y + 4, 12, RSTONE)
    k.fill(c, 0, g - 2, 12, 15, y + 3, 12, RBRICK)
    for x in range(0, 16, 4):
        k.fill(c, x, g - 2, 13, x, y + 3, 13, RTILES)
        k.put(c, x, y + 4, 13, flat(RSTONE_SLAB))
    k.fill(c, 0, y + 1, 12, 15, y + 1, 12, TEAL)
    jrfence(c, 0, 12, 15, 12, y + 5, 5, "high", 5)
    for x in (0, 15):  # continuidade com o módulo vizinho
        for v in range(y + 5, y + 11):
            n, pt, nb = c.blocks[(x, v, 12)]
            p = dict(pt)
            p["west"] = p["east"] = "true"
            c.blocks[(x, v, 12)] = (n, tuple(sorted(p.items())), nb)
    # Redstone sob a passarela até as bases
    for x in range(16):
        k.put(c, x, y + 3, 11, "minecraft:smooth_stone")
    k.put(c, 13, y + 1, 10, S("minecraft:lever", face="wall", facing="north", powered=False))
    k.put(c, 13, y + 1, 11, "minecraft:smooth_stone")
    k.put(c, 14, y, 10, "factory_blocks:metalbox")
    k.put(c, 14, y + 1, 10, "factory_blocks:circuit")
    eqf(c, 12, y, 10, "immersiveengineering:capacitor_lv")
    eq(c, 12, y + 1, 10, "create:redstone_link", facing="up", receiver=True)
    # Escada para a passarela e armário
    flight(c, 0, y, 9, "east", 5, PLANK_STAIRS, support=PLANK)
    k.fill(c, 5, y + 4, 9, 5, y + 4, 9, PLANK)
    for x in range(0, 5):
        k.put(c, x, y + 5, 8, S("minecraft:jungle_fence"))
        k.put(c, x, y + 5, 10, S("minecraft:jungle_fence"))
    k.put(c, 10, y, 10, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="bottom"))
    k.put(c, 10, y + 1, 10, S("mcwfurnitures:jungle_wardrobe", facing="north", hinge="left", connection="top"))
    # Eclusa: duas portas e ponte sobre o fosso
    k.fill(c, 7, y, 11, 7, y + 2, 13, AIR)
    k.door(c, 7, y, 11, "mcwdoors:metal_reinforced_door", "south")
    k.fill(c, 6, y, 13, 6, y + 2, 15, S(STEEL_BARS))
    k.fill(c, 8, y, 13, 8, y + 2, 15, S(STEEL_BARS))
    k.fill(c, 6, y + 3, 13, 8, y + 3, 15, flat(STEEL_SLAB))
    k.fill(c, 7, y, 12, 7, y + 1, 15, AIR)
    k.put(c, 7, y + 2, 15, STEEL_BLOCK)
    k.put(c, 7, y + 2, 11, YELLOW)
    # Fosso seco com rochas e habitat
    for x in range(16):
        for z in range(13, 19):
            deep = (3, 3, 3, 2, 2, 1)[z - 13]
            if 6 <= x <= 8 and z < 18:
                k.put(c, x, g, z, RSTONE if x != 7 else GRATE)
                k.fill(c, x, g - 3, z, x, g - 1, z, RSTONE)
                continue
            for v in range(g - deep + 1, g + 1):
                k.put(c, x, v, z, AIR)
            k.put(c, x, g - deep, z, "minecraft:gravel" if noise(3, x, z, 2) > .5 else "minecraft:coarse_dirt")
        for z in (18, 19):
            if noise(5, (x % 16) * 1.0, z, 2) > .42 and not 5 < x < 9:
                k.fill(c, x, g - 1, z, x, g + (noise(6, x, z, 2) > .55), z, ROCKS[(x * 3 + z) % 4])
    k.door(c, 7, y, 15, "mcwdoors:metal_reinforced_door", "south")
    for x, z in ((11, 22), (12, 22), (11, 23), (12, 23), (10, 22), (12, 21), (13, 23), (11, 24)):
        k.put(c, x, g, z, WATER)
        k.put(c, x, g - 1, z, "minecraft:clay")
    eqf(c, 3, y, 21, JR + "feeder", "south")
    eqf(c, 8, y + 4, 13, JR + "security_camera", "south")
    k.tree(c, 3, y, 24, "palm", rng, 6)
    for x in (4, 12):
        k.put(c, x, y + 3, 8, k.lantern(True)) if x == 12 else None
    gn.flora(c, 0, 19, 15, 26, g, rng, .55, .4)
    return done(c)


@plan("p19_genesis_plan_marine_lagoon", title="Laguna marinha Genesis", category="Genesis", function="tanque de espécie aquática com galeria submersa e arquibancada",
      era=6, organization="Genesis Corporation",
      manual=["O tanque é aberto em cima. Confira todos os vidros da galeria antes de encher.",
              "O modelo já traz a água. Se a impressora não puser os fluidos, encha pela borda com balde.",
              "A galeria sul fica no nível do jardim e olha para dentro do tanque por janelas em arco.",
              "O tanque menor a leste isola o animal. A grade entre os dois é fixa: retire as barras para passar o animal.",
              "O pórtico com a caixa de isca é cenário. Use o jurassicreborn:feeder da plataforma norte.",
              "A casa de filtros tem bomba, tanques e capacitor soltos, sem tubo nem cabo: a ligação é sua.",
              "Suba à borda pela escada oeste da arquibancada ou pela escada de mão do tanque menor."],
      recovery="Bomba, tanques, comedouro, câmeras e capacitor saem com picareta, vazios.",
      floors=[("Galeria submersa", 2, 7, 5), ("Borda e arquibancada", 10, 17, 13)], loot={}, validation="visual")
def lagoon():
    """Tanque oval elevado com rochas, galeria envidraçada em arco, arquibancada de madeira e pórtico de trato."""
    rng, g = random.Random(1918), 2
    c = canvas(57, 23, 49)
    y = g + 1
    ground(c, g, "minecraft:grass_block", seed=79, margin=4, patch=("minecraft:sand", .66))
    cx, cz, rx, rz, top = 25, 21, 17, 12, y + 8
    main = lambda x, z, d=0: ((x - cx) / (rx + d)) ** 2 + ((z - cz) / (rz + d)) ** 2 <= 1
    side = lambda x, z, d=0: math.hypot(x - 46, z - 21) <= 6.3 + d
    body = lambda x, z, d=0: main(x, z, d) or side(x, z, d)
    for x in range(57):
        for z in range(49):
            if not body(x, z, 1.6):
                continue
            if body(x, z):
                bed = y + round(max(0, 2.6 * noise(3, x, z, 5) - .8 + max(0, (cz - z - 5) * .45)))
                bed = min(bed, y + 4) if main(x, z, -1) else y
                k.fill(c, x, g - 1, z, x, bed, z, "minecraft:sandstone")
                k.put(c, x, bed, z, "minecraft:sand" if noise(6, x, z, 3) > .3 else "minecraft:gravel")
                k.fill(c, x, bed + 1, z, x, top - 1, z, WATER)
                k.fill(c, x, top, z, x, top + 6, z, AIR)
            else:
                out = not body(x, z, .6)
                a = math.degrees(math.atan2(z - cz, x - cx))
                rib = round(a) % 15 < 3
                k.fill(c, x, g - 1, z, x, top, z, CONC)
                if True:
                    k.put(c, x, y, z, RSTONE)
                    k.put(c, x, y + 4, z, TEAL)
                    k.put(c, x, top, z, RTILES)
                    if rib:
                        k.fill(c, x, y, z, x, top, z, RTILES)
                k.put(c, x, top + 1, z, GLASS if out and not rib else STEEL_BLOCK if out else AIR)
    # Grade entre os dois tanques
    for z in range(17, 26):
        for x in (41,):
            if k.get(c, x, y + 3, z) in (CONC, WATER, TEAL, RTILES):
                k.fill(c, x, y + 1, z, x, top - 1, z, S(STEEL_BARS, waterlogged=True) if "waterlogged" in states()[STEEL_BARS] else S("minecraft:iron_bars", waterlogged=True))
                k.fill(c, x - 1, y + 1, z, x - 1, top - 1, z, WATER)
                k.fill(c, x + 1, y + 1, z, x + 1, top - 1, z, WATER)
            k.put(c, x, top, z, YELLOW)
            for u in (40, 42):
                k.put(c, u, top, z, GRATE)
    # Rochedo com cascata seca e recife
    for px, pz, r, h in ((13, 14, 4, 11), (18, 11, 4, 9), (32, 12, 3, 8), (10, 21, 3, 6)):
        for x in range(px - r, px + r + 1):
            for z in range(pz - r, pz + r + 1):
                q = math.hypot(x - px, z - pz) / r + (noise(9, x, z, 2.5) - .5) * .4
                if q <= 1 and body(x, z):
                    for v in range(y, y + round(h * (1 - q * q) ** .5) + 1):
                        k.put(c, x, v, z, ROCKS[(v // 2 + x // 3) % 4])
    for x in range(8, 42):
        for z in range(10, 33):
            for v in range(y, y + 6):
                if k.get(c, x, v, z) in ("minecraft:sand", "minecraft:gravel") and k.get(c, x, v + 1, z) == WATER and rng.random() < .2:
                    k.put(c, x, v + 1, z, rng.choice(["minecraft:seagrass", "minecraft:brain_coral_block", "minecraft:tube_coral_block", "minecraft:seagrass", "minecraft:fire_coral_block"]))
    gallery(c, y, g, top, rng)
    stands(c, y, g, top, rng)
    filters(c, y, g, top, rng)
    # Pórtico de trato
    for x in (24, 26):
        k.fill(c, x, g, 5, x, top + 7, 5, YELLOW)
    truss(c, 25, top + 6, 3, 25, 21, 2, YELLOW, S(STEEL_BARS))
    k.fill(c, 24, top + 7, 5, 26, top + 7, 5, YELLOW)
    k.fill(c, 25, top + 3, 19, 25, top + 5, 19, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, 25, top + 2, 19, S(JR + "food_crate_aquatic", facing="north"))
    k.fill(c, 23, top, 7, 27, top, 11, GRATE)
    for z in range(7, 12):
        for x in (23, 27):
            k.put(c, x, top + 1, z, RAIL)
    for x in (24, 26):
        k.put(c, x, top + 1, 11, RAIL)
    eqf(c, 25, top + 1, 10, JR + "feeder", "south")
    for x, z, kd in ((4, 6, "palm"), (52, 8, "palm"), (4, 40, "palm"), (53, 42, "palm"), (38, 4, "palm")):
        k.tree(c, x, g + 1, z, kd, rng)
    gn.flora(c, 0, 0, 56, 48, g, rng, .35, .25)
    k.finish(c)
    connect_extra(c)
    soak(c, top - 1)
    c.finished = True
    return c


def gallery(c, y, g, top, rng):
    """Galeria sul em arco com vidro no fundo do tanque."""
    x1, x2, z1, z2 = 15, 35, 32, 38
    k.fill(c, x1 - 1, g, z1 - 1, x2 + 1, g, z2 + 1, RSTONE)
    k.fill(c, x1, y, z1 + 1, x2, y + 4, z2, AIR)
    for x in range(x1 - 1, x2 + 2):
        post = (x - 25) % 5 == 0
        k.put(c, x, y, z2 + 1, RSTONE)
        k.fill(c, x, y + 1, z2 + 1, x, y + 4, z2 + 1, POST if post else WHITE)
        if post:
            k.fill(c, x, g, z2 + 2, x, y + 5, z2 + 2, POST)
        for z in range(z1 - 1, z2 + 2):
            k.put(c, x, y + 5, z, PLANK)
        for z in range(z1 + 1, z2 + 1):
            k.put(c, x, g, z, DEEPF if x % 4 else TEAL)
    for z in range(z1 - 1, z2 + 2):
        for x in (x1 - 1, x2 + 1):
            k.fill(c, x, y, z, x, y + 4, z, WHITE)
            k.put(c, x, y, z, RSTONE)
    for x in range(x1, x2 + 1):  # janela até a água
        for z in range(28, z1 + 1):
            for v in range(y + 1, y + 4):
                b_ = k.get(c, x, v, z)
                if b_ in (CONC, RSTONE, RTILES, TEAL):
                    k.put(c, x, v, z, GLASS_BLOCK if (x - 25) % 7 != 0 else STEEL_BLOCK)
                elif b_ in ("minecraft:sand", "minecraft:gravel", "minecraft:sandstone", "minecraft:seagrass") or b_.endswith("coral_block"):
                    k.put(c, x, v, z, WATER)
        for v in range(y, y + 5):
            for z in range(z1 - 1, z1 + 1):
                if k.is_air(c, x, v, z) and (x < 19 or x > 31 or v in (y, y + 4)):
                    k.put(c, x, v, z, WHITE)
    for x in (18, 32):
        k.fill(c, x, y, z2 + 1, x, y + 2, z2 + 1, AIR)
        k.door(c, x, y, z2 + 1, "mcwdoors:metal_windowed_door", "north")
        k.put(c, x, y + 2, z2 + 1, WHITE)
        k.put(c, x, g, z2 + 2, GTILES)
        k.fill(c, x, y, z2 + 2, x, y + 2, z2 + 2, AIR)
    for x in (21, 28):
        k.put(c, x, y, 36, st(JR + "park_bench", facing="north", part="left"))
        k.put(c, x + 1, y, 36, st(JR + "park_bench", facing="north", part="right"))
    for x in (17, 25, 33):
        k.put(c, x, y + 4, 35, S("createdeco:blue_industrial_iron_lamp", facing="down", inverted=False, lit=True, waterlogged=False))
    k.put(c, 16, y, 34, "minecraft:potted_fern")
    k.put(c, 34, y, 34, "minecraft:potted_fern")


DEEPF = "minecraft:polished_deepslate"


def stands(c, y, g, top, rng):
    """Arquibancada sobre a galeria, com cobertura de sapê e rampa lateral."""
    for i in range(4):
        z = 35 + i * 2
        v = top + 1 + i
        for x in range(14, 37):
            for zz in (z, z + 1):
                k.fill(c, x, y + 5 if zz <= 39 else g, zz, x, v - 1, zz, PLANK if (x - 25) % 5 else POST) if x in (14, 36) or zz == z else None
                k.put(c, x, v - 1, zz, PLANK)
                k.fill(c, x, v, zz, x, top + 9, zz, AIR)
            if x not in (24, 25, 26):
                k.put(c, x, v, z + 1, k.stair(PLANK_STAIRS, "south"))
            else:
                k.put(c, x, v, z + 1, k.stair(PLANK_STAIRS, "south"))
    for x in range(14, 37):
        for z in (32, 33, 34):
            k.put(c, x, top, z, PLANK)
            k.fill(c, x, top + 1, z, x, top + 4, z, AIR)
        k.fill(c, x, y + 6, 34, x, top - 1, 34, PLANK if (x - 25) % 5 else POST)
        k.put(c, x, top + 1, 32, GLASS) if k.get(c, x, top + 1, 31) == "minecraft:air" and False else None
        k.fill(c, x, top + 4, 43, x, top + 5, 43, PLANK if (x - 25) % 5 else POST)
        post = (x - 25) % 5 == 0
        for v in range(g, top + 4):  # costas da arquibancada: sapata, faixa e réguas em relevo
            k.put(c, x, v, 43, POST if post else RSTONE if v < y + 2 else TEAL if v == y + 6 else S(LOG, axis="x") if v == y + 5 else PLANK)
            if post or v == g:
                k.put(c, x, v, 44, POST if post else "minecraft:moss_block")
        if not post and noise(7, x, 1, 2) > .35:
            k.put(c, x, g + 1, 44, k.leaves("minecraft:jungle_leaves"))
            k.put(c, x, g + 2, 44, k.leaves("minecraft:azalea_leaves")) if noise(3, x, 5, 2) > .5 else None
    for x in (14, 20, 30, 36):
        k.fill(c, x, top + 5, 42, x, top + 8, 42, POST)
        k.fill(c, x, top + 2, 36, x, top + 7, 36, POST)
    for i, z in enumerate(range(33, 46)):
        for x in range(12, 39):
            k.put(c, x, top + 7 + (i // 3), z, flat(THATCH_CAP, "top" if i % 3 else "bottom")) if z > 33 else None
    for i in range(9):  # escada externa a oeste
        for z in (33, 34):
            x = 4 + i
            k.put(c, x, y + i, z, k.stair(PLANK_STAIRS, "east"))
            k.fill(c, x, g + 1, z, x, y + i - 1, z, POST if i % 3 == 0 else PLANK) if i else None
            k.fill(c, x, y + i + 1, z, x, y + i + 4, z, AIR)
        k.put(c, 4 + i, y + i + 1, 35, S("minecraft:jungle_fence"))
    k.fill(c, 13, top, 33, 13, top, 34, PLANK)
    k.fill(c, 13, g, 34, 13, top - 1, 34, POST)
    k.fill(c, 13, top + 1, 33, 14, top + 3, 34, AIR)


def filters(c, y, g, top, rng):
    """Casa de filtros ao norte do tanque de manejo, com escada para a borda."""
    x1, z1, x2, z2 = 42, 4, 53, 12
    k.fill(c, x1, g, z1, x2, g, z2, CONC)
    k.fill(c, x1 + 1, y, z1 + 1, x2 - 1, y + 4, z2 - 1, AIR)
    panel_wall(c, x1, z1, x2, z2, y, 6, CORR, top=ORANGE, every=4, glass=GLASS, win=(3,))
    gable_low(c, x1 - 1, z1 - 2, x2 + 1, z2 + 2, y + 5, "x", ends=(x1, x2), end_block=CORR)
    k.fill(c, x1, y, 8, x1, y + 1, 8, AIR)
    k.door(c, x1, y, 8, "mcwdoors:metal_warning_door", "east")
    for x in (45, 47, 49):
        for v in (0, 1):
            eq(c, x, y + v, 6, "mekanism:basic_fluid_tank")
        k.put(c, x, y + 2, 6, "factory_blocks:large_pipes")
        k.put(c, x + 1, y + 2, 6, "factory_blocks:large_pipes")
    eqf(c, 51, y, 6, "mekanism:electric_pump", "west")
    eqf(c, 52, y, 9, "immersiveengineering:capacitor_lv")
    k.put(c, 52, y, 8, "factory_blocks:metalbox")
    k.put(c, 52, y + 1, 8, "factory_blocks:circuit")
    eqf(c, 45, y, 11, "refurbished_furniture:light_freezer", "north")
    k.put(c, 46, y, 11, BARREL)
    k.fill(c, 48, y + 2, 7, 48, y + 2, 14, "factory_blocks:large_pipes")
    hang(c, 48, y + 4, 8, gn.HEAT_LAMP)
    ladder(c, 53, y, top, 21, "east")
    k.fill(c, 52, y, 21, 52, top, 21, CONC)
    k.put(c, 53, top + 1, 21, AIR)
    k.put(c, 52, top + 1, 21, AIR)
    for a in (30, 200, 330):
        x, z = 25 + round(18 * math.cos(math.radians(a))), 21 + round(13 * math.sin(math.radians(a)))
        if k.get(c, x, top, z) != AIR:
            k.fill(c, x, top + 1, z, x, top + 3, z, POST)
            eqf(c, x, top + 4, z, JR + "white_security_camera", "north" if z > 21 else "south")


@plan("p19_genesis_plan_hatchery_dome", title="Cúpula aviário e berçário Genesis", category="Genesis", function="aviário fechado com ninhos, berçário e passarela de copa",
      era=6, organization="Genesis Corporation",
      manual=["Entre só pelo vestíbulo sul. São três portas em linha: nunca abra duas ao mesmo tempo.",
              "O berçário redondo no centro-leste tem quatro incubadoras e cama aquecida. A lâmpada sobre a cama é só luz.",
              "Os ninhos altos ficam em três plataformas ligadas pela passarela de copa.",
              "Reponha comida pelo jurassicreborn:feeder do pátio.",
              "A casca mistura vidro e barras de aço, sem vãos. Confira se a impressão ficou completa antes de soltar qualquer animal.",
              "O lago aceita peixe. A cascata é só uma fonte: retire-a se quiser menos ruído.",
              "O pé-direito livre do jardim é cortado pela árvore e pelas passarelas: pense nisso ao escolher a espécie."],
      recovery="Incubadoras, comedouros, câmeras e computador saem com picareta.",
      floors=[("Jardim e berçário", 2, 10, 5), ("Passarela de copa", 10, 16, 13)], loot={}, validation="visual")
def hatchery():
    """Cúpula geodésica de 37 blocos com árvore emergente, cascata em rocha, berçário de vidro e três ninhos suspensos."""
    rng, g = random.Random(1919), 2
    y = g + 1
    c = canvas(45, 27, 53)
    cx, cz, R = 22, 22, 19
    ground(c, g, "minecraft:grass_block", seed=83, margin=4, patch=("minecraft:podzol", .7))
    for x in range(45):
        for z in range(45):
            d = math.hypot(x - cx, z - cz)
            if d <= R + .5:
                k.put(c, x, g, z, RSTONE if d > R - 1.2 else "minecraft:moss_block" if noise(2, x, z, 4) > .5 else "minecraft:grass_block")
                k.fill(c, x, g - 1, z, x, g - 1, z, "minecraft:dirt")
    gn.geodesic_dome(c, cx, cz, g + 2, R + .2, rng, freq=2, mesh=.3)
    for x in range(45):
        for z in range(45):
            d = math.hypot(x - cx, z - cz)
            if R - 1.1 < d <= R + .4:
                k.fill(c, x, y, z, x, y, z, RSTONE)
                k.put(c, x, y + 1, z, TEAL if round(math.degrees(math.atan2(z - cz, x - cx))) % 24 < 5 else RTILES)
            elif d <= R - 1.1:
                k.put(c, x, y, z, AIR)
    # Rochedo com cascata e lago
    for x in range(6, 20):
        for z in range(5, 17):
            q = math.hypot((x - 13) / 6, (z - 10) / 4.5) + (noise(9, x, z, 2.5) - .5) * .4
            if q <= 1 and math.hypot(x - cx, z - cz) < R - 1.6:
                h = round(9 * (1 - q * q) ** .55)
                for v in range(g, y + h):
                    k.put(c, x, v, z, ROCKS[(v // 2 + x // 3) % 4])
                k.put(c, x, y + h, z, "minecraft:moss_block") if h > 1 else None
    pond(c, 15, 18, 5, 3, g, 7, 1, "minecraft:moss_block")
    for v in range(g + 1, y + 7):
        k.put(c, 14, v, 14, WATER)
        k.put(c, 14, v, 13, ROCKS[v % 4])
        for x in (13, 15):
            k.put(c, x, v, 14, ROCKS[(v + x) % 4])
    k.put(c, 14, g, 14, WATER)
    k.fill(c, 14, g, 15, 14, g, 17, WATER)
    # Árvore emergente e bosque
    gn.giant_tree(c, 24, 12, g, 13, rng)
    for x, z, kd in ((8, 26, "palm"), (34, 13, "palm"), (12, 33, "palm")):
        k.tree(c, x, y, z, kd, rng, 6)
    nursery(c, 31, 29, y, g, rng)
    platforms(c, cx, cz, y, g, rng)
    airlock(c, cx, cz, R, y, g, rng)
    # Caminho circular de pedra
    for x in range(45):
        for z in range(45):
            d = math.hypot(x - cx, z - cz)
            if (abs(d - 10.5) < 1.1 or abs(x - cx) <= 1 and 10 < z - cz < R) and k.get(c, x, g, z) in gn.SOILS:
                k.put(c, x, g, z, gn.GPATH if noise(4, x, z, 2) > .3 else "minecraft:gravel")
    eqf(c, 18, y, 30, JR + "feeder", "north")
    gn.nest(c, 35, 19, g, rng, 2)
    gn.nest(c, 10, 22, g, rng, 2)
    gn.flora(c, 4, 4, 40, 40, g, rng, .4, .35)
    gn.flora(c, 0, 0, 44, 52, g, rng, .2, .2)
    for x, z in ((3, 46), (41, 47)):
        k.tree(c, x, y, z, "palm", rng)
    # Postes baixos no caminho circular, lanternas sob os ninhos e musgo solto retirado
    for i in range(12):
        x, z = (round(q + 12.4 * f(i / 12 * math.tau + .2)) for q, f in ((cx, math.cos), (cz, math.sin)))
        if k.get(c, x, g, z) in gn.SOILS + ("minecraft:moss_block",) and k.is_air(c, x, y + 1, z):
            k.put(c, x, y, z, S("minecraft:jungle_fence"))
            k.put(c, x, y + 1, z, k.lantern())
    for px, pz in ((9, 27), (33, 17)):
        for a, b_ in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
            k.put(c, px + a, y + 6, pz + b_, k.lantern(True), keep=True)
    for x in range(45):
        for z in range(53):
            for v in range(1, 27):
                if k.get(c, x, v, z) == "minecraft:moss_carpet" and k.get(c, x, v - 1, z).split("[")[0] not in gn.SOILS + ("minecraft:moss_block", "minecraft:hay_block"):
                    k.put(c, x, v, z, AIR)
    return done(c)


def nursery(c, cx, cz, y, g, rng):
    """Berçário de vidro com telhado de sapê, incubadoras e cama aquecida."""
    disc(c, cx, g, cz, 5, QUARTZ)
    for v in range(y, y + 4):
        disc(c, cx, v, cz, 4, AIR)
        disc(c, cx, v, cz, 5, RSTONE if v == y else GLASS_BLOCK if v < y + 3 else PLANK, 4.3)
    for i in range(8):
        a = i / 8 * math.tau + .39
        k.fill(c, cx + round(5 * math.cos(a)), y, cz + round(5 * math.sin(a)), cx + round(5 * math.cos(a)), y + 3, cz + round(5 * math.sin(a)), POST)
    disc(c, cx, y + 3, cz, 4, PLANK)
    cone(c, cx, y + 4, cz, 6.4, step=1.15, tip="minecraft:lantern")
    k.fill(c, cx - 5, y, cz, cx - 5, y + 1, cz, AIR)
    k.door(c, cx - 5, y, cz, "mcwdoors:metal_windowed_door", "east")
    for dx, dz, f in ((0, -3, "south"), (3, 0, "west"), (0, 3, "north"), (2, -2, "west")):
        eqf(c, cx + dx, y, cz + dz, JR + "incubator", f)
    disc(c, cx, y - 1, cz, 1, "minecraft:hay_block")
    k.put(c, cx, y + 2, cz, gn.HEAT_LAMP)
    k.put(c, cx + 2, y, cz + 2, QUARTZ)
    eqf(c, cx + 2, y + 1, cz + 2, "computercraft:computer_normal", "north")
    k.put(c, cx - 2, y, cz + 3, BARREL)
    k.put(c, cx - 2, y, cz - 3, "supplementaries:jar")


def platforms(c, cx, cz, y, g, rng):
    """Três plataformas-ninho com passarelas em leque e torre de escada."""
    t = y + 7
    spots = ((22, 30), (9, 27), (33, 17))
    spiral(c, 22, 30, y, t, rng)
    for i, (px, pz) in enumerate(spots):
        for a in range(-4, 5):
            for b_ in range(-4, 5):
                d = math.hypot(a, b_)
                x, z = px + a, pz + b_
                if d > 4.3 or i == 0 and max(abs(a), abs(b_)) < 2 or math.hypot(x - cx, z - cz) > 17.4:
                    continue
                k.put(c, x, t, z, PLANK)
                k.fill(c, x, t + 1, z, x, t + 3, z, AIR) if k.get(c, x, t + 1, z).endswith("leaves") else None
                if d > 3.4 and k.is_air(c, x, t + 1, z):
                    k.put(c, x, t + 1, z, S("minecraft:jungle_fence"))
        if i:
            k.fill(c, px, y, pz, px, t - 1, pz, S(LOG, axis="y"))
            for d in H4:
                line(c, (px, t - 4, pz), (px + VEC[d][0] * 3, t - 1, pz + VEC[d][1] * 3), S("minecraft:jungle_fence"), keep=True)
            disc(c, px, t + 1, pz, 2, S("minecraft:hay_block", axis="y"), 1.3)
            k.put(c, px, t + 1, pz, S("minecraft:white_candle", candles="3", lit=False, waterlogged=False))
    for (ax, az), (bx, bz) in ((spots[0], spots[1]), (spots[0], spots[2])):  # pontes
        n = max(abs(bx - ax), abs(bz - az))
        for s in range(4, n - 2):
            x, z = round(ax + (bx - ax) * s / n), round(az + (bz - az) * s / n)
            for b_ in (-1, 0, 1):
                p = (x, z + b_) if abs(bx - ax) > abs(bz - az) else (x + b_, z)
                k.put(c, p[0], t, p[1], PLANK)
                if b_ == 0:
                    k.fill(c, p[0], t + 1, p[1], p[0], t + 3, p[1], AIR)
        for s in range(4, n - 2):
            x, z = round(ax + (bx - ax) * s / n), round(az + (bz - az) * s / n)
            for b_ in (-2, 2):
                p = (x, z + b_) if abs(bx - ax) > abs(bz - az) else (x + b_, z)
                if k.is_air(c, p[0], t + 1, p[1]) and k.is_air(c, p[0], t, p[1]):
                    k.put(c, p[0], t, p[1], S("minecraft:jungle_fence"))
                    k.put(c, p[0], t + 1, p[1], S("minecraft:jungle_fence"))
    eqf(c, 22, t + 3, 30, JR + "security_camera", "north") if k.is_air(c, 22, t + 3, 30) else None


def airlock(c, cx, cz, R, y, g, rng):
    """Vestíbulo de três portas com sala do tratador."""
    z1, z2 = cz + R - 2, cz + R + 9
    k.fill(c, cx - 3, g, z1, cx + 3, g, z2, RSTONE)
    k.fill(c, cx - 2, y, z1, cx + 2, y + 3, z2 - 1, AIR)
    for z in range(z1, z2 + 1):
        for x in (cx - 3, cx + 3):
            k.fill(c, x, y, z, x, y + 3, z, POST if z % 4 == 0 else WHITE)
            k.put(c, x, y, z, RSTONE)
            if z % 4 == 2 and z > cz + R:
                k.fill(c, x, y + 1, z, x, y + 2, z, GLASS)
        for x in range(cx - 4, cx + 5):
            k.put(c, x, y + 4 + (abs(x - cx) < 3), z, flat(STEEL_SLAB, "bottom" if abs(x - cx) != 2 else "bottom"))
        for x in (cx - 2, cx + 2):
            k.put(c, x, y + 4, z, WHITE)
    for z in (z1, z1 + 5, z2):
        for x in range(cx - 2, cx + 3):
            k.fill(c, x, y, z, x, y + 4, z, WHITE if z == z2 else GLASS_BLOCK)
        k.put(c, cx, y + 2, z, YELLOW)
        k.door(c, cx, y, z, "mcwdoors:metal_reinforced_door", "north")
    for z in (z1 + 7, z1 + 8):
        k.put(c, cx - 2, y, z, S("mcwfurnitures:jungle_wardrobe", facing="east", hinge="left", connection="bottom"))
        k.put(c, cx - 2, y + 1, z, S("mcwfurnitures:jungle_wardrobe", facing="east", hinge="left", connection="top"))
    k.put(c, cx + 2, y, z1 + 8, S("refurbished_furniture:white_basin", facing="west"))
    k.put(c, cx + 2, y, z1 + 3, BARREL)
    for z in (z1 + 3, z1 + 8):
        k.put(c, cx, y + 3, z, CEIL)
        k.put(c, cx, y + 4, z, WHITE)
    for x in range(cx - 2, cx + 3):
        for z in range(z2 + 1, c.sz):
            k.fill(c, x, 0, z, x, g - 1, z, "minecraft:dirt")
            k.put(c, x, g, z, gn.GPATH)
            k.fill(c, x, y, z, x, y + 3, z, AIR)
