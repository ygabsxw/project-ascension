"""Siderúrgica da Ascension Industries: alto-forno, coqueria, laminação e pátio de sucata."""
from structures_p19.cidade_kit import *

G = 6
FB, FBR = "immersiveengineering:blastbrick", "immersiveengineering:blastbrick_reinforced"
COKE = "immersiveengineering:cokebrick"
RUST, RUSTP = "factory_blocks:rust", "factory_blocks:rust_plates"
HULL = "createdeco:industrial_iron_hull"
SHEET = "createdeco:industrial_iron_sheet_metal"
YEL = "immersiveengineering:sheetmetal_colored_yellow"
SLABS = "immersiveengineering:slab_sheetmetal_steel"
SLABI = "immersiveengineering:slab_sheetmetal_iron"
WIN = "create:industrial_iron_window_pane"
BR, CLK = "minecraft:bricks", "immersiveengineering:clinker_brick"
COAL = ["minecraft:coal_block", "minecraft:black_concrete_powder", "tfmg:coal_coke_block"]
SCRAP = [RUST, RUSTP, "minecraft:iron_block", "factory_blocks:gears", "minecraft:weathered_copper", HULL, RUST]


def furnace(c, x, z):
    """Alto-forno: cadinho, ventaneiras, cuba cônica, goela e tubos de gás até o coletor de pó."""
    disc(c, x, G, z, 9, CONC)
    stack(c, x, z, G + 1, G + 7, 5.4, 5.4, FBR, SHEET, 4, bottom=CONC)
    stack(c, x, z, G + 8, G + 10, 5.8, 6.4, FB)
    stack(c, x, z, G + 11, G + 27, 6.3, 3.6, FB, SHEET, 5)
    stack(c, x, z, G + 28, G + 30, 3.7, 3.7, HULL)
    for i, r in enumerate((3.2, 2.3, 1.3)):
        disc(c, x, G + 31 + i, z, r, STEEL)
    k.fill(c, x - 3, G + 1, z - 3, x + 3, G + 2, z + 3, "minecraft:basalt")
    disc(c, x, G + 9, z, 8.2, RUSTP, 7.4)  # bustle pipe
    for a in range(8):
        u, v = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
        strut(c, (round(x + 8 * u), G + 8, round(z + 8 * v)), (round(x + 6 * u), G + 6, round(z + 6 * v)), HULL)
    for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):  # gas uptakes
        k.fill(c, x + a, G + 29, z + b, x + a, G + 35, z + b, RUSTP)
        strut(c, (x + a, G + 35, z + b), (x, G + 37, z), RUSTP)
    k.fill(c, x, G + 33, z, x, G + 38, z, RUSTP)
    # Tap hole and its frame.
    k.fill(c, x - 1, G + 2, z + 5, x + 1, G + 4, z + 6, SHEET)
    k.put(c, x, G + 3, z + 6, "minecraft:basalt")
    k.put(c, x, G + 2, z + 6, AIR)


def catcher(c, x, z, top):
    """Coletor de pó com cone de descarga, sobre pernas."""
    stack(c, x, z, G + 11, G + 19, 3.4, 3.4, RUSTP, SHEET, 4)
    for i, r in enumerate((3, 2.2, 1.4, .7)):
        disc(c, x, G + 10 - i, z, r, RUST)
        disc(c, x, G + 20 + i, z, r, RUST)
    for a, b in ((3, 3), (-3, 3), (3, -3), (-3, -3)):
        k.fill(c, x + a, G + 1, z + b, x + a, G + 12, z + b, STEELSCAF)
    k.fill(c, x - 1, G + 1, z - 1, x + 1, G + 3, z + 1, SHEET)
    for d in (0, 1):
        strut(c, (26, G + 38 - d, z), (x, G + 23, z), RUSTP)
        strut(c, (26, G + 38 - d, z + 1), (x, G + 23, z + 1), RUSTP)


def stove(c, x, z, h):
    """Regenerador de ar quente com cúpula."""
    disc(c, x, G, z, 4.6, CONC)
    stack(c, x, z, G + 1, G + h, 3.4, 3.4, IRON, RUST, 6)
    dome(c, x, G + h, z, 3.4, 3, IRON, None, inside=None)
    k.fill(c, x, G + h + 3, z, x, G + h + 4, z, HULL)
    k.fill(c, x - 1, G + 2, z + 3, x + 1, G + 4, z + 3, FB)
    k.fill(c, x, G + 7, z + 4, x, G + 7, z + 5, RUSTP)
    ladder(c, x + 4, G + 1, G + h, z, "east")


