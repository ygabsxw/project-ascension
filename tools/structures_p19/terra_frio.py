"""Instalações de clima frio: silo criogênico da Genesis, radiotelescópio de Atlas e Nexus e posto meteorológico."""
from structures_p19.terra_util import *

COLD = ["minecraft:snowy_plains", "minecraft:snowy_taiga", "minecraft:ice_spikes", "minecraft:snowy_slopes", "biomesoplenty:tundra",
        "biomesoplenty:snowy_coniferous_forest", "regions_unexplored:frozen_tundra", "regions_unexplored:frozen_pine_taiga", "regions_unexplored:icy_heights"]
CONC, LEAD = "immersiveengineering:concrete", "immersiveengineering:concrete_leaded"
RIB = "jurassicreborn:corrugated_steel"


def snowfield(x, h, z):
    n = noise(17, x, z, 4)
    return "minecraft:stone" if n > .8 else "minecraft:packed_ice" if n < .12 else "minecraft:snow_block"


def drawers(c, x, y, z, facing, h=2, wood="birch", kind=4):
    for i in range(h):
        eq(c, x, y + i, z, f"functionalstorage:{wood}_{kind}", facing=facing, subfacing=facing, locked=False)


# --------------------------------------------------------------------------- seed vault

SEED_LOOT = {
    "p19_polar_seed_vault": table((3, [("wheat_seeds", 3), ("beetroot_seeds", 3), ("melon_seeds", 2), ("pumpkin_seeds", 2), ("farmersdelight:cabbage_seeds", 2),
                                       ("farmersdelight:tomato_seeds", 2), ("supplementaries:flax_seeds", 2), ("farm_and_charm:oat_seeds", 2)]),
                                  (2, [("spruce_sapling", 2), ("jungle_sapling", 1), ("jurassicreborn:wild_potato_seeds", 1), ("sweet_berries", 2), ("bone_meal", 3)])),
    "p19_polar_dna_bank": table((2, [("jurassicreborn:empty_test_tube", 4), ("jurassicreborn:empty_vial", 3), ("jurassicreborn:petri_dish", 3), ("jurassicreborn:empty_syringe", 2)]),
                                (1, [("jurassicreborn:plant_cells", 2), ("jurassicreborn:dna_base_material", 1), ("glass_bottle", 3)]), (1, [("paper", 3), ("ice", 2), "iron_ingot"]))}


@natural("p19_polar_seed_vault", title="Silo polar de sementes", category="biologia", function="Guarda criogênica de sementes e amostras de DNA",
         era=5, organization="Genesis Corporation", biomes=COLD, placement=place("land", 14, 52, 1, 48), loot=SEED_LOOT, validation="pendente",
         floors=[("Câmaras e corredor", 4, 10, 7), ("Vestíbulo", 14, 20, 17)],
         manual=["O frio das câmaras vem da rocha gelada. Os freezers da sala técnica esperam energia e fluido refrigerante do jogador.",
                 "As máquinas de DNA pedem energia, tubos de ensaio e amostras próprias. Nenhuma amostra pronta foi deixada nelas."],
         recovery="Gaveteiros, sequenciador, extrator e armazém de DNA saem com picareta. Retire o conteúdo antes.")
