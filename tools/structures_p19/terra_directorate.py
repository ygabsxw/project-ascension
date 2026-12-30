"""Instalações da Ascension Directorate: Sítio Zero, bunker de comando em três peças subterrâneas."""
from structures_p19.terra_util import *

LEAD = "immersiveengineering:concrete_leaded"
WALL, DARK, TRIM = "immersiveengineering:concrete", "minecraft:deepslate_bricks", "minecraft:polished_deepslate"
SECTOR = ["minecraft:cyan_concrete", "minecraft:orange_concrete", "minecraft:yellow_concrete"]
SEA = "minecraft:sea_lantern"
STEEL = "mcwdoors:metal_reinforced_door"
GATE = "ascension:p19_site_zero_"
LOOT = {
    "p19_site_zero_guard": table((2, [("paper", 3), ("iron_ingot", 3), ("bread", 3), ("torch", 2), ("redstone", 2)]), (1, ["compass", "clock", ("immersiveengineering:component_iron", 2)])),
    "p19_site_zero_archive": table((3, [("paper", 5), ("book", 4), ("ink_sac", 3), ("map", 2)]), (2, [("create:electron_tube", 2), ("computercraft:disk", 3), ("immersiveengineering:component_electronic", 2)])),
    "p19_site_zero_council": table((2, [("gold_ingot", 2), ("quartz", 3), ("amethyst_shard", 2)]), (2, [("ae2:calculation_processor", 1), ("ae2:logic_processor", 2), ("mekanism:basic_control_circuit", 2)]), (1, ["ender_pearl", "echo_shard", "spyglass"])),
}
COMMON = dict(category="comando", organization="Ascension Directorate", era=9, loot={}, validation="visual",
              recovery="Terminais, telas e unidades saem com picareta e devem voltar vazios ao inventário. Concreto e ardósia não são recuperáveis como equipamento.")


def bands(c, x1, z1, x2, z2, y, axis):
    """Três faixas de setor no piso, ciano, laranja e amarela."""
    for i, s in enumerate(SECTOR):
        if axis == "z":
            k.fill(c, x1 + i, y, z1, x1 + i, y, z2, s)
        else:
            k.fill(c, x1, y, z1 + i, x2, y, z1 + i, s)


def tunnel(c, x, y, z1, z2, half=2, h=4, sector=True):
    """Corredor ao longo de Z com nervuras e luz de retorno."""
    k.fill(c, x - half - 1, y, z1, x + half + 1, y + h + 1, z2, DARK)
    k.fill(c, x - half, y + 1, z1, x + half, y + h, z2, AIR)
    k.fill(c, x - half, y, z1, x + half, y, z2, "minecraft:polished_andesite")
    if sector:
        bands(c, x - 1, z1, x + 1, z2, y, "z")
    for z in range(z1, z2 + 1):
        if (z - z1) % 4 == 1:
            for s in (-1, 1):
                k.fill(c, x + s * half, y + h, z, x + s * half, y + h, z, k.stair("minecraft:deepslate_brick_stairs", "west" if s < 0 else "east", "top"))
                k.put(c, x + s * (half + 1), y + 1, z, SEA)


def seat(c, x, y, z, facing, color):
    k.put(c, x, y, z, st(f"another_furniture:{color}_sofa", facing=facing, type="single"))


# ----------------------------------------------------------------- piece 1: gate and shaft

@natural("p19_directorate_site_zero", title="Sítio Zero", function="Comando e arquivo central em abrigo profundo",
         biomes=["minecraft:frozen_peaks", "minecraft:badlands", "minecraft:windswept_savanna", "biomesoplenty:wasteland"],
         placement=place("land", 28, 96, 3, 112),
         floors=[("Galeria de acesso", 3, 8, 6), ("Poço da escada", 9, 27, 18), ("Portal", 28, 37, 31)],
         pools={"p19_directorate_council": [("p19_directorate_council", 1)], "p19_directorate_containment": [("p19_directorate_containment", 1)]},
         manual=["Desça pela escada do poço. A lanterna do mar marca o caminho de volta.",
                 "Os terminais do posto ligam sem rede. Rede, disco e programa ficam por conta do jogador."],
         **{**COMMON, "loot": LOOT})