def coke_battery(c, x1, x2, z1, z2):
    """Bateria de fornos: portas estreitas, montantes de aço, carro de carga no teto."""
    k.fill(c, x1, G, z1 - 3, x2, G, z2 + 4, CONC)
    k.fill(c, x1, G + 1, z1, x2, G + 7, z2, COKE)
    k.fill(c, x1, G + 8, z1, x2, G + 8, z2, CLK)
    for i, x in enumerate(range(x1 + 2, x2 - 1, 3)):
        for z, dz, f in ((z1, -1, "north"), (z2, 1, "south")):
            k.fill(c, x, G + 2, z, x, G + 6, z, RUSTP if i % 4 else "minecraft:basalt")
            if i % 5 == 3 and dz > 0:  # doors left open, chamber swept
                k.fill(c, x, G + 2, z - 3, x, G + 5, z, AIR)
            k.fill(c, x + 1, G + 1, z + dz, x + 1, G + 8, z + dz, STEEL)
            k.put(c, x, G + 7, z + dz, k.slab(SLABS, "top"))
            k.put(c, x - 1, G + 7, z + dz, k.slab(SLABS, "top"))
        for z in range(z1 + 2, z2 - 1, 3):
            k.put(c, x, G + 9, z, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
    for z in (z1, z2):
        for x in range(x1, x2 + 1):
            k.put(c, x, G + 9, z, GUARD)
    for z in (z1 + 1, z2 - 1):
        k.fill(c, x1, G + 9, z, x2, G + 9, z, S("minecraft:rail", shape="east_west", waterlogged=False))
    # Larry car over the ovens.
    a = x1 + 15
    k.fill(c, a, G + 10, z1 + 1, a + 4, G + 10, z2 - 1, STEEL)
    for x in (a, a + 3):
        k.fill(c, x, G + 11, z1 + 2, x + 1, G + 13, z1 + 3, YEL)
        k.fill(c, x, G + 11, z2 - 3, x + 1, G + 13, z2 - 2, YEL)
    k.fill(c, a, G + 11, z1 + 4, a + 4, G + 11, z2 - 4, STEELSCAF)
    # Gas main on brackets.
    k.fill(c, x1, G + 11, z1 - 2, x2, G + 11, z1 - 2, RUSTP)
    k.fill(c, x1, G + 12, z1 - 2, x2, G + 12, z1 - 2, RUSTP)
    for x in range(x1 + 3, x2, 6):
        k.fill(c, x, G + 1, z1 - 2, x, G + 10, z1 - 2, STEELSCAF)
        k.fill(c, x, G + 9, z1 - 1, x, G + 9, z1 - 1, STEELSCAF)
    for y in (11, 12):
        k.fill(c, x2 + 1, G + y, z1 - 2, x2 + 1, G + y, z1 - 2, RUSTP)
    k.fill(c, x2 + 1, G + 1, z1 - 2, x2 + 1, G + 10, z1 - 2, RUSTP)
    k.fill(c, x1 - 2, G + 11, z1 - 2, x1 - 1, G + 12, z1 - 2, RUSTP)
    k.fill(c, x1 - 2, G + 1, z1 - 2, x1 - 2, G + 10, z1 - 2, RUSTP)
    # Quench car standing on its own track.
    rail_track(c, x1 - 4, z2 + 3, x2 + 6, z2 + 3, G)
    k.fill(c, x2 - 12, G + 2, z2 + 2, x2 - 5, G + 2, z2 + 4, STEEL)
    for x in range(x2 - 12, x2 - 4):
        for z in (z2 + 2, z2 + 4):
            k.put(c, x, G + 3, z, RUST)
        k.put(c, x, G + 3, z2 + 3, "tfmg:coal_coke_block" if x % 3 else "minecraft:gravel")


def coal_tower(c, x1, z1, rng):
    """Silo de carvão de tijolo sobre pórtico, com elevador de correia."""
    x2, z2 = x1 + 8, z1 + 8
    for x in (x1, x1 + 4, x2):
        for z in (z1, z1 + 4, z2):
            if (x, z) != (x1 + 4, z1 + 4):
                k.fill(c, x, G + 1, z, x, G + 9, z, CONC)
    v = Vol(c, rect(x1, z1, x2, z2, 1), G + 9, [6, 6], BR, STEEL, STEEL, corner=CLK, band=CLK)
    v.windows(1, w=1, step=3, sill=2, h=2, glass=WIN, cill="minecraft:brick_stairs", m=2)
    v.pilasters(CLK, 4, y1=G + 10)
    v.outline(v.top, lambda s: k.stair("minecraft:brick_stairs", OPP[s], "top"))
    v.hip("minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", 0, v.top + 1)
    for a in (-1, 1):  # hopper mouths
        k.fill(c, x1 + 4 + a * 2, G + 7, z1 + 4, x1 + 4 + a * 2, G + 8, z1 + 4, HULL)
    heap(c, x1 + 4, z1 + 4, 3, 3, 4, G + 10, COAL[:1] + COAL[2:], rng)


def rolling_mill(c, land, rng):
    """Galpão de laminação com lanternim, ponte rolante, gaiolas em linha e anexo de escritório."""
    x1, z1, x2, z2, H = 54, 22, 90, 41, 12
    def skin(x, y, z):
        if y <= G + 3:
            return BR
        return SHEET if (x + z) % 7 == 0 else RUSTP if noise(5, x + z, y, 3) > .77 else STEEL
    v = Vol(c, rect(x1, z1, x2, z2), G, [H], skin, CONC, AIR, band=None, land=land, base=CONC)
    for x, z in v.inner:
        k.put(c, x, v.top, z, AIR)
    v.pilasters(STEEL, 6, y1=G + 1)
    v.windows(0, sides=("north", "south"), w=4, step=6, sill=6, h=3, glass=WIN, m=2, lintel=SLABS)
    v.outline(G + 4, lambda s: k.stair("minecraft:brick_stairs", OPP[s], "bottom"))
    top = low_roof(c, x1, z1, x2, z2, G + H, "south", SLABI, STEEL, 1, True)
    # Monitor along the ridge.
    k.fill(c, x1 + 3, top - 1, 30, x2 - 3, top, 33, AIR)
    for x in range(x1 + 3, x2 - 2):
        for z in (29, 34):
            k.fill(c, x, top - 1, z, x, top + 1, z, STEEL if x % 5 == 0 else WIN)
        for z in range(28, 36):
            k.put(c, x, top + 2 + (z in (31, 32)), z, k.slab(SLABI))
    for x in (x1 + 3, x2 - 3):
        k.fill(c, x, top - 1, 29, x, top + 1, 34, STEEL)
    for x in range(x1 + 6, x2, 6):  # roof trusses
        k.fill(c, x, G + H, z1 + 1, x, G + H, z2 - 1, STEELSCAF)
        for w in (25, 38):
            k.fill(c, x, G + H, w, x, G + H + 1, w, STEELSCAF)
    # Overhead crane on its rails, hook parked with a chain.
    for z in (z1 + 1, z2 - 1):
        k.fill(c, x1 + 1, G + 9, z, x2 - 1, G + 9, z, STEEL)
    for x in (72, 74):
        k.fill(c, x, G + 10, z1 + 1, x, G + 10, z2 - 1, YEL)
    k.fill(c, 73, G + 10, 33, 73, G + 10, 35, HULL)
    k.fill(c, 73, G + 7, 34, 73, G + 9, 34, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, 73, G + 6, 34, HULL)
    # Gates: east for coils, west for slabs, with one leaf missing.
    for x, w in ((x1, (29, 34)), (x2, (28, 35))):
        k.fill(c, x, G + 1, w[0], x, G + 6, w[1], AIR)
        k.fill(c, x, G + 7, w[0] - 1, x, G + 7, w[1] + 1, YEL)
        k.fill(c, x - (1 if x == x1 else -1), G + 1, w[0] - 4, x - (1 if x == x1 else -1), G + 6, w[0] - 1, RUSTP)
    # Roller table and four stands, all motionless and swept.
    for x in range(x1 + 3, x2 - 7):
        k.put(c, x, G + 1, 31, S("minecraft:stripped_dark_oak_log", axis="z") if x % 2 else STEEL)
        k.put(c, x, G + 1, 32, S("minecraft:stripped_dark_oak_log", axis="z") if x % 2 else STEEL)
        for z in (30, 33):
            k.put(c, x, G + 1, z, STEELSCAF)
    for x in (62, 67, 72, 77):
        for z in (29, 34):
            k.fill(c, x, G + 1, z, x + 1, G + 5, z, "minecraft:green_terracotta" if x != 72 else RUST)
        k.fill(c, x, G + 5, 30, x + 1, G + 5, 33, "minecraft:green_terracotta")
        for y in (2, 4):
            k.fill(c, x, G + y, 30, x, G + y, 33, S("minecraft:polished_basalt", axis="z"))
        k.fill(c, x, G + 1, 36, x + 1, G + 2, 37, "minecraft:cyan_terracotta")  # drive motor
        k.put(c, x, G + 1, 35, HULL)
        k.put(c, x + 1, G + 3, 36, k.slab(SLABS))
    for x in range(57, 61):
        k.put(c, x, G + 2, 31, RUST)
        k.put(c, x, G + 2, 32, RUST)
    # Coils near the east gate and plate stacks by the north wall.
    for x, z in ((85, 24), (85, 26), (82, 24), (82, 26), (79, 24), (86, 38), (83, 38)):
        for q in (0, 1):
            k.put(c, x + q, G + 1, z, S("minecraft:polished_basalt", axis="z"))
            k.put(c, x + q, G + 2, z, S("minecraft:polished_basalt", axis="z"))
    for x in (58, 63, 68):
        for q in range(3):
            k.fill(c, x, G + 1 + q, 24, x + 3, G + 1 + q, 25, k.slab(SLABS) if q == 2 else STEEL)
    lights(c, x1 + 4, 26, x2 - 3, 38, G + H - 1, 6, S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))
    # Pulpit over the line.
    k.fill(c, 66, G + 5, 38, 72, G + 5, 40, STEEL)
    k.fill(c, 66, G + 6, 37, 72, G + 8, 37, "minecraft:glass_pane")
    k.fill(c, 66, G + 5, 37, 72, G + 5, 37, YEL)
    for x in (66, 72):
        k.fill(c, x, G + 1, 37, x, G + 5, 37, STEELSCAF)
        k.fill(c, x, G + 6, 38, x, G + 8, 40, STEEL)
    k.fill(c, 66, G + 9, 37, 72, G + 9, 40, STEEL)
    ladder(c, 65, G + 1, G + 6, 40, "west")
    k.fill(c, 66, G + 1, 40, 66, G + 5, 40, STEEL)
    k.fill(c, 66, G + 6, 40, 66, G + 7, 40, AIR)
    k.fill(c, 65, G + 7, 40, 65, G + 8, 40, AIR)
    for x in (68, 70):
        eq(c, x, G + 6, 38, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, 69, G + 6, 38, "factory_blocks:circuit")
    k.put(c, 69, G + 6, 39, S("refurbished_furniture:spruce_chair", facing="north", tucked=False))
    # Brick office annex on the south side, two floors.
    a = Vol(c, rect(58, 42, 78, 49), G, [4, 4], lambda x, y, z: BR, ["minecraft:polished_andesite", "minecraft:spruce_planks"], "minecraft:smooth_stone", corner=CLK, band=CLK, land=land, base=CONC)
    a.windows(0, ("south", "east", "west"), 2, 4, 1, 2, 3, "minecraft:glass_pane", "minecraft:stone_brick_stairs", "minecraft:stone_brick_slab", skip=lambda x, z: 66 <= x <= 69 and z == 49)
    a.windows(1, ("south", "east", "west"), 2, 4, 1, 2, 3, "minecraft:glass_pane", "minecraft:stone_brick_stairs", "minecraft:stone_brick_slab")
    a.pilasters(CLK, 5, sides=("south",), y1=G + 1)
    a.outline(a.top, lambda s: k.stair("minecraft:stone_brick_stairs", OPP[s], "top"), sides=("south", "east", "west"))
    a.flat("minecraft:brick_wall")
    a.door(68, 49, "south", "mcwdoors:metal_windowed_door", canopy="minecraft:stone_brick_slab")
    I = "minecraft:light_gray_concrete"
    wall(c, 65, 43, 65, 48, G + 1, G + 3, I, [(65, 46)], "mcwdoors:metal_door")
    wall(c, 71, 43, 71, 48, G + 1, G + 3, I, [(71, 46)], "mcwdoors:metal_door")
    wall(c, 66, 45, 66, 45, G + 1, G + 3, I)
    room(c, 59, 43, 64, 48, G + 1, 3, "locker", [(65, 46)], seed=3, light=LAMP, loot="p19_city_steel_office", barrel=True)
    room(c, 72, 43, 77, 48, G + 1, 3, "workshop", [(71, 46)], "spruce", seed=4, light=LAMP)
    k.fill(c, 65, G + 1, 41, 65, G + 1, 41, AIR)
    k.fill(c, 69, G + 1, 42, 69, G + 2, 42, AIR)
    k.fill(c, 69, G + 1, 41, 69, G + 2, 41, AIR)
    k.door(c, 69, G + 1, 42, "mcwdoors:metal_warning_door", "north")
    steps(c, 66, G + 1, 47, "north", 4, "minecraft:stone_brick_stairs", 1, None)
    # A escada cobre a frente de z=46: a porta do vestiário fica em z=48, ao lado da entrada, no lugar de um armário.
    k.fill(c, 65, G + 1, 46, 65, G + 2, 46, I)
    k.fill(c, 64, G + 1, 48, 64, G + 2, 48, AIR)
    k.door(c, 65, G + 1, 48, "mcwdoors:metal_door", "east")
    k.fill(c, 66, G + 5, 43, 66, G + 7, 43, AIR)
    for z in (45, 46, 47):
        k.put(c, 67, G + 5, z, S("minecraft:spruce_fence"))
    k.put(c, 66, G + 5, 48, S("minecraft:spruce_fence"))
    wall(c, 70, 43, 70, 48, G + 5, G + 7, I, [(70, 44)], "mcwdoors:metal_windowed_door")
    room(c, 59, 43, 64, 48, G + 5, 3, "office", [], "spruce", seed=5, light=LAMP)
    room(c, 71, 43, 77, 48, G + 5, 3, "archive", [(70, 44)], "spruce", seed=6, light=LAMP, loot="p19_city_steel_office")


