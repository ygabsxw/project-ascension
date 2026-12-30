"""Plantas Genesis de apoio aos animais: centro veterinário e estação de alimentação."""
from structures_p19.genesis_comum import *

WHITE, QUARTZ = "minecraft:white_concrete", "minecraft:smooth_quartz"
CONC = "immersiveengineering:concrete"


def portal(c, x1, x2, z, y, h, f="north", leaf=True):
    """Portão de correr para animais grandes: trilho, folhas de aço recolhidas e moldura amarela."""
    k.fill(c, x1, y, z, x2, y + h - 1, z, AIR)
    k.fill(c, x1 - 1, y, z, x1 - 1, y + h, z, YELLOW)
    k.fill(c, x2 + 1, y, z, x2 + 1, y + h, z, YELLOW)
    k.fill(c, x1, y + h, z, x2, y + h, z, YELLOW)
    d = VEC[f][1]
    if leaf:
        k.fill(c, x1 - 3, y + h, z + d, x2 + 3, y + h, z + d, S("minecraft:chain", axis="x", waterlogged=False))
        for x in range(x2 + 2, x2 + 4):
            k.fill(c, x, y, z + d, x, y + h - 1, z + d, STEEL_BLOCK if x % 2 else CORR)


@plan("p19_genesis_plan_vet_center", title="Centro veterinário Genesis", category="Genesis", function="triagem, cirurgia e internação de animais grandes",
      era=5, organization="Genesis Corporation",
      manual=["Traga o animal pelo portão norte de 5 por 5 até a nave central. O piso escuro marca o corredor de manejo.",
              "A mesa cirúrgica fica sob a clarabóia. Guinchos e arcos são cenário e não prendem o animal.",
              "As duas baias ao sul fecham com grade de aço. Ponha feno ou carne no jurassicreborn:feeder de cada uma.",
              "A ala oeste tem recepção, farmácia e escritório. A ala leste tem laboratório, frio e quarentena.",
              "O laboratório tem dna_digitizer, dna_storage e fossil_cleaner. As máquinas não têm entrada de energia.",
              "O capacitor da ala leste está vazio e sem cabo: a ligação à rede LV é sua.",
              "O plantão tem duas camas para marcar o ponto de reaparecimento."],
      recovery="Máquinas, geladeiras, tanque, capacitor e comedouros saem com picareta, vazios.",
      floors=[("Atendimento e alas", 2, 9, 5)], loot={}, validation="visual")