def site_zero():
    rng = random.Random(1909)
    c = canvas(35, 41, 41)
    g, cx, cz = 28, 17, 13
    ground(c, g, "minecraft:stone", "minecraft:stone", seed=41, margin=7, patch=("minecraft:gravel", .6))
    for x in range(35):
        for z in range(41):
            if k.get(c, x, g, z) == "minecraft:stone" and noise(6, x, z, 3) > .66:
                k.put(c, x, g, z, "minecraft:andesite")
    hollow(c, g - 3)
    # Shaft: two-block concrete lining, solid core with a strip of light, square stair around it.
    k.fill(c, cx - 6, 2, cz - 6, cx + 6, g + 5, cz + 6, WALL)
    k.fill(c, cx - 4, 4, cz - 4, cx + 4, g + 4, cz + 4, AIR)
    k.fill(c, cx - 4, 3, cz - 4, cx + 4, 3, cz + 4, "minecraft:polished_andesite")
    k.fill(c, cx - 2, 3, cz - 2, cx + 2, g + 4, cz + 2, WALL)
    for d in H4:
        dx, dz = VEC[d]
        k.fill(c, cx + dx * 2, 5, cz + dz * 2, cx + dx * 2, g + 2, cz + dz * 2, "minecraft:cyan_stained_glass")
        k.fill(c, cx + dx, 5, cz + dz, cx + dx, g + 2, cz + dz, "minecraft:gray_concrete")
        for y in range(6, g + 2, 5):
            k.put(c, cx + dx, y, cz + dz, SEA)
    corners = [(-1, -1), (-1, 1), (1, 1), (1, -1)]
    y = 3
    for f in range(5):
        (ax, az), (bx, bz) = corners[f % 4], corners[(f + 1) % 4]
        face = {(0, 1): "south", (1, 0): "east", (0, -1): "north", (-1, 0): "west"}[(bx - ax) // 2, (bz - az) // 2]
        dx, dz = VEC[face]
        for i in range(5):
            y += 1
            for w in (3, 4):
                px = cx + (ax * w if dx == 0 else dx * (i - 2))
                pz = cz + (az * w if dz == 0 else dz * (i - 2))
                k.put(c, px, y, pz, k.stair("minecraft:polished_deepslate_stairs", face))
                k.put(c, px, y - 1, pz, k.stair("minecraft:polished_deepslate_stairs", OPP[face], "top"), keep=True)
                k.protect(c, *[(px, y + v, pz) for v in range(4)])
        for u in (3, 4):
            for v in (3, 4):
                k.put(c, cx + bx * u, y, cz + bz * v, SECTOR[f % 3] if (u, v) == (4, 4) else "minecraft:polished_andesite")
    # Gallery to the council: opening on the north side of corner zero.
    tunnel(c, cx, 3, 0, cz - 6)
    k.fill(c, cx - 4, 4, cz - 6, cx + 2, 7, cz - 5, AIR)
    k.fill(c, cx - 4, 3, cz - 6, cx + 2, 3, cz - 5, "minecraft:polished_andesite")
    k.fill(c, cx - 5, 3, cz - 7, cx - 3, 8, cz - 7, DARK)
    socket(c, cx, 4, 0, "north", GATE + "council", pool="ascension:p19_directorate_council")
    for z in (3,):
        for x in (cx - 2, cx + 2):
            k.fill(c, x, 4, z, x, 6, z, TRIM)
        k.fill(c, cx - 2, 7, z, cx + 2, 7, z, "tfmg:yellow_caution_block")
    k.put(c, cx + 4, 4, cz - 4, BARREL)
    k.put(c, cx + 3, 4, cz - 4, S("supplementaries:sack", open=False))
    chest(c, cx + 4, 4, cz - 1, "p19_site_zero_guard", "west")

    # --- gate house over and in front of the shaft
    vz1, vz2 = cz + 7, cz + 14   # vestibule
    k.fill(c, cx - 7, g - 1, vz1 - 1, cx + 7, g + 6, vz2 + 1, WALL)
    k.fill(c, cx - 5, g + 1, vz1, cx + 5, g + 4, vz2, AIR)
    k.fill(c, cx - 5, g, vz1, cx + 5, g, vz2, "minecraft:polished_andesite")
    k.fill(c, cx - 4, g + 1, cz + 5, cx - 3, g + 3, cz + 6, AIR)          # top of the stair, south-west corner
    k.fill(c, cx - 4, g, cz + 5, cx - 3, g, cz + 6, "minecraft:polished_andesite")
    # Lid: one long slope that dies into the ground at the back.
    def slope(z):
        if z < cz - 6:
            return g + 6 - (cz - 6 - z) * 2
        return g + 6 + round((z - cz + 6) * 4 / (vz2 + 12 - cz))
    for z in range(cz - 8, vz2 + 6):
        h = slope(z)
        for x in range(cx - 8, cx + 9):
            for y in range(g - 1 if z < cz - 5 or abs(x - cx) > 6 else g + 5 if z <= vz2 + 1 else h - 2, h + 1):
                k.put(c, x, y, z, WALL if (x - cx) % 4 or y < h else LEAD)
    for x in range(cx - 13, cx + 14):               # earth and stone thrown over the back half
        for z in range(cz - 12, cz + 5):
            t = min(h2 for h2 in (g + 8 - max(0, abs(x - cx) - 8) * 1.5 - max(0, cz - 5 - z) * 1.4 - max(0, z - cz) * .9 + noise(3, x, z, 3) * 1.6,))
            for y in range(g + 1, round(t) + 1):
                soil = pick(rng, ("minecraft:stone", 3), ("minecraft:andesite", 2), "minecraft:coarse_dirt", "minecraft:tuff")
                # The last steps and the top landing stay open: this is the only way down to the shelter.
                if not (cx - 4 <= x <= cx - 3 and cz <= z <= cz + 4 and y <= g + 3):
                    k.put(c, x, y, z, soil, keep=True)
    # Fins: heavier than needed, they hold the cut in the slope.
    for s in (-1, 1):
        for z in range(cz + 1, 40):
            h = slope(min(z, vz2 + 5)) + 1 - max(0, z - (vz2 + 4)) * 2 // 3
            for x in (cx + s * 9, cx + s * 10):
                for y in range(g - 2, max(g + 1, h) + 1):
                    k.put(c, x, y, z, "minecraft:light_gray_concrete" if y == h else LEAD if z % 5 == 0 and x == cx + s * 10 else WALL)
            if z % 5 == 0 and h > g + 2:
                k.fill(c, cx + s * 11, g - 2, z, cx + s * 11, h - 2, z, LEAD)
                k.put(c, cx + s * 11, h - 1, z, k.stair("immersiveengineering:stairs_concrete", "west" if s > 0 else "east"))
        for z in range(vz2 + 3, 38, 4):
            k.put(c, cx + s * 8, g + 1, z, SEA)
            k.put(c, cx + s * 8, g + 2, z, k.slab("minecraft:deepslate_brick_slab"))
    # Forecourt, with the sector bands that lead the way down.
    k.fill(c, cx - 8, g, vz2 + 2, cx + 8, g, 37, "tfmg:asphalt")
    for x in range(cx - 8, cx + 9):
        for z in range(35, 41):
            if noise(12, x, z, 2.5) > .35 + (37 - z) * .12:
                k.put(c, x, g, z, "minecraft:coarse_dirt")
    k.fill(c, cx - 8, g + 1, vz2 + 2, cx + 8, g + 5, 40, AIR, keep=True)
    bands(c, cx - 1, vz1, cx + 1, 36, g, "z")
    # Recessed doorway between two inclined jambs.
    k.fill(c, cx - 3, g + 1, vz2 + 1, cx + 3, g + 4, vz2 + 1, DARK)
    for s in (-1, 1):
        for i in range(4):
            k.fill(c, cx + s * (4 + i // 2), g + 1, vz2 + 2 + i, cx + s * 8, g + 6, vz2 + 2 + i, WALL)
        k.fill(c, cx + s * 4, g + 1, vz2 + 2, cx + s * 4, g + 5, vz2 + 2, "immersiveengineering:concrete_leaded")
    k.fill(c, cx - 3, g + 5, vz2 + 2, cx + 3, g + 5, vz2 + 2, SEA)
    k.fill(c, cx - 1, g + 4, vz2 + 1, cx + 1, g + 4, vz2 + 1, "tfmg:yellow_caution_block")
    wide_door(c, cx - 1, g + 1, vz2 + 1, STEEL, "north", 1, 0)
    k.put(c, cx + 2, g + 2, vz2 + 2, S("immersiveengineering:warning_sign_attention", facing="south"))
    # Vestibule: guard counter behind glass, lockers with boots left in pairs, search table.
    k.fill(c, cx + 2, g + 1, vz1 + 2, cx + 2, g + 1, vz2 - 1, st("mcwfurnitures:dark_oak_counter", facing="west"))
    k.fill(c, cx + 2, g + 2, vz1 + 2, cx + 2, g + 4, vz2 - 1, "minecraft:gray_stained_glass_pane")
    k.fill(c, cx + 2, g + 1, vz1, cx + 2, g + 4, vz1, WALL)
    k.fill(c, cx + 2, g + 3, vz1 + 1, cx + 2, g + 4, vz1 + 1, WALL)
    eq(c, cx + 4, g + 1, vz2 - 2, "computercraft:computer_advanced", facing="west")
    for z in (vz2 - 4, vz2 - 3):
        eq(c, cx + 5, g + 3, z, "computercraft:monitor_advanced", facing="west", orientation="north")
    k.put(c, cx + 3, g + 1, vz2 - 2, k.stair("minecraft:dark_oak_stairs", "west"), keep=True)
    k.put(c, cx + 5, g + 1, vz2, "minecraft:potted_dead_bush")
    chest(c, cx + 5, g + 1, vz1, "p19_site_zero_guard", "west")
    for z in range(vz1 + 1, vz2):
        k.put(c, cx - 5, g + 1, z, st("mcwfurnitures:spruce_wardrobe", facing="east", connection="bottom", hinge="left"))
        k.put(c, cx - 5, g + 2, z, st("mcwfurnitures:spruce_wardrobe", facing="east", connection="top", hinge="left"))
    k.fill(c, cx - 3, g + 1, vz2 - 4, cx - 3, g + 1, vz2 - 2, k.stair("minecraft:polished_andesite_stairs", "east"))
    for x in (cx - 3, cx + 4):
        k.put(c, x, g + 4, vz1 + 4, SEA)
    # Vent stack and antenna disguised as rock pins.
    for x, z in ((cx - 5, cz - 2), (cx + 5, cz + 1)):
        k.fill(c, x, g + 6, z, x + 1, g + 10, z + 1, WALL)
        k.put(c, x, g + 10, z, st("minecraft:iron_trapdoor", facing="north", half="top", open=False))
        k.put(c, x + 1, g + 9, z + 1, "factory_blocks:vent")
    mast(c, cx + 1, g + 6, g + 12, cz + 2)
    for x, z, r in ((4, 6, 2), (30, 10, 3), (5, 30, 2), (31, 32, 2), (8, 3, 1)):
        rock(c, x, g + 1, z, r, ["minecraft:stone", "minecraft:andesite", "minecraft:tuff"], rng)
    return c


# ----------------------------------------------------------------- piece 2: council and archive

ARCHIVE = [("tfmg:yellow_caution_block", "minecraft:bricks"), ("minecraft:orange_concrete", "minecraft:white_concrete"),
           ("minecraft:dark_prismarine", "minecraft:cyan_terracotta"), ("minecraft:orange_terracotta", "minecraft:smooth_sandstone"),
           ("ad_astra:iron_plating", "minecraft:light_blue_concrete"), ("immersiveengineering:sheetmetal_steel", "minecraft:gray_concrete"),
           ("supplementaries:daub", "minecraft:stripped_spruce_log")]


@piece("p19_directorate_council", title="Sítio Zero · Conselho e arquivo", function="Sala do conselho e arquivo das sete organizações",
       floors=[("Conselho, arquivo e plantão", 2, 8, 5)],
       manual=["A mesa tem sete lugares voltados para um centro vazio. Os nichos do arquivo repetem o material de cada organização."], **COMMON)
def council():
    rng = random.Random(1910)
    c = canvas(51, 17, 41)
    y, cx, cz = 2, 25, 19
    # Council drum with stepped ceiling and an oculus of water-coloured glass.
    for v in range(0, 14):
        r = 12 if v < 8 else 12 - (v - 7) * 1.5
        disc(c, cx, y + v - 1, cz, r, WALL)
        if v > 1:
            disc(c, cx, y + v - 1, cz, r - 1.4 if v < 8 else r - 1.6, AIR)
    disc(c, cx, y, cz, 10.6, "minecraft:polished_andesite")
    disc(c, cx, y, cz, 9, "minecraft:polished_deepslate", 8.3)
    disc(c, cx, y + 12, cz, 3.4, SEA)
    disc(c, cx, y + 11, cz, 3.4, "minecraft:cyan_stained_glass")
    for i in range(14):
        a = (i + .5) * math.tau / 14
        px, pz = round(cx + math.cos(a) * 10.4), round(cz + math.sin(a) * 10.4)
        if min(abs(px - cx), abs(pz - cz)) > 2:
            k.fill(c, px, y + 1, pz, px, y + 7, pz, TRIM)
            k.put(c, px, y + 5, pz, SEA)
    # Round table: seven seats, seven materials, nothing in the middle.
    disc(c, cx, y + 1, cz, 5, "minecraft:polished_deepslate", 3.4)
    disc(c, cx, y, cz, 3.2, "minecraft:black_concrete")
    disc(c, cx, y, cz, 1.4, SEA, .6)
    colors = ["yellow", "orange", "cyan", "brown", "white", "gray", "green"]
    for i in range(7):
        a = -math.pi / 2 + (i + .5) * math.tau / 7
        px, pz = round(cx + math.cos(a) * 4.6), round(cz + math.sin(a) * 4.6)
        k.put(c, px, y + 1, pz, ARCHIVE[i][0])
        k.put(c, px, y + 2, pz, st("createdeco:yellow_placard", face="floor", facing="north") if i == 3 else pick(rng, S("cluttered:book_open", facing="north", waterlogged=False), S("minecraft:candle", candles=1, lit=False, waterlogged=False)))
        sx, sz = round(cx + math.cos(a) * 6.7), round(cz + math.sin(a) * 6.7)
        f = max(H4, key=lambda d: -(VEC[d][0] * math.cos(a) + VEC[d][1] * math.sin(a)))
        seat(c, sx, y + 1, sz, f, colors[i])
    # Wall of screens on the north side, above the passage.
    for x in range(cx - 3, cx + 4):
        for v in (5, 6):
            eq(c, x, y + v, cz - 10, "computercraft:monitor_advanced", facing="south", orientation="north")
        k.put(c, x, y + 4, cz - 10, k.slab("minecraft:deepslate_brick_slab", "top"))
        for v in (4, 5, 6, 7):
            k.put(c, x, y + v, cz - 11, WALL)
    # South antechamber and socket.
    tunnel(c, cx, y, cz + 11, 40)
    for x in (cx - 2, cx + 2):
        k.fill(c, x, y + 1, 34, x, y + 3, 34, TRIM)
    k.fill(c, cx - 2, y + 4, 34, cx + 2, y + 4, 34, "tfmg:yellow_caution_block")
    k.fill(c, cx - 2, y + 1, cz + 10, cx + 2, y + 4, cz + 11, AIR)
    socket(c, cx, y + 1, 40, "south", name=GATE + "council")
    # North passage to containment, behind a second frame.
    tunnel(c, cx, y, 0, cz - 11)
    k.fill(c, cx - 2, y + 1, cz - 11, cx + 2, y + 3, cz - 10, AIR)
    k.fill(c, cx - 2, y + 1, 5, cx + 2, y + 4, 5, DARK)
    k.fill(c, cx - 1, y + 3, 5, cx, y + 3, 5, "minecraft:orange_concrete")
    wide_door(c, cx - 1, y + 1, 5, STEEL, "north", 1, 0)
    socket(c, cx, y + 1, 0, "north", GATE + "containment", pool="ascension:p19_directorate_containment")

    # --- archive of the seven organizations, west
    shell(c, 0, y - 1, 3, 12, y + 6, 36, DARK, "minecraft:polished_deepslate", WALL)
    k.fill(c, 1, y, 4, 11, y, 35, "minecraft:polished_andesite")
    k.fill(c, 9, y, 4, 9, y, 35, "minecraft:cyan_concrete")
    for i, (a, b) in enumerate(ARCHIVE):
        z = 5 + i * 4
        k.fill(c, 1, y + 1, z - 1, 7, y + 5, z - 1, WALL)
        k.fill(c, 7, y + 1, z - 1, 7, y + 5, z - 1, TRIM)
        k.fill(c, 1, y + 1, z, 1, y + 4, z + 2, a)
        k.fill(c, 1, y + 2, z + 1, 1, y + 3, z + 1, b)
        k.fill(c, 1, y + 5, z, 7, y + 5, z + 2, b)
        k.put(c, 7, y + 5, z + 1, a)
        k.put(c, 4, y + 5, z + 1, SEA)
        for x in range(2, 7):
            for q, side in ((z, "south"), (z + 2, "north")):
                if side == "north" and x > 5:
                    continue
                s = pick(rng, ("minecraft:bookshelf", 3), (st("cluttered:card_index", facing=side, part=rng.randint(1, 4)), 2), (BARREL, 1), (st("minecraft:chiseled_bookshelf", facing=side), 2))
                k.put(c, x, y + 1, q, s)
                if rng.random() < .75:
                    k.put(c, x, y + 2, q, pick(rng, ("minecraft:bookshelf", 3), "supplementaries:book_pile", (st("minecraft:chiseled_bookshelf", facing=side), 1)))
        if i in (0, 2, 4, 6):
            k.put(c, 2, y + 2, z + 1, AIR)
            chest(c, 2, y + 1, z + 1, "p19_site_zero_archive", "east")
    k.fill(c, 1, y + 1, 33, 7, y + 5, 33, WALL)
    # The reading end: last bay stays empty, shelves already dismounted.
    k.put(c, 3, y + 1, 35, st("handcrafted:dark_oak_desk", facing="north", color="none"))
    k.put(c, 4, y + 1, 35, st("handcrafted:dark_oak_desk", facing="north", color="none"))
    k.put(c, 4, y + 2, 35, S("cluttered:book_open", facing="north", waterlogged=False))
    k.put(c, 3, y + 1, 34, k.stair("minecraft:dark_oak_stairs", "north"))
    for x, z in ((6, 35), (7, 35), (7, 34)):
        k.put(c, x, y + 1, z, S("cluttered:cardboard_box_open", facing="north", open_state="closed", waterlogged=False))
    for z in (8, 16, 24, 32):
        k.put(c, 10, y + 6, z, SEA)
    k.fill(c, 12, y, cz - 2, 14, y + 5, cz + 2, WALL)
    k.fill(c, 12, y, cz - 1, 15, y, cz + 1, "minecraft:cyan_concrete")
    k.fill(c, 12, y + 1, cz - 1, 15, y + 3, cz + 1, AIR)

    # --- duty wing, east: radio room, server room, bunks
    shell(c, 38, y - 1, 3, 50, y + 5, 36, DARK, "minecraft:deepslate_bricks", WALL)
    k.fill(c, 39, y, 4, 49, y, 35, "minecraft:polished_andesite")
    k.fill(c, 36, y, cz - 2, 38, y + 5, cz + 2, WALL)
    k.fill(c, 35, y, cz - 1, 38, y, cz + 1, "minecraft:orange_concrete")
    k.fill(c, 35, y + 1, cz - 1, 38, y + 3, cz + 1, AIR)
    k.fill(c, 41, y, 4, 41, y, 35, "minecraft:orange_concrete")
    k.fill(c, 43, y + 1, 4, 43, y + 4, 35, "minecraft:light_gray_concrete")
    for z in (13, 25):
        k.fill(c, 39, y + 1, z, 49, y + 4, z, "minecraft:light_gray_concrete")
    k.fill(c, 39, y + 1, 13, 42, y + 4, 13, AIR)
    k.fill(c, 39, y + 1, 25, 42, y + 4, 25, AIR)
    for z in (9, 19, 30):
        opening(c, 43, y + 1, z, "mcwdoors:metal_windowed_door", "east")
    for z in range(5, 13):          # server room: two rows, one drive bay pulled for good
        for x in (46, 48):
            if z in (9,):
                continue
            if z in (6, 11):
                eq(c, x, y + 1, z, "ae2:drive", facing="west", spin=0)
            else:
                k.put(c, x, y + 1, z, "factory_blocks:megacell")
            k.put(c, x, y + 2, z, rng.choice(["factory_blocks:circuit", "factory_blocks:gcircuit", "factory_blocks:megacell"]))
            k.put(c, x, y + 3, z, "factory_blocks:cables")
    room(c, 44, 14, 49, 24, y + 1, 4, "control", None, [(43, 19)], 5, "dark_oak", loot="p19_site_zero_council")
    eq(c, 46, y + 1, 21, "computercraft:computer_advanced", facing="west")
    eq(c, 46, y + 1, 22, "computercraft:wireless_modem_advanced", facing="down")
    room(c, 44, 26, 49, 35, y + 1, 4, "dorm", None, [(43, 30)], 6, "dark_oak", loot="p19_site_zero_guard")
    room(c, 39, 26, 42, 35, y + 1, 4, "cafe", None, [(41, 25)], 8, "dark_oak")
    for x, z in ((41, 8), (41, 19), (41, 30), (47, 8), (47, 19), (47, 30)):
        k.put(c, x, y + 5, z, SEA)
    chest(c, 39, y + 1, 4, "p19_site_zero_council", "south")
    for z in (6, 8, 10):
        k.put(c, 39, y + 1, z, st("cluttered:card_index", facing="east", part=1))
        k.put(c, 39, y + 2, z, "supplementaries:book_pile")
    return c


# ----------------------------------------------------------------- piece 3: empty containment

@piece("p19_directorate_containment", title="Sítio Zero · Contenção", function="Câmara de contenção com sala de observação, vazia",
       floors=[("Observação", 9, 14, 12), ("Fundo da câmara", 1, 8, 5)],
       manual=["Os sete braços apontam para um pedestal sem nada. Nenhum campo está ativo."], **COMMON)
def containment():
    rng = random.Random(1911)
    c = canvas(37, 23, 41)
    cx, cz, y = 18, 16, 9
    # Octagonal well, three-block lining.
    def octo(r, x, z):
        return max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) * .72) <= r
    for x in range(37):
        for z in range(35):
            for v in range(0, 22):
                if octo(15, x, z) and not octo(12.2, x, z) or octo(15, x, z) and v in (0, 1, 21):
                    k.put(c, x, v, z, WALL if v % 5 else DARK)
                elif octo(12.2, x, z):
                    k.put(c, x, v, z, AIR)
    for x in range(37):
        for z in range(35):
            if octo(12.2, x, z):
                ring = octo(12.2, x, z) and not octo(11.1, x, z)
                k.put(c, x, 1, z, "minecraft:polished_deepslate" if not ring else "tfmg:yellow_caution_block")
                k.put(c, x, 20, z, DARK if (x + z) % 7 else SEA)
    # Ribs and light slots.
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        px, pz = round(cx + math.cos(a) * 11.6), round(cz + math.sin(a) * 11.6)
        for dx in (0, 1):
            k.fill(c, px - (dx if math.cos(a) > 0 else -dx), 2, pz, px - (dx if math.cos(a) > 0 else -dx), 20, pz, TRIM)
        for v in (4, 9, 14, 18):
            k.put(c, px, v, pz, SEA)
    # The empty seat: dais, broken circle, seven restraint arms from the walls.
    disc(c, cx, 1, cz, 6, "minecraft:cyan_concrete", 5.3)
    for v, r in ((2, 3.4), (3, 2.3)):
        disc(c, cx, v, cz, r, "minecraft:polished_deepslate")
    disc(c, cx, 3, cz, 1.2, "minecraft:black_concrete")
    k.put(c, cx, 4, cz, st("supplementaries:pedestal", up=False, down=False))
    for v in (17, 18, 19):
        disc(c, cx, v, cz, 3.4 - (19 - v) * .7, "immersiveengineering:sheetmetal_steel")
    k.put(c, cx, 16, cz, S("minecraft:end_rod", facing="down"))
    for i in range(7):
        a = -math.pi / 2 + i * math.tau / 7
        ox, oz = cx + math.cos(a) * 11.5, cz + math.sin(a) * 11.5
        ix, iz = cx + math.cos(a) * 4.6, cz + math.sin(a) * 4.6
        if math.sin(a) > .8:
            continue
        line(c, (round(ox), 12, round(oz)), (round((ox + ix) / 2), 13, round((oz + iz) / 2)), "immersiveengineering:sheetmetal_steel")
        line(c, (round((ox + ix) / 2), 13, round((oz + iz) / 2)), (round(ix), 8, round(iz)), "minecraft:orange_concrete")
        k.put(c, round(ix), 7, round(iz), S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))
        k.put(c, round((ox + ix) / 2), 13, round((oz + iz) / 2), "create:industrial_iron_block")
        eq(c, round(ox), 2, round(oz), "immersiveengineering:capacitor_lv")
    # Entrance gallery at the level of the council.
    tunnel(c, cx, y, 32, 40)
    socket(c, cx, y + 1, 40, "south", name=GATE + "containment")
    # Observation deck around the south half, glass towards the void.
    for x in range(cx - 11, cx + 12):
        for z in range(cz + 5, cz + 13):
            if octo(12.2, x, z):
                k.put(c, x, y, z, "minecraft:polished_andesite")
                if z == cz + 5:
                    k.fill(c, x, y + 1, z, x, y + 4, z, "minecraft:cyan_stained_glass" if (x - cx) % 4 else TRIM)
                k.fill(c, x, y + 5, z, x, 20, z, WALL)
    k.fill(c, cx - 2, y + 1, cz + 12, cx + 2, y + 4, 35, AIR)
    bands(c, cx - 1, cz + 7, cx + 1, 35, y, "z")
    for x in range(cx - 7, cx + 8):
        if abs(x - cx) in (3, 4, 6, 7):
            eq(c, x, y + 1, cz + 6, "create:contraption_controls", facing="south", virtual=False) if abs(x - cx) in (3, 6) else k.put(c, x, y + 1, cz + 6, "factory_blocks:pgcircuit")
            k.put(c, x, y + 2, cz + 6, S("refurbished_furniture:computer", facing="south", powered=False) if abs(x - cx) in (4, 7) else AIR)
    for x in (cx - 4, cx + 4, cx + 7):
        k.put(c, x, y + 1, cz + 8, st("refurbished_furniture:dark_oak_chair", facing="north", tucked=False))
    k.put(c, cx - 7, y + 1, cz + 10, st("refurbished_furniture:dark_oak_chair", facing="east", tucked=False))
    for x in (cx - 6, cx, cx + 6):
        k.put(c, x, y + 5, cz + 9, SEA)
    chest(c, cx + 8, y + 1, cz + 9, "p19_site_zero_council", "west")
    # Way down: flight along the west wall from the deck to the well.
    k.fill(c, cx - 9, y + 1, cz + 5, cx - 9, y + 4, cz + 5, DARK)
    k.fill(c, cx - 9, y + 1, cz + 5, cx - 9, y + 2, cz + 5, AIR)
    k.door(c, cx - 9, y + 1, cz + 5, STEEL, "south")
    for i in range(7):
        z = cz + 4 - 7 + i + 1
        k.put(c, cx - 9, 2 + i, z, k.stair("minecraft:polished_deepslate_stairs", "south"))
        k.put(c, cx - 10, 2 + i, z, k.stair("minecraft:polished_deepslate_stairs", "south"))
        for v in range(2, 2 + i):
            k.put(c, cx - 9, v, z, WALL)
            k.put(c, cx - 10, v, z, WALL)
        k.fill(c, cx - 10, 3 + i, z, cx - 9, 5 + i, z, AIR)
        k.put(c, cx - 8, 3 + i, z, "minecraft:iron_bars")
    k.fill(c, cx - 10, y, cz + 4, cx - 9, y, cz + 4, "minecraft:polished_andesite")
    k.fill(c, cx - 10, y + 1, cz + 4, cx - 9, y + 3, cz + 4, AIR)
    # Cleaning cart and folded covers: somebody left in good order.
    for x, z in ((cx + 8, cz + 1), (cx + 8, cz + 2)):
        k.put(c, x, 2, z, S("refurbished_furniture:spruce_crate", open=False))
    k.put(c, cx + 8, 3, cz + 1, "minecraft:white_carpet")
    k.put(c, cx + 7, 2, cz + 4, "minecraft:cauldron")
    return c