def cast_house(c, land, x, z, rng):
    """Casa de corrida: piso alto, canais de gusa e telhado de duas águas com lanternim."""
    x1, x2, z1, z2 = x - 9, x + 9, z + 9, z + 24
    k.fill(c, x1, G, z + 5, x2, G + 1, z2, CONC)
    k.fill(c, x1, G + 1, z + 9, x2, G + 1, z2, "minecraft:polished_tuff")
    for u in (x1, x2):
        for w in range(z1, z2 + 1, 5):
            k.fill(c, u, G + 2, w, u, G + 12, w, STEEL)
            k.fill(c, u, G + 2, w, u, G + 3, w, YEL)
    top = low_roof(c, x1, z1, x2, z2, G + 12, "east", SLABS, STEEL, 1, True)
    k.fill(c, x - 2, top + 1, z1 + 1, x + 2, top + 1, z2 - 1, k.slab(SLABI, "top"))
    for w in range(z1 + 1, z2, 3):
        for u in (x - 2, x + 2):
            k.put(c, u, top, w, STEELSCAF)
    for w in range(z1, z2 + 1, 5):
        k.fill(c, x1, G + 11, w, x2, G + 11, w, STEELSCAF)
    k.fill(c, x1, G + 8, z1, x1, G + 11, z2, RUSTP, keep=True)
    # Main runner forks into two spouts over the ladle track.
    for w in range(z + 7, z + 19):
        for u in (-1, 0, 1):
            k.put(c, x + u, G + 2, w, FB if u else AIR)
        k.put(c, x, G + 1, w, "minecraft:smooth_basalt")
    for s in (-1, 1):
        for i in range(6):
            a, b = x + s * (1 + i), z + 19 + i
            k.put(c, a, G + 1, b, "minecraft:smooth_basalt")
            k.put(c, a, G + 2, b, AIR)
            k.put(c, a - s, G + 2, b, FB, keep=False)
            k.put(c, a + s, G + 2, b, FB)
            k.put(c, a, G + 1, b - 1, "minecraft:smooth_basalt")
    k.put(c, x, G + 2, z + 19, AIR)
    # Clay gun and drill, tool rack, shovels box.
    k.fill(c, x + 4, G + 2, z + 10, x + 4, G + 3, z + 10, YEL)
    k.fill(c, x + 2, G + 3, z + 9, x + 3, G + 3, z + 9, HULL)
    k.fill(c, x - 6, G + 2, z + 11, x - 6, G + 2, z + 15, FB)
    k.put(c, x - 7, G + 2, z + 11, BARREL)
    k.put(c, x - 7, G + 2, z + 13, "minecraft:smithing_table")
    steps(c, x1 - 2, G + 1, z + 14, "east", 1, "minecraft:stone_brick_stairs", 3)
    k.fill(c, x1 - 1, G + 1, z + 14, x1 - 1, G + 1, z + 16, CONC)
    steps(c, x2 + 1, G + 1, z + 14, "west", 1, "minecraft:stone_brick_stairs", 3)
    for w in (z1, z1 + 5, z1 + 10):
        for u in (x - 5, x + 5):
            k.put(c, u, G + 10, w, LAMP)
    # Torpedo car under the spouts.
    y = G + 1
    for a in (x - 6, x + 6):
        k.fill(c, a - 3, y + 1, z2 + 2, a + 3, y + 1, z2 + 4, STEEL)
        for u, r in ((-3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 0)):
            k.fill(c, a + u, y + 2, z2 + 3 - r, a + u, y + 2 + r, z2 + 3 + r, RUST if a < x else HULL)
        k.put(c, a, y + 3, z2 + 3, "minecraft:basalt")


