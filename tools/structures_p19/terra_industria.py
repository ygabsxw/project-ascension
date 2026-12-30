"""Indústria pesada da Ascension Industries: terminal ferroviário petroquímico e pedreira escalonada."""
from structures_p19.terra_util import *

CONC, STEEL, IRON, YEL = "immersiveengineering:concrete", "immersiveengineering:sheetmetal_steel", "immersiveengineering:sheetmetal_iron", "immersiveengineering:sheetmetal_colored_yellow"
LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False)
GRATE = "immersiveengineering:steel_scaffolding_grate_top"
PLAINS = ["minecraft:plains", "minecraft:savanna", "minecraft:desert", "biomesoplenty:grassland", "biomesoplenty:dryland", "biomesoplenty:shrubland",
          "regions_unexplored:prairie", "regions_unexplored:steppe", "regions_unexplored:barley_fields"]

OIL_LOOT = {
    "p19_industry_oil_rail": table((3, [("iron_ingot", 4), ("coal", 3), ("create:andesite_alloy", 3), ("bucket", 1), ("redstone", 2), ("leather", 2)]),
                                   (2, [("immersiveengineering:component_steel", 2), ("tfmg:steel_ingot", 2), ("create:iron_sheet", 3), ("tfmg:bitumen", 2)]),
                                   (1, [("create:electron_tube", 2), ("create:brass_ingot", 2), ("tfmg:fire_extinguisher", 1)])),
    "p19_industry_oil_office": table((2, [("paper", 4), ("clock", 1), ("compass", 1), ("ink_sac", 2), ("bread", 3)]), (1, [("map", 2), ("create:railway_casing", 1), ("lantern", 2)]))}


@natural("p19_industry_oil_rail_terminal", title="Terminal ferroviário de combustíveis", category="ferrovia", function="Carga de vagões-tanque e estocagem de derivados",
         era=4, organization="Ascension Industries", biomes=PLAINS, placement=place("land", 4, 60, 1, 60), loot=OIL_LOOT, validation="pendente",
         floors=[("Pátio, oficina e bombas", 4, 10, 7), ("Passarela de carga e despacho", 11, 16, 13)],
         manual=["Os trilhos terminam na borda do terreno. Para usar, ligue a sua via e coloque estação e sinal.",
                 "Bombas, válvulas e coluna estão sem fluido e sem rotação. Os vagões são cenário: não montam trem.",
                 "A mesa de bombas segue a ordem coluna, tanque, bomba, coletor e braço."],
         recovery="Bombas, motor, oficina e computador saem com picareta ou chave do Create. Trilhos retirados à mão.")
