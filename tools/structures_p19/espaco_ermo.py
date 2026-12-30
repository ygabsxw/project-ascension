"""Corpos hostis: posto geotérmico em Io e garimpo ancorado em Fobos."""
import random

from structures_p19.espaco_kit import *

CRUST, CINDER, SULF, SCOB = "adastraplanets:sulfur_crust", "adastraplanets:cinder", "adastraplanets:sulfurous_rock", "adastraplanets:sulfurous_cobblestone"
LEAD, CONC, ORANGE, CYAN = "immersiveengineering:concrete_leaded", "immersiveengineering:concrete", "minecraft:orange_concrete", "minecraft:cyan_concrete"
LGRAY = "minecraft:light_gray_concrete"
YELLOW = "minecraft:yellow_concrete"


def wellhead(c, x, g, z, h=5):
    """Árvore de válvulas sobre laje, com manoplas e saída lateral."""
    k.fill(c, x - 2, g, z - 2, x + 2, g, z + 2, LEAD)
    k.fill(c, x, 0, z, x, g + h, z, STEEL)
    for y, d in ((g + 2, "north"), (g + 3, "east"), (g + 4, "south")):
        dx, dz = VEC[d]
        k.put(c, x + dx, y, z + dz, "minecraft:red_concrete")
    k.put(c, x, g + h + 1, z, "tfmg:industrial_pipe")
    for u, v in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.fill(c, x + u, g + 1, z + v, x + u, g + h, z + v, STEELSCAF)
    for u in range(-2, 3):
        for v in range(-2, 3):
            if abs(u) == 2 or abs(v) == 2:
                k.put(c, x + u, g + h, z + v, GRATE)


@natural("p19_space_io_forge", title="Posto geotérmico de Io", category="espaço", function="Vapor geotérmico e coleta de enxofre",
         era=8, organization="Helios Energy", dimension="adastraplanets:io", biomes=["adastraplanets:io_sulfur_plains"],
         placement=place("land", 7, 96, 1, 44), validation="visual",
         floors=[("Casa de turbinas", 7, 14, 9), ("Habitação elevada", 12, 18, 14)],
         loot={"p19_space_io_plant": table((3, [("immersiveengineering:dust_sulfur", 4), ("adastraplanets:ember_crystal_shard", 2), ("ad_astra:steel_plate", 3), ("immersiveengineering:wire_steel", 2)]),
                                           (2, [("adastraplanets:raw_igneum", 2), ("quartz", 3), ("magma_cream", 1)])),
               "p19_space_io_crew": table((3, [("bread", 3), ("dried_kelp", 2), "paper", "clock"]), (1, ["ad_astra:gas_tank", ("ad_astra:steel_rod", 2)]))},
         manual=["Solo quente: há blocos de magma nas fissuras. Usar as passarelas.",
                 "Poços a oeste, separador de vapor no meio, turbinas a leste. Laranja leva vapor, ciano devolve condensado.",
                 "A carcaça de turbina é parcial e não forma multibloco. Montar turbina própria com rotor novo."],
         recovery="Gerador de calor, bombas, capacitores e suporte à vida saem com configurador ou picareta, vazios e frios. As carcaças de turbina podem ser retiradas uma a uma.")