def skip_hoist(c, x, z):
    """Poço de carga e ponte inclinada até a goela."""
    # Um bloco de fundura: poço mais fundo obrigava a base do molde a descer e abria um fosso no terreno.
    k.fill(c, 2, G - 1, z - 4, 11, G, z + 4, CONC)
    k.fill(c, 3, G, z - 3, 10, G + 6, z + 3, AIR)
    for a in range(3, 11, 3):
        k.fill(c, a, G, z - 3, a + 1, G, z - 3, HULL)
    k.fill(c, 3, G, z + 3, 3, G, z + 3, "minecraft:coal_block")
    for a in (2, 11):
        for b in (z - 4, z + 4):
            k.fill(c, a, G + 1, b, a, G + 7, b, STEELSCAF)
    low_roof(c, 2, z - 4, 11, z + 4, G + 7, "south", SLABS, None, 1, True)
    p, q = (4, G, 0), (x - 3, G + 33, 0)
    for w in (-2, 2):
        for dy in (0, 3):
            strut(c, (p[0], p[1] + dy, z + w), (q[0], q[1] + dy, z + w), STEELSCAF)
    for w in (-1, 0, 1):
        strut(c, (p[0], p[1], z + w), (q[0], q[1], z + w), GRATE)
    n = 9
    for i in range(1, n):
        a, y = round(p[0] + (q[0] - p[0]) * i / n), round(p[1] + (q[1] - p[1]) * i / n)
        k.fill(c, a, y + 3, z - 2, a, y + 3, z + 2, STEELSCAF)
        for w in (-2, 2):
            k.fill(c, a, y, z + w, a, y + 3, z + w, STEELSCAF)
    a, y = round(p[0] + (q[0] - p[0]) * .45), round(p[1] + (q[1] - p[1]) * .45)
    k.fill(c, a - 1, y + 1, z - 1, a + 1, y + 3, z + 1, YEL)
    k.fill(c, a, y + 3, z, a, y + 3, z, "minecraft:coal_block")
    for i, w in ((.5, 12), (.28, 6)):
        a, y = round(p[0] + (q[0] - p[0]) * i), round(p[1] + (q[1] - p[1]) * i)
        for b in (z - 2, z + 2):
            k.fill(c, a, G + 1, b, a, y - 1, b, STEELSCAF)


