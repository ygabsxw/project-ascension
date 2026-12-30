"""Nexus Technologies: fundição de automação e drones, com pórticos externos, torre de dados e pousos em árvore."""
from structures_p19.terra_util import *

CONC, DARK, STEEL, YEL, TRIM = ("minecraft:gray_concrete", "minecraft:gray_concrete", "immersiveengineering:sheetmetal_steel",
                                "immersiveengineering:sheetmetal_colored_yellow", "minecraft:polished_andesite")
GLASS, BARS, PLATE = "minecraft:gray_stained_glass", "minecraft:iron_bars", "oritech:machine_plating_block"
HALLWALL = "minecraft:light_gray_concrete"
FLAT = S("industrialforegoing:conveyor", facing="east", type="flat", waterlogged=False)
LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False)
STRIP = S("simplylight:illuminant_panel", facing="down")

NEXUS_LOOT = {
    "p19_nexus_line": table((3, [("iron_ingot", 4), ("copper_ingot", 3), ("redstone", 3), ("create:andesite_alloy", 3), ("create:cogwheel", 2)]),
                            (2, [("create:electron_tube", 3), ("create:brass_ingot", 2), ("create:precision_mechanism", 1), ("create:iron_sheet", 3)])),
    "p19_nexus_data": table((2, [("quartz", 3), ("redstone", 3), ("paper", 3), ("computercraft:disk", 2)]),
                            (2, [("ae2:certus_quartz_crystal", 3), ("ae2:logic_processor", 2), ("ae2:calculation_processor", 1), ("ae2:cell_component_1k", 1)])),
    "p19_nexus_crew": table((2, [("bread", 3), ("clock", 1), ("paper", 3), ("leather", 2), ("lantern", 2)]), (1, [("create:wrench", 1), ("compass", 2), ("spyglass", 1)]))}


def drone(c, x, y, z, body="create:industrial_iron_block", cargo=False):
    """Quadricóptero pousado, 3 × 3: corpo, quatro braços e rotores."""
    k.put(c, x, y, z, body)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx and dz:
                k.put(c, x + dx, y, z + dz, S("minecraft:iron_trapdoor", facing="north" if dz > 0 else "south", half="top", open=False, powered=False, waterlogged=False))
            elif dx or dz:
                k.put(c, x + dx, y, z + dz, BARS)
    k.put(c, x, y + 1, z, k.slab("minecraft:polished_deepslate_slab"))
    if cargo:
        k.put(c, x, y - 1, z, cargo)


def pad(c, cx, y, cz, r, base, park=True, port=True):
    """Pouso octogonal sobre árvore de aço: tronco, oito ramos, aro amarelo e guarda-corpo aberto em um lado."""
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            m = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * .72)
            if m <= r + .1:
                rim = m > r - .75
                ringed = 1.6 < math.hypot(dx, dz) < 2.7
                k.put(c, cx + dx, y, cz + dz, YEL if rim else "minecraft:yellow_concrete" if ringed else CONC)
                if rim:
                    k.put(c, cx + dx, y - 1, cz + dz, STEEL)
    if base is not None:
        k.fill(c, cx - 1, base, cz, cx + 1, y - 5, cz, STEEL)
        k.fill(c, cx, base, cz - 1, cx, y - 5, cz + 1, STEEL)
        k.fill(c, cx, y - 5, cz, cx, y - 1, cz, STEEL)
        for i in range(8):
            a = i * math.tau / 8
            line(c, (cx, y - 5, cz), (cx + round(math.cos(a) * (r - 1)), y - 1, cz + round(math.sin(a) * (r - 1))), YEL if i % 2 == 0 else STEEL)
    if port:
        eq(c, cx, y + 1, cz, "oritech:drone_port_block")


