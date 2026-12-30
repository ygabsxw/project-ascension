"""Plantas de laboratório: ensaio de materiais e estufa climática."""
from structures_p19.cidade_kit import *

BASE = dict(category="ciência", validation="visual")
LV = "immersiveengineering:connector_lv"
OFF = k.CEILING_LIGHT_OFF


def bench(c, x, y, z, f, top=None, wood="birch"):
    """Bancada voltada para f, com um objeto em cima."""
    k.put(c, x, y, z, S(f"mcwfurnitures:{wood}_modern_desk", facing=OPP[f], connection="single"))
    if top:
        k.put(c, x, y + 1, z, top)


@plan("p19_lab_materials", title="Laboratório de ensaio de materiais", function="Tração, impacto, tratamento térmico, química e microscopia", organization="Nexus Technologies", era=4,
      floors=[("Ensaios, forno e química", 1, 6, 4), ("Microscopia, metrologia e controle", 6, 11, 9), ("Biblioteca técnica", 11, 16, 14)],
      manual=["Insumos principais: concreto do Immersive Engineering, chapas de aço e cobre, tijolo de clínquer, vidro. A fachada oeste usa oito materiais diferentes. Lista exata na mesa do Schematicannon.",
              "Orientação: entrada ao sul, em (20,2,24). A torre de queda fica a nordeste e precisa de 29 blocos livres de altura.",
              "Fluxo: amostra entra pelo portão norte, é cortada e pesada, passa por tração em (13,2,8) ou queda, segue ao forno ao sul e termina na microscopia do andar leste.",
              "Energia: conectores LV em (10,2,14) e (33,2,26). Os fornos elétricos e a prensa não vêm ligados.",
              "Partida: ligar um forno por vez. O aquecedor em (24,2,36) funciona só com energia e um forno comum ao lado.",
              "Limitações: a máquina de tração e a torre de queda são cenário, sem física. Nada de amostra radioativa: não há blindagem."],
      compatibility="Immersive Engineering + Create + Mekanism · operação pendente", **BASE)