def scrap_yard(c, land, rng):
    """Baias de concreto, pilhas por tipo e pórtico com eletroímã."""
    x1, x2, z1, z2 = 56, 88, 57, 69
    land.paint(rect(x1, z1, x2, z2, 2), lambda x, z: "minecraft:gravel" if noise(8, x, z, 3) > .5 else "minecraft:coarse_dirt")
    for x in (57, 66, 75, 84):
        y = land.top(x, 69)
        k.fill(c, x, G - 1, 63, x, G + 3, 70, "minecraft:gray_concrete")
        k.fill(c, x, G + 4, 63, x, G + 4, 70, k.slab("minecraft:smooth_stone_slab"))
    for x in range(57, 85):
        k.fill(c, x, G - 1, 70, x, G + 3, 70, "minecraft:gray_concrete" if x % 4 else "minecraft:light_gray_concrete")
    sets = (SCRAP, [RUST, "minecraft:iron_block", HULL, "minecraft:cut_copper"], ["minecraft:weathered_copper", "minecraft:oxidized_cut_copper", "minecraft:copper_block", "minecraft:exposed_copper"])
    for i, x in enumerate((61, 70, 79)):
        heap(c, x, 66, 4, 3, 5 - i % 2, G + 1, sets[i], rng, 1.4)
    k.car(c, 62, G, 60, "east", "light_blue", rng)
    k.car(c, 70, G, 60, "west", "red", rng)
    k.fill(c, 78, G + 1, 59, 80, G + 2, 61, sets[0][0])  # baled scrap
    k.fill(c, 78, G + 3, 60, 79, G + 3, 60, "factory_blocks:gears")
    # Gantry crane on two rails.
    for z in (57, 71):
        k.fill(c, 57, G, z, 87, G, z, CONC)
        k.fill(c, 57, G + 1, z, 87, G + 1, z, S("minecraft:rail", shape="east_west", waterlogged=False))
    for z in (57, 71):
        k.fill(c, 73, G + 1, z, 77, G + 1, z, YEL)
        for d in range(9):
            for s in (-1, 1):
                k.put(c, 75 + s * round(2 - d * .22), G + 2 + d, z, YEL)
        k.put(c, 75, G + 6, z, YEL)
    k.fill(c, 74, G + 11, 54, 74, G + 11, 72, YEL)
    k.fill(c, 76, G + 11, 54, 76, G + 11, 72, YEL)
    for z in range(54, 73, 3):
        k.put(c, 75, G + 11, z, STEELSCAF)
    k.fill(c, 74, G + 12, 64, 76, G + 13, 66, HULL)
    k.fill(c, 75, G + 7, 65, 75, G + 10, 65, S("minecraft:chain", axis="y", waterlogged=False))
    k.fill(c, 75, G + 11, 65, 75, G + 11, 65, STEEL)
    disc(c, 75, G + 6, 65, 1.2, "minecraft:polished_deepslate")
    k.fill(c, 73, G + 8, 58, 73, G + 10, 60, "minecraft:glass")
    k.fill(c, 72, G + 8, 58, 72, G + 10, 60, YEL)
    k.fill(c, 72, G + 11, 58, 73, G + 11, 60, YEL)
    k.fill(c, 72, G + 7, 58, 73, G + 7, 60, YEL)


