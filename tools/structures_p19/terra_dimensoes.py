"""Bases fora da superfície comum: posto geotérmico da Helios no Nether e santuário de contenção no End."""
from structures_p19.terra_util import *

STEEL, IRON, CONC, LEAD = ("immersiveengineering:sheetmetal_steel", "immersiveengineering:sheetmetal_iron",
                           "immersiveengineering:concrete", "immersiveengineering:concrete_leaded")
GRATE = "immersiveengineering:steel_scaffolding_grate_top"
WARM = "minecraft:orange_concrete"
COOL = "minecraft:cyan_concrete"

GEO_LOOT = {"p19_nether_geothermal": table((3, [("iron_ingot", 3), ("coal", 3), ("quartz", 3), ("bread", 2), ("glowstone_dust", 2), ("magma_cream", 1)]),
                                           (2, [("create:andesite_alloy", 3), ("immersiveengineering:component_steel", 2), ("create:brass_ingot", 1), ("copper_ingot", 3)]),
                                           (1, [("fire_charge", 2), ("golden_carrot", 1), ("immersiveengineering:wirecoil_copper", 2)]))}


# Y absoluto pretendido: piso do convés (índice 13) em Y=44. O índice 0 cai em Y=31, a última camada do mar de lava,
# e as estacas entram na lava. Registro proposto: start_height {"absolute": 31}, sem project_start_to_heightmap,
# terrain_adaptation "none", step "underground_decoration", spacing 48. O volume de ar próprio abre a caverna.
@natural("p19_nether_geothermal", title="Posto geotérmico Fornalha Baixa", category="energia", function="Captação de calor da lava e geração a vapor",
       era=4, organization="Helios Energy", dimension="minecraft:the_nether",
       biomes=["minecraft:nether_wastes", "minecraft:basalt_deltas", "minecraft:crimson_forest", "minecraft:warped_forest"],
       placement=place("fixed", 31, 48, 1, 40), pool=[("p19_nether_geothermal", 1)], loot=GEO_LOOT, validation="visual",
       floors=[("Estacas e subida de lava", 0, 12, 8), ("Convés e casa de máquinas", 13, 19, 17), ("Controle elevado", 20, 27, 23)],
       manual=["Altura fixa: piso em Y=44, com o índice 0 da peça em Y=31, sobre o mar de lava.",
               "Caldeira, motores a vapor e geradores térmicos estão vazios e desligados. Água, lava e transmissão são ligadas pelo jogador.",
               "Leve proteção contra fogo: a grade do convés deixa ver a lava."],
       recovery="Motores a vapor, alternador, geradores térmicos e bombas saem com picareta ou chave do Create, sempre vazios.",
       compatibility="Core · sem alimentação · altura fixa pelo modo fixed do catálogo")