def seed_vault():
    rng = random.Random(1920)
    c = canvas(47, 32, 63)
    g, cx = 14, 23

    def hill(x, z):
        n = noise(23, x, z, 7) * 2.2 - .8
        h = 11 * math.exp(-((x - cx) / 14) ** 2 - ((z - 21) / 15) ** 2)
        edge = min(x, z, 46 - x, 62 - z) / 6
        return (h + n * min(1, h / 3 + .2)) * min(1, edge)
    tops = relief(c, g, hill, snowfield, "minecraft:snow_block", "minecraft:stone", 23, 6)

    # --- the wedge
    z0, z1 = 29, 51
    for z in range(z0, z1 + 1):
        t = g + 5 + round((z - z0) * 7 / (z1 - z0))
        for x in range(cx - 5, cx + 6):
            side = abs(x - cx) == 5
            for y in range(g - 1, t + 1):
                if side or y >= t - 1 or y <= g:
                    k.put(c, x, y, z, LEAD if side and (z - z0) % 6 == 0 else CONC)
                else:
                    k.put(c, x, y, z, AIR if z > 38 else CONC)
            k.put(c, x, t + 1, z, k.slab("immersiveengineering:slab_concrete") if not side else CONC)
        for s in (-6, 6):       # shadow line and buttress
            if (z - z0) % 6 == 0:
                k.fill(c, cx + s, g - 1, z, cx + s, t - 1, z, LEAD)
                k.put(c, cx + s, t, z, k.stair("immersiveengineering:stairs_concrete", "east" if s < 0 else "west"))
    # Front: recessed mouth, light panel of ice and glass above the doors.
    k.fill(c, cx - 4, g + 1, z1 - 1, cx + 4, g + 10, z1, AIR)
    for x in range(cx - 4, cx + 5):
        for y in range(g + 1, g + 11):
            glow = y > g + 4 and abs(x - cx) < 4
            tri = (x + y) % 4 == 0 or (x - y) % 4 == 0
            k.put(c, x, y, z1 - 2, ("minecraft:light_blue_stained_glass" if tri else "minecraft:packed_ice" if (x * 3 + y) % 5 else "minecraft:sea_lantern") if glow else CONC)
    k.fill(c, cx - 4, g + 4, z1 - 1, cx + 4, g + 4, z1 - 1, "minecraft:orange_terracotta")
    for s in (-1, 1):
        k.fill(c, cx + s * 4, g + 1, z1 - 1, cx + s * 4, g + 3, z1 - 1, LEAD)
        k.put(c, cx + s * 3, g + 3, z1 - 1, S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))
    wide_door(c, cx - 1, g + 1, z1 - 2, "mcwdoors:metal_reinforced_door", "north", 1, 0)
    # Apron bridge over the drift, cable rail and one stake line.
    k.fill(c, cx - 3, g, z1 - 1, cx + 3, g, z1 + 6, "immersiveengineering:concrete_reinforced")
    k.fill(c, cx - 3, g + 1, z1 + 1, cx + 3, g + 6, z1 + 9, AIR)
    k.fill(c, cx - 1, g, z1 + 1, cx + 1, g, z1 + 6, st("createdeco:iron_catwalk", bottom=False))
    for s in (-3, 3):
        k.fill(c, cx + s, g + 1, z1 + 1, cx + s, g + 1, z1 + 6, "minecraft:iron_bars")
        for z in (z1 + 1, z1 + 6):
            k.fill(c, cx + s, g - 1, z, cx + s, g + 2, z, LEAD)
    for i, x in enumerate(range(6, 18, 4)):
        k.fill(c, x, tops.get((x, 52), g) + 1, 52, x, tops.get((x, 52), g) + 3, 52, "minecraft:spruce_fence")
        k.put(c, x, tops.get((x, 52), g) + 4, 52, "minecraft:orange_wool")

    # --- vestibule: coats, boots, weighing table
    k.fill(c, cx - 4, g, z0 + 11, cx + 4, g, z1 - 3, "jurassicreborn:refined_gypsum_panel")
    k.fill(c, cx - 4, g + 1, 39, cx + 4, g + 9, 39, CONC)
    for z in range(42, 48, 1):
        k.put(c, cx - 4, g + 1, z, k.stair("minecraft:jungle_stairs", "west"))
        k.put(c, cx - 4, g + 3, z, S("minecraft:tripwire_hook", facing="east", attached=False, powered=False) if z % 2 else AIR)
    for z in (43, 46):
        k.put(c, cx + 4, g + 1, z, st("handcrafted:jungle_desk", facing="west", color="none"))
    k.put(c, cx + 4, g + 1, 44, st("handcrafted:jungle_desk", facing="west", color="none"))
    k.put(c, cx + 4, g + 2, 43, S("refurbished_furniture:computer", facing="west", powered=False))
    k.put(c, cx + 4, g + 2, 44, S("cluttered:book_open", facing="west", waterlogged=False))
    k.put(c, cx + 3, g + 1, 44, k.stair("minecraft:jungle_stairs", "west"))
    k.put(c, cx + 4, g + 1, 41, "minecraft:potted_fern")
    for z in (42, 47):
        k.put(c, cx, g + 7 + (z > 45), z, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, cx, g + 6 + (z > 45), z, k.lantern(True))
    eq(c, cx + 4, g + 1, 47, "jurassicreborn:cleaning_station", facing="west")

    # --- ribbed tunnel, ten steps down to the rock
    for i, z in enumerate(range(39, 23, -1)):
        f = max(4, g - i - 0) if i else g
        k.fill(c, cx - 3, f - 1, z, cx + 3, f + 5, z, RIB if z % 3 else "immersiveengineering:sheetmetal_steel")
        k.fill(c, cx - 2, f + 1, z, cx + 2, f + 3, z, AIR)
        k.fill(c, cx - 1, f + 4, z, cx + 1, f + 4, z, AIR)
        if 0 < i <= 10:
            for x in range(cx - 1, cx + 2):
                k.put(c, x, f + 1, z, k.stair("immersiveengineering:stairs_concrete", "south"))
                k.protect(c, *[(x, f + 1 + v, z) for v in range(4)])
            for x in (cx - 2, cx + 2):
                k.put(c, x, f + 1, z, "immersiveengineering:slab_concrete" if False else k.stair("immersiveengineering:stairs_concrete", "south"))
        else:
            k.fill(c, cx - 2, f, z, cx + 2, f, z, "jurassicreborn:refined_gypsum_panel")
        if z % 3 == 0:
            k.put(c, cx, f + 5, z, "minecraft:sea_lantern")
        pipe(c, [(cx - 2, f + 4, z), (cx - 2, f + 4, z)], "factory_blocks:small_pipes") if i < 0 else None
    wide_door(c, cx - 1, g + 1, 39, "mcwdoors:metal_warning_door", "north", 1, 0)
    k.fill(c, cx + 1, g + 1, 39, cx + 2, g + 3, 39, CONC)
    k.fill(c, cx - 2, g + 1, 39, cx - 2, g + 3, 39, CONC)
    k.fill(c, cx - 1, g + 3, 39, cx, g + 4, 39, CONC)

    # --- cross hall and rooms at the bottom
    f = 4
    shell(c, 3, f - 1, 17, 43, f + 6, 23, CONC, "minecraft:stone", "minecraft:stone")
    k.fill(c, 4, f, 18, 42, f, 22, "jurassicreborn:refined_gypsum_panel")
    k.fill(c, 4, f, 20, 42, f, 20, "minecraft:lime_terracotta")
    k.fill(c, cx - 2, f + 1, 23, cx + 2, f + 4, 24, AIR)
    k.fill(c, cx - 2, f, 23, cx + 2, f, 24, "jurassicreborn:refined_gypsum_panel")
    for x in range(5, 43, 6):
        for z in (18, 22):
            if abs(x - cx) > 3:
                k.fill(c, x, f + 1, z, x, f + 5, z, S("jurassicreborn:araucaria_log", axis="y"))
        k.fill(c, x, f + 5, 18, x, f + 5, 22, S("jurassicreborn:araucaria_log", axis="z"))
        k.put(c, x + 3, f + 5, 20, "minecraft:sea_lantern")
    # Three vaults cut in the rock.
    for n, (x1, x2, tone) in enumerate(((4, 14, "minecraft:lime_concrete"), (17, 29, "minecraft:orange_concrete"), (32, 42, "minecraft:yellow_concrete"))):
        zz = 3 if n == 1 else 5
        shell(c, x1 - 1, f - 1, zz - 1, x2 + 1, f + 6, 17, CONC, "minecraft:stone", "minecraft:packed_ice")
        k.fill(c, x1, f, zz, x2, f, 16, "jurassicreborn:gypsum_tiles")
        mid = (x1 + x2) // 2
        k.fill(c, mid - 1, f + 1, 17, mid + 2, f + 3, 17, tone)
        wide_door(c, mid, f + 1, 17, "mcwdoors:metal_windowed_door", "north", 1, 0)
        for x in range(x1, x2 + 1):         # frost on ceiling and walls
            for z in range(zz, 17):
                if noise(31 + n, x, z, 2.5) > .62:
                    k.put(c, x, f + 5, z, k.slab("ecologics:snow_brick_slab", "top"))
                if (x in (x1, x2) or z == zz) and noise(37, x + z, n, 2) > .55:
                    k.put(c, x1 - 1 if x == x1 else x2 + 1 if x == x2 else x, f + 4, zz - 1 if z == zz and x not in (x1, x2) else z, "minecraft:packed_ice")
        for z in (zz + 3, zz + 9):
            k.put(c, mid, f + 6, z, "minecraft:sea_lantern")
        if n != 1:
            for x in (x1 + 1, x1 + 4, x2 - 3, x2) if n == 0 else (x1 + 1, x1 + 4, x2 - 3, x2):
                for z in range(zz + 1, 14):
                    if z in (9,) or x == mid:
                        continue
                    k.put(c, x, f + 1, z, st("functionalstorage:birch_4", facing="west", subfacing="west", locked=False) if False else "jurassicreborn:araucaria_planks")
                    if z % 4 == 2:
                        k.put(c, x, f + 1, z, BARREL)
                    k.put(c, x, f + 2, z, pick(rng, (S("refurbished_furniture:birch_crate", open=False), 4), (S("minecraft:chiseled_bookshelf", facing="west"), 2), ("supplementaries:jar", 1)))
                    if rng.random() < .5:
                        k.put(c, x, f + 3, z, pick(rng, S("refurbished_furniture:birch_crate", open=False), "minecraft:potted_fern", "minecraft:flower_pot"))
            chest(c, x1 + 2, f + 1, zz, "p19_polar_seed_vault", "south")
            chest(c, x2 - 1, f + 1, zz, "p19_polar_seed_vault", "south", barrel=True)
            for x in (mid, mid + 1):
                drawers(c, x, f + 1, zz, "south", 3)
    # DNA bank in the middle vault: a ring of cryo columns around the archive, four of them already empty.
    zc = 9
    for i in range(10):
        a = (i + .5) * math.tau / 10
        x, z = round(cx + math.cos(a) * 4.6), round(zc + math.sin(a) * 4.4)
        k.put(c, x, f + 1, z, "immersiveengineering:sheetmetal_steel")
        empty = i in (1, 2, 5, 8)
        for v in (2, 3):
            k.put(c, x, f + v, z, "minecraft:light_gray_stained_glass" if empty else "minecraft:blue_ice")
        k.put(c, x, f + 4, z, "immersiveengineering:sheetmetal_steel")
        k.put(c, x, f + 5, z, "factory_blocks:small_pipes")
    disc(c, cx, f, zc, 2.4, "minecraft:orange_terracotta")
    for dx in (-1, 0, 1):
        eq(c, cx + dx, f + 1, zc, "jurassicreborn:dna_storage")
    k.put(c, cx, f + 2, zc, st("jurassicreborn:display_block"))
    chest(c, cx - 5, f + 1, 15, "p19_polar_dna_bank", "east")
    k.put(c, cx + 5, f + 1, 15, BARREL)

    # Laboratory, south-west.
    shell(c, 4, f - 1, 23, 18, f + 5, 35, "minecraft:smooth_sandstone", "minecraft:stone", CONC)
    k.fill(c, 5, f, 24, 17, f, 34, "jurassicreborn:araucaria_planks")
    k.fill(c, 4, f - 1, 23, 18, f + 6, 23, CONC)
    opening(c, 11, f + 1, 23, "mcwdoors:metal_windowed_door", "south")
    k.fill(c, 5, f + 3, 35, 17, f + 3, 35, "minecraft:orange_terracotta")
    for i, m in enumerate(("dna_extractor", "dna_sequencer", "dna_synthesizer")):
        eq(c, 5, f + 1, 26 + i * 3, "jurassicreborn:" + m, facing="east")
        k.put(c, 5, f + 1, 27 + i * 3, "minecraft:smooth_quartz")
        k.put(c, 5, f + 2, 27 + i * 3, S("cluttered:assorted_glass_jars", facing="east", waterlogged=False))
    eq(c, 17, f + 1, 26, "jurassicreborn:incubator", facing="west")
    eq(c, 17, f + 1, 28, "jurassicreborn:embryonic_machine", facing="west", dish=False, tubes=False)
    eq(c, 17, f + 1, 31, "refurbished_furniture:light_fridge", facing="west")
    k.put(c, 17, f + 2, 31, S("refurbished_furniture:light_freezer", facing="west", open=False))
    k.fill(c, 9, f + 1, 28, 13, f + 1, 29, "minecraft:smooth_quartz")
    for x, s in ((9, "supplementaries:jar"), (10, S("cluttered:book_open", facing="south", waterlogged=False)), (12, "minecraft:brewing_stand"), (13, S("refurbished_furniture:computer", facing="south", powered=False))):
        k.put(c, x, f + 2, 28 if x != 13 else 29, s)
    for x in (10, 12):
        k.put(c, x, f + 1, 31, st("refurbished_furniture:jungle_chair", facing="north", tucked=False))
    for x in range(8, 15, 2):
        k.put(c, x, f + 1, 34, "minecraft:grass_block")
        k.put(c, x + 1, f + 1, 34, "minecraft:grass_block")
        k.put(c, x, f + 2, 34, "minecraft:dead_bush" if x == 8 else "minecraft:fern")
        k.put(c, x, f + 4, 34, "minecraft:sea_lantern")
    for x in (8, 14):
        k.put(c, x, f + 5, 27, "minecraft:sea_lantern")
    chest(c, 15, f + 1, 24, "p19_polar_dna_bank", "south")

    # Plant room, south-east: freezers, tank, ducts up to the vents.
    shell(c, 28, f - 1, 23, 42, f + 5, 35, CONC, "minecraft:stone", CONC)
    k.fill(c, 29, f, 24, 41, f, 34, "tfmg:factory_floor")
    k.fill(c, 28, f - 1, 23, 42, f + 6, 23, CONC)
    opening(c, 35, f + 1, 23, "mcwdoors:metal_warning_door", "south")
    for x in (30, 32, 38, 40):
        eq(c, x, f + 1, 33, "tfmg:freezer")
        pipe(c, [(x, f + 2, 33), (x, f + 4, 33)], "tfmg:steel_pipe", ("down", "north"))
    pipe(c, [(29, f + 4, 32), (41, f + 4, 32)], "tfmg:steel_pipe")
    vessel(c, 34, f + 1, 32, 2, 3, "tfmg:steel_fluid_tank")
    eq(c, 41, f + 1, 27, "immersiveengineering:capacitor_lv")
    eq(c, 41, f + 1, 28, "immersiveengineering:capacitor_lv")
    k.fill(c, 41, f + 1, 25, 41, f + 3, 25, "factory_blocks:metalbox")
    k.put(c, 40, f + 2, 25, S("immersiveengineering:warning_sign_electric", facing="west")) if False else None
    k.fill(c, 29, f + 1, 26, 29, f + 1, 29, "minecraft:spruce_planks")
    k.put(c, 29, f + 2, 27, S("minecraft:lantern", hanging=False, waterlogged=False))
    k.put(c, 29, f + 1, 30, BARREL)
    for x in (32, 38):
        k.put(c, x, f + 5, 27, "minecraft:sea_lantern")
    # Two exhaust necks break the snow beside the wedge.
    for x, z in ((36, 30), (12, 32)):
        y = tops[x, z]
        k.fill(c, x, y - 2, z, x + 1, y + 2, z + 1, "immersiveengineering:sheetmetal_steel")
        for a in (0, 1):
            k.put(c, x + a, y + 3, z, k.stair("immersiveengineering:stairs_concrete", "south"))
            k.put(c, x + a, y + 2, z + 1, "factory_blocks:vent")
    for x, z, h in ((5, 40, 9), (41, 44, 8), (39, 50, 7), (7, 12, 8)):
        if (x, z) in tops:
            k.tree(c, x, tops[x, z] + 1, z, "spruce", rng, h)
    k.finish(c)
    snow(c, 5, (0, 24, 46, 62), 4, .8)
    c.finished = True
    return c