@natural("p19_city_steel_mill", title="Siderúrgica Pedra Rubra", category="indústria", function="Produção de gusa, coque e perfis laminados",
         era=4, organization="Ascension Industries",
         biomes=["minecraft:savanna_plateau", "minecraft:badlands", "minecraft:wooded_badlands", "biomesoplenty:lush_savanna",
                 "bloomingnature:baobab_savanna", "regions_unexplored:baobab_savanna"],
         placement=place("land", G, 72, 1, 60), floors=[("Pátio e galpões", G, G + 5, G + 3), ("Escritório e púlpito", G + 4, G + 9, G + 7)],
         loot={"p19_city_steel_office": table((3, [("iron_ingot", 5), ("coal", 6), ("iron_nugget", 5), "bucket", ("paper", 3)]),
                                              (2, [("immersiveengineering:ingot_steel", 2), ("immersiveengineering:coal_coke", 5), ("create:iron_sheet", 4), "create:andesite_alloy"])),
               "p19_city_steel_yard": table((3, [("raw_iron", 5), ("raw_copper", 4), ("iron_nugget", 6), "chain"]), (1, ["iron_block", ("copper_ingot", 4), ("create:zinc_ingot", 3)]))},
         manual=["O alto-forno, a coqueria e os regeneradores são construção: nenhum multibloco está formado.",
                 "Computadores do púlpito saem com picareta. Religar exige energia própria."],
         validation="visual", recovery="Computadores e bancadas com picareta; chapas e tijolos refratários com a ferramenta própria.")