def oil_terminal():
    rng = random.Random(1960)
    c = canvas(71, 34, 57)
    g = 4
    ground(c, g, "minecraft:grass_block", seed=71, margin=7, patch=("minecraft:coarse_dirt", .62))
    T1, T2, T3 = 11, 19, 39
    # Ballast beds and yard paving with worn edges.
    for x in range(71):
        for z in range(57):
            if not k.get(c, x, g, z).startswith("minecraft:"):
                continue
            n = noise(13, x, z, 4)
            if min(abs(z - T1), abs(z - T2)) <= 2 or abs(z - T3) <= 2 and x < 26:
                k.fill(c, x, g - 1, z, x, g, z, "minecraft:dirt")
                k.put(c, x, g, z, "minecraft:andesite" if n > .6 else "minecraft:gravel" if n > .25 else "minecraft:cobblestone")
            elif 14 <= z <= 16 or 5 + n * 3 < x < 66 - n * 3 and 22 <= z < 52 - n * 3:
                k.put(c, x, g, z, CONC if n < .72 else "immersiveengineering:concrete_brick_cracked" if n < .8 else "minecraft:coarse_dirt")
    rail(c, 0, 70, g + 1, T1)
    rail(c, 0, 70, g + 1, T2)
    rail(c, 0, 22, g + 1, T3)
    for z in (T1, T2):
        k.fill(c, 0, g + 2, z - 1, 70, g + 7, z + 1, AIR, keep=True)
    # Rolling stock, parked and coupled; one tank stands apart with its dome open.
    for i, (body, band) in enumerate((("minecraft:gray_concrete", YEL), ("minecraft:gray_concrete", YEL), ("minecraft:white_concrete", "minecraft:red_concrete"))):
        tank_wagon(c, 14 + i * 12, g + 2, T1, 11, body, band)
        if i:
            k.put(c, 13 + i * 12, g + 3, T1, st("create:shaft", axis="x"))
    tank_wagon(c, 20, g + 2, T2, 11, "minecraft:black_concrete", IRON)
    tank_wagon(c, 45, g + 2, T2, 11, "minecraft:gray_concrete", YEL)
    # Shunter at the west end of track one.
    for a in range(3, 13):
        for b in (-1, 0, 1):
            k.put(c, a, g + 3, T1 + b, STEEL)
            for v in (4, 5):
                k.put(c, a, g + v, T1 + b, YEL if a < 9 else "minecraft:gray_concrete")
            if a >= 9:
                k.put(c, a, g + 6, T1 + b, "minecraft:light_blue_stained_glass" if a in (9, 12) or b else AIR)
                k.put(c, a, g + 7, T1 + b, IRON)
    for a in (4, 6):
        k.put(c, a, g + 6, T1, "factory_blocks:exhaust")
    for a in (5, 10):
        k.put(c, a, g + 2, T1, st("railways:doubleaxle_bogey", axis="x"))
    k.fill(c, 2, g + 3, T1 - 1, 2, g + 3, T1 + 1, "tfmg:yellow_caution_block")

    # --- loading rack: island platform, high walkway, folded wing roof
    y = g + 7
    for x in range(14, 56):
        for z in range(13, 18):
            k.put(c, x, y, z, GRATE if x % 7 else YEL)
        for z in (13, 17):
            if x % 7 not in (3, 4) or x > 50:
                k.put(c, x, y + 1, z, "minecraft:iron_bars")
    for x in range(14, 56, 7):
        for z in (14, 16):
            k.fill(c, x, g + 1, z, x, g + 12, z, "create:industrial_iron_block" if z == 14 else STEEL)
        for d in range(1, 6):
            for z, s in ((14, -1), (16, 1)):
                k.put(c, x, g + 11 + d // 2, z + s * d, STEEL)
    for x in range(13, 57):
        for d in range(0, 8):
            for s in (-1, 1):
                k.put(c, x, g + 12 + d // 2, 15 + s * d, k.slab("immersiveengineering:slab_sheetmetal_iron", "top" if d % 2 else "bottom") if x % 7 != 6 else k.slab("immersiveengineering:slab_sheetmetal_colored_yellow", "top" if d % 2 else "bottom"))
    # Loading arms: riser, valve wheel, elbow over the wagon dome.
    for i, x in enumerate((19, 26, 31, 43, 50)):
        for s, zt in ((-1, T1), (1, T2)):
            if (s > 0 and x in (31, 43)) or (s < 0 and x == 50):
                continue
            parked = (i + s) % 3 == 0
            pipe(c, [(x, y + 1, 15), (x, y + 3, 15), (x, y + 3, 15 + s * 3 if not parked else 15 + s)], "tfmg:steel_pipe", ("down",))
            if not parked:
                pipe(c, [(x, y + 3, 15 + s * 4), (x, y + 1, 15 + s * 4)], "tfmg:steel_pipe", ("up",))
                k.put(c, x, y + 1, zt, S("minecraft:iron_trapdoor", facing="east", half="bottom", open=True, powered=False, waterlogged=False))
        eq(c, x, y + 2, 15, "tfmg:steel_fluid_valve", facing="up", axis_along_first=False) if i % 2 == 0 else None
    pipe(c, [(15, y - 1, 15), (57, y - 1, 15), (57, y - 1, 24), (57, g + 1, 24)], "tfmg:steel_pipe")
    flight(c, 63, g + 1, 14, "west", 7, "immersiveengineering:stairs_steel_scaffolding_grate_top", 2, "minecraft:iron_bars")
    k.fill(c, 55, y, 13, 56, y, 17, GRATE)
    k.fill(c, 55, y + 1, 13, 56, y + 3, 15, AIR)
    k.fill(c, 55, y - 1, 15, 57, y - 1, 15, STEEL)
    for x in range(17, 55, 7):
        k.put(c, x, g + 11, 15, LAMP)
    chest(c, 16, y + 1, 15, "p19_industry_oil_rail", "east", barrel=True)

    # --- pump house, manifold and three tanks in a bund
    k.walls(c, 52, g + 1, 25, 64, g + 5, 31, "minecraft:bricks")
    k.fill(c, 53, g, 26, 63, g, 30, "tfmg:factory_floor")
    k.fill(c, 53, g + 1, 26, 63, g + 4, 30, AIR)
    for x in range(52, 65, 4):
        for z in (24, 32):
            k.fill(c, x, g + 1, z, x, g + 4, z, IRON)
            k.put(c, x, g + 5, z, k.stair("minecraft:brick_stairs", "south" if z == 24 else "north"))
    for x in (54, 58, 62):
        k.fill(c, x, g + 2, 31, x + 0, g + 4, 31, "minecraft:glass_pane")
        k.fill(c, x, g + 2, 25, x, g + 4, 25, "minecraft:glass_pane")
    shed(c, 51, 24, 65, 32, g + 5, "north", IRON, "immersiveengineering:slab_sheetmetal_iron", 6, "minecraft:bricks")
    wide_door(c, 56, g + 1, 31, "mcwdoors:metal_warning_door", "north", 1, 0)
    k.fill(c, 56, g + 3, 31, 57, g + 3, 31, "minecraft:bricks")
    for x in (54, 58, 61):
        eq(c, x, g + 1, 27, "tfmg:steel_mechanical_pump", facing="north")
        pipe(c, [(x, g + 1, 26), (x, g + 3, 26)], "tfmg:steel_pipe", ("south",))
        k.put(c, x, g + 1, 28, st("tfmg:steel_pipe", north=True, south=True))
        k.put(c, x, g + 1, 29, "create:andesite_casing")
        eq(c, x + 1, g + 1, 27, "create:gearbox", axis="y")
    pipe(c, [(53, g + 3, 26), (63, g + 3, 26)], "tfmg:steel_pipe")
    eq(c, 63, g + 1, 29, "tfmg:regular_engine", facing="west", shaft_facing="west", engine_state="single", extended=False)
    chest(c, 53, g + 1, 30, "p19_industry_oil_rail", "north")
    k.put(c, 58, g + 4, 28, LAMP)
    tanks = ((58, 44, 6, 9, "minecraft:white_concrete"), (44, 45, 5, 12, "minecraft:white_concrete"), (46, 32, 4, 8, "minecraft:light_gray_concrete"))
    for x in range(37, 67):                      # bund wall and its worn slab
        for z in range(27, 53):
            if x < 51 or z > 35:
                d = min(x - 37, 66 - x if z > 35 else 50 - x, z - 27 if x < 51 else z - 35, 52 - z)
                if d == 0:
                    k.put(c, x, g + 1, z, CONC)
                    k.put(c, x, g + 2, z, k.slab("immersiveengineering:slab_concrete"))
                k.put(c, x, g, z, "immersiveengineering:concrete_tile" if (x + z) % 9 else "minecraft:coarse_dirt")
    for i, (tx, tz, r, h, wall) in enumerate(tanks):
        disc(c, tx, g, tz, r + 1.3, "immersiveengineering:concrete_reinforced")
        tank_round(c, tx, g + 1, tz, r, h, wall, YEL if i == 0 else IRON, IRON, ladder_side="west")
        k.put(c, tx - r - 1, g + 1, tz, S("minecraft:ladder", facing="west", waterlogged=False))
        for a in range(-1, 2):                   # numbered band, drawn with bars of colour
            k.put(c, tx + a * 2, g + h - 1, tz + r, "minecraft:red_concrete" if a <= i - 1 else wall)
    pipe(c, [(58, g + 1, 37), (58, g + 1, 34), (58, g + 4, 34), (58, g + 4, 33)], "tfmg:steel_pipe", ("south", "north"))
    pipe(c, [(50, g + 2, 45), (51, g + 2, 45), (51, g + 2, 34), (54, g + 2, 34), (54, g + 2, 32)], "tfmg:steel_pipe", ("west", "north"))
    pipe(c, [(50, g + 3, 32), (51, g + 3, 32)], "tfmg:steel_pipe", ("west", "east"))
    for x, z in ((41, 27), (62, 35)):            # stiles over the bund
        k.put(c, x, g + 1, z, k.stair("immersiveengineering:stairs_concrete", "south"))
        k.put(c, x, g + 2, z, AIR)

    # --- stabilisation column with ladders and platforms, flare beyond it
    cx, cz = 66, 22
    for v in range(1, 24):
        disc(c, cx, g + v, cz, 1.6 if v > 6 else 2, IRON if v % 6 else YEL)
    disc(c, cx, g + 24, cz, 1, STEEL)
    for v in (7, 13, 19):
        disc(c, cx, g + v, cz, 3, GRATE, 1.7)
        disc(c, cx, g + v + 1, cz, 3, "minecraft:iron_bars", 2.6)
    for v in range(1, 20):
        k.put(c, cx, g + v, cz + 2, S("minecraft:ladder", facing="south", waterlogged=False))
    k.fill(c, cx, g + 1, cz + 2, cx, g + 1, cz + 2, S("minecraft:ladder", facing="south", waterlogged=False))
    eq(c, cx - 2, g + 2, cz, "tfmg:steel_distillation_controller", facing="west")
    pipe(c, [(cx, g + 25, cz), (cx, g + 26, cz), (cx - 4, g + 26, cz), (cx - 4, g + 3, cz), (cx - 4, g + 3, cz + 3)], "tfmg:steel_pipe", ("down", "south"))
    pipe(c, [(cx - 4, g + 3, cz + 4), (cx - 4, g + 3, cz + 4)], "tfmg:steel_pipe", ("north",))

    # --- running shed with inspection pit, west
    sx1, sx2, sz1, sz2 = 3, 24, 31, 47
    k.fill(c, sx1, g, sz1, sx2, g, sz2, CONC)
    for x in range(sx1, sx2 + 1):
        for z in (sz1, sz2):
            pier = (x - sx1) % 7 == 0
            for v in range(1, 8):
                k.put(c, x, g + v, z, STEEL if pier else "minecraft:bricks" if v < 3 else "minecraft:glass_pane" if v in (4, 5) and (x - sx1) % 7 in (2, 3, 4, 5) else "minecraft:bricks")
            if pier:
                s = -1 if z == sz1 else 1
                k.fill(c, x, g + 1, z + s, x, g + 6, z + s, STEEL)
                k.put(c, x, g + 7, z + s, k.stair("minecraft:polished_deepslate_stairs", "south" if s < 0 else "north"))
    for x in (sx1, sx2):
        k.fill(c, x, g + 1, sz1, x, g + 7, sz2, "minecraft:bricks")
        k.fill(c, x, g + 1, T3 - 2, x, g + 6, T3 + 2, AIR if x == sx1 else "minecraft:bricks")
        k.fill(c, x, g + 7, T3 - 3, x, g + 7, T3 + 3, "tfmg:yellow_caution_block" if x == sx1 else YEL)
    k.fill(c, sx1 + 1, g + 1, sz1 + 1, sx2 - 1, g + 7, sz2 - 1, AIR)
    sawtooth(c, sx1 - 1, sz1 - 1, sx2 + 1, sz2 + 1, g + 8, 8, 4, IRON, "immersiveengineering:slab_sheetmetal_iron", "minecraft:light_blue_stained_glass", "minecraft:bricks")
    rail(c, 0, 20, g + 1, T3)
    k.fill(c, 8, g - 2, T3 - 1, 17, g, T3 + 1, CONC)
    k.fill(c, 8, g - 1, T3, 17, g, T3, AIR)
    k.fill(c, 6, g, T3, 7, g, T3, AIR)
    k.put(c, 7, g - 1, T3, k.stair("immersiveengineering:stairs_concrete", "west"))
    k.fill(c, 6, g + 1, T3, 7, g + 1, T3, AIR)
    k.put(c, 6, g, T3, k.stair("immersiveengineering:stairs_concrete", "west"))
    k.fill(c, 6, g - 1, T3, 6, g - 1, T3, CONC)
    k.put(c, 21, g + 1, T3, st("railways:buffer", facing="west", style="standard", diagonal=False))
    # A bogie lifted out on trestles, tools in order on the wall.
    for x in (10, 14):
        k.fill(c, x, g + 1, T3 - 4, x, g + 1, T3 - 3, "minecraft:spruce_planks")
    k.fill(c, 9, g + 2, T3 - 4, 15, g + 2, T3 - 3, STEEL)
    for x in (10, 14):
        k.put(c, x, g + 3, T3 - 4, st("create:large_cogwheel", axis="z"))
    k.fill(c, 4, g + 7, T3, 23, g + 7, T3, YEL)
    k.fill(c, 12, g + 4, T3, 12, g + 6, T3, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, 12, g + 3, T3, "minecraft:iron_block") if False else k.put(c, 12, g + 3, T3, "create:industrial_iron_block")
    room(c, 8, 41, 23, 46, g + 1, 6, "workshop", None, [(4, 43)], 14, "spruce", loot="p19_industry_oil_rail")
    eq(c, 22, g + 1, 33, "create:mechanical_press", facing="south") if False else eq(c, 22, g + 3, 33, "create:mechanical_press", facing="west")
    k.fill(c, 22, g + 3, 32, 22, g + 3, 32, "create:andesite_casing")
    k.fill(c, 22, g + 1, 32, 22, g + 2, 32, "create:andesite_casing")
    eq(c, 22, g + 1, 33, "create:depot")
    eq(c, 19, g + 1, 33, "create:mechanical_saw", facing="up", axis_along_first=False, flipped=False)
    k.fill(c, 5, g + 1, 33, 5, g + 2, 34, "immersiveengineering:wooden_barrel")
    k.put(c, 7, g + 1, 33, BARREL)
    for x in (7, 15, 21):
        k.fill(c, x, g + 8, sz1, x, g + 8, sz2, STEEL)
        k.put(c, x, g + 7, 34, LAMP)
        k.put(c, x, g + 7, 44, LAMP)
    wide_door(c, 24, g + 1, 43, "mcwdoors:metal_warning_door", "west", 0, 1)

    # --- dispatcher tower between shed and tanks
    a1, b1, a2, b2 = 27, 28, 35, 36
    k.walls(c, a1, g + 1, b1, a2, g + 7, b2, "minecraft:bricks")
    k.fill(c, a1 + 1, g, b1 + 1, a2 - 1, g, b2 - 1, "minecraft:spruce_planks")
    k.fill(c, a1 + 1, g + 1, b1 + 1, a2 - 1, g + 7, b2 - 1, AIR)
    for x, z in ((a1, b1), (a2, b1), (a1, b2), (a2, b2)):
        k.fill(c, x, g + 1, z, x, g + 11, z, STEEL)
    k.fill(c, a1 - 1, g + 7, b1 - 1, a2 + 1, g + 7, b2 + 1, "minecraft:spruce_planks")
    k.ring(c, a1 - 1, g + 8, b1 - 1, a2 + 1, b2 + 1, "minecraft:iron_bars")
    k.walls(c, a1, g + 8, b1, a2, g + 8, b2, "minecraft:bricks")
    k.walls(c, a1, g + 9, b1, a2, g + 10, b2, "minecraft:light_blue_stained_glass")
    k.walls(c, a1, g + 11, b1, a2, g + 11, b2, YEL)
    for x in (a1, a2):
        for z in (b1, b2):
            k.fill(c, x, g + 8, z, x, g + 11, z, STEEL)
    k.fill(c, a1 - 1, g + 12, b1 - 1, a2 + 1, g + 12, b2 + 1, "minecraft:gray_concrete")
    k.fill(c, a1 + 1, g + 13, b1 + 1, a2 - 1, g + 13, b2 - 1, k.slab("minecraft:tuff_brick_slab"))
    mast(c, a2 - 1, g + 13, g + 18, b1 + 1)
    for z in (b1 + 3, b1 + 5):
        k.fill(c, a1, g + 3, z, a1, g + 4, z, "minecraft:glass_pane")
        k.fill(c, a2, g + 3, z, a2, g + 4, z, "minecraft:glass_pane")
    wide_door(c, 30, g + 1, b1, "mcwdoors:metal_windowed_door", "south", 1, 0)
    ladder(c, a2 - 1, g + 1, g + 8, b2 - 1, "north")
    k.put(c, a2 - 1, g + 7, b2 - 1, S("minecraft:ladder", facing="north", waterlogged=False))
    k.protect(c, *[(a2 - i, g + 1, b2 - j) for i in (1, 2, 3) for j in (1, 2, 3)])
    room(c, a1 + 1, b1 + 1, a2 - 1, b2 - 1, g + 1, 5, "locker", None, [(30, b1), (31, b1)], 4, "spruce")
    chest(c, a1 + 1, g + 1, b1 + 1, "p19_industry_oil_office", "south")
    for x in range(a1 + 2, a2 - 1):              # desk faces the rack, north
        k.put(c, x, g + 8, b1 + 1, st("mcwfurnitures:spruce_modern_desk", facing="north", connection="single"))
    eq(c, 30, g + 9, b1 + 1, "computercraft:computer_normal", facing="south")
    k.put(c, 32, g + 9, b1 + 1, S("cluttered:book_open", facing="south", waterlogged=False))
    k.put(c, 29, g + 9, b1 + 1, "minecraft:potted_fern")
    k.put(c, 31, g + 8, b1 + 3, st("refurbished_furniture:spruce_chair", facing="north", tucked=False))
    chest(c, a1 + 1, g + 8, b2 - 1, "p19_industry_oil_office", "north")
    k.put(c, 31, g + 11, b1 + 4, LAMP)
    k.put(c, a1 + 2, g + 8, b2 - 1, st("another_furniture:brown_sofa", facing="north", type="single"))
    # Yard: signals, drums, fire point, containers and one gate left open.
    for x, z in ((8, 15), (62, 9)):
        k.fill(c, x, g + 1, z, x, g + 4, z, "minecraft:iron_bars")
        k.put(c, x, g + 5, z, st("railways:semaphore", facing="east" if x < 30 else "west", flipped=False, full=False, upside_down=False))
    for x, z in ((29, 24), (30, 24), (29, 25), (34, 25)):
        k.put(c, x, g + 1, z, st("createdieselgenerators:oil_barrel", axis="y", color="yellow" if x < 34 else "black"))
    shipping(c, 27, g + 1, 47, "x", "yellow", 2)
    shipping(c, 27, g + 3, 47, "x", "gray", 2) if False else None
    k.crate_stack(c, 35, g + 1, 47, rng, 2)
    for x in (12, 28, 44, 60):
        k.fill(c, x, g + 1, 6, x, g + 6, 6, "create:industrial_iron_block")
        k.fill(c, x, g + 6, 6, x, g + 6, 8, STEEL)
        k.put(c, x, g + 5, 8, LAMP)
    k.scatter_plants(c, 1, 1, 69, 55, rng, .13, None, g + 1)
    wash(c, rng, .35)
    return c