# --------------------------------------------------------------------------- deep dish

DISH_LOOT = {
    "p19_terra_deep_dish": table((3, [("paper", 4), ("redstone", 3), ("copper_ingot", 3), ("bread", 2), ("glass_pane", 2)]),
                                 (2, [("create:electron_tube", 2), ("computercraft:disk", 2), ("immersiveengineering:component_electronic", 2), ("immersiveengineering:wirecoil_copper", 3)]),
                                 (1, [("spyglass", 1), ("map", 2), ("quartz", 3)]))}


def paraboloid(c, v, n, R, f, face, rib, back):
    """Refletor de raio R com vértice v e eixo unitário n; nervuras radiais e anéis no dorso."""
    e1 = (-n[2], 0, n[0])
    L = math.hypot(*e1)
    e1 = tuple(a / L for a in e1)
    e2 = (n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2], n[0] * e1[1] - n[1] * e1[0])
    m = R + 3
    for x in range(round(v[0]) - m, round(v[0]) + m + 1):
        for y in range(round(v[1]) - m, round(v[1]) + m + 1):
            for z in range(round(v[2]) - m, round(v[2]) + m + 1):
                p = (x - v[0], y - v[1], z - v[2])
                t = sum(a * b for a, b in zip(p, n))
                a, b = sum(q * w for q, w in zip(p, e1)), sum(q * w for q, w in zip(p, e2))
                rho = math.hypot(a, b)
                s = t - rho * rho / (4 * f)
                if rho > R + .3:
                    continue
                if -.62 < s <= .62:
                    k.put(c, x, y, z, rib if rho > R - .8 else face)
                elif -1.9 < s <= -.62 and rho < R - .5:
                    ang = math.atan2(b, a) / math.tau * 12 % 1
                    if min(ang, 1 - ang) * math.tau / 12 * rho < .6 or abs(rho - R * .55) < .6 or rho < 2.6:
                        k.put(c, x, y, z, back, keep=True)
    rim = [tuple(v[i] + n[i] * R * R / (4 * f) + e1[i] * math.cos(q) * R + e2[i] * math.sin(q) * R for i in range(3)) for q in (math.pi / 2, math.pi / 2 + math.tau / 3, math.pi / 2 - math.tau / 3)]
    return rim, tuple(v[i] + n[i] * f * 1.55 for i in range(3))