@natural("p19_nexus_automation_foundry", title="Fundição de automação Nexus", category="fabrica", function="Montagem de drones em linha automática, com almoxarifado digital",
         era=5, organization="Nexus Technologies", biomes=["minecraft:plains", "minecraft:meadow", "minecraft:forest", "minecraft:sunflower_plains", "biomesoplenty:grassland",
                                                           "biomesoplenty:pasture", "regions_unexplored:prairie", "regions_unexplored:grassland"],
         placement=place("land", 4, 60, 1, 60), loot=NEXUS_LOOT, validation="pendente",
         floors=[("Linhas de montagem e recepção", 4, 11, 8), ("Almoxarifado digital", 12, 19, 16), ("Controle de voo", 20, 27, 24), ("Pouso da cobertura", 28, 33, 30)],
         manual=["As duas linhas correm de oeste para leste. Ligue energia e rotação máquina por máquina, da prensa ao braço.",
                 "O almoxarifado tem uma rede AE2 e uma Refined Storage separadas, sem discos e sem energia.",
                 "O porto de drones exige a montagem do multibloco do Oritech. Os drones parados são cenário."],
         recovery="Máquinas, unidades de disco, portos e computadores saem com picareta ou chave, vazios. A estrutura amarela é só aço.")
def automation_foundry():
    rng = random.Random(2005)
    c = canvas(61, 36, 57)
    g = 4
    ground(c, g, "minecraft:grass_block", seed=205, margin=7, patch=("minecraft:coarse_dirt", .8))
    for x in range(61):                          # precise paving, one straight joint each six blocks
        for z in range(57):
            if not k.get(c, x, g, z).startswith("minecraft:"):
                continue
            n = noise(31, x, z, 4)
            if 3 + n * 3 < x < 58 - n * 3 and 31 <= z < 50 - n * 3 or 9 <= x <= 20 and z >= 31:
                k.put(c, x, g, z, TRIM if x % 6 == 0 or z % 6 == 0 else "immersiveengineering:concrete" if n < .8 else "minecraft:gravel")

    # --- production hall: low aisles, high nave, V roof hung from slanted yellow portals
    x1, x2, za, zb, zc, zd, mid = 6, 41, 8, 12, 26, 30, 19
    k.fill(c, x1 - 1, g, za - 1, x2 + 1, g, zd + 1, TRIM)
    k.fill(c, x1 + 1, g, za + 1, x2 - 1, g, zd - 1, "minecraft:polished_andesite")
    k.walls(c, x1, g + 1, za, x2, g + 7, zd, HALLWALL)
    k.fill(c, x1 + 1, g + 1, za + 1, x2 - 1, g + 16, zd - 1, AIR)
    for x in range(x1, x2 + 1):
        frame = (x - x1) % 7 == 0
        for z in (za, zd):                       # aisle fronts: ribs, ribbon glazing in deep reveals
            i = (x - x1) % 7
            if not frame:
                k.put(c, x, g + 1, z, TRIM)
                if i in (2, 3, 4, 5):
                    k.fill(c, x, g + 3, z, x, g + 5, z, "minecraft:gray_stained_glass_pane")
                k.put(c, x, g + 7, z, YEL if i in (2, 3, 4, 5) else HALLWALL)
        for z in range(za - 1, zd + 2):          # aisle roofs
            if z <= zb or z >= zc:
                k.put(c, x, g + 8, z, CONC if za <= z <= zd else k.slab("minecraft:polished_andesite_slab", "bottom"))
        for z in (zb, zc):                       # clerestory
            for v in range(9, 16):
                k.put(c, x, g + v, z, STEEL if frame or v == 9 else GLASS if v < 15 else CONC)
            if frame:
                k.fill(c, x, g + 1, z, x, g + 8, z, STEEL)
    for x in (x1, x2):                           # gables: vertical ribs, tall slot in the middle
        for z in range(zb, zc + 1):
            top = g + 12 + abs(z - mid) // 2
            for v in range(g + 8, top + 1):
                k.put(c, x, v, z, GLASS if abs(z - mid) in (0, 1, 3, 4) and v < top else STEEL if abs(z - mid) in (2, 5) else CONC)
    for x in range(x1 - 2, x2 + 3):              # V roof, valley gutter in the middle
        for z in range(zb - 3, zc + 4):
            d = abs(z - mid)
            h = g + 13 + d // 2
            rib = (x - x1) % 7 == 0
            k.put(c, x, h, z, YEL if rib and d % 2 else CONC if d % 2 else k.slab("minecraft:polished_andesite_slab", "bottom") if not rib else CONC)
            if d == 0:
                k.put(c, x, h, z, STEEL)
    for i, x in enumerate(range(x1, x2 + 1, 7)): # portals
        for s, z0, z1 in ((-1, 4, 10), (1, 34, 28)):
            line(c, (x, g + 1, z0), (x, g + 20, z1), YEL)
            line(c, (x, g + 1, z0 + (1 if s < 0 else -1)), (x, g + 20, z1 + (1 if s < 0 else -1)), YEL)
            k.fill(c, x - 1, g, z0 - 1, x + 1, g + 1, z0 + 1, "immersiveengineering:concrete_reinforced", )
        k.fill(c, x, g + 20, 10, x, g + 21, 28, YEL)
        for z in (14, 19, 24):
            top = g + 13 + abs(z - mid) // 2
            k.fill(c, x, top + 1, z, x, g + 19, z, S("minecraft:chain", axis="y", waterlogged=False))
    for z in (14, 24):                           # purlins between the portals
        k.fill(c, x1, g + 21, z, x2, g + 21, z, STEEL)
    for x, z in ((10, 9), (24, 9), (31, 28), (17, 28)):
        k.fill(c, x, g + 9, z, x + 2, g + 9, z + 1, "factory_blocks:metalbox")
        k.fill(c, x, g + 10, z, x + 1, g + 10, z + 1, "factory_blocks:fan")
    # West gate, one leaf slid half open; docks on the south aisle.
    k.fill(c, x1, g + 1, 15, x1, g + 6, 23, AIR)
    k.fill(c, x1, g + 7, 14, x1, g + 7, 24, "tfmg:yellow_caution_block")
    for z in range(15, 19):
        k.fill(c, x1 + 1, g + 1, z, x1 + 1, g + 6, z, PLATE if z % 2 else YEL)
    for z in (14, 24):
        k.fill(c, x1, g + 1, z, x1, g + 7, z, STEEL)
    for x in (9, 16):
        k.fill(c, x, g + 1, zd, x + 3, g + 4, zd, AIR)
        k.fill(c, x - 1, g + 1, zd, x - 1, g + 5, zd, STEEL)
        k.fill(c, x + 4, g + 1, zd, x + 4, g + 5, zd, STEEL)
        k.fill(c, x - 1, g + 5, zd, x + 4, g + 5, zd, "tfmg:yellow_caution_block")
        k.fill(c, x - 1, g + 6, zd + 1, x + 4, g + 6, zd + 2, k.slab("immersiveengineering:slab_sheetmetal_colored_yellow", "top"))
        k.fill(c, x, g + 4, zd, x + 3, g + 4, zd, "minecraft:light_gray_stained_glass_pane" if x == 16 else AIR)
    k.fill(c, 16, g + 1, zd, 19, g + 3, zd, "createdeco:industrial_iron_sheet_metal")
    # Floor lanes: yellow edges of the walk, hatch at the robots.
    for z in (17, 21):
        k.fill(c, x1 + 1, g, z, x2 - 1, g, z, "minecraft:yellow_concrete")
    k.fill(c, x1 + 1, g, 18, x2 - 1, g, 20, "minecraft:light_gray_concrete")

    # Line A (north): sheet, press, etch, fit. Line B (south): frame, rotors, test, pack.
    for z, stations in ((15, "A"), (23, "B")):
        k.fill(c, 9, g + 1, z, 38, g + 1, z, FLAT)
        for x in range(9, 39, 7):
            k.put(c, x, g + 1, z, "create:brass_casing")
    for x in (12, 13):                           # presses on brass frames, over depots
        k.put(c, x, g + 1, 15, st("create:depot"))
        eq(c, x, g + 3, 15, "create:mechanical_press", facing="south")
    k.fill(c, 11, g + 1, 14, 11, g + 3, 14, "create:brass_casing")
    k.fill(c, 14, g + 1, 14, 14, g + 3, 14, "create:brass_casing")
    k.fill(c, 11, g + 3, 15, 14, g + 3, 15, "create:brass_casing", keep=True)
    k.fill(c, 11, g + 4, 14, 14, g + 4, 15, "create:brass_casing")
    for x in (18, 19, 20):                       # deployers hang from a rack
        k.put(c, x, g + 1, 15, st("create:depot"))
        eq(c, x, g + 3, 15, "create:deployer", facing="down", axis_along_first=True)
    k.fill(c, 17, g + 4, 15, 21, g + 4, 15, "create:andesite_casing")
    for x in (17, 21):
        k.fill(c, x, g + 1, 14, x, g + 4, 14, "create:andesite_casing")
        k.put(c, x, g + 4, 15, "create:andesite_casing")
    for x in (25, 28, 33, 36):
        eq(c, x, g + 1, 14, "create:mechanical_arm", ceiling=False)
    k.put(c, 26, g + 1, 15, st("create:depot"))
    k.put(c, 34, g + 1, 15, st("create:depot"))
    k.put(c, 26, g + 2, 15, k.slab("minecraft:polished_deepslate_slab"))
    for x, b in ((11, "oritech:foundry_block"), (17, "oritech:pulverizer_block"), (32, "oritech:assembler_block"), (36, "oritech:charger_block")):
        eq(c, x, g + 1, 24, b)
        k.put(c, x + 1, g + 1, 24, "oritech:machine_core_1")
        k.put(c, x + 1, g + 2, 24, st("oritech:machine_extender", addon_used=False))
    for dx in range(3):                          # crafter wall closes line B, seen from the walk
        for dy in range(3):
            eq(c, 22 + dx, g + 2 + dy, 24, "create:mechanical_crafter", facing="north", pointing="right" if dx < 2 else "down")
    k.fill(c, 22, g + 1, 24, 24, g + 1, 24, "create:brass_casing")
    k.fill(c, 22, g + 5, 24, 24, g + 5, 24, "create:brass_casing")
    for x in (28, 29):
        eq(c, x, g + 3, 23, "oritech:laser_arm_block")
        k.put(c, x, g + 4, 23, "oritech:machine_core_1")
    k.fill(c, 27, g + 4, 23, 30, g + 4, 24, "oritech:machine_core_1", keep=True)
    for x in (27, 30):
        k.fill(c, x, g + 1, 24, x, g + 4, 24, YEL)
    drone(c, 36, g + 2, 23)
    k.fill(c, 35, g + 1, 22, 37, g + 1, 22, k.slab("minecraft:polished_andesite_slab"))
    # Bridge crane: rails on the nave columns, one yellow girder with a hook.
    for z in (13, 25):
        k.fill(c, x1 + 1, g + 9, z, x2 - 1, g + 9, z, STEEL)
    for x in (23, 25):
        k.fill(c, x, g + 9, 13, x, g + 9, 25, YEL)
    k.fill(c, 23, g + 9, 18, 25, g + 9, 19, "create:industrial_iron_block")
    k.fill(c, 24, g + 7, 19, 24, g + 8, 19, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, 24, g + 6, 19, "create:industrial_iron_block")
    for x in range(x1 + 3, x2, 7):
        for z in (16, 22):
            top = g + 13 + abs(z - mid) // 2
            k.put(c, x, top - 1, z, LAMP)
    # North aisle: raw stock, two rooms, battery bay.
    for x in range(8, 19):
        if x % 3:
            for v in (1, 2, 3):
                k.put(c, x, g + v, 9, st("functionalstorage:oak_1", facing="south", subfacing="south", locked=False) if v < 3 else st("create:item_vault", axis="x", large=False))
        else:
            k.fill(c, x, g + 1, 9, x, g + 4, 9, STEEL)
    k.fill(c, 8, g + 4, 9, 18, g + 4, 9, k.slab("minecraft:polished_andesite_slab"))
    k.walls(c, 20, g + 1, 9, 34, g + 7, 12, HALLWALL)
    k.fill(c, 21, g + 1, 9, 26, g + 7, 11, AIR)
    k.fill(c, 28, g + 1, 9, 33, g + 7, 11, AIR)
    for x in (22, 23, 24, 30, 31, 32):
        k.fill(c, x, g + 3, 8, x, g + 5, 8, "minecraft:gray_stained_glass_pane")
        k.fill(c, x, g + 2, 12, x, g + 4, 12, GLASS)
    person_door(c, 26, g + 1, 12, "mcwdoors:metal_windowed_door", "north")
    person_door(c, 28, g + 1, 12, "mcwdoors:metal_windowed_door", "north")
    room(c, 21, 9, 26, 11, g + 1, 5, "workshop", None, [(26, 12)], 6, "dark_oak", "yellow", loot="p19_nexus_line")
    room(c, 28, 9, 33, 11, g + 1, 5, "locker", None, [(28, 12)], 7, "dark_oak", "yellow", loot="p19_nexus_crew")
    k.fill(c, 21, g + 6, 9, 33, g + 6, 11, CONC, keep=True)
    for x in (23, 31):
        k.put(c, x, g + 5, 10, STRIP)
    for x in range(36, 41):
        k.fill(c, x, g + 1, 9, x, g + 2, 9, S("ae2:dense_energy_cell", fullness=0) if x % 2 else "oritech:machine_core_1")
    k.fill(c, 36, g + 3, 9, 40, g + 3, 9, k.slab("minecraft:polished_andesite_slab"))
    # South aisle: docks inside, packing tables, drone on a bench.
    for x, z in ((9, 27), (12, 27), (16, 27)):
        k.crate_stack(c, x, g + 1, z, rng, 2)
    chest(c, 14, g + 1, 29, "p19_nexus_line", "north")
    for x in (24, 30, 36):
        k.fill(c, x, g + 1, 29, x + 3, g + 1, 29, k.slab("minecraft:polished_andesite_slab", "top"))
        k.put(c, x, g + 1, 29, STEEL), k.put(c, x + 3, g + 1, 29, STEEL)
        k.put(c, x + 1, g + 2, 29, S("minecraft:iron_trapdoor", facing="south", half="bottom", open=False, powered=False, waterlogged=False))
        k.put(c, x + 2, g + 2, 29, "create:industrial_iron_block" if x == 24 else k.slab("minecraft:polished_deepslate_slab"))
    eq(c, 33, g + 2, 29, "computercraft:computer_advanced", facing="north", state="off")
    eq(c, 24, g + 2, 29, "computercraft:turtle_normal", facing="north")

    # --- data tower: round, three high floors, helical stair in the middle
    cx, cz, r = 50, 19, 7
    for y in range(g - 1, g + 25):
        disc(c, cx, y, cz, r - 1, AIR if y > g else TRIM)
        level = (y - g) % 8
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                d = math.hypot(dx, dz)
                if r - .65 < d <= r + .35:
                    ang = (math.atan2(dz, dx) / math.tau * 16) % 1
                    rib = min(ang, 1 - ang) < .17
                    k.put(c, cx + dx, y, cz + dz, STEEL if rib else CONC if level in (0, 1) or y < g + 2 else "minecraft:light_gray_concrete" if level == 7 else "minecraft:light_gray_stained_glass")
        if level == 0 and y > g:
            disc(c, cx, y, cz, r - 1, TRIM)
            disc(c, cx, y, cz, r + 1, YEL, r + .4)
    disc(c, cx, g + 24, cz, r + 2, CONC)
    disc(c, cx, g + 23, cz, r + 1, STEEL, r + .4)
    pad(c, cx, g + 24, cz, r + 2, None, port=False)
    for y in range(g + 1, g + 25):
        k.fill(c, cx - 1, y, cz - 1, cx + 1, y, cz + 1, AIR)
    spiral(c, cx, cz, g, g + 24, "minecraft:polished_andesite_stairs", STEEL, TRIM)
    k.put(c, cx, g + 26, cz, k.slab("minecraft:polished_andesite_slab"))
    for lv in (8, 16):                           # rail around the stair hole
        for dx in (-2, 2):
            for dz in range(-2, 3):
                if not (dx == -2 and dz == 0):
                    k.put(c, cx + dx, g + lv + 1, cz + dz, BARS)
        for dx in (-1, 0, 1):
            for dz in (-2, 2):
                k.put(c, cx + dx, g + lv + 1, cz + dz, BARS)
        k.protect(c, *[(cx - 2 - i, g + lv + v, cz) for i in range(2) for v in (1, 2, 3)])
    for dx, dz in [(2, i) for i in range(-2, 3)] + [(i, j) for i in (-1, 0, 1) for j in (-2, 2)] + [(-2, -2), (-2, -1), (-2, 1), (-2, 2)]:
        k.put(c, cx + dx, g + 25, cz + dz, BARS)
    # Link to the hall and street door south.
    k.fill(c, x2, g, 18, 43, g, 20, TRIM)
    k.fill(c, x2, g + 1, 17, 43, g + 5, 21, CONC)
    k.fill(c, x2 - 1, g + 1, 18, 44, g + 4, 20, AIR)
    k.fill(c, x2 + 1, g + 3, 17, x2 + 1, g + 3, 21, GLASS, keep=True)
    k.fill(c, cx - 1, g + 1, cz + r, cx + 1, g + 4, cz + r, AIR)
    k.fill(c, cx - 1, g + 4, cz + r, cx + 1, g + 4, cz + r, YEL)
    k.fill(c, cx - 1, g + 3, cz + r, cx + 1, g + 3, cz + r, "minecraft:gray_stained_glass_pane")
    k.fill(c, cx - 1, g + 1, cz + r, cx - 1, g + 2, cz + r, STEEL)
    wide_door(c, cx, g + 1, cz + r, "mcwdoors:metal_windowed_door", "north", 1, 0)
    k.fill(c, cx - 2, g + 5, cz + r, cx + 3, g + 5, cz + r + 2, k.slab("immersiveengineering:slab_sheetmetal_colored_yellow", "top"))
    k.fill(c, cx - 2, g, cz + r, cx + 3, g, cz + r + 5, TRIM)
    # Ground: reception ring.
    for dx in (-2, -1, 0, 1, 2):
        k.put(c, cx + dx, g + 1, cz - 4, st("mcwfurnitures:dark_oak_modern_desk", facing="north", connection="single"))
    eq(c, cx, g + 2, cz - 4, "computercraft:computer_normal", facing="north", state="off")
    k.put(c, cx, g + 1, cz - 5, st("refurbished_furniture:dark_oak_chair", facing="south", tucked=False))
    k.put(c, cx + 2, g + 2, cz - 4, "minecraft:potted_fern")
    for dz in (-2, 0, 2):
        k.put(c, cx + 6, g + 1, cz + dz, st("another_furniture:yellow_sofa", facing="west", type="single"))
    k.put(c, cx + 6, g + 1, cz - 1, "minecraft:potted_bamboo"), k.put(c, cx + 6, g + 1, cz + 1, k.slab("minecraft:polished_andesite_slab", "top"))
    chest(c, cx + 4, g + 1, cz + 4, "p19_nexus_crew", "west")
    # First floor: AE2 on the east wall, Refined Storage on the north, craft row on the south.
    y = g + 9
    for dz in range(-3, 4):
        for v in range(3):
            if dz in (-3, 3) or v == 2:
                k.put(c, cx + 6 if abs(dz) < 3 else cx + 5, y + v, cz + dz, "ae2:sky_stone_block" if v < 2 else "ae2:smooth_sky_stone_block")
            elif dz == 0:
                eq(c, cx + 6, y + v, cz, "ae2:controller", state="offline", type="block")
            else:
                eq(c, cx + 6, y + v, cz + dz, "ae2:drive", facing="west", spin=0)
    for dx in range(-3, 4):
        for v in range(3):
            zz = cz - 6 if abs(dx) < 3 else cz - 5
            if abs(dx) == 3 or v == 2:
                k.put(c, cx + dx, y + v, zz, "refinedstorage:machine_casing")
            elif dx == 0:
                eq(c, cx, y + v, zz, "refinedstorage:controller", energy_type="off") if v == 0 else eq(c, cx, y + v, zz, "refinedstorage:grid", direction="south")
            else:
                eq(c, cx + dx, y + v, zz, "refinedstorage:disk_drive")
    for dx, b, p in ((-2, "ae2:crafting_unit", {}), (-1, "ae2:molecular_assembler", {}), (0, "ae2:pattern_provider", {"push_direction": "all"}), (1, "ae2:molecular_assembler", {}), (2, "ae2:crafting_unit", {})):
        eq(c, cx + dx, y, cz + 6, b, **p)
        k.put(c, cx + dx, y + 1, cz + 6, k.slab("minecraft:polished_andesite_slab"))
    eq(c, cx + 4, y, cz + 4, "ae2:energy_acceptor")
    eq(c, cx + 4, y + 1, cz + 4, "ae2:inscriber", facing="west", spin=0)
    chest(c, cx - 4, y, cz + 4, "p19_nexus_data", "east")
    k.put(c, cx - 4, y, cz - 4, "refinedstorage:machine_casing")
    eq(c, cx - 4, y + 1, cz - 4, "refinedstorage:crafting_grid", direction="south")
    # Second floor: flight control, desks follow the glass; balcony door to the pads.
    y = g + 17
    for dx, dz, f in ((6, -2, "west"), (6, -1, "west"), (6, 0, "west"), (6, 1, "west"), (6, 2, "west"), (-1, -6, "south"), (0, -6, "south"), (1, -6, "south"), (4, -4, "west")):
        k.put(c, cx + dx, y, cz + dz, st("mcwfurnitures:dark_oak_modern_desk", facing="east" if f == "west" else "north", connection="single"))
    for dx, dz, f in ((6, -1, "west"), (6, 1, "west"), (0, -6, "south")):
        eq(c, cx + dx, y + 1, cz + dz, "computercraft:monitor_advanced", facing=f, orientation="north", state=states()["computercraft:monitor_advanced"]["state"][-1])
    eq(c, cx + 6, y + 1, cz, "computercraft:computer_advanced", facing="west", state="off")
    for dx, dz, f in ((5, -1, "east"), (5, 1, "east"), (0, -5, "north")):
        k.put(c, cx + dx, y, cz + dz, st("refurbished_furniture:dark_oak_chair", facing=f, tucked=False))
    eq(c, cx - 4, y, cz - 4, "ae2:wireless_access_point", state="off", facing="up") if "state" in states()["ae2:wireless_access_point"] else None
    chest(c, cx - 4, y, cz + 4, "p19_nexus_data", "east")
    for lv in (7, 15, 23):
        for i in range(8):
            a = i * math.tau / 8 + .39
            k.put(c, cx + round(math.cos(a) * 4.2), g + lv, cz + round(math.sin(a) * 4.2), STRIP)
    disc(c, cx, g + 25, cz, r + 1.6, BARS, r + 1.1, keep=True)
    for dx, dz in ((-6, -4), (-6, 4), (5, -5), (5, 5)):
        k.put(c, cx + dx, g + 25, cz + dz, S("minecraft:lantern", hanging=False, waterlogged=False))
    drone(c, cx + 5, g + 25, cz)
    mast(c, cx, g + 25, g + 30, cz - 7)

    # --- drone pads: two trees in the yard, bridges at two heights
    p1, p2 = (50, 38, g + 16, 5), (36, 42, g + 12, 5)
    for px, pz, py, pr in (p1, p2):
        pad(c, px, py, pz, pr, g + 1)
    k.fill(c, cx, g + 17, cz + r, cx, g + 18, cz + r, AIR)
    k.door(c, cx, g + 17, cz + r, "mcwdoors:metal_windowed_door", "north")
    k.protect(c, (cx, g + 17, cz + r - 1), (cx, g + 18, cz + r - 1))
    walkway(c, cx - 1, g + 16, cz + r + 1, cx + 1, 33, "immersiveengineering:steel_scaffolding_grate_top", BARS)
    k.fill(c, cx, g + 17, cz + r + 1, cx, g + 18, 34, AIR)
    walkway(c, 40, g + 12, 39, 40, 41, CONC)
    for i in range(4):                           # stair from the tall pad to the low one
        for z in (38, 39):
            k.put(c, 44 - i, g + 15 - i + 1, z, k.stair("minecraft:polished_andesite_stairs", "east"))
            k.fill(c, 44 - i, g + 17 - i, z, 44 - i, g + 20 - i, z, AIR)
        for z in (37, 40):
            k.put(c, 44 - i, g + 16 - i, z, STEEL)
            k.put(c, 44 - i, g + 17 - i, z, BARS)
    k.fill(c, 39, g + 12, 38, 41, g + 12, 40, CONC, keep=True)
    for (px, pz, py, pr) in (p1, p2):            # rail with gaps at bridge and stair
        for dx in range(-pr, pr + 1):
            for dz in range(-pr, pr + 1):
                m = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * .72)
                X, Z = px + dx, pz + dz
                if pr - .75 < m <= pr + .1 and not (abs(X - cx) <= 1 and Z < 35) and not (38 <= Z <= 40 and 38 < X < 47):
                    k.put(c, X, py + 1, Z, BARS, keep=True)
    drone(c, p2[0] - 2, p2[2] + 1, p2[1] + 2)
    drone(c, p1[0] + 2, p1[2] + 1, p1[1] + 2)
    k.put(c, p2[0], g + 1, p2[1] + 2, BARREL)

    # --- yard: test cage, truck at the open dock, containers, chargers
    a1, b1, a2, b2, top = 22, 38, 29, 47, g + 9
    k.fill(c, a1, g, b1, a2, g, b2, CONC)
    for x in range(a1, a2 + 1):
        for z in range(b1, b2 + 1):
            edge = x in (a1, a2) or z in (b1, b2)
            corner = x in (a1, a2) and z in (b1, b2)
            if edge:
                k.fill(c, x, g + 1, z, x, top, z, YEL if corner else BARS)
            if edge or (x - a1) % 3 == 0 or (z - b1) % 3 == 0:
                k.put(c, x, top, z, YEL if edge else BARS)
    k.fill(c, 25, g + 1, b1, 26, g + 3, b1, AIR)
    disc(c, 25, g, 43, 2, "minecraft:yellow_concrete", 1.3)
    k.put(c, 25, g + 1, 43, k.slab("minecraft:polished_andesite_slab", "top"))
    k.put(c, 25, g + 2, 43, "create:industrial_iron_block")
    drone(c, 25, g + 3, 43)
    k.truck(c, 11, g, 38, "south", "yellow", rng, "createdeco:gray_shipping_container")
    shipping(c, 4, g + 1, 38, "z", "gray", 2)
    shipping(c, 15, g + 1, 41, "z", "yellow", 2)
    for x in (32, 41, 56):
        k.street_lamp(c, x, g, 34, lit=False)
    for x in range(20, 25):
        k.put(c, x, g + 1, 52, k.leaves("minecraft:spruce_leaves")) if k.get(c, x, g, 52) == "minecraft:grass_block" else None
    for x, z in ((46, 50), (55, 48), (4, 52), (57, 6)):
        k.tree(c, x, g + 1, z, "birch", rng)
    k.scatter_plants(c, 1, 1, 59, 55, rng, .12, None, g + 1)
    wash(c, rng, .15)
    tidy(c)
    return c