def materials():
    rng = random.Random(611)
    c = canvas(46, 32, 42)
    CON, DK, SM = "immersiveengineering:concrete", "minecraft:gray_concrete", "minecraft:smooth_stone"
    CU, GL, FL = "create:weathered_copper_shingles", "minecraft:light_gray_stained_glass_pane", "minecraft:polished_andesite"
    core, west, north = rect(18, 16, 26, 24), rect(4, 18, 18, 30), rect(9, 3, 24, 16)
    south, east0, east1 = rect(22, 24, 34, 38), rect(26, 14, 36, 22), rect(26, 12, 43, 23)
    for x, z in grow(core | west | north | south | east0) | rect(36, 13, 42, 22) | rect(17, 24, 22, 34) | rect(11, 0, 20, 3) | rect(24, 2, 30, 8):
        k.put(c, x, 0, z, "minecraft:stone_bricks")
    for x, z in rect(18, 25, 21, 34) | rect(12, 0, 19, 2) | rect(37, 14, 41, 21):
        k.put(c, x, 0, z, "minecraft:andesite" if (x + z) % 3 else SM)
    # North hall: ribbed steel shed with clerestory, 9 clear.
    N = Vol(c, north, 1, [10], lambda x, y, z: DK if y < 4 else "immersiveengineering:sheetmetal_aluminum" if (x + z) % 4 else "immersiveengineering:sheetmetal_iron", FL, "immersiveengineering:sheetmetal_steel", corner=DK)
    N.pilasters(STEEL, 4, ("north", "west"), 1, 11)
    N.windows(0, ("north", "west"), 2, 4, 6, 2, 1, GL)
    N.flat(DK)
    for x in range(11, 23, 4):  # roof lights
        for z in (6, 12):
            k.fill(c, x, 11, z, x + 1, 11, z + 1, "minecraft:light_gray_stained_glass")
    k.fill(c, 14, 2, 3, 17, 5, 3, AIR)
    for x in (13, 18):
        k.fill(c, x, 2, 3, x, 6, 2, "immersiveengineering:sheetmetal_colored_yellow")
    k.fill(c, 13, 6, 1, 18, 6, 3, "immersiveengineering:sheetmetal_colored_yellow")
    k.fill(c, 14, 5, 3, 17, 5, 3, "immersiveengineering:sheetmetal_iron")
    k.fill(c, 14, 1, 2, 17, 1, 2, k.stair("minecraft:stone_brick_stairs", "south"))
    # West wing: every bay of the facade is a different specimen.
    BAY = ["minecraft:bricks", "minecraft:weathered_cut_copper", "minecraft:deepslate_tiles", "minecraft:stripped_spruce_wood", "immersiveengineering:sheetmetal_aluminum",
           "minecraft:white_terracotta", "minecraft:cut_sandstone", "createdeco:dusk_bricks"]
    def facade(x, y, z):
        if y in (6, 11):
            return CON
        i = (x - 5) // 3 + 4 if z == 30 or z == 18 else (z - 18) // 3
        return BAY[i % 8]
    W = Vol(c, west, 1, [5, 5], facade, [SM, "minecraft:birch_planks"], CON, corner=CON, band=CON)
    W.pilasters(CON, 3, ("west", "south"), 1, 12)
    for i in (0, 1):
        W.windows(i, ("west", "south"), 1, 3, 1, 2, 2, "minecraft:glass_pane") if i else W.windows(i, ("west",), 1, 6, 1, 2, 2, "minecraft:glass_pane")
    W.flat(CON, "minecraft:smooth_stone_slab")
    # East wing: glazed base and overhanging copper box on raking struts.
    E0 = Vol(c, east0, 1, [5], CON, "minecraft:smooth_quartz", CON, corner=CON)
    E0.windows(0, ("north", "south", "east"), 3, 4, 1, 3, 1, GL)
    E1 = Vol(c, east1, 6, [5], lambda x, y, z: CU if (x + y) % 7 else "create:exposed_copper_shingles", "minecraft:smooth_quartz", CU, corner=DK, band=DK)
    for side in ("north", "south", "east"):
        for run in E1.runs(side):
            for x, z in run[1:-1]:
                if (x if side != "east" else z) % 5 and x > 26:
                    k.fill(c, x, 8, z, x, 9, z, GL)
    E1.outline(10, k.slab("create:exposed_copper_shingle_slab", "top"), ("north", "south", "east"))
    E1.flat(DK, "minecraft:smooth_stone_slab")
    for z in (14, 21):
        strut(c, (37, 1, z), (42, 5, z), STEEL)
        k.put(c, 37, 0, z, DK)
    # Heat treatment: clinker shed, tile gable and three flues.
    CK = "immersiveengineering:clinker_brick"
    Q = Vol(c, south, 1, [6], CK, "immersiveengineering:concrete_tile", CK, corner="minecraft:polished_deepslate")
    Q.windows(0, ("west", "south"), 2, 4, 1, 3, 2, "minecraft:glass_pane", "minecraft:deepslate_brick_stairs", arch="minecraft:deepslate_brick_stairs")
    gable(c, 22, 24, 34, 38, 7, "z", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", CK, 1, 1)
    for z in (28, 31, 34):
        k.fill(c, 35, 0, z - 1, 36, 5, z + 1, CK)
        k.fill(c, 35, 6, z, 36, 13, z, CK), k.fill(c, 35, 14, z, 36, 14, z, "minecraft:polished_deepslate")
        k.put(c, 35, 15, z, k.slab("minecraft:polished_deepslate_slab")), k.put(c, 36, 15, z, k.slab("minecraft:polished_deepslate_slab"))
    # Core: concrete stair tower with a glazed library lantern.
    K = Vol(c, core, 1, [5, 5, 5], CON, ["minecraft:polished_andesite", "minecraft:birch_planks", "minecraft:birch_planks"], CON, band=DK)
    for x, z in core:
        if (x, z) in K.edge and (x, z) not in K.corners() and (x + z) % 4:
            k.fill(c, x, 13, z, x, 14, z, GL)
    K.outline(16, k.slab("minecraft:smooth_stone_slab", "top"))
    K.flat(DK, "minecraft:smooth_stone_slab")
    # Doorways between volumes.
    for x, z, f, d in ((19, 16, "south", "mcwdoors:metal_warning_door"), (18, 21, "east", "mcwdoors:metal_door"), (26, 20, "west", "mcwdoors:metal_hospital_door"), (25, 24, "north", "mcwdoors:metal_reinforced_door")):
        k.door(c, x, 2, z, d, f)
        dx, dz = VEC[f]
        k.protect(c, *[(x + s * dx, y, z + s * dz) for s in (-1, 1) for y in (2, 3)])
    for x, z, f, d in ((18, 21, "east", "mcwdoors:metal_door"), (26, 20, "west", "mcwdoors:metal_hospital_door")):
        k.door(c, x, 7, z, d, f)
        dx, dz = VEC[f]
        k.protect(c, *[(x + s * dx, y, z + s * dz) for s in (-1, 1) for y in (7, 8)])
    K.door(20, 24, "south", "mcwdoors:metal_windowed_door", double=(1, 0), canopy="minecraft:smooth_stone_slab")
    k.fill(c, 20, 1, 25, 21, 1, 25, k.stair("minecraft:stone_brick_stairs", "north"))
    k.fill(c, 19, 5, 25, 21, 5, 28, k.slab("minecraft:smooth_stone_slab", "top"))
    k.fill(c, 19, 1, 28, 19, 4, 28, STEEL)
    k.fill(c, 20, 8, 16, 24, 9, 16, "minecraft:glass_pane")
    steps(c, 20, 2, 17, "east", 5, "minecraft:polished_andesite_stairs")
    steps(c, 24, 7, 23, "west", 5, "minecraft:birch_stairs")
    for x in range(20, 25):
        k.put(c, x, 7, 18, "minecraft:glass_pane"), k.put(c, x, 12, 22, "minecraft:glass_pane")
    k.put(c, 25, 12, 22, "minecraft:glass_pane")
    # Lobby, control floor, library.
    for z in (21, 22):
        k.put(c, 24, 2, z, S("mcwfurnitures:birch_counter", facing="west"))
    k.put(c, 24, 3, 21, "another_furniture:service_bell"), k.put(c, 19, 2, 19, "handcrafted:white_glazed_wide_pot")
    for z in (19, 22):
        k.put(c, 22, 7, z, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
        k.put(c, 22, 8, z, S("refurbished_furniture:computer", facing="south", powered=False))
    for x in (20, 21, 22, 23):
        k.fill(c, x, 12, 17, x, 12, 17, "minecraft:bookshelf")
    k.fill(c, 25, 12, 18, 25, 14, 20, "minecraft:bookshelf"), k.fill(c, 19, 12, 18, 19, 13, 19, "minecraft:bookshelf")
    k.fill(c, 21, 12, 20, 23, 12, 20, k.slab("minecraft:birch_slab", "top"))
    for x in (21, 23):
        k.put(c, x, 12, 19, S("refurbished_furniture:birch_chair", facing="south", tucked=False)), k.put(c, x, 12, 21, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    lights(c, 20, 19, 24, 22, 5, 3, OFF), lights(c, 20, 19, 24, 21, 10, 3, OFF), lights(c, 21, 19, 24, 21, 15, 2)
    # Tensile rig, cutting line and overhead crane.
    k.fill(c, 11, 2, 7, 15, 2, 9, STEEL)
    for x in (11, 15):
        k.fill(c, x, 3, 8, x, 8, 8, "immersiveengineering:sheetmetal_colored_yellow")
    k.fill(c, 11, 9, 8, 15, 9, 8, STEEL), k.fill(c, 11, 6, 8, 15, 6, 8, STEEL)
    k.put(c, 13, 3, 8, STEEL), k.put(c, 13, 5, 8, "minecraft:iron_bars"), k.put(c, 13, 4, 8, "minecraft:iron_bars")
    k.fill(c, 13, 7, 8, 13, 8, 8, S("minecraft:chain", axis="y", waterlogged=False))
    for x in (12, 14):
        k.put(c, x, 3, 9, AIR)
    k.put(c, 11, 2, 12, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single")), k.put(c, 11, 3, 12, S("refurbished_furniture:computer", facing="south", powered=False))
    for z in (4, 14):
        k.fill(c, 10, 9, z, 23, 9, z, STEEL)
    k.fill(c, 20, 10, 4, 20, 10, 14, "immersiveengineering:sheetmetal_colored_yellow")
    k.put(c, 20, 9, 9, STEEL), k.fill(c, 20, 7, 9, 20, 8, 9, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, 20, 6, 9, "minecraft:iron_block")
    eq(c, 13, 2, 14, "create:mechanical_saw", facing="up", axis_along_first=True, flipped=False)
    eq(c, 15, 2, 14, "create:depot"), eq(c, 15, 4, 14, "create:mechanical_press", facing="north")
    k.fill(c, 15, 2, 15, 15, 5, 15, STEEL), k.put(c, 15, 5, 14, STEEL)
    eq(c, 10, 2, 14, LV, facing="down")
    k.put(c, 12, 2, 14, S("minecraft:grindstone", face="floor", facing="north"))
    for x, b in ((18, "minecraft:copper_block"), (20, "minecraft:cut_sandstone"), (22, "minecraft:deepslate_tiles")):
        k.put(c, x, 2, 11, k.slab("minecraft:spruce_slab")), k.put(c, x, 3, 11, b)
    # Drop tower: open steel cage around a glass guide tube.
    frame_tower(c, 25, 3, 29, 7, 1, 25, 6, STEEL, GRATE, GUARD, lambda x, z: 26 < x < 28 and z == 5, (28, 4, "west"))
    disc(c, 27, 0, 5, 1.5, "minecraft:polished_deepslate"), k.fill(c, 25, 1, 3, 29, 1, 7, "minecraft:polished_deepslate")
    for y in range(3, 26):
        k.put(c, 27, y, 5, "minecraft:glass" if y % 6 else "immersiveengineering:sheetmetal_iron")
    k.put(c, 27, 2, 5, "minecraft:anvil"), k.put(c, 27, 3, 5, AIR), k.put(c, 27, 22, 5, "minecraft:iron_block")
    for y in range(2, 25, 6):
        for a, b in (((25, y, 3), (29, y + 5, 3)), ((29, y, 7), (25, y + 5, 7)), ((29, y, 3), (29, y + 5, 7))):
            strut(c, a, b, STEEL)
    k.fill(c, 25, 26, 5, 29, 26, 5, STEEL), k.put(c, 27, 27, 5, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.fill(c, 24, 2, 5, 25, 3, 5, AIR), k.door(c, 24, 2, 5, "mcwdoors:metal_warning_door", "west")
    k.protect(c, *[(x, y, 5) for x in (23, 25) for y in (2, 3)])
    # Heat treatment: electric furnaces under the flues, quench tanks, forge corner.
    for z in (28, 31, 34):
        eq(c, 33, 2, z, "mekanism:energized_smelter", facing="west")
        k.put(c, 33, 2, z - 1, "immersiveengineering:blastbrick"), k.put(c, 33, 2, z + 1, "immersiveengineering:blastbrick") if z == 34 else None
        k.fill(c, 33, 3, z - 1, 33, 3, z + 1, k.slab("minecraft:polished_deepslate_slab")), k.fill(c, 33, 3, z, 33, 5, z, CK)
        k.put(c, 30, 2, z, S("minecraft:cauldron"))
    eq(c, 24, 2, 36, "immersiveengineering:furnace_heater", facing="north")
    k.put(c, 23, 2, 36, S("minecraft:blast_furnace", facing="north", lit=False)), k.put(c, 25, 2, 36, S("minecraft:furnace", facing="north", lit=False))
    eq(c, 33, 2, 26, LV, facing="down")
    k.put(c, 26, 2, 31, "minecraft:anvil"), k.put(c, 26, 2, 33, "minecraft:smithing_table"), k.put(c, 23, 2, 30, BARREL)
    k.fill(c, 27, 2, 36, 29, 2, 36, k.slab("minecraft:deepslate_brick_slab", "top"))
    k.put(c, 28, 3, 36, "minecraft:iron_block")
    lights(c, 25, 27, 31, 35, 7, 4, LAMP)
    # Specimen store and server/metrology rooms to the west.
    wall(c, 11, 19, 11, 29, 2, 5, "minecraft:light_gray_concrete", [(11, 21)], "mcwdoors:metal_door", "west")
    wall(c, 11, 19, 11, 29, 7, 10, "minecraft:light_gray_concrete", [(11, 21)], "mcwdoors:metal_door", "west")
    room(c, 12, 19, 17, 29, 2, 4, "storage", [(18, 21), (11, 21)], "birch", seed=5, light=OFF)
    room(c, 5, 19, 10, 29, 2, 4, "archive", [(11, 21)], "birch", seed=6, light=OFF)
    room(c, 12, 19, 17, 29, 7, 4, "office", [(18, 21), (11, 21)], "birch", "cyan", seed=7, light=OFF)
    room(c, 5, 19, 10, 29, 7, 4, "server", [(11, 21)], "birch", seed=8, light=OFF)
    # Chemistry below, microscopy above.
    room(c, 27, 15, 35, 21, 2, 4, "lab", [(26, 20)], "birch", "cyan", seed=9, light=OFF)
    wall(c, 35, 13, 35, 22, 7, 10, "minecraft:white_concrete", [(35, 20)], "mcwdoors:metal_hospital_door", "west")
    k.fill(c, 35, 8, 14, 35, 9, 18, "minecraft:light_blue_stained_glass_pane")
    for z in (15, 18):  # electron microscopes: column on a damped block
        k.fill(c, 39, 7, z, 40, 7, z, "minecraft:smooth_quartz")
        k.fill(c, 39, 8, z, 39, 9, z, "immersiveengineering:sheetmetal_colored_white"), k.put(c, 40, 8, z, S("refurbished_furniture:computer", facing="east", powered=False))
        k.put(c, 41, 7, z, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    k.fill(c, 37, 7, 13, 40, 7, 13, "minecraft:smooth_quartz"), k.put(c, 38, 8, 13, S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
    room(c, 27, 13, 34, 22, 7, 4, "lab", [(26, 20), (35, 20)], "birch", "cyan", seed=10, light=OFF)
    lights(c, 38, 15, 41, 21, 10, 5, OFF)
    # Roof plant: ducts on W, solar on E, condenser fans on N.
    for x in range(30, 41, 3):
        for z in (15, 19):
            k.fill(c, x, 12, z, x + 1, 12, z + 1, "immersiveengineering:slab_sheetmetal_colored_blue")
    for z in (21, 25):
        k.fill(c, 7, 12, z, 9, 13, z + 1, "factory_blocks:vent"), k.fill(c, 7, 14, z, 9, 14, z + 1, k.slab("immersiveengineering:slab_sheetmetal_iron"))
        k.fill(c, 10, 12, z, 14, 12, z, IRON)
    return c


GLA, RIB = "minecraft:glass", "create:waxed_oxidized_copper_tiles"


@plan("p19_lab_climate_house", title="Casa de climas", function="Três climas de estufa, banco de sementes e propagação", organization="Projeto Gênesis", era=4,
      floors=[("Trópico, deserto e montanha", 1, 5, 3), ("Galeria e herbário", 6, 11, 8)],
      manual=["Insumos principais: vidro, telha de cobre oxidado encerada, tijolo, terra, areia, pedra e mudas. Lista exata na mesa do Schematicannon.",
              "Orientação: eixo leste-oeste, prédio de tijolo ao sul com a entrada em (23,2,38). Manter o norte sem sombra.",
              "Climas: centro tropical com lago, ala oeste árida, ala leste de montanha. As antecâmaras de vidro em x=12 e x=34 separam os três.",
              "Água: o lago central e o tanque a sudeste são enchidos à mão com balde depois da impressão.",
              "Energia: conector LV em (17,2,28). Três immersiveengineering:cloche na sala de propagação, entregues vazios e sem ligação.",
              "Partida: encher a água, pôr sementes e fertilizante nas redomas, só então ligar a energia.",
              "Limitações: o clima é cenário, não muda bioma nem temperatura. Folhas são persistentes. O crescimento depende de luz do dia."],
      compatibility="Immersive Engineering + Create · operação pendente", **BASE)
def climate_house():
    rng = random.Random(612)
    c = canvas(47, 25, 41)
    BR, FLO = "minecraft:bricks", "minecraft:smooth_stone"
    CZ = 14
    def seg(x, z, a, b):
        return math.hypot(x - min(max(x, a), b), z - CZ)
    def rc(y):
        if y <= 5:
            return 10.4
        if y <= 9:
            return 6.6 + 3.8 * math.sqrt(max(0, 1 - ((y - 5) / 4.6) ** 2))
        if y <= 12:
            return 6.4
        return 6.4 * math.sqrt(max(0, 1 - ((y - 12) / 6.2) ** 2))
    def rw(y):
        return 6.4 if y <= 4 else 6.4 * math.sqrt(max(0, 1 - ((y - 4) / 6.2) ** 2))
    def body(x, y, z):
        if 1 <= y <= 18 and seg(x, z, 20, 26) <= rc(y):
            return 1
        return 2 if 1 <= y <= 10 and seg(x, z, 8, 38) <= rw(y) else 0
    cells = {(x, y, z): b for x in range(1, 46) for z in range(3, 26) for y in range(1, 19) if (b := body(x, y, z))}
    # Glass skin with copper ribs every four blocks, brick plinth, copper rings.
    for (x, y, z), b in cells.items():
        skin = any((x + a, y, z + d) not in cells for a, d in N8) or (x, y + 1, z) not in cells
        if not skin:
            k.put(c, x, y, z, AIR if y > 1 else FLO)
            continue
        cx = min(max(x, 20), 26) if b == 1 else min(max(x, 8), 38)
        ang = round(math.degrees(math.atan2(z - CZ, x - cx)) / 30) if x != cx else None
        rib = (x % 4 == 3) if ang is None else abs(math.degrees(math.atan2(z - CZ, x - cx)) - ang * 30) < 5
        ring = y in (5, 9, 12) if b == 1 else y == 4
        k.put(c, x, y, z, BR if y <= 2 else RIB if rib or ring else GLA)
    for x, z in {(x, z) for x, y, z in cells if y == 1}:
        k.put(c, x, 0, z, "minecraft:stone_bricks")
    for x, z in grow({(x, z) for x, y, z in cells if y == 1}):
        k.put(c, x, 0, z, "minecraft:stone_bricks", keep=True)
    k.fill(c, 20, 19, CZ, 26, 19, CZ, RIB)
    for x in range(20, 27, 2):
        k.put(c, x, 20, CZ, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for x in range(9, 38):
        if (x, 10, CZ) in cells and (x, 11, CZ) not in cells:
            k.put(c, x, 11, CZ, RIB)
    # Paths and beds: soil in y=1 where the walk does not pass.
    def soil(x, z, s):
        if (x, 1, z) in cells and c.blocks.get((x, 2, z), AIR) == AIR or (x, 1, z) in cells and k.is_air(c, x, 2, z):
            k.put(c, x, 1, z, s)
    for x in range(2, 45):
        for z in range(4, 25):
            if (x, 1, z) not in cells or not k.is_air(c, x, 2, z):
                continue
            r = math.hypot((x - 23) / 1.25, z - CZ)
            if x < 12:
                walk = abs(z - CZ) <= 1 and x > 4
                s = "minecraft:sand" if rng.random() < .75 else "minecraft:red_sand" if rng.random() < .6 else "minecraft:terracotta"
            elif x > 34:
                walk = abs(z - CZ) <= 1 and x < 42
                s = rng.choice(["minecraft:grass_block", "minecraft:podzol", "minecraft:stone", "minecraft:moss_block", "minecraft:grass_block"])
            else:
                walk = 4.4 < r < 6.3 or abs(z - CZ) <= 1 and abs(x - 23) > 6 or abs(x - 23) <= 1 and z > CZ + 5
                s = rng.choice(["minecraft:grass_block", "minecraft:moss_block", "minecraft:podzol", "minecraft:grass_block"])
            soil(x, z, "minecraft:smooth_stone" if walk and (x + z) % 5 else "minecraft:polished_andesite" if walk else s)
    # Glass airlocks between climates.
    for x in (12, 34):
        for y in range(2, 11):
            for z in range(4, 25):
                if (x, y, z) in cells and k.is_air(c, x, y, z) and (x, y, z) not in ((x, 2, CZ), (x, 3, CZ)):
                    k.put(c, x, y, z, RIB if y in (4, 8) or abs(z - CZ) == 1 else GLA)
        k.door(c, x, 2, CZ, "mcwdoors:metal_windowed_door", "west" if x < 20 else "east")
        k.protect(c, *[(x + a, y, CZ) for a in (-1, 1) for y in (2, 3)])
    # Tropical centre: pond, rocks, two tall trees and understorey.
    for x in range(18, 29):
        for z in range(10, 19):
            r = math.hypot((x - 23) / 1.2, z - CZ)
            if r < 3.1:
                k.put(c, x, 0, z, "minecraft:clay"), k.put(c, x, 1, z, "minecraft:water")
                if rng.random() < .3:
                    k.put(c, x, 2, z, "minecraft:lily_pad")
            elif r < 4.1 and rng.random() < .4:
                k.put(c, x, 2, z, rng.choice(["minecraft:mossy_cobblestone", S("minecraft:fern"), "minecraft:moss_carpet"]))
    JL, JW = S("minecraft:jungle_leaves", persistent=True, distance=1, waterlogged=False), S("minecraft:jungle_log", axis="y")
    def palm(x, z, h, n=3):
        k.fill(c, x, 1, z, x, 1 + h, z, JW)
        k.put(c, x, 2 + h, z, JL)
        for dx, dz in VEC.values():
            for i in range(1, n + 1):
                p = (x + dx * i, 2 + h - (i > 1) - (i > 2), z + dz * i)
                if cells.get(p) and k.is_air(c, *p):
                    k.put(c, *p, JL)
        for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            for i in (1, 2):
                p = (x + dx * i, 1 + h + (i == 1), z + dz * i)
                if cells.get(p) and k.is_air(c, *p):
                    k.put(c, *p, JL)
    for x, z, h in ((17, 9, 6), (29, 19, 7), (28, 8, 5), (19, 17, 12), (27, 11, 11)):
        palm(x, z, h)
    flora = [S("minecraft:fern"), S("minecraft:large_fern", half="lower"), "minecraft:azalea", "minecraft:flowering_azalea", "minecraft:blue_orchid", S("minecraft:short_grass"), S("minecraft:big_dripleaf", facing="south", tilt="none", waterlogged=False)]
    for x in range(13, 34):
        for z in range(4, 25):
            if k.is_air(c, x, 2, z) and cells.get((x, 2, z)) and c.blocks.get((x, 1, z)) and rng.random() < .5:
                b = str(c.blocks[x, 1, z])
                if any(q in b for q in ("grass_block", "moss_block", "podzol")):
                    f = rng.choice(flora)
                    if "large_fern" in str(f):
                        k.put(c, x, 2, z, S("minecraft:large_fern", half="lower")), k.put(c, x, 3, z, S("minecraft:large_fern", half="upper"))
                    else:
                        k.put(c, x, 2, z, f)
    # Arid wing.
    for x, z, h in ((5, 11, 3), (8, 17, 2), (10, 10, 4), (3, 16, 1), (7, 9, 2), (10, 18, 3)):
        if all(k.is_air(c, x + a, 2, z + b) for a, b in list(VEC.values()) + [(0, 0)]):
            k.put(c, x, 1, z, "minecraft:sand"), k.fill(c, x, 2, z, x, 1 + h, z, S("minecraft:cactus", age=0))
    for x, z in ((6, 17), (9, 12), (4, 12), (11, 16), (6, 10)):
        if k.is_air(c, x, 2, z) and "sand" in str(c.blocks.get((x, 1, z))) and not any("cactus" in str(c.blocks.get((x + a, 2, z + b))) for a, b in VEC.values()):
            k.put(c, x, 2, z, "minecraft:dead_bush")
    # Mountain wing: a rock slope with small spruces and snow.
    for x in range(35, 45):
        for z in range(8, 21):
            h = round(max(0, abs(z - CZ) - 2.2) * .8 + math.sin(x * 1.3 + z) * .5)
            for y in range(2, 2 + h):
                if (x, y, z) in cells and k.is_air(c, x, y, z) and abs(z - CZ) > 2:
                    k.put(c, x, y, z, "minecraft:stone" if (x * z) % 4 else "minecraft:mossy_cobblestone")
                    if k.is_air(c, x, y + 1, z) and y == 1 + h:
                        k.put(c, x, y + 1, z, S("minecraft:snow", layers=1 + (x + z) % 3))
    SL = S("minecraft:spruce_leaves", persistent=True, distance=1, waterlogged=False)
    for x, z in ((37, 17), (40, 11)):
        k.fill(c, x, 1, z, x, 5, z, S("minecraft:spruce_log", axis="y"))
        for y, r in ((4, 1.2), (6, 1.2), (7, 0)):
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if math.hypot(a, b) <= r and cells.get((x + a, y, z + b)) and k.is_air(c, x + a, y, z + b):
                        k.put(c, x + a, y, z + b, SL)
        k.put(c, x, 6, z, SL)
    # Gallery at the drum: copper ring on slim posts with a ladder.
    for x in range(12, 35):
        for z in range(4, 25):
            d = seg(x, z, 20, 26)
            if 5 < d <= 6.3 and k.is_air(c, x, 9, z):
                k.put(c, x, 9, z, GRATE)
                if d <= 5.7 and not (x == 23 and z < CZ):
                    k.put(c, x, 10, z, GUARD)
    for x in (18, 23, 28):
        for z in (CZ - 6, CZ + 6):
            k.fill(c, x, 1, z, x, 8, z, STEEL)
    ladder(c, 23, 2, 9, CZ - 5, "south")
    for y in range(9, 11):
        k.put(c, 23, y, CZ - 5, S("minecraft:ladder", facing="south", waterlogged=False) if y == 9 else AIR)
    # Brick laboratory: two storeys, stepped gables, slate roof.
    lab = rect(14, 26, 32, 37) | rect(20, 37, 26, 39)
    for x, z in grow(lab) | rect(21, 24, 25, 26):
        k.put(c, x, 0, z, "minecraft:stone_bricks")
    L = Vol(c, lab, 1, [5, 5], lambda x, y, z: "minecraft:stone_bricks" if y == 2 else BR, [FLO, "minecraft:spruce_planks"], "minecraft:spruce_planks", corner="minecraft:stone_bricks", band="minecraft:stone_bricks")
    L.windows(0, ("south", "west", "east"), 2, 4, 1, 2, 2, cill="minecraft:stone_brick_stairs", arch="minecraft:brick_stairs", skip=lambda x, z: z == 39)
    L.windows(1, H4, 2, 4, 1, 2, 2, cill="minecraft:stone_brick_stairs", arch="minecraft:brick_stairs")
    L.outline(L.top, lambda q: k.stair("minecraft:stone_brick_stairs", OPP[q], "top"))
    gable(c, 14, 26, 32, 37, 12, "x", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", BR, 1, 0)
    gable(c, 20, 32, 26, 39, 12, "z", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", BR, 1, 1)
    L.door(23, 39, "south", "mcwdoors:spruce_classic_door", double=(1, 0), canopy="minecraft:stone_brick_slab")
    k.fill(c, 23, 1, 40, 24, 1, 40, k.stair("minecraft:stone_brick_stairs", "north"))
    # Link between lab and palm house.
    k.fill(c, 22, 1, 24, 24, 1, 26, FLO), k.fill(c, 22, 2, 23, 24, 3, 26, AIR)
    for x in (21, 25):
        k.fill(c, x, 0, 24, x, 4, 26, BR)
    k.fill(c, 21, 4, 24, 25, 4, 26, BR), k.fill(c, 22, 4, 23, 24, 4, 23, RIB)
    k.fill(c, 22, 2, 26, 22, 3, 26, BR), k.fill(c, 24, 2, 26, 24, 3, 26, BR)
    k.door(c, 23, 2, 26, "mcwdoors:metal_windowed_door", "north")
    k.protect(c, *[(23, y, z) for y in (2, 3) for z in (25, 27, 28)])
    PLA = "minecraft:white_terracotta"
    wall(c, 20, 27, 20, 36, 2, 5, PLA, [(20, 31)], "mcwdoors:spruce_classic_door", "west")
    wall(c, 27, 27, 27, 36, 2, 5, PLA, [(27, 31)], "mcwdoors:spruce_classic_door", "east")
    steps(c, 25, 2, 28, "south", 5, "minecraft:spruce_stairs")
    for z in range(28, 33):
        k.put(c, 24, 7, z, S("minecraft:spruce_fence"))
    k.put(c, 25, 7, 27, S("minecraft:spruce_fence")), k.put(c, 26, 7, 28, S("minecraft:spruce_fence"))
    for z in range(29, 33):
        k.put(c, 26, 7, z, S("minecraft:spruce_fence"))
    # Propagation: three cloches on a tiled bench, potting table.
    for z in (29, 31, 35):
        eq(c, 16, 2, z, "immersiveengineering:cloche", facing="east")
    eq(c, 17, 2, 28, LV, facing="down")
    for z in (28, 32, 33):
        k.put(c, 15, 2, z, S("mcwfurnitures:spruce_counter", facing="east")), k.put(c, 15, 3, z, S("minecraft:potted_fern") if z % 2 else "minecraft:potted_cactus")
    k.put(c, 19, 2, 28, "minecraft:composter"), k.put(c, 19, 2, 35, BARREL), k.put(c, 19, 2, 36, BARREL)
    room(c, 28, 27, 31, 36, 2, 4, "lab", [(27, 31)], "spruce", "green", seed=5, light=OFF)
    wall(c, 20, 27, 20, 36, 7, 10, PLA, [(20, 34)], "mcwdoors:spruce_classic_door", "west")
    wall(c, 27, 27, 27, 36, 7, 10, PLA, [(27, 34)], "mcwdoors:spruce_classic_door", "east")
    room(c, 15, 27, 19, 36, 7, 4, "archive", [(20, 34)], "spruce", seed=6, light=OFF)
    room(c, 28, 27, 31, 36, 7, 4, "office", [(27, 34)], "spruce", "green", seed=7, light=OFF)
    k.put(c, 21, 2, 35, S("mcwfurnitures:spruce_counter", facing="east")), k.put(c, 21, 2, 34, S("mcwfurnitures:spruce_counter", facing="east")), k.put(c, 21, 3, 34, "another_furniture:service_bell")
    for z in (28, 30):
        k.fill(c, 21, 7, z, 21, 9, z, "minecraft:bookshelf")
    k.put(c, 22, 7, 37, "minecraft:potted_azalea_bush")
    lights(c, 22, 29, 23, 36, 5, 5, OFF), lights(c, 22, 29, 22, 36, 10, 5, OFF), lights(c, 17, 29, 17, 35, 5, 5, OFF)
    # Rain tank and cold frames either side of the lab.
    disc(c, 38, 0, 29, 4, "minecraft:stone_bricks")
    stack(c, 38, 29, 1, 5, 3, 3, "minecraft:waxed_oxidized_copper", RIB, 4, bottom="minecraft:stone_bricks")
    disc(c, 38, 4, 29, 2.1, "minecraft:water"), disc(c, 38, 3, 29, 2.1, "minecraft:stone_bricks")
    k.fill(c, 38, 6, 22, 38, 6, 29, IRON), k.fill(c, 38, 5, 29, 38, 6, 29, IRON)
    for z in (28, 32, 36):
        k.fill(c, 5, 0, z, 11, 0, z + 2, "minecraft:stone_bricks")
        k.fill(c, 5, 1, z, 11, 1, z + 2, BR), k.fill(c, 6, 1, z + 1, 10, 1, z + 1, "minecraft:farmland")
        for x in range(6, 11):
            k.put(c, x, 2, z + 1, S(f"minecraft:{('wheat', 'carrots', 'potatoes')[(z // 4) % 3]}", age=3))
            k.put(c, x, 2, z, S("minecraft:glass_pane"))
    for x in range(5, 14):
        for z in (31, 35):
            k.put(c, x, 0, z, "minecraft:gravel")
    k.fill(c, 12, 0, 27, 12, 0, 38, "minecraft:gravel")
    return c