def vet():
    """Nave central alta com lanternim para animais grandes e duas alas baixas com varandas."""
    rng, g = random.Random(1914), 2
    y = g + 1
    c = canvas(49, 21, 39)
    ground(c, g, "minecraft:grass_block", seed=71, margin=4, patch=("minecraft:podzol", .72))
    nx1, nx2, z1, z2 = 17, 31, 7, 31
    k.fill(c, 5, g, 11, 43, g, 27, RSTONE)
    k.fill(c, nx1, g, z1, nx2, g, z2, RSTONE)
    # Alas
    for x1, x2 in ((5, 17), (31, 43)):
        k.fill(c, x1 + 1, y, 12, x2 - 1, y + 3, 26, AIR)
        k.fill(c, x1 + 1, g, 12, x2 - 1, g, 26, GTILES)
        panel_wall(c, x1, 11, x2, 27, y, 5, WHITE, top=ORANGE, every=4, glass=GLASS, win=(2, 3))
        k.fill(c, x1 + 1, y + 4, 12, x2 - 1, y + 4, 26, WHITE)
        a, b_ = (x1 - 2, x2 - 1) if x1 == 5 else (x1 + 1, x2 + 2)
        for i in range(a, b_ + 1):  # telhado de uma água que sobe para a nave
            t = i - a if x1 == 5 else b_ - i
            for z in range(9, 30):
                k.put(c, i, y + 4 + t // 2, z, flat(STEEL_SLAB, "bottom" if t % 2 == 0 else "top"))
                if z in (11, 27) and x1 < i < x2:
                    k.fill(c, i, y + 5, z, i, y + 3 + t // 2, z, PLANK)
    # Nave
    k.fill(c, nx1 + 1, y, z1 + 1, nx2 - 1, y + 13, z2 - 1, AIR)
    panel_wall(c, nx1, z1, nx2, z2, y, 9, WHITE, top=TEAL, every=6, relief=0)
    for x in range(nx1 + 1, nx2):
        for z in range(z1 + 1, z2):
            k.put(c, x, g, z, RTILES if abs(x - 24) <= 2 else QUARTZ if (x + z) % 2 else "minecraft:light_gray_concrete")
    for z in range(z1 + 1, z2):
        if z % 6 != 1:
            for x in (nx1, nx2):
                k.fill(c, x, y + 6, z, x, y + 7, z, GLASS)
    rh = roofs_(c, nx1, z1, nx2, z2, y + 8)
    for z in range(z1 + 4, z2 - 3):  # lanternim
        for x in range(22, 27):
            k.put(c, x, y + 14, z, AIR)
        for x in (22, 26):
            k.put(c, x, y + 14, z, GLASS_BLOCK if z % 4 else POST)
            k.put(c, x, y + 15, z, flat(STEEL_SLAB))
        for x in (23, 24, 25):
            for v in range(y + 12, y + 15):
                k.put(c, x, v, z, AIR)
            k.put(c, x, y + 15, z, flat(STEEL_SLAB, "top"))
        k.fill(c, 23, y + 13, z, 25, y + 13, z, AIR)
    for z in range(z1 + 3, z2, 6):  # pórticos de madeira
        for x in range(nx1 + 1, nx2):
            d = min(x - nx1, nx2 - x)
            k.put(c, x, y + 8 + (d > 3), z, S(LOG, axis="x"))
        for s in (1, 2):
            k.put(c, nx1 + s, y + 8 - s, z, POST)
            k.put(c, nx2 - s, y + 8 - s, z, POST)
    portal(c, 22, 26, z1, y, 5, "north")
    gn.emblem(c, 21, y + 7, z1 - 1, "x")
    portal(c, 23, 25, z2, y, 4, "south", leaf=False)
    k.fill(c, 23, y, z2, 25, y + 3, z2, S(STEEL_BARS))
    for w, x in ((17, "west"), (31, "east")):
        for z in (14, 22):
            k.fill(c, w, y, z, w, y + 2, z, AIR)
            k.door(c, w, y, z, "mcwdoors:metal_hospital_door", x)
            k.put(c, w, y + 2, z, TEAL)
    # Cirurgia: mesa, arco, instrumentos e guincho
    k.fill(c, 22, y, 15, 26, y, 18, QUARTZ)
    for x, z in ((22, 15), (26, 15), (22, 18), (26, 18)):
        k.put(c, x, y, z, STEEL_BLOCK)
    for x in range(21, 28):
        k.put(c, x, y + 6, 16, "factory_blocks:large_pipes" if x not in (21, 27) else STEEL_BLOCK)
    for x in (21, 27):
        k.fill(c, x, y, 16, x, y + 5, 16, "minecraft:quartz_pillar")
    for x in (23, 25):
        k.put(c, x, y + 5, 16, S("minecraft:end_rod", facing="down"))
    k.put(c, 24, y + 5, 16, "minecraft:sea_lantern")
    for z, t in ((13, "minecraft:cauldron"), (15, "refurbished_furniture:birch_storage_cabinet"), (17, "minecraft:smooth_quartz"), (18, "minecraft:smooth_quartz")):
        k.put(c, 19, y, z, S(t, facing="east", hinge="left", open=False) if "cabinet" in t else t)
    k.put(c, 19, y + 1, 17, S("refurbished_furniture:computer", facing="east", powered=False))
    k.put(c, 19, y + 1, 18, "supplementaries:jar")
    for z in (12, 20):
        hang(c, 24, y + 8, z, gn.RED_LAMP)
    # Baias de recuperação ao sul
    for x in range(nx1 + 1, nx2):
        if abs(x - 24) > 1:
            k.put(c, x, y, 24, RSTONE)
            k.fill(c, x, y + 1, 24, x, y + 3, 24, S(STEEL_BARS))
    for x in (20, 28):
        k.put(c, x, y, 24, S(JR + "corrugated_steel_fence_gate", facing="north", open=False, in_wall=False, powered=False))
        k.fill(c, x, y + 1, 24, x, y + 1, 24, S(JR + "corrugated_steel_fence_gate", facing="north", open=False, in_wall=False, powered=False))
    for z in range(25, z2):
        for x in (22, 26):
            k.put(c, x, y, z, RSTONE)
            k.fill(c, x, y + 1, z, x, y + 3, z, S(STEEL_BARS))
        for x in list(range(18, 22)) + list(range(27, 31)):
            k.put(c, x, g, z, "minecraft:hay_block" if noise(3, x, z, 2) > .55 else "minecraft:packed_mud")
    for x, f in ((19, "east"), (29, "west")):
        eqf(c, x, y, 28, JR + "feeder", f)
        k.put(c, x, y, 26, S("minecraft:water_cauldron", level=3))
        eqf(c, x - 1 if f == "east" else x + 1, y + 5, 25, JR + "white_security_camera", f)
    wing_w(c, y, rng)
    wing_e(c, y, rng)
    # Doca do veículo e jardim
    for z in range(0, z1):
        for x in range(19, 30):
            if noise(8, x, z, 3) > .2 or 21 < x < 27:
                k.put(c, x, g, z, "minecraft:gravel" if abs(x - 24) in (1, 2) else "minecraft:packed_mud")
                k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
                k.protect(c, (x, g + 1, z))
    jeep(c, 34, g, 5, "west", rng, color="white", stripe="orange")
    k.fill(c, 29, g, 3, 38, g, 7, "minecraft:gravel")
    k.fill(c, 29, y, 3, 30, y, 7, AIR)
    for x, z, kd in ((6, 5, "palm"), (12, 33, "palm"), (44, 33, "araucaria"), (44, 7, "palm"), (37, 34, "palm"), (4, 30, "ginkgo")):
        k.tree(c, x, g + 1, z, kd, rng)
    gn.flora(c, 0, 0, 48, 38, g, rng, .42, .3)
    return done(c)


def roofs_(c, x1, z1, x2, z2, top):
    from structures_p19.mar_comum import roofs
    return roofs(c, [(x1, z1, x2, z2, "z")], top, STEEL_STAIRS, STEEL_SLAB, PLANK, over=2)


def wing_w(c, y, rng):
    """Ala oeste: recepção, farmácia e escritório com plantão."""
    for z in (17, 21):
        k.fill(c, 6, y, z, 16, y + 3, z, WHITE)
    k.fill(c, 5, y, 14, 5, y + 2, 14, AIR)
    k.door(c, 5, y, 14, "mcwdoors:metal_windowed_door", "east")
    k.put(c, 5, y + 2, 14, GLASS)
    for z in (13, 14, 15):
        k.put(c, 4, y - 1, z, GTILES)
        k.put(c, 3, y - 1, z, GTILES)
        k.fill(c, 4, y, z, 4, y + 2, z, AIR)
    for x in range(10, 14):
        k.put(c, x, y, 15, S("mcwfurnitures:birch_counter", facing="north"))
    k.put(c, 10, y + 1, 15, "another_furniture:service_bell")
    eqf(c, 12, y + 1, 15, "computercraft:computer_normal", "south")
    for x, t in ((7, "right"), (8, "left")):
        k.put(c, x, y, 12, S("another_furniture:green_sofa", facing="south", type=t))
    k.put(c, 9, y, 12, "minecraft:potted_fern")
    k.put(c, 12, y, 12, st(JR + "park_bench", facing="south", part="left"))
    k.put(c, 13, y, 12, st(JR + "park_bench", facing="south", part="right"))
    for x in (12, 15):
        k.door(c, x, y, 17, "mcwdoors:metal_hospital_door", "south") if x == 15 else None
    k.door(c, 15, y, 21, "mcwdoors:metal_hospital_door", "north")
    furnish(Room(c, 6, 18, 16, 20, y, 4, [(15, 17), (15, 21)], "pharmacy", rng, "birch", "cyan"), CEIL)
    r = Room(c, 6, 22, 16, 26, y, 4, [(15, 21), (17, 22)], rng=rng, wood="birch", color="orange")
    for x in (7, 10):
        bed(r, x, 25, "south", "white")
        k.put(c, x + 1, y, 26, S("handcrafted:birch_nightstand", facing="north", color="none", waterlogged=False))
    for x in (12, 13):
        k.put(c, x, y, 26, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
    k.put(c, 12, y + 1, 26, S("refurbished_furniture:computer", facing="north", powered=False))
    k.put(c, 13, y, 24, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    for x, z in ((9, 14), (9, 24), (14, 24)):
        k.put(c, x, y + 3, z, CEIL)


def wing_e(c, y, rng):
    """Ala leste: laboratório, câmara fria e quarentena envidraçada."""
    for z in (18, 21):
        k.fill(c, 32, y, z, 42, y + 3, z, WHITE)
    k.door(c, 34, y, 18, "mcwdoors:metal_hospital_door", "south")
    k.door(c, 34, y, 21, "mcwdoors:metal_hospital_door", "north")
    for i, n in enumerate(("dna_digitizer", "dna_storage", "fossil_cleaner")):
        eqf(c, 35 + i * 2, y, 12, JR + n, "south")
        k.put(c, 36 + i * 2, y, 12, QUARTZ)
        k.put(c, 36 + i * 2, y + 1, 12, ("minecraft:brewing_stand", "supplementaries:jar", S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))[i])
    for x in range(36, 40):
        k.put(c, x, y, 15, QUARTZ)
    eqf(c, 37, y + 1, 15, "computercraft:monitor_normal", "north")
    k.put(c, 39, y + 1, 15, "supplementaries:jar")
    k.put(c, 37, y, 14, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    for z in (14, 16):
        k.put(c, 42, y, z, S("refurbished_furniture:birch_storage_cabinet", facing="west", hinge="left", open=False))
    for x, b_ in ((37, "light_fridge"), (38, "light_freezer"), (39, "light_freezer"), (40, "light_fridge")):
        eqf(c, x, y, 20, "refurbished_furniture:" + b_, "north")
    eqf(c, 42, y, 19, "immersiveengineering:capacitor_lv")
    eq(c, 42, y + 1, 19, "immersiveengineering:connector_lv", facing="down")
    k.fill(c, 37, y, 22, 37, y + 3, 26, GLASS_BLOCK)
    k.fill(c, 37, y, 24, 37, y + 1, 24, AIR)
    k.door(c, 37, y, 24, "mcwdoors:metal_reinforced_door", "east")
    for x in range(38, 43):
        for z in range(22, 27):
            k.put(c, x, y - 1, z, "minecraft:moss_block" if noise(4, x, z, 2) > .5 else "minecraft:hay_block")
    eqf(c, 41, y, 25, JR + "feeder", "north")
    eq(c, 36, y, 26, "mekanism:basic_fluid_tank")
    k.put(c, 35, y, 26, "minecraft:cauldron")
    k.put(c, 40, y + 3, 24, gn.HEAT_LAMP)
    for x, z in ((38, 14), (34, 24), (36, 19)):
        k.put(c, x, y + 3, z, CEIL)


@plan("p19_genesis_plan_feeding_station", title="Estação de alimentação Genesis", category="Genesis", function="armazenagem, preparo e entrega de ração",
      era=5, organization="Genesis Corporation",
      manual=["Encoste o lado sul na cerca do recinto. Os quatro jurassicreborn:feeder abrem para dentro dele.",
              "Cada feeder aceita carne e vegetal em metades separadas. Há um funil sobre cada comedouro: encha o funil pelo lado do celeiro.",
              "Os silos são cenário cheio de feno, com visor de vidro. O barril embaixo de cada um está vazio e serve de depósito.",
              "Fardos de paleoplantas ficam no mezanino. O pau de carga na empena é cenário; suba pela escada.",
              "Carne vai na câmara fria. As geladeiras e o congelador saem sem ligação elétrica.",
              "A estufa a oeste já vem plantada e tem porta para o celeiro."],
      recovery="Comedouros, funis, geladeiras, tanques e bomba saem com picareta. Retire a comida antes.",
      floors=[("Preparo e silos", 2, 7, 5), ("Mezanino de fardos", 7, 12, 10)], loot={}, validation="visual")
def feeding():
    """Celeiro de madeira com mezanino, dois silos com faixa de vidro, estufa e frente de comedouros."""
    rng, g = random.Random(1915), 2
    y = g + 1
    c = canvas(43, 23, 33)
    ground(c, g, "minecraft:grass_block", seed=73, margin=4, patch=("minecraft:coarse_dirt", .68))
    x1, z1, x2, z2 = 14, 8, 28, 24
    k.fill(c, x1, g, z1, x2, g, z2, RSTONE)
    k.fill(c, x1 + 1, y, z1 + 1, x2 - 1, y + 14, z2 - 1, AIR)
    panel_wall(c, x1, z1, x2, z2, y, 9, PLANK, top=S(LOG, axis="x"), every=5, glass=GLASS, win=(3, 6))
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            k.put(c, x, g, z, CONC)
    from structures_p19.mar_comum import roofs
    # Telhado de mansarda: aço íngreme embaixo, sapê por cima
    roofs(c, [(x1, z1, x2, z2, "z")], y + 8, STEEL_STAIRS, STEEL_SLAB, lambda x, v, z: POST if (x - 21) % 5 == 0 else PLANK, over=2)
    # Mezanino em U
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            if not (18 <= x <= 24 and 12 <= z <= 20):
                k.put(c, x, y + 4, z, PLANK)
            elif x in (18, 24) or z in (12, 20):
                k.put(c, x, y + 4, z, PLANK)
                k.put(c, x, y + 5, z, S("minecraft:jungle_fence"))
    for x, z in ((18, 12), (24, 12), (18, 20), (24, 20)):
        k.fill(c, x, y, z, x, y + 3, z, POST)
    flight(c, 27, y, 21, "north", 5, PLANK_STAIRS, support=PLANK)
    k.put(c, 26, y + 5, 21, S("minecraft:jungle_fence"))
    for x, z in ((15, 9), (16, 9), (15, 10), (15, 15), (15, 16), (15, 22), (16, 23), (17, 23), (20, 23), (21, 23), (22, 9), (23, 9), (24, 9)):
        b_ = rng.choice(["paleo_bale_fern", "paleo_bale_cycad", "paleo_bale_cycadeoidea", "paleo_bale_other"])
        ax = rng.choice(("x", "z", "y"))
        k.put(c, x, y + 5, z, S(JR + b_, axis=ax))
        if rng.random() < .5:
            k.put(c, x, y + 6, z, S(JR + b_, axis=ax))
    # Portas e pau de carga ao norte
    portal(c, 19, 23, z1, y, 4, "north")
    k.fill(c, 20, y + 6, z1, 22, y + 8, z1, AIR)
    for x in (19, 23):
        k.fill(c, x, y + 5, z1, x, y + 9, z1, POST)
    for z in range(z1 - 4, z1 + 1):
        k.put(c, 21, y + 11, z, S(LOG, axis="z"))
    k.fill(c, 21, y + 6, z1 - 3, 21, y + 10, z1 - 3, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, 21, y + 5, z1 - 3, S("minecraft:hay_block", axis="x"))
    # Preparo no térreo: ilha, moinho, frio
    for x in range(20, 23):
        k.put(c, x, y, 15, S("mcwfurnitures:jungle_counter", facing="north"))
        k.put(c, x, y, 16, S("mcwfurnitures:jungle_counter", facing="south"))
    k.put(c, 20, y + 1, 15, S("refurbished_furniture:jungle_cutting_board", facing="north"))
    eqf(c, 22, y + 1, 16, "computercraft:computer_normal", "south")
    for z, b_ in ((10, "light_freezer"), (11, "light_freezer"), (12, "light_fridge")):
        eqf(c, x1 + 1, y, z, "refurbished_furniture:" + b_, "east")
    k.put(c, x1 + 1, y, 9, "minecraft:packed_ice")
    for z, b_ in ((14, "create:millstone"), (16, "create:basin")):
        eqf(c, x1 + 1, y, z, b_)
    k.put(c, x1 + 1, y, 15, S("minecraft:composter", level=3))
    k.put(c, x1 + 1, y, 18, "minecraft:cauldron")
    for i, n in enumerate(("carnivore", "herbivore", "omnivore", "herbivore", "insectivore", "aquatic")):
        k.put(c, x2 - 1, y + i % 2, 10 + i // 2 * 2, JR + "food_crate_" + n)
    # Pilhas, sacaria, carrinho e faixa de circulação no piso
    for z in range(z1 + 1, z2):
        for x in (19, 23):
            if z % 3:
                k.put(c, x, g, z, "minecraft:yellow_concrete")
    for x, z, n, b_ in ((16, 20, 3, "paleo_bale_fern"), (17, 20, 2, "paleo_bale_cycad"), (16, 21, 2, "paleo_bale_other"), (17, 22, 1, "paleo_bale_fern"), (25, 9, 2, "paleo_bale_cycad"), (26, 9, 1, "paleo_bale_other")):
        for v in range(n):
            k.put(c, x, y + v, z, S(JR + b_, axis="xzy"[v]), keep=True)
    for x, z in ((25, 16), (25, 17), (25, 18)):
        k.put(c, x, y, z, S("supplementaries:sack", open=False), keep=True)
    k.put(c, 25, y + 1, 17, S("supplementaries:sack", open=False), keep=True)
    for x in (20, 21):  # carrinho de trato
        for z in (19, 20):
            k.put(c, x, y, z, S("minecraft:jungle_trapdoor", facing="north", half="top", open=False, powered=False, waterlogged=False))
            k.put(c, x, y + 1, z, JR + "food_crate_" + ("herbivore", "insectivore", "omnivore", "carnivore")[(x + z) % 4])
    k.put(c, 22, y, 19, S("minecraft:grindstone", face="floor", facing="west"))
    for x in (17, 20, 23, 26):
        k.put(c, x, y, z2 - 1, BARREL)
    # Frente dos comedouros: calhas no muro sul
    for x in (17, 20, 23, 26):
        k.fill(c, x - 1, g, z2 + 1, x + 1, g, z2 + 3, RSTONE)
        eqf(c, x, y, z2 + 2, JR + "feeder", "south")
        k.put(c, x, y, z2, RSTONE)
        k.fill(c, x, y + 1, z2, x, y + 2, z2, AIR)
        eq(c, x, y + 1, z2 + 2, "minecraft:hopper", facing="down")
        k.put(c, x, y + 1, z2 - 1, BARREL)
    k.fill(c, x1 - 2, y + 4, z2 + 1, x2 + 2, y + 4, z2 + 3, AIR)
    for i, z in enumerate((z2 + 1, z2 + 2, z2 + 3)):
        for x in range(x1 - 1, x2 + 2):
            k.put(c, x, y + 4 - i // 2, z, flat(STEEL_SLAB, "top" if i % 2 == 0 else "bottom"))
    for x in (x1 - 1, x2 + 1):
        k.fill(c, x, g, z2 + 3, x, y + 2, z2 + 3, POST)
    # Silos com faixa de vidro, funil e escada
    for cx, cz in ((34, 12), (34, 20)):
        for v in range(y + 3, y + 14):
            disc(c, cx, v, cz, 3, STEEL if v % 4 else IRON, 2.3)
            disc(c, cx, v, cz, 2, "minecraft:hay_block" if v < y + 9 else AIR)
            k.put(c, cx - 3, v, cz, GLASS_BLOCK)
        for i, r in enumerate((3, 2, 1)):
            disc(c, cx, y + 3 - i, cz, r, IRON)
        disc(c, cx, y + 14, cz, 3, flat(STEEL_SLAB, "top"))
        disc(c, cx, y + 15, cz, 2, flat(STEEL_SLAB))
        k.put(c, cx, y + 15, cz, "factory_blocks:exhaust")
        k.put(c, cx, y, cz, BARREL)
        for a, b_ in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
            k.fill(c, cx + a, g, cz + b_, cx + a, y + 4, cz + b_, STEEL_BLOCK)
        ladder(c, cx + 4, y, y + 14, cz, "east")
        k.fill(c, cx, y + 16, cz, cx, y + 16, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.fill(c, 34, y + 16, 13, 34, y + 16, 19, GRATE)
    for x in range(29, 34):
        k.put(c, x, y + 2, 16, "factory_blocks:large_pipes")
    k.fill(c, 34, y + 2, 13, 34, y + 2, 19, "factory_blocks:large_pipes")
    # Estufa de forragem a oeste
    k.fill(c, 4, g, 10, 13, g, 22, RSTONE)
    k.fill(c, 5, y, 11, 12, y + 5, 21, AIR)
    for z in range(10, 23):
        for x, v in ((4, 0), (4, 1), (4, 2), (5, 3), (6, 4), (7, 5), (8, 6), (9, 6), (10, 5), (11, 4), (12, 3), (13, 2), (13, 1), (13, 0)):
            k.put(c, x, y + v, z, RSTONE if v == 0 else POST if z % 4 == 2 else GLASS_BLOCK)
        if z in (10, 22):
            for x in range(5, 13):
                for v in range(0, min(x - 4, 13 - x) + 3):
                    k.put(c, x, y + v, z, GLASS_BLOCK if v else RSTONE)
        elif z not in (16,):
            for x in (6, 7, 10, 11):
                k.put(c, x, g, z, "minecraft:moss_block")
                gn.plant_tall(c, x, y, z, rng.choice(gn.PREHISTORIC_TALL)) if (x + z) % 3 == 0 else k.put(c, x, y, z, rng.choice(gn.PREHISTORIC))
    for z in (10,):
        k.door(c, 8, y, z, "mcwdoors:jungle_glass_door", "south")
        k.put(c, 8, y + 2, z, GLASS_BLOCK)
    k.fill(c, 13, y, 16, 14, y + 1, 16, AIR)
    k.door(c, 14, y, 16, "mcwdoors:jungle_tropical_door", "east")
    eq(c, 12, y, 21, "mekanism:basic_fluid_tank")
    for z in range(0, z1):
        for x in range(17, 26):
            if 18 < x < 24 or noise(8, x, z, 2) > .35:
                k.put(c, x, g, z, "minecraft:packed_mud" if x in (20, 22) else "minecraft:gravel")
                k.fill(c, x, y, z, x, y + 3, z, AIR) if k.is_air(c, x, y + 3, z) else None
                k.protect(c, (x, y, z))
    for x, z in ((21, 11), (21, 21), (17, 16), (25, 16)):
        hang(c, x, y + 7 if 18 <= x <= 24 and 12 <= z <= 20 else y + 3, z, gn.HEAT_LAMP)
    for x, z, kd in ((5, 4, "palm"), (39, 28, "palm"), (38, 4, "ginkgo"), (7, 28, "araucaria")):
        k.tree(c, x, g + 1, z, kd, rng)
    gn.flora(c, 0, 0, 42, 32, g, rng, .4, .3)
    return done(c)