def geothermal():
    rng = random.Random(1940)
    c = canvas(51, 38, 45)
    g = 13
    # Own air: a flattened bubble, so the cavern edge is never a box.
    for x in range(51):
        for y in range(3, 38):
            for z in range(45):
                q = ((x - 24) / 26) ** 2 + ((z - 22) / 23) ** 2 + ((y - g) / 25) ** 2
                if q + noise(3, x, z + y, 6) * .25 < 1.05:
                    k.put(c, x, y, z, AIR)
    # Basalt shoulder on the east: the station leans on it.
    for x in range(33, 51):
        for z in range(2, 43):
            h = g - 1 + (x - 37) * .55 + noise(9, x, z, 5) * 5 - abs(z - 20) * .22
            edge = min(z - 1, 43 - z, 50 - x + 2)
            if edge < 4 and noise(2, x, z, 4) * 4 > edge:
                continue
            for y in range(max(0, round(h) - 13), min(36, round(h)) + 1):
                n = noise(5, x + y, z, 3)
                k.put(c, x, y, z, "minecraft:blackstone" if n > .62 else st("minecraft:basalt", axis="y") if n > .3 else "minecraft:netherrack")
            if x > 38 and noise(8, x, z, 2) > .8:
                k.fill(c, x, round(h), z, x, round(h) + rng.randint(1, 4), z, st("minecraft:basalt", axis="y"))

    def deck(x, z):
        if 9 <= x <= 36 and 6 <= z <= 36:
            return min(x - 9, 36 - x) + min(z - 6, 36 - z) >= 3
        return 2 <= x <= 9 and 12 <= z <= 24 and (x - 2) + min(z - 12, 24 - z) >= 2
    for x in range(51):
        for z in range(45):
            if not deck(x, z):
                continue
            rim = not all(deck(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            k.fill(c, x, g + 1, z, x, g + 8, z, AIR)
            k.put(c, x, g, z, WARM if rim and (x + z) % 4 < 2 else CONC if rim or z in (6, 21, 36) or x in (9, 22, 36) else GRATE if x < 13 or z > 30 else CONC)
            k.put(c, x, g - 1, z, STEEL if rim or x % 9 == 0 or z % 10 == 6 else AIR)
            if rim:
                k.put(c, x, g + 1, z, "minecraft:iron_bars")
    # Piles down to the lava, braced in pairs.
    piles = [(x, z) for x in (10, 18, 27, 34) for z in (8, 20, 33)] + [(3, 14), (3, 22)]
    for x, z in piles:
        k.fill(c, x, 0, z, x + 1, g - 2, z + 1, "tfmg:rebar_concrete" if x != 3 else LEAD)
        k.fill(c, x - 1, g - 2, z - 1, x + 2, g - 2, z + 2, LEAD)
        k.fill(c, x, 0, z, x + 1, 1, z + 1, "minecraft:polished_blackstone_bricks")
    for z in (8, 20, 33):
        for a, b in ((11, 18), (19, 27), (28, 34)):
            line(c, (a, 3, z), (b, g - 3, z), STEEL, keep=True)
            line(c, (a, g - 3, z), (b, 3, z), STEEL, keep=True)
    # Three lava risers and the manifold that feeds the exchangers.
    for i, z in enumerate((14, 18, 22)):
        for y in range(0, g + 5):
            disc(c, 6, y, z, 1, WARM if y % 5 == 3 else "tfmg:heavy_machinery_casing" if y in (0, g, g + 4) else STEEL)
            if y > 0:
                k.put(c, 6, y, z, "minecraft:magma_block" if y < 3 else "minecraft:gray_concrete")
        eq(c, 6, g + 5, z, "tfmg:steel_mechanical_pump", facing="up")
        pipe(c, [(6, g + 6, z), (6, g + 7, z), (11, g + 7, z)], "tfmg:steel_pipe", ("down",))
    pipe(c, [(11, g + 7, 12), (11, g + 7, 24)], "tfmg:steel_pipe")
    pipe(c, [(11, g + 7, 18), (15, g + 7, 18)], "tfmg:steel_pipe", (None, "east"))

    # --- turbine hall
    x1, x2, z1, z2 = 14, 31, 9, 25
    k.walls(c, x1, g + 1, z1, x2, g + 6, z2, "minecraft:white_concrete")
    k.fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:light_gray_concrete")
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            if (x - x1) % 4 == 1:
                s = -1 if z == z1 else 1
                k.fill(c, x, g + 1, z + s, x, g + 6, z + s, LEAD)
                k.put(c, x, g + 7, z + s, k.stair("immersiveengineering:stairs_concrete", "south" if s < 0 else "north"))
            elif (x - x1) % 4 != 1:
                k.fill(c, x, g + 3, z, x, g + 5, z, "minecraft:light_blue_stained_glass_pane")
                k.put(c, x, g + 1, z, WARM)
    vault(c, x1, z1, x2, z2, g + 7, "x", IRON, 6, STEEL, 4, "minecraft:white_concrete")
    for x in range(x1 + 3, x2 - 2, 4):                 # ridge ventilators
        k.fill(c, x, g + 13, 16, x + 1, g + 14, 18, STEEL)
        k.put(c, x, g + 14, 17, "factory_blocks:vent")
        k.put(c, x + 1, g + 14, 17, "factory_blocks:vent")
    k.fill(c, x1 + 1, g + 12, 17, x2 - 1, g + 12, 17, STEEL)
    for x in (18, 22, 26, 30):                       # lights under the ridge purlin
        k.put(c, x, g + 11, 17, S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))
    for z in (12, 22):
        k.fill(c, x1 + 1, g + 7, z, x2 - 1, g + 7, z, st("create:metal_girder", x=True, z=False, top=False, bottom=False))
    k.fill(c, 24, g + 8, 11, 25, g + 8, 23, "minecraft:yellow_concrete")
    k.fill(c, 24, g + 5, 17, 24, g + 7, 17, S("minecraft:chain", axis="y", waterlogged=False))
    # Helios mark on both gables: the sun cut by a line.
    for x, s in ((x1 - 1, -1), (x2 + 1, 1)):
        for dz in range(-3, 4):
            for dy in range(-3, 4):
                if math.hypot(dz, dy) <= 3.3 and dy != 0:
                    k.put(c, x, g + 9 + dy, 17 + dz, WARM)
                elif dy == 0:
                    k.put(c, x, g + 9, 17 + dz, k.slab("minecraft:smooth_quartz_slab"))
    # Boiler with engines on two faces, shared shaft, flywheel and alternator.
    for x in range(18, 21):
        for z in range(16, 19):
            k.put(c, x, g + 1, z, "minecraft:polished_blackstone_bricks")
    for x, z in ((18, 17), (20, 17), (19, 16)):
        k.put(c, x, g + 1, z, "minecraft:magma_block")
    vessel(c, 18, g + 2, 16, 3, 4, "create:fluid_tank")
    for z in (16, 18):
        eq(c, 21, g + 3, z, "create:steam_engine", face="wall", facing="east")
        k.fill(c, 23, g + 1, z, 23, g + 2, z, "create:andesite_casing")
    k.fill(c, 23, g + 3, 14, 23, g + 3, 20, st("create:shaft", axis="z"))
    k.put(c, 23, g + 3, 20, st("create:flywheel", axis="z"))
    k.fill(c, 23, g + 1, 14, 23, g + 2, 14, "create:andesite_casing")
    eq(c, 23, g + 3, 13, "createaddition:alternator", facing="south")
    k.fill(c, 23, g + 1, 13, 23, g + 2, 13, "create:brass_casing")
    pipe(c, [(15, g + 7, 18), (15, g + 5, 18), (17, g + 5, 18)], "tfmg:steel_pipe", (None, "east"))
    k.put(c, 19, g + 6, 17, st("create:steam_whistle", facing="south", wall=False, size="medium"))
    # Dry side: thermal generators, capacitors and the switchboard.
    for z in (11, 13, 15):
        eq(c, 29, g + 1, z, "powah:thermo_generator_basic")
        k.put(c, 29, g + 2, z, "factory_blocks:large_pipes")
        pipe(c, [(29, g + 3, z), (29, g + 6, z)], "tfmg:steel_pipe", ("down",))
    pipe(c, [(29, g + 6, 11), (29, g + 6, 15)], "tfmg:steel_pipe")
    for z in (19, 20, 21):
        eq(c, 30, g + 1, z, "immersiveengineering:capacitor_lv")
        k.put(c, 30, g + 2, z, "factory_blocks:circuit" if z != 20 else "factory_blocks:metalbox")
    k.put(c, 28, g + 1, 23, S("refurbished_furniture:workbench", facing="north", powered=False))
    k.put(c, 27, g + 1, 23, S("minecraft:grindstone", face="floor", facing="north"))
    k.put(c, 26, g + 1, 23, BARREL)
    k.put(c, 26, g + 2, 23, "minecraft:cyan_carpet")
    chest(c, 16, g + 1, 11, "p19_nether_geothermal", "south")
    for z in range(10, 25):                          # hot lane and cold lane on the floor
        k.put(c, 16, g, z, WARM)
        k.put(c, 26, g, z, COOL)
    k.fill(c, 14, g + 1, 13, 14, g + 3, 14, AIR)
    wide_door(c, 14, g + 1, 13, "mcwdoors:metal_warning_door", "east", 0, 1)
    k.fill(c, 13, g + 4, 12, 13, g + 4, 15, "tfmg:yellow_caution_block")
    wide_door(c, 21, g + 1, 25, "mcwdoors:metal_warning_door", "north", 1, 0)

    # --- control cabin on stilts, reached by an outside stair
    a1, a2, b1, b2, f = 13, 24, 28, 36, g + 6
    for x in (a1, a2):
        for z in (b1, b2 - 1):
            k.fill(c, x, g + 1, z, x, f - 1, z, LEAD)
    k.fill(c, a1, f, b1, a2, f, b2, CONC)
    k.walls(c, a1, f + 1, b1, a2, f + 5, b2, "minecraft:white_concrete")
    k.fill(c, a1 + 1, f + 1, b1 + 1, a2 - 1, f + 5, b2 - 1, AIR)
    for z in (b1, b2):
        k.fill(c, a1 + 1, f + 2, z, a2 - 1, f + 4, z, "minecraft:light_blue_stained_glass")
        for x in range(a1, a2 + 1, 4):
            k.fill(c, x, f + 1, z, x, f + 5, z, LEAD)
    k.fill(c, a1, f + 2, b1 + 2, a1, f + 4, b2 - 2, "minecraft:light_blue_stained_glass")
    k.fill(c, a1 - 1, f + 6, b1 - 1, a2 + 1, f + 6, b2 + 1, "minecraft:light_gray_concrete")
    k.ring(c, a1 - 1, f + 7, b1 - 1, a2 + 1, b2 + 1, k.slab("minecraft:smooth_quartz_slab"))
    k.fill(c, a1, f + 5, b1, a2, f + 5, b1, WARM)
    k.hvac(c, a1 + 2, f + 7, b1 + 3, 3, 2, rng)
    mast(c, a2 - 1, f + 7, f + 10, b1 + 2)
    flight(c, 30, g + 1, 31, "west", 6, "immersiveengineering:stairs_steel_scaffolding_grate_top", 2, "minecraft:iron_bars")
    k.fill(c, 31 - 7, f, 31, 31 - 6, f, 32, GRATE)
    for u in (31, 32):
        k.fill(c, a2, f + 1, u, a2, f + 2, u, AIR)
    wide_door(c, a2, f + 1, 31, "mcwdoors:metal_windowed_door", "west", 0, 1)
    for x in range(a1 + 2, a2 - 1):
        if x % 4 == 1:
            continue
        k.put(c, x, f + 1, b1 + 1, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:metalbox")
    eq(c, a1 + 3, f + 2, b1 + 1, "computercraft:computer_normal", facing="south")
    eq(c, a1 + 5, f + 2, b1 + 1, "create:stressometer", facing="south", axis_along_first=False)
    k.put(c, a1 + 7, f + 2, b1 + 1, S("refurbished_furniture:computer", facing="south", powered=False))
    for x in (a1 + 3, a1 + 7):
        k.put(c, x, f + 1, b1 + 3, st("refurbished_furniture:birch_chair", facing="north", tucked=False))
    k.put(c, a1 + 1, f + 1, b2 - 2, st("mcwfurnitures:spruce_wardrobe", facing="east", connection="bottom", hinge="left"))
    k.put(c, a1 + 1, f + 2, b2 - 2, st("mcwfurnitures:spruce_wardrobe", facing="east", connection="top", hinge="left"))
    k.put(c, a1 + 4, f + 1, b2 - 1, st("another_furniture:orange_sofa", facing="north", type="left"))
    k.put(c, a1 + 5, f + 1, b2 - 1, st("another_furniture:orange_sofa", facing="north", type="right"))
    k.put(c, a1 + 7, f + 1, b2 - 1, S("refurbished_furniture:light_fridge", facing="north", open=False))
    k.put(c, a1 + 7, f + 2, b2 - 1, S("refurbished_furniture:light_freezer", facing="north", open=False))
    chest(c, a1 + 9, f + 1, b2 - 1, "p19_nether_geothermal", "north")
    for x in (a1 + 3, a1 + 8):
        k.put(c, x, f + 5, b1 + 4, k.CEILING_LIGHT_OFF)
    # Under the cabin: spare parts under tarps.
    for x, z in ((15, 33), (16, 33), (15, 34), (21, 34)):
        k.put(c, x, g + 1, z, S("refurbished_furniture:spruce_crate", open=False))
    k.fill(c, 15, g + 2, 33, 16, g + 2, 33, "minecraft:gray_carpet")
    k.put(c, 18, g + 1, 34, "immersiveengineering:wooden_barrel")

    # --- twin stacks and radiator bank on the shoulder side
    for i, z in enumerate((12, 20)):
        for y in range(g - 2, g + 20 - i * 4):
            t = (y - g) / 20
            disc(c, 41, y, z, 2.6 - t * .8, WARM if y in (g + 12 - i * 4, g + 13 - i * 4) else "immersiveengineering:concrete_brick" if y < g + 3 else "tfmg:concrete", 1.5 - t * .6)
        disc(c, 41, g - 2, z, 3.4, LEAD)
        disc(c, 41, g + 20 - i * 4, z, 2.3, STEEL, 1.2)
        tube(c, (32, g + 5, z), (39, g + 5, z), 1.2, STEEL, "minecraft:gray_concrete")
        for x in (35, 38):
            tube(c, (x, g + 5, z), (x + .6, g + 5, z), 1.9, LEAD)
            k.fill(c, x, g + 1, z, x, g + 3, z, STEEL, keep=True)
    for x in range(28, 34):
        for y in (1, 2, 3):
            k.put(c, x, g + y, 35, "factory_blocks:gvent" if y < 3 else COOL)
    pipe(c, [(27, g + 1, 35), (27, g + 1, 34)], "tfmg:steel_pipe", ("east",))
    # Lookout pier with a rail gap closed by chain.
    chest(c, 34, g + 1, 28, "p19_nether_geothermal", "west", barrel=True)
    for x, z in ((12, 9), (12, 33), (33, 27)):
        k.fill(c, x, g + 1, z, x, g + 4, z, "minecraft:iron_bars")
        k.put(c, x, g + 5, z, "minecraft:shroomlight")
    # Stair cut in the basalt, the overland way in.
    for i in range(7):
        x = 37 + i
        k.fill(c, x, g - 1 + i // 2, 27, x, g + i // 2, 29, "minecraft:polished_blackstone_bricks")
        k.fill(c, x, g + 1 + i // 2, 27, x, g + 6 + i // 2, 29, AIR)
    k.fill(c, 35, g + 1, 28, 37, g + 2, 28, AIR)
    k.fill(c, 34, g + 1, 27, 36, g + 1, 27, AIR)
    return c


# --------------------------------------------------------------------------- end

END_LOOT = {
    "p19_end_containment": table((3, [("paper", 3), ("book", 3), ("candle", 3), ("chorus_fruit", 3), ("glass_bottle", 2)]),
                                 (2, [("ender_pearl", 3), ("amethyst_shard", 3), ("ars_nouveau:source_gem", 3), ("quartz", 3)]),
                                 (1, [("botania:mana_pearl", 2), ("echo_shard", 1), ("spyglass", 1), ("popped_chorus_fruit", 3)])),
    "p19_end_containment_log": table((2, [("paper", 4), ("book", 3), ("ink_sac", 2)]), (1, [("computercraft:disk", 3), ("ae2:calculation_processor", 1), ("clock", 2)]))}


@natural("p19_end_containment", title="Santuário do Anel Aberto", category="ciência", function="Vigília e contenção, hoje sem nada dentro",
         era=8, organization="Aether Institute", dimension="minecraft:the_end", biomes=["minecraft:end_highlands", "minecraft:end_midlands"],
         placement=place("land", 11, 84, 1, 52), loot=END_LOOT, validation="visual",
         floors=[("Claustro e praça", 11, 17, 14), ("Interior da esfera", 15, 27, 19)],
         manual=["A esfera está aberta e vazia. As correntes são só estrutura.",
                 "Mesa, pedestais e braseiro voltam a funcionar com fonte trazida pelo jogador; os computadores ligam isolados.",
                 "Os alojamentos têm esteiras: cama explode no End."],
         recovery="Pedestais, braseiro ritual, mesa do escriba e computadores saem com picareta.", compatibility="Core · sem alimentação · com Directorate")
def end_containment():
    rng = random.Random(1950)
    c = canvas(55, 40, 55)
    g, cx, cz = 11, 27, 27
    # Island root: irregular disc that tapers, so it grips highlands and overhangs without a flat box.
    for x in range(55):
        for z in range(55):
            d = math.hypot(x - cx, z - cz)
            r = 24.5 + noise(4, x, z, 6) * 4 - 2
            if d > r:
                continue
            deep = round((1 - (d / r) ** 1.6) * 11 + noise(6, x, z, 3) * 2)
            for y in range(max(0, g - deep), g + 1):
                k.put(c, x, y, z, "minecraft:end_stone")
            k.fill(c, x, g + 1, z, x, 39, z, AIR)
    for z in range(46, 55):                 # tongue of rock that takes the path to the rim
        w = 5 - (z - 46) // 4 + round(noise(8, z, 1, 3) * 2)
        for x in range(cx - w, cx + w + 1):
            k.fill(c, x, g - 1 - (54 - z) // 3, z, x, g, z, "minecraft:end_stone", keep=True)
            k.fill(c, x, g + 1, z, x, g + 9, z, AIR)
    base, dark = "minecraft:end_stone_bricks", "minecraft:deepslate_bricks"
    # Plaza with the drawing; the circle is left unclosed to the south.
    disc(c, cx, g, cz, 13.5, "minecraft:polished_deepslate")
    for r, s in ((13.2, "minecraft:quartz_bricks"), (9.4, "minecraft:dark_prismarine"), (6, "minecraft:quartz_bricks")):
        disc(c, cx, g, cz, r, s, r - .8)
    for i in range(300):
        a = math.radians(100) + i / 300 * math.tau * .94
        rr = 12.4 - i / 300 * 6
        k.put(c, round(cx + math.cos(a) * rr), g, round(cz + math.sin(a) * rr), "minecraft:quartz_block")
    # Cloister: open horseshoe, colonnade inside, wall outside, roof of dark prismarine.
    gap = math.radians(38)
    for x in range(55):
        for z in range(55):
            d = math.hypot(x - cx, z - cz)
            a = (math.atan2(z - cz, x - cx) - math.pi / 2 + math.pi) % math.tau - math.pi   # 0 = south
            if not 14.6 < d < 22.6 or abs(a) < gap:
                continue
            end = abs(a) < gap + .8 / d * 1.2
            wall = d > 21.4
            k.put(c, x, g, z, "minecraft:polished_andesite" if d < 21.4 else dark)
            k.put(c, x, g - 1, z, dark)
            if wall or end:
                k.fill(c, x, g + 1, z, x, g + 6, z, dark if end or wall and (x + z) % 9 else "minecraft:polished_deepslate")
                k.fill(c, x, g + 1, z, x, g + 2, z, base)
            u = (d - 14.6) / 8
            roof = g + 7 + round(math.sin(min(1, u * 1.15) * math.pi) * 2.4)
            k.fill(c, x, g + 6 if d < 15.7 else roof, z, x, roof, z, "minecraft:dark_prismarine" if d > 15.7 else "minecraft:quartz_bricks")
            if roof > g + 7 and not end and not wall:
                k.fill(c, x, g + 7, z, x, roof - 1, z, AIR)
            if wall:
                k.fill(c, x, g + 6, z, x, roof, z, dark)
                k.put(c, x, g + 6, z, "minecraft:quartz_bricks")
    for i in range(-13, 14):                    # columns and outer buttresses
        a = math.pi / 2 + i * math.radians(11.4) + math.pi
        ox, oz = math.cos(a), math.sin(a)
        off = abs((a - math.pi / 2 + math.pi) % math.tau - math.pi)
        if off < gap + .05:
            continue
        x, z = round(cx + ox * 15), round(cz + oz * 15)
        k.fill(c, x, g + 1, z, x, g + 6, z, S("minecraft:quartz_pillar", axis="y"))
        k.put(c, x, g + 1, z, "minecraft:chiseled_quartz_block")
        if i % 2 == 0:
            for r, top in ((23.2, 6), (24.2, 3)):
                bx, bz = round(cx + ox * r), round(cz + oz * r)
                k.fill(c, bx, g - 3, bz, bx, g + top, bz, "minecraft:polished_deepslate")
        else:
            wx, wz = round(cx + ox * 22), round(cz + oz * 22)
            k.fill(c, wx, g + 3, wz, wx, g + 5, wz, "minecraft:cyan_stained_glass")
    # Seven pylons lean in and hold the sphere with chains.
    sy = g + 11
    for i in range(7):
        a = -math.pi / 2 + i * math.tau / 7 + math.pi / 7 * 0
        if abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) < .35:
            continue
        p = [(cx + math.cos(a) * r, cz + math.sin(a) * r) for r in (12.6, 10.2)]
        tube(c, (p[0][0], g + 1, p[0][1]), (p[1][0], sy + 9, p[1][1]), 1.3, "minecraft:polished_deepslate", "minecraft:obsidian", .7)
        top = (round(p[1][0]), sy + 9, round(p[1][1]))
        k.put(c, top[0], top[1] + 1, top[2], "minecraft:sea_lantern")
        k.put(c, top[0], top[1] + 2, top[2], k.slab("minecraft:deepslate_brick_slab"))
        q = (round(cx + math.cos(a) * 5.4), sy + 3, round(cz + math.sin(a) * 5.4))
        axis = "x" if abs(math.cos(a)) > .7 else "z"
        line(c, (top[0], sy + 8, top[2]), q, S("minecraft:chain", axis=axis, waterlogged=False), keep=True)
        for v in (3, 7):
            f = v / (sy + 8 - g)
            k.put(c, round(p[0][0] + (p[1][0] - p[0][0]) * f), g + 1 + v, round(p[0][1] + (p[1][1] - p[0][1]) * f), "minecraft:cyan_concrete" if v == 3 else "minecraft:orange_concrete")
    # The sphere: lead and glass, one quarter slid open, inside swept clean.
    R = 6.4
    for x in range(cx - 8, cx + 9):
        for y in range(sy - 8, sy + 9):
            for z in range(cz - 8, cz + 9):
                dx, dy, dz = x - cx, y - sy, z - cz
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d > R + .35:
                    continue
                a = (math.atan2(dz, dx) - math.pi / 2 + math.pi) % math.tau - math.pi
                if d <= R - .65:
                    k.put(c, x, y, z, "minecraft:polished_deepslate" if dy == -5 else "minecraft:quartz_bricks" if dy == -4 else LEAD if dy < -5 else AIR)
                elif abs(a) < .62 and -4 < dy < 5:
                    k.put(c, x, y, z, AIR)
                elif abs(dy) <= 0 or min(abs(dx), abs(dz)) == 0 and abs(dx) + abs(dz) > 1:
                    k.put(c, x, y, z, "create:industrial_iron_block")
                else:
                    k.put(c, x, y, z, "minecraft:tinted_glass" if (dx + dy + dz) % 5 else LEAD)
    for s in (-1, 1):                       # the slid leaves
        for y in range(-3, 5):
            for z in range(0, 4):
                w = math.sqrt(max(0, R * R - y * y))
                k.put(c, round(cx + s * (w * .86 + 1.0)), sy + y, round(cz + 3.6 + z * .6), LEAD if y in (-3, 4) else "minecraft:tinted_glass", keep=True)
    disc(c, cx, sy - 4, cz, 2.3, "minecraft:cyan_concrete", 1.4)
    k.put(c, cx, sy - 4, cz, "minecraft:black_concrete")
    k.put(c, cx, sy + 5, cz, k.S("minecraft:end_rod", facing="down"))
    for y in range(g + 1, sy - 6):
        disc(c, cx, y, cz, 3.2 - (y - g) * .3, "minecraft:polished_deepslate")
    # Straight stair from the plaza to the opening (seven steps).
    for i in range(7):
        z = cz + 12 - i
        for x in range(cx - 1, cx + 2):
            k.put(c, x, g + 1 + i, z, k.stair("minecraft:polished_deepslate_stairs", "north"))
            k.fill(c, x, g + 1, z, x, g + i, z, dark) if i else None
            k.fill(c, x, g + 2 + i, z, x, g + 5 + i, z, AIR)
            k.protect(c, (x, g + 2 + i, z), (x, g + 3 + i, z))
        for x in (cx - 2, cx + 2):
            k.fill(c, x, g + 1, z, x, g + 1 + i, z, "minecraft:polished_deepslate")
            if i % 3 == 0:
                k.put(c, x, g + 2 + i, z, S("minecraft:soul_lantern", hanging=False, waterlogged=False))
    k.fill(c, cx - 1, sy - 4, cz + 4, cx + 1, sy - 4, cz + 5, "minecraft:quartz_bricks")
    k.fill(c, cx - 1, sy - 3, cz + 4, cx + 1, sy, cz + 7, AIR)

    # --- rooms in the cloister: partitions at fixed bearings
    def at(deg, r):
        a = math.radians(deg)                 # 0 = east, 90 = south
        return round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
    for deg in (150, 205, 335, 30):
        for i in range(0, 14):
            x, z = at(deg, 15.8 + i * .45)
            if 17.2 < math.hypot(x - cx, z - cz) < 19:
                k.fill(c, x, g + 4, z, x, g + 8, z, dark, keep=True)
            else:
                k.fill(c, x, g + 1, z, x, g + 8, z, dark, keep=True)
    # West: scriptorium. North: vigil altar. East: Directorate records.
    for deg in (158, 166, 174, 182, 190, 198):
        x, z = at(deg, 20.4)
        k.fill(c, x, g + 1, z, x, g + (3 if deg % 4 else 2), z, "minecraft:bookshelf")
    eq(c, *at(178, 17.6)[:1], g + 1, at(178, 17.6)[1], "ars_nouveau:scribes_table")
    k.put(c, at(168, 17.6)[0], g + 1, at(168, 17.6)[1], S("minecraft:lectern", facing="east", has_book=False, powered=False))
    x, z = at(192, 18)
    k.put(c, x, g + 1, z, st("handcrafted:warped_table") if "handcrafted:warped_table" in states() else "minecraft:quartz_bricks")
    k.put(c, x, g + 2, z, S("minecraft:candle", candles=3, lit=False, waterlogged=False))
    chest(c, *at(186, 20)[:1], g + 1, at(186, 20)[1], "p19_end_containment", "east")
    x, z = at(270, 19)
    eq(c, x, g + 1, z, "ars_nouveau:ritual_brazier")
    for deg in (240, 252, 288, 300):
        x, z = at(deg, 19.6)
        eq(c, x, g + 1, z, "ars_nouveau:arcane_pedestal", facing="up")
        x, z = at(deg, 17.2)
        k.put(c, x, g + 1, z, "minecraft:cyan_carpet")
    for deg in range(222, 320, 14):
        x, z = at(deg, 20.6)
        k.put(c, x, g + 1, z, "minecraft:quartz_bricks", keep=True)
        k.put(c, x, g + 2, z, S("minecraft:candle", candles=1 + deg % 3, lit=False, waterlogged=False))
    for i, deg in enumerate((345, 352, 0, 8, 16)):
        x, z = at(deg, 20.2)
        k.put(c, x, g + 1, z, st("cluttered:card_index", facing="west", part=1 + i % 4))
        k.put(c, x, g + 2, z, st("cluttered:card_index", facing="west", part=1 + (i + 1) % 4))
    for deg in (350, 4):
        x, z = at(deg, 17.5)
        k.put(c, x, g + 1, z, st("handcrafted:dark_oak_desk", facing="east", color="none"))
        eq(c, x, g + 2, z, "computercraft:computer_normal", facing="east")
        k.put(c, x + 1, g + 1, z, k.stair("minecraft:dark_oak_stairs", "east"))
    x, z = at(22, 20)
    chest(c, x, g + 1, z, "p19_end_containment_log", "west")
    # Sleeping cells at both ends of the horseshoe, mats laid out.
    for deg, col in ((140, "cyan"), (42, "gray")):
        x, z = at(deg, 19.4)
        head = -1 if deg == 140 else 1
        for px, tone in ((x, col), (x + head, "white")):  # esteiras: cama explode no End
            if k.is_air(c, px, g + 1, z):
                k.put(c, px, g + 1, z, f"minecraft:{tone}_carpet")
        x, z = at(deg + (6 if deg == 140 else -6), 17)
        k.put(c, x, g + 1, z, S("minecraft:barrel", facing="up", open=False))
    for deg in range(135, 410, 18):
        x, z = at(deg, 18)
        for y in range(g + 12, g + 5, -1):
            if k.get(c, x, y, z) != AIR and k.is_air(c, x, y - 1, z):
                k.put(c, x, y - 1, z, S("minecraft:soul_lantern", hanging=True, waterlogged=False))
                break
    # Way in from the south, chorus and broken pillars at the rim.
    for i in range(9):
        z = cz + 14 + i
        for x in range(cx - 2, cx + 3):
            if noise(2, x, z, 2) > .18:
                k.put(c, x, g, z, base if x in (cx - 2, cx + 2) or i % 4 == 0 else "minecraft:polished_deepslate", keep=False)
    for s in (-1, 1):
        for z in (cz + 16, cz + 21):
            k.fill(c, cx + s * 4, g + 1, z, cx + s * 4, g + (5 if z < cz + 20 or s > 0 else 2), z, S("minecraft:purpur_pillar", axis="y"))
            if z < cz + 20 or s > 0:
                k.put(c, cx + s * 4, g + 6, z, S("minecraft:soul_lantern", hanging=False, waterlogged=False))
    return c