@natural("p19_terra_deep_dish", title="Radiotelescópio Cume Branco", category="ciência", function="Escuta de céu profundo e enlace de longa distância",
         era=5, organization="Atlas Aerospace", biomes=["minecraft:snowy_slopes", "minecraft:grove", "minecraft:frozen_peaks", "minecraft:jagged_peaks", "biomesoplenty:crag",
                                                         "biomesoplenty:snowy_fir_clearing", "regions_unexplored:icy_heights", "regions_unexplored:mountains"],
         placement=place("land", 6, 60, 1, 52), loot=DISH_LOOT, validation="pendente",
         floors=[("Controle e alojamento", 6, 11, 9), ("Mirante de operação", 12, 17, 15), ("Trilho de azimute", 6, 20, 13)],
         manual=["A antena é cenário e está travada. Sinal, rede e programa são montagem do jogador nos computadores recuperados.",
                 "O gerador do anexo está sem combustível e desligado do quadro."],
         recovery="Computadores, monitores, modem e gerador saem com picareta. O refletor devolve chapa metálica comum.")
def deep_dish():
    rng = random.Random(1930)
    c = canvas(63, 45, 51)
    g = 6
    ground(c, g, "minecraft:snow_block", "minecraft:stone", seed=29, margin=8, patch=("minecraft:stone", .68))
    # --- pedestal: concrete drum, rail ring, turning frame
    px, pz = 42, 25
    for y in range(g - 2, g + 1):
        disc(c, px, y, pz, 11, CONC)
    disc(c, px, g + 1, pz, 11, CONC, 7.6)
    disc(c, px, g + 1, pz, 7.4, AIR)
    disc(c, px, g + 2, pz, 9.3, "create:industrial_iron_block", 8.6)
    disc(c, px, g + 1, pz, 11.4, k.slab("immersiveengineering:slab_concrete"), 10.7)
    for y in range(g + 1, g + 6):
        disc(c, px, y, pz, 3, CONC, 2.2)
        disc(c, px, y, pz, 2.1, AIR)
    disc(c, px, g + 6, pz, 3.4, "minecraft:polished_andesite")
    n = (-.42, .66, .62)
    q = math.hypot(*n)
    n = tuple(a / q for a in n)
    v = (px + .5, g + 17.0, pz - 3.5)
    # Two braced side frames carrying the elevation axis (axis is horizontal, perpendicular to n).
    hx, hz = -n[2] / math.hypot(n[0], n[2]), n[0] / math.hypot(n[0], n[2])
    fx, fz = n[0] / math.hypot(n[0], n[2]), n[2] / math.hypot(n[0], n[2])
    steel, white = "immersiveengineering:sheetmetal_steel", "ad_astra:iron_plating"
    for s in (-1, 1):
        ax, az = v[0] + hx * 7 * s - n[0] * 3, v[2] + hz * 7 * s - n[2] * 3
        ay = v[1] - 2.5
        for t in (-7, 6):
            fx0, fz0 = px + hx * 6.2 * s + fx * t, pz + hz * 6.2 * s + fz * t
            line(c, (round(fx0), g + 3, round(fz0)), (round(ax), round(ay), round(az)), steel)
            line(c, (round(fx0) + 1, g + 3, round(fz0)), (round(ax) + 1, round(ay), round(az)), steel)
            tube(c, (fx0 - hx * .6, g + 3, fz0 - hz * .6), (fx0 + hx * 1.6, g + 3, fz0 + hz * 1.6), 1, "minecraft:gray_concrete")
        a = [(px + hx * 6.2 * s + fx * t * .55, pz + hz * 6.2 * s + fz * t * .55) for t in (-7, 6)]
        line(c, (round(a[0][0]), g + 9, round(a[0][1])), (round(a[1][0]), g + 9, round(a[1][1])), white)
        tube(c, (ax - hx * 1.5, ay, az - hz * 1.5), (ax + hx * 1.5, ay, az + hz * 1.5), 2, white, "create:industrial_iron_block")
        line(c, (round(ax), round(ay), round(az)), (round(v[0] - n[0] * 2), round(v[1] - n[1] * 2), round(v[2] - n[2] * 2)), steel, thick=0)
    for t in (-7, 6):
        b = [(px + hx * 6.2 * s + fx * t, pz + hz * 6.2 * s + fz * t) for s in (-1, 1)]
        line(c, (round(b[0][0]), g + 4, round(b[0][1])), (round(b[1][0]), g + 4, round(b[1][1])), steel)
    k.fill(c, px, g + 7, pz, px, g + 12, pz, "minecraft:gray_concrete")
    # Counterweight on the back.
    tube(c, (v[0] - n[0] * 2, v[1] - n[1] * 2, v[2] - n[2] * 2), (v[0] - n[0] * 8, v[1] - n[1] * 8 + 1, v[2] - n[2] * 8), 1, steel)
    tube(c, (v[0] - n[0] * 7, v[1] - n[1] * 7 + 1, v[2] - n[2] * 7), (v[0] - n[0] * 10, v[1] - n[1] * 10 + 1, v[2] - n[2] * 10), 2.4, "minecraft:gray_concrete", "minecraft:gray_concrete")
    rim, focus = paraboloid(c, v, n, 14, 9.5, "minecraft:white_concrete", "minecraft:light_gray_concrete", steel)
    for p in rim:
        line(c, tuple(round(a) for a in p), tuple(round(a) for a in focus), "immersiveengineering:sheetmetal_iron", keep=True)
    tube(c, focus, tuple(focus[i] + n[i] * 3 for i in range(3)), 1.6, "minecraft:yellow_concrete", "minecraft:gray_concrete")
    tube(c, tuple(v[i] + n[i] for i in range(3)), tuple(v[i] + n[i] * 4 for i in range(3)), 1.5, "minecraft:light_gray_concrete", "minecraft:gray_concrete", .6)
    # Door and equipment in the drum, access steps on the west.
    k.fill(c, px - 11, g + 1, pz - 1, px - 3, g + 4, pz + 1, AIR)
    k.fill(c, px - 11, g, pz - 1, px - 3, g, pz + 1, "minecraft:polished_andesite")
    opening(c, px - 3, g + 1, pz, "mcwdoors:metal_warning_door", "east")
    eq(c, px + 1, g + 1, pz, "ae2:drive", facing="west", spin=0)
    k.put(c, px + 1, g + 2, pz, "factory_blocks:circuit")
    chest(c, px, g + 1, pz + 1, "p19_terra_deep_dish", "north")
    k.put(c, px, g + 1, pz - 1, "factory_blocks:metalbox")
    k.put(c, px, g + 5, pz, S("minecraft:lantern", hanging=True, waterlogged=False))

    # --- control building: long low hall, two-storey lookout, generator annex
    at = ATLAS.with_(wall="minecraft:white_concrete", accent="minecraft:polished_andesite", roof="minecraft:light_gray_concrete")
    hall = k.Building(c, 5, 8, 19, 30, g, 1, 6, at, rng, bay=5)
    hall.shell(bands=False).windows(("west", "north"), h=2, lintel=True)
    hall.flat_roof(True, False)
    look = k.Building(c, 15, 27, 27, 39, g, 2, 6, at, rng, bay=4)
    look.shell()
    look.windows(("west", "south"), h=2, floors=[0])
    for side in ("east", "north", "south"):
        look.curtain_wall(side, 0, 99, [1])
    look.flat_roof(True, False)
    k.fill(c, 14, g + 13, 26, 28, g + 13, 40, k.slab("minecraft:smooth_stone_slab"), keep=True)
    k.fill(c, 16, g + 1, 28, 18, g + 4, 29, "minecraft:white_concrete")
    k.fill(c, 16, g + 1, 29, 17, g + 3, 29, AIR)
    k.fill(c, 16, g, 28, 17, g, 30, "minecraft:polished_andesite")
    for z in range(28, 31):
        k.fill(c, 16, g + 1, z, 17, g + 3, z, AIR)
    core = look.stair_core(18, 36, "x")
    # Raised roof of the hall with clerestory, breaks the flat line.
    k.fill(c, 9, g + 7, 11, 15, g + 8, 26, "minecraft:light_blue_stained_glass")
    k.fill(c, 10, g + 6, 12, 14, g + 8, 25, AIR)
    shed(c, 8, 10, 16, 27, g + 9, "west", "minecraft:light_gray_concrete", "minecraft:smooth_stone_slab", 6)
    for z in range(11, 27, 5):
        k.fill(c, 9, g + 6, z, 15, g + 6, z, "ad_astra:iron_plating")
    # Partitions of the hall: server | control (tall, middle) | crew.
    wall = "minecraft:white_concrete"
    k.fill(c, 7, g + 1, 15, 17, g + 5, 15, wall)
    k.fill(c, 7, g + 1, 24, 17, g + 5, 24, wall)
    k.fill(c, 10, g + 6, 15, 14, g + 8, 15, "minecraft:light_blue_stained_glass")
    k.fill(c, 10, g + 6, 24, 14, g + 8, 24, "minecraft:light_blue_stained_glass")
    opening(c, 12, g + 1, 15, "mcwdoors:metal_windowed_door", "north")
    opening(c, 12, g + 1, 24, "mcwdoors:metal_windowed_door", "south")
    room(c, 7, 10, 17, 14, g + 1, 5, "server", None, [(12, 15)], 3, "birch")
    room(c, 7, 25, 14, 28, g + 1, 5, "bedroom", None, [(12, 24)], 4, "birch", "blue")
    k.fill(c, 15, g + 1, 25, 15, g + 5, 28, wall)
    opening(c, 15, g + 1, 27, "mcwdoors:metal_windowed_door", "east")
    k.fill(c, 18, g + 1, 25, 18, g + 5, 27, "minecraft:white_concrete")
    # Control room: consoles face the dish through the east window.
    k.fill(c, 18, g + 2, 17, 18, g + 4, 22, "minecraft:light_blue_stained_glass")
    for z in range(17, 23):
        k.put(c, 16, g + 1, z, st("mcwfurnitures:birch_modern_desk", facing="east", connection="single"))
        if z in (17, 19, 21):
            eq(c, 16, g + 2, z, "computercraft:computer_normal", facing="west")
            k.put(c, 15, g + 1, z, st("refurbished_furniture:birch_chair", facing="east", tucked=False))
        elif z == 22:
            k.put(c, 16, g + 2, z, S("cluttered:book_open", facing="west", waterlogged=False))
    for z in (18, 19, 20, 21):
        for y in (3, 4):
            eq(c, 7, g + y, z, "computercraft:monitor_normal", facing="east", orientation="north")
        k.put(c, 7, g + 1, z, "factory_blocks:pgcircuit")
        k.put(c, 7, g + 2, z, k.slab("minecraft:smooth_stone_slab"))
    k.put(c, 11, g + 1, 19, st("handcrafted:birch_table"))
    k.put(c, 11, g + 1, 20, st("handcrafted:birch_table"))
    k.put(c, 11, g + 2, 19, st("supplementaries:globe", facing="south"))
    k.put(c, 11, g + 2, 20, "minecraft:white_carpet")
    chest(c, 8, g + 1, 23, "p19_terra_deep_dish", "north")
    for z in (17, 22):
        k.put(c, 12, g + 8, z, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, 12, g + 7, z, k.lantern(True))
    # Lookout: canteen below, lounge with telescope above.
    look.entrance("south", 21, 2, True)
    r = room(c, 19, 29, 25, 34, g + 1, 5, "cafe", k.CEILING_LIGHT_OFF, [(18, 29), (21, 35)], 9, "birch")
    ax, az = 24, 31
    k.fill(c, ax, g + 7, az, ax, g + 7, az, "minecraft:lightning_rod")
    k.put(c, ax, g + 8, az, S("minecraft:lightning_rod", facing="east", powered=False, waterlogged=False))
    for z in (29, 33):
        k.put(c, 25, g + 7, z, k.stair("minecraft:birch_stairs", "west"))
    k.put(c, 18, g + 7, 30, st("handcrafted:birch_desk", facing="east", color="none"))
    k.put(c, 18, g + 7, 31, st("handcrafted:birch_desk", facing="east", color="none"))
    k.put(c, 18, g + 8, 30, S("refurbished_furniture:computer", facing="east", powered=False))
    k.fill(c, 17, g + 7, 29, 17, g + 8, 32, "minecraft:bookshelf")
    k.put(c, 21, g + 7, 29, st("another_furniture:blue_sofa", facing="south", type="left"))
    k.put(c, 22, g + 7, 29, st("another_furniture:blue_sofa", facing="south", type="right"))
    chest(c, 17, g + 7, 33, "p19_terra_deep_dish", "east")
    for z in (30, 34):
        k.put(c, 21, g + 11, z, k.CEILING_LIGHT_OFF)
    # Generator annex under a vault, fuel tank outside.
    k.fill(c, 6, g, 32, 13, g, 42, CONC)
    k.walls(c, 6, g + 1, 32, 13, g + 3, 42, CONC)
    k.fill(c, 7, g + 1, 33, 12, g + 3, 41, AIR)
    vault(c, 6, 32, 13, 42, g + 3, "z", "immersiveengineering:sheetmetal_iron", 4, "immersiveengineering:sheetmetal_steel", 5, CONC)
    opening(c, 13, g + 1, 37, "mcwdoors:metal_warning_door", "west")
    eq(c, 9, g + 1, 36, "tfmg:regular_engine", facing="north", shaft_facing="north", engine_state="single", extended=False)
    eq(c, 9, g + 1, 35, "tfmg:generator", facing="south")
    eq(c, 7, g + 1, 34, "immersiveengineering:capacitor_lv")
    eq(c, 7, g + 1, 35, "immersiveengineering:capacitor_lv")
    pipe(c, [(9, g + 2, 36), (9, g + 5, 36)], "tfmg:steel_pipe", ("down",))
    k.put(c, 12, g + 1, 34, S("refurbished_furniture:workbench", facing="west", powered=False))
    k.put(c, 12, g + 1, 40, BARREL)
    k.put(c, 7, g + 1, 40, "immersiveengineering:wooden_barrel")
    k.put(c, 10, g + 6, 38, S("minecraft:lantern", hanging=True, waterlogged=False))
    chest(c, 12, g + 1, 33, "p19_terra_deep_dish", "south", barrel=True)
    vessel(c, 3, g + 1, 36, 2, 3, "tfmg:steel_fluid_tank")
    pipe(c, [(5, g + 1, 36), (6, g + 1, 36)], "tfmg:steel_pipe", ("west", "east"))
    # Cable bridge from the lookout to the drum.
    for x in range(28, px - 9):
        k.put(c, x, g + 5, pz + 5 + 1, "immersiveengineering:sheetmetal_steel")
        k.put(c, x, g + 6, pz + 6, "factory_blocks:cables")
        if x % 5 == 0:
            k.fill(c, x, g + 1, pz + 6, x, g + 4, pz + 6, "minecraft:polished_andesite")
    # Marked path (white line of Atlas) and flood lamps.
    for x in range(20, px - 10):
        for z in (pz - 1, pz, pz + 1):
            k.put(c, x, g, z, "minecraft:white_concrete" if z == pz and x % 4 < 2 else "minecraft:gray_concrete")
    k.fill(c, 19, g + 1, pz, 19, g + 2, pz, AIR)
    path(c, [(21, 41), (24, 47), (32, 48)], 3, rng, ["minecraft:gravel", "minecraft:andesite"], g)
    for x, z in ((30, 14), (55, 40), (32, 42)):
        k.fill(c, x, g + 1, z, x, g + 5, z, "minecraft:iron_bars")
        k.put(c, x, g + 6, z, "minecraft:sea_lantern")
    for x, z, r in ((56, 8, 3), (28, 6, 2), (58, 44, 2), (4, 4, 2)):
        rock(c, x, g + 1, z, r, ["minecraft:stone", "minecraft:andesite", "minecraft:packed_ice"], rng)
    for x, z, h in ((33, 5, 9), (25, 8, 8), (47, 41, 9), (57, 21, 8)):
        k.tree(c, x, g + 1, z, "spruce", rng, h)
    tidy(c)
    k.finish(c)
    snow(c, 9, None, 4, .74)
    c.finished = True
    return c