def steel_mill():
    rng = random.Random(4041)
    c = canvas(96, 46, 76)
    surf = mix(41, ("minecraft:gravel", .72), ("minecraft:grass_block", .7), "minecraft:coarse_dirt")
    land = Land(c, G, 41, [(2, 10, 50, 74, 14), (30, 3, 72, 36, 12), (48, 16, 94, 74, 13)], lambda x, z: 2.4 * noise(4, x, z, 11) - .8,
                [(5, 9, 91, 71, G, 5)], surf, "minecraft:dirt", "minecraft:red_sandstone", amp=7)
    # Service road and yard paving.
    land.path([(46, 74), (46, 40), (50, 36), (50, 18), (70, 18), (92, 20)], lambda x, z: "tfmg:asphalt" if noise(2, x, z, 3) < .75 else "minecraft:gravel", 2)
    land.path([(50, 32), (56, 32)], "tfmg:asphalt", 2)
    x, z = 26, 24
    furnace(c, x, z)
    frame_tower(c, x - 8, z - 8, x + 8, z + 8, G + 1, G + 29, 7, hole=lambda a, b: max(abs(a - x), abs(b - z)) < 7, stair_at=(x + 9, z - 5, "east"))
    k.fill(c, x + 8, G + 1, z - 5, x + 8, G + 29, z - 5, STEELSCAF)
    for y in range(G + 8, G + 30, 7):
        k.fill(c, x + 8, y + 1, z - 5, x + 8, y + 2, z - 5, AIR)
        for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            r = 6 if y < G + 20 else 5
            k.fill(c, x + a * 4, y, z + b * 4, x + a * 7, y, z + b * 7, GRATE, keep=True)
    skip_hoist(c, x, z)
    catcher(c, 41, z, G + 23)
    for i, a in enumerate((40, 49, 58)):
        stove(c, a, 11, 20 - (i == 2))
    k.fill(c, 34, G + 7, 16, 58, G + 7, 16, RUSTP)
    k.fill(c, 34, G + 8, 16, 58, G + 8, 16, RUSTP)
    strut(c, (34, G + 7, 16), (32, G + 9, 19), RUSTP)
    for a in (36, 45, 54):
        k.fill(c, a, G + 1, 16, a, G + 6, 16, STEELSCAF)
    disc(c, 67, G, 10, 3.6, CONC)
    stack(c, 67, 10, G + 1, G + 34, 2.8, 1.8, BR, CLK, 8, bottom=CONC)
    k.fill(c, 61, G + 4, 11, 64, G + 4, 11, FB)
    cast_house(c, land, x, z, rng)
    rail_track(c, 3, 51, 92, 51, G)
    coke_battery(c, 9, 39, 58, 66)
    coal_tower(c, 41, 58, rng)
    disc(c, 5, G, 62, 3.4, CONC)
    stack(c, 5, 62, G + 1, G + 32, 2.6, 1.5, BR, CLK, 7, bottom=CONC)
    rolling_mill(c, land, rng)
    scrap_yard(c, land, rng)
    chest(c, 54, G + 1, 62, "p19_city_steel_yard", "west")
    chest(c, 19, G + 2, 46, "p19_city_steel_yard", "north")
    heap(c, 8, 41, 4, 5, 4, G + 1, COAL, rng)
    heap(c, 8, 12, 4, 3, 4, G + 1, ["minecraft:red_sand", RUST, "minecraft:raw_iron_block", "minecraft:granite"], rng)
    heap(c, 18, 10, 4, 3, 3, G + 1, ["minecraft:calcite", "minecraft:diorite", "minecraft:gravel"], rng)
    for a, b, f in ((52, 48, "west"), (43, 38, "east"), (52, 20, "south"), (90, 48, "south"), (30, 54, "north")):
        lamp_post(c, a, G + 1, b, 5, STEELSCAF, f)
    land.plants(rng, .13, ["minecraft:short_grass", "minecraft:fern", "minecraft:short_grass"])
    return c