def io_forge():
    rng = random.Random(1971)
    c = canvas(66, 40, 58)
    g = 7
    ground(c, g, CRUST, under=SULF, seed=121, margin=9, patch=(CINDER, .72))
    dunes(c, g, CRUST, seed=9, amp=3.2, scale=9, avoid=lambda x, z: 6 < x < 60 and 6 < z < 52, patch=(CINDER, .6))
    # Branching fissure: cooled crust, magma at the bottom, steam vents along it.
    for x in range(c.sx):
        zc = 13 + 5 * math.sin(x / 8) + 2 * math.sin(x / 3)
        for z in range(c.sz):
            d = abs(z - zc)
            if d < 2.8 and not k.is_air(c, x, g, z):
                dep = 4 if d < .9 else 3 if d < 1.7 else 1
                for y in range(g - dep + 1, g + 1):
                    k.put(c, x, y, z, AIR)
                k.put(c, x, g - dep, z, "minecraft:magma_block" if d < 1.4 else CINDER)
                k.put(c, x, g - dep - 1, z, SULF)
            elif d < 4.4 and k.get(c, x, g, z) == CRUST:
                k.put(c, x, g, z, CINDER if noise(4, x, z, 2) > .35 else SCOB)
                if noise(5, x, z, 3) > .72:
                    k.put(c, x, g + 1, z, SCOB)
    for x, z in ((20, 21), (47, 6), (59, 22), (7, 24)):
        for u in range(-2, 3):
            for v in range(-2, 3):
                h = round(3 - math.hypot(u, v) * 1.2)
                for y in range(g + 1, g + 1 + h):
                    k.put(c, x + u, y, z + v, SCOB if rng.random() < .5 else CRUST, keep=True)
        k.put(c, x, g + 3, z, "adastraplanets:sulfur_vent")
    # Wells on both lips of the fissure, footbridge across it.
    wells = ((12, 24), (12, 34), (20, 42))
    for x, z in wells:
        wellhead(c, x, g, z)
        k.fill(c, x, g + 6, z, x + 5, g + 6, z, ORANGE)
    for x in (25, 26, 27):
        for z in range(5, 25):
            k.put(c, x, g + 1, z, GRATE)
            for y in (g + 2, g + 3, g + 4):
                k.put(c, x, y, z, AIR)
            if x != 26:
                k.put(c, x, g + 2, z, GUARD)
    for z in (5, 24):
        for x in (25, 27):
            k.fill(c, x, g - 2, z, x, g, z, LEAD)
    # Steam header on trestles to the separators and the turbine hall.
    k.fill(c, 17, g + 6, 24, 17, g + 6, 42, ORANGE)
    k.fill(c, 20, g + 6, 42, 17, g + 6, 42, ORANGE)
    k.fill(c, 17, g + 6, 33, 30, g + 6, 33, ORANGE)
    k.fill(c, 17, g + 5, 36, 30, g + 5, 36, "minecraft:cyan_terracotta")
    for x, z in ((17, 25), (17, 30), (17, 39), (22, 33), (27, 33), (22, 36), (27, 36)):
        k.fill(c, x, g + 1, z, x, g + 4 + (z != 36), z, STEELSCAF)
    for x, z, h in ((24, 29, 10), (24, 40, 13)):
        disc(c, x, g, z, 3.4, LEAD)
        D = Hull(c).tube("y", g + 2, g + h, x, z, 2.4).tube("y", g + h + 1, g + h + 2, x, z, 2, 1)
        D.shell(lambda a, y, b_: ORANGE if y == g + 4 else LEAD if y == g + h else STEEL if (y - g) % 4 == 0 else ALU, STEELSCAF)
        for u, v in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            k.put(c, x + u, g + 1, z + v, LEAD)
        k.fill(c, x, g + h + 3, z, x, g + h + 6, z, STEEL)
    k.fill(c, 24, g + 6, 32, 24, g + 6, 38, ORANGE)
    # Turbine hall: leaded base, tall white nave with buttresses and clerestory, lower aisle.
    B = Hull(c).box(31, g, 27, 52, g + 7, 43).box(33, g + 8, 30, 50, g + 11, 40)
    for z in range(30, 41):
        B.box(33, g + 12, z, 50, g + 12 + max(0, 2 - abs(z - 35) // 2), z)

    def skin(x, y, z):
        if y <= g + 1:
            return LEAD
        if y >= g + 12:
            return LGRAY
        if y > g + 7:
            return GLASS if y in (g + 9, g + 10) and x % 4 and z in (30, 40) else "minecraft:white_concrete"
        if x % 7 == 3 and z in (27, 43) or z in (27, 35, 43) and x in (31, 52):
            return CONC
        if y == g + 6:
            return ORANGE if z == 27 or x == 31 else CYAN
        return GLASS if y in (g + 3, g + 4) and x % 7 in (5, 6, 0) else WHITE
    B.shell(skin)
    B.deck(g, LGRAY)
    for x in (31, 38, 45, 52):  # raking buttresses
        for i in range(4):
            for z, s in ((26, -1), (44, 1)):
                k.fill(c, x, g, z + s * i, x, g + 7 - i * 2, z + s * i, CONC)
    for x in range(36, 49, 4):  # twin cooling stacks on the roof
        k.fill(c, x, g + 15, 35, x, g + 16, 35, LEAD)
        k.put(c, x, g + 17, 35, "factory_blocks:vent")
    airlock(c, 48, g + 1, 27, "north", 4, 2, 3, WHITE, LEAD)
    # Two turbine casings on plinths with an aisle, condensers, control gallery.
    for z in (32, 38):
        k.fill(c, 35, g + 1, z - 1, 45, g + 1, z + 1, CONC)
        T = Hull(c).tube("x", 35, 45, g + 3, z, 1.5)
        T.shell(lambda x, y, zz: "mekanismgenerators:turbine_vent" if x in (38, 42) else "mekanismgenerators:turbine_casing" if x < 44 else ORANGE, "mekanismgenerators:turbine_casing")
        k.fill(c, 46, g + 3, z, 47, g + 3, z, STEEL)
        k.fill(c, 48, g + 1, z - 1, 49, g + 4, z + 1, "minecraft:copper_block")
        k.fill(c, 48, g + 2, z - 1, 49, g + 3, z - 1, "factory_blocks:fan")
        k.fill(c, 32, g + 6, z, 36, g + 6, z, ORANGE)
        k.fill(c, 36, g + 5, z, 36, g + 5, z, ORANGE)
    for x in (33, 34, 35):
        eq(c, x, g + 1, 42, "immersiveengineering:capacitor_mv")
    eq(c, 38, g + 1, 42, "mekanismgenerators:heat_generator", facing="north")
    eq(c, 40, g + 1, 42, "mekanism:electric_pump", facing="north")
    eq(c, 42, g + 1, 42, "mekanism:basic_fluid_tank")
    eq(c, 43, g + 1, 42, "mekanism:basic_fluid_tank")
    console(c, 40, g + 1, 28, "south", 3)
    rack(c, 42, g + 1, 28, "south", 3)
    chest(c, 34, g + 1, 28, "p19_space_io_plant", "south")
    for x in range(35, 50, 5):
        k.put(c, x, ground_y(c, x, 35, g + 13) - 1, 35, CEIL)
    # Sulfur yard: open condensing pans, heaps and a conveyor to the bin.
    k.fill(c, 33, g, 47, 51, g, 53, CONC)
    for x in (34, 39, 44):
        k.ring(c, x, g + 1, 47, x + 3, 50, LEAD)
        k.fill(c, x + 1, g + 1, 48, x + 2, g + 1, 49, "minecraft:yellow_concrete_powder" if x < 44 else CONC)
    rubble(c, 36, g + 1, 53, 2, rng, ["minecraft:yellow_concrete_powder", SCOB], 3)
    rubble(c, 47, g + 1, 53, 2, rng, ["minecraft:yellow_concrete_powder"], 2)
    k.fill(c, 34, g + 5, 46, 46, g + 5, 46, "tfmg:industrial_pipe")
    for x in (34, 40, 46):
        k.fill(c, x, g + 1, 46, x, g + 4, 46, STEELSCAF)
    # Habitat on stilts with a heat shield skirt, reached by an outside stair.
    hy = g + 5
    H = Hull(c).tube("z", 32, 46, 59, hy + 2, 4).tube("z", 32, 30, 59, hy + 2, 4, curve=ogive).tube("z", 46, 48, 59, hy + 2, 4, curve=ogive)
    H.shell(lambda x, y, z: LEAD if y <= hy - 1 else GLASS if y in (hy + 2, hy + 3) and z % 5 in (1, 2) else CONC if z % 5 == 4 else WHITE)
    H.deck(hy, LGRAY)
    k.fill(c, 55, hy - 3, 30, 63, hy - 3, 48, k.slab("immersiveengineering:slab_sheetmetal_aluminum"))
    for x in (56, 62):
        for z in (32, 39, 46):
            k.fill(c, x, g - 1, z, x, hy, z, STEEL)
    k.put(c, 55, hy, 39, PLATE)
    k.door(c, 55, hy + 1, 39, DOOR, "west")
    k.fill(c, 56, hy + 1, 39, 56, hy + 2, 39, AIR)
    k.put(c, 55, hy + 3, 39, BLUE)
    k.fill(c, 53, hy, 38, 54, hy, 40, GRATE)
    k.fill(c, 54, hy, 41, 54, hy, 41, GRATE)
    for i in range(5):
        for w in (0, 1):
            k.put(c, 53 + w, hy - i, 41 + i, k.stair("minecraft:polished_andesite_stairs", "north"))
            for h in (1, 2, 3):
                k.put(c, 53 + w, hy - i + h, 41 + i, AIR)
            for h in range(g + 1, hy - i):
                k.put(c, 53 + w, h, 41 + i, STEELSCAF)
    k.put(c, 53, hy + 1, 38, GUARD)
    k.put(c, 53, hy + 1, 39, GUARD)
    k.put(c, 53, hy + 1, 40, GUARD)
    for z in (33, 35):
        for x, f in ((57, "west"), (61, "east")):
            k.put(c, x, hy + 1, z, S("minecraft:orange_bed", facing="north", part="head", occupied=False))
            k.put(c, x, hy + 1, z + 1, S("minecraft:orange_bed", facing="north", part="foot", occupied=False)) if z == 35 else k.put(c, x, hy + 1, z + 1, S("minecraft:orange_bed", facing="north", part="foot", occupied=False))
    eq(c, 62, hy + 1, 39, "ad_astra:oxygen_loader", facing="west")
    eq(c, 62, hy + 1, 40, "ad_astra:energizer", facing="west")
    eq(c, 57, hy + 1, 46, "ad_astra:oxygen_distributor", face="floor", facing="north")
    k.put(c, 62, hy + 1, 43, S("refurbished_furniture:light_stove", facing="west", lit=False, open=False))
    k.put(c, 62, hy + 1, 44, S("refurbished_furniture:white_kitchen_sink", facing="west"))
    k.put(c, 58, hy + 1, 43, "refurbished_furniture:birch_table")
    k.put(c, 59, hy + 1, 43, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    chest(c, 60, hy + 1, 47, "p19_space_io_crew", "north")
    hang(c, 59, 33, 59, 46, hy + 1)
    # Paths and scattered slag.
    for x in range(9, 58):
        for z in (46, 45):
            if 44 < z and k.get(c, x, g, z) in (CRUST, CINDER) and noise(6, x, z, 2) > .3 and x > 54:
                k.put(c, x, g, z, CONC)
    for x, z, r in ((6, 44, 2), (40, 5, 2), (15, 52, 2), (62, 12, 1), (30, 52, 1)):
        boulder(c, x, ground_y(c, x, z) + 1, z, r, [SCOB, SULF, CINDER], rng)
    k.put(c, 9, g + 1, 47, S("adastraplanets:ember_crystal_cluster", facing="up", waterlogged=False), keep=True)
    return trim(c)


@natural("p19_space_phobos_outpost", title="Garimpo ancorado de Fobos", category="espaço", function="Lavra leve de carbonáceos e lançamento de fardos",
         era=8, organization="Ascension Industries", dimension="adastraplanets:phobos", biomes=["adastraplanets:phobos_grooves"],
         placement=place("land", 6, 80, 1, 28), validation="visual", floors=[("Vala", 2, 7, 6), ("Abrigo", 8, 12, 10)],
         loot={"p19_space_phobos": table((3, [("coal", 4), ("ad_astra:steel_nugget", 3), ("ad_astra:desh_nugget", 2), "iron_pickaxe"]),
                                         (2, [("bread", 3), ("ad_astra:gas_tank", 1), ("adastraplanets:raw_ferrolith", 2)]))},
         manual=["Gravidade mínima: amarrar-se aos cabos-guia. Tudo aqui está preso por estacas.",
                 "O trilho de lançamento é estrutural. A rede ainda guarda o último fardo."],
         recovery="Perfuratriz, bateria e suporte à vida saem com configurador ou picareta, vazios.")
def phobos():
    rng = random.Random(1972)
    c = canvas(46, 26, 44)
    g = 6
    REG, ROCK, CCOB, DARKR = "adastraplanets:carbon_regolith", "adastraplanets:carbon_rock", "adastraplanets:carbon_cobblestone", "adastraplanets:dark_regolith"
    ground(c, g, REG, under=ROCK, seed=131, margin=8, patch=(DARKR, .66))
    # Parallel grooves, the signature of this moon; one was widened into the cut.
    for x in range(c.sx):
        for z in range(c.sz):
            if k.is_air(c, x, g, z):
                continue
            w = (x * .35 + z) % 13
            if w < 2.2 and not (12 < x < 31 and 15 < z < 32):
                k.put(c, x, g, z, AIR)
                k.put(c, x, g - 1, z, DARKR)
            elif 2.2 <= w < 3.4 and noise(3, x, z, 3) > .5 and not (10 < x < 40 and 12 < z < 34):
                k.put(c, x, g + 1, z, REG)
    crater(c, 38, 34, g, 4, 3, DARKR, ROCK, 1.2, 7)
    for x in range(5, 30):
        for z in range(4, 13):
            d = min(x - 4, 30 - x, (z - 3) * 1.4, (13 - z) * 1.4)
            dep = min(4, round(d * .8 + noise(7, x, z, 3)))
            for y in range(g - dep + 1, g + 5):
                k.put(c, x, y, z, AIR)
            if dep > 0:
                k.put(c, x, g - dep, z, "minecraft:coal_block" if noise(8, x, z, 2) > .86 else "adastraplanets:ferrolith_ore" if noise(9, x, z, 2) > .84 else CCOB)
    for i in range(4):  # ramp of the cut
        for z in (7, 8, 9):
            k.put(c, 28 - i, g - i, z, k.stair("minecraft:polished_tuff_stairs", "east"))
            k.fill(c, 28 - i, g - i + 1, z, 28 - i, g + 3, z, AIR)
            k.fill(c, 28 - i, g - 4, z, 28 - i, g - i - 1, z, ROCK, keep=True)
    # Shelter: faceted drum on six screw legs, low profile, wrapped in tie-downs.
    sx, sz = 21, 23
    H = Hull(c).tube("y", g + 2, g + 5, sx, sz, 5.6, octagon=True).tube("y", g + 6, g + 7, sx, sz, 5, 3.4, octagon=True)
    H.shell(lambda x, y, z: "minecraft:polished_tuff" if y == g + 2 else YELLOW if y == g + 5 else "minecraft:glass" if y == g + 4 and (x + z) % 5 in (1, 2) else STEEL if y == g + 7 else IRON)
    fy = g + 3
    for dx, dz in ((5, 3), (-5, 3), (5, -3), (-5, -3), (3, 5), (-3, 5), (3, -5), (-3, -5)):
        k.fill(c, sx + dx, g - 2, sz + dz, sx + dx, g + 2, sz + dz, "create:industrial_iron_block")
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        line(c, (sx + 3 * dx, g + 7, sz + 3 * dz), (sx + 9 * dx, g + 1, sz + 9 * dz), S("minecraft:iron_bars", waterlogged=False), keep=True)
        k.put(c, sx + 9 * dx, g + 1, sz + 9 * dz, YELLOW)
    airlock(c, sx + 6, fy, sz, "east", 3, 2, 3, IRON, "minecraft:polished_tuff", stripe=YELLOW)
    k.fill(c, sx + 5, fy, sz, sx + 5, fy + 1, sz, AIR)
    k.fill(c, sx + 6, g + 1, sz - 1, sx + 9, g + 1, sz + 1, STEELSCAF)
    for i in range(3):
        for z in (sz - 1, sz, sz + 1):
            k.put(c, sx + 10 + i, g + 2 - i, z, k.stair("minecraft:polished_tuff_stairs", "west"))
            k.fill(c, sx + 10 + i, g + 1, z, sx + 10 + i, g + 1 - i, z, STEELSCAF, keep=True) if i < 1 else None
            for h in (1, 2, 3):
                k.put(c, sx + 10 + i, g + 2 - i + h, z, AIR)
    bunk(c, sx - 3, fy, sz + 2, "west", "yellow", "spruce")
    bunk(c, sx - 3, fy, sz - 2, "west", "yellow", "spruce")
    console(c, sx + 1, fy, sz - 4, "south", 3)
    eq(c, sx + 3, fy, sz + 3, "ad_astra:oxygen_loader", facing="north")
    eq(c, sx + 1, fy, sz + 4, "ad_astra:energizer", facing="north")
    eq(c, sx - 1, fy, sz + 4, "ad_astra:oxygen_distributor", face="floor", facing="north")
    k.put(c, sx - 4, fy, sz, "refurbished_furniture:spruce_table")
    k.put(c, sx, fy, sz + 4, "minecraft:smoker")
    chest(c, sx + 2, fy, sz + 4, "p19_space_phobos", "north")
    k.put(c, sx, g + 6, sz, CEIL)
    mast(c, sx - 2, g + 7, sz - 1, 6, STEEL)
    # Boom drill over the cut, conveyor to the bagging frame, net with the last bale.
    k.fill(c, 15, g, 14, 18, g + 1, 16, YELLOW)
    k.fill(c, 16, g + 2, 15, 17, g + 3, 16, STEEL)
    line(c, (16, g + 3, 14), (12, g + 6, 10), YELLOW)
    line(c, (17, g + 3, 14), (13, g + 6, 10), YELLOW)
    line(c, (12, g + 6, 10), (11, g - 2, 8), STEELSCAF)
    k.put(c, 11, g - 3, 8, S("create:mechanical_drill", facing="down", waterlogged=False))
    c.equipment.add("create:mechanical_drill")
    for i in range(9):
        k.put(c, 24 + i, g - 2 + i, 11, STEEL)
        k.put(c, 24 + i, g - 1 + i, 11, "minecraft:coal_block" if i % 3 == 0 else k.slab("minecraft:polished_tuff_slab"))
        k.put(c, 24 + i, g - 2 + i, 10, STEELSCAF)
        if i in (4, 8):
            for h in range(g - 3 + i, g - 5, -1):
                if not k.is_air(c, 24 + i, h, 10):
                    break
                k.put(c, 24 + i, h, 10, STEELSCAF)
    for x in (32, 37):
        for z in (9, 13):
            k.fill(c, x, g, z, x, g + 6, z, "create:industrial_iron_block")
    for x in range(32, 38):
        for z in range(9, 14):
            if x in (32, 37) or z in (9, 13):
                k.put(c, x, g + 6, z, YELLOW)
                k.put(c, x, g + 3, z, S("minecraft:iron_bars", waterlogged=False), keep=True)
    k.fill(c, 33, g + 1, 10, 36, g + 2, 12, CCOB)
    k.fill(c, 34, g + 3, 10, 35, g + 3, 12, "minecraft:coal_block")
    # Launch rail pointing at the sky.
    for i in range(14):
        y = g + 1 + round(i * .62)
        for z in (17, 19):
            k.put(c, 30 + i, y, z, STEEL)
        if i % 3 == 0:
            k.put(c, 30 + i, y, 18, YELLOW)
            for z in (17, 19):
                for h in range(y - 1, g - 1, -1):
                    if not k.is_air(c, 30 + i, h, z):
                        break
                    k.put(c, 30 + i, h, z, STEELSCAF)
    k.fill(c, 31, g + 2, 18, 32, g + 3, 18, S("createdeco:brown_shipping_container", axis="x", large=False))
    eq(c, 29, g + 1, 17, "mekanism:basic_energy_cube", facing="west")
    chest(c, 29, g + 1, 19, "p19_space_phobos", "west", barrel=True)
    # Guide cable from the airlock to the cut.
    for i, (x, z) in enumerate(((34, 24), (33, 20), (30, 14), (27, 13))):
        y = ground_y(c, x, z) + 1
        k.put(c, x, y, z, GUARD)
        k.put(c, x, y + 1, z, YELLOW)
    k.fill(c, 10, g + 1, 31, 10, g + 2, 31, STEELSCAF)
    solar(c, 7, g + 3, 29, 13, 33)
    for x, z, r in ((5, 20, 2), (40, 6, 1), (30, 38, 2), (14, 38, 1)):
        boulder(c, x, ground_y(c, x, z) + 1, z, r, [CCOB, ROCK], rng)
    return trim(c)
