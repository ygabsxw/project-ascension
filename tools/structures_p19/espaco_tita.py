"""Titã: extrator de hidrocarbonetos da Ascension Industries, entre dunas de tolina."""
import random

from structures_p19.espaco_kit import *

THOLIN, HAZE, COB = "adastraplanets:tholin_sand", "adastraplanets:hazed_rock", "adastraplanets:hazed_cobblestone"
CONC, TUFF, BRICK, YEL = "immersiveengineering:concrete", "minecraft:polished_tuff", "minecraft:bricks", "minecraft:yellow_concrete"
BEAM = "create:industrial_iron_block"


def nodding(c, x, g, z, side=1):
    """Cavalo de pau cênico: base, cavalete em A, viga oscilante, cabeça e contrapeso. Eixo em X."""
    k.fill(c, x - 5, g, z - 1, x + 6, g, z + 1, CONC)
    for w in (-1, 1):
        line(c, (x - 2, g + 1, z + w), (x, g + 6, z), BEAM)
        line(c, (x + 2, g + 1, z + w), (x, g + 6, z), BEAM)
    line(c, (x - 6 * side, g + 8, z), (x + 5 * side, g + 6, z), "minecraft:yellow_concrete")
    k.put(c, x, g + 7, z, STEEL)
    for y in range(5, 9):
        k.put(c, x - 6 * side, g + y, z, YEL)
    k.put(c, x - 7 * side, g + 7, z, YEL)
    k.put(c, x - 7 * side, g + 6, z, YEL)
    k.fill(c, x - 7 * side, g + 2, z, x - 7 * side, g + 5, z, S("minecraft:chain", axis="y", waterlogged=False))
    k.fill(c, x - 7 * side, g - 2, z, x - 7 * side, g + 1, z, "tfmg:industrial_pipe")
    k.fill(c, x + 4 * side, g + 1, z - 1, x + 5 * side, g + 3, z + 1, STEEL)
    k.put(c, x + 5 * side, g + 4, z, BEAM)
    k.put(c, x + 5 * side, g + 5, z, BEAM)


def column(c, x, g, z, h, r, wall=ALU, stripe=YEL, platforms=(6, 12, 18), side="south"):
    """Coluna de processo com saia, plataformas em anel, escada e saídas no topo."""
    disc(c, x, g, z, r + 1.5, CONC)
    H = Hull(c).tube("y", g + 1, g + h, x, z, r).tube("y", g + h + 1, g + h + math.ceil(r), x, z, r, r * .3)
    H.shell(lambda a, y, b_: TUFF if y <= g + 2 else stripe if (y - g) % 9 == 0 else STEEL if (y - g) % 9 in (3, 6) else wall, wall if r < 2.5 else AIR)
    dx, dz = VEC[side]
    X, Z = x + dx * (math.floor(r) + 1), z + dz * (math.floor(r) + 1)
    for p in platforms:
        disc(c, x, g + p, z, r + 1.6, GRATE, r + .35)
        disc(c, x, g + p + 1, z, r + 1.6, GUARD, r + 1)
    for y in range(g + 1, g + max(platforms) + 1):
        k.put(c, X, y, Z, S("minecraft:ladder", facing=side, waterlogged=False))
        k.protect(c, (X, y, Z))
    for p in platforms:
        k.put(c, X, g + p + 1, Z, AIR)


@natural("p19_space_titan_extractor", title="Extrator de metano de Titã", category="espaço", function="Extração, separação e carga de hidrocarbonetos",
         era=8, organization="Ascension Industries", dimension="adastraplanets:titan",
         biomes=["adastraplanets:titan_highlands", "adastraplanets:titan_dunes"], placement=place("land", 5, 88, 1, 48), validation="visual",
         floors=[("Pátio e habitação", 5, 9, 7), ("Ponte de tubos", 10, 14, 11)],
         loot={"p19_space_titan_plant": table((3, [("ad_astra:steel_plate", 3), ("immersiveengineering:wire_steel", 3), ("ad_astra:ice_shard", 2), "tfmg:steel_ingot"]),
                                              (2, [("adastraplanets:raw_tholinar", 2), ("adastraplanets:amber_crystal_shard", 2), ("immersiveengineering:dust_sulfur", 1)])),
               "p19_space_titan_hab": table((3, [("bread", 4), ("coal", 3), "paper", "ad_astra:cheese", "clock"]), (1, [("ad_astra:gas_tank", 2), "ad_astra:wrench"]))},
         manual=["Atmosfera densa e fria: traje obrigatório fora e dentro até ligar oxigênio e energia.",
                 "Esferas e colunas são cascos vazios. Os cavalos de pau são cênicos; usar bomba própria no poço.",
                 "Sequência original: poço, separador, coluna, esferas, braço de carga na plataforma."],
         recovery="Bombas, separadores, câmaras e tanques Mekanism saem com configurador ou picareta, vazios. Carregador de oxigênio e refinaria Ad Astra saem com picareta de ferro.")
def titan_extractor():
    rng = random.Random(1922)
    c = canvas(70, 36, 62)
    g = 5
    ground(c, g, THOLIN, under=HAZE, seed=57, margin=9, patch=(HAZE, .8))
    dunes(c, g, THOLIN, seed=12, amp=3.4, scale=8, avoid=lambda x, z: 5 < x < 64 and 5 < z < 55)
    # Working yard: poured slab with worn edges, not a full rectangle.
    for x in range(8, 60):
        for z in range(9, 40):
            if noise(21, x, z, 6) * 6 < min(x - 8, z - 9, 59 - x, 39 - z) + 1.6:
                k.put(c, x, g, z, CONC if (x % 9 and z % 9) else TUFF)
    # Three producing wells on the west edge, flow lines to the separators.
    for z in (12, 21, 30):
        nodding(c, 14, g, z)
        pipe(c, [(8, g + 1, z), (8, g + 1, z + 2), (22, g + 1, z + 2)])
    pipe(c, [(22, g + 1, 14), (22, g + 1, 32)])
    # Separator skid with real machines under a braced canopy.
    k.fill(c, 24, g, 25, 34, g, 33, TUFF)
    for i, b_ in enumerate(("mekanism:electric_pump", "mekanism:electrolytic_separator", "mekanism:pressurized_reaction_chamber", "mekanism:chemical_infuser")):
        eq(c, 25 + i * 3, g + 1, 29, b_, facing="south")
        k.put(c, 25 + i * 3, g + 1, 28, STEEL)
        k.fill(c, 25 + i * 3, g + 2, 28, 25 + i * 3, g + 5, 28, "tfmg:industrial_pipe")
    for x in (24, 29, 34):
        for z in (26, 32):
            k.fill(c, x, g + 1, z, x, g + 5, z, BEAM)
    for x in range(23, 36):
        for z in range(25, 34):
            k.put(c, x, g + 6, z, k.slab("immersiveengineering:slab_sheetmetal_colored_yellow" if z in (25, 33) else "immersiveengineering:slab_sheetmetal_iron"))
    for x in (26, 32):
        k.put(c, x, g + 5, 30, CEIL)
    for x in (25, 28, 31):
        eq(c, x, g + 1, 32, "mekanism:basic_fluid_tank")
    chest(c, 33, g + 1, 31, "p19_space_titan_plant", "west")
    # Fractionation: two unequal columns, reboiler and exchangers.
    column(c, 28, g, 15, 21, 2.6, ALU, YEL, (7, 14, 20), "south")
    column(c, 36, g, 13, 15, 1.7, IRON, BRICK, (7, 13), "south")
    bullet(c, "x", 41, 49, g + 3, 12, 1.8, ALU, YEL, g, TUFF)
    pipe(c, [(28, g + 25, 15), (28, g + 27, 15), (34, g + 27, 15), (34, g + 18, 15), (36, g + 18, 15)])
    pipe(c, [(36, g + 11, 11), (36, g + 11, 9), (43, g + 11, 9), (43, g + 5, 9), (43, g + 5, 12)])
    # Pipe rack from wells to the sphere park: trussed bents, four lines, walkway above.
    for x in range(22, 61, 6):
        for z in (20, 23):
            k.fill(c, x, g + 1, z, x, g + 6, z, BEAM)
        k.fill(c, x, g + 5, 19, x, g + 5, 24, BEAM)
    for i, z in enumerate((20, 21, 22, 23)):
        k.fill(c, 22, g + 6, z, 59, g + 6, z, ("tfmg:industrial_pipe", "minecraft:orange_terracotta", "tfmg:industrial_pipe", "minecraft:cyan_terracotta")[i])
    walkway(c, 22, g + 7, 21, 59, 22, GRATE, None)
    for x in range(22, 60):
        for z in (20, 23):
            k.put(c, x, g + 7, z, GUARD, keep=True)
    k.fill(c, 22, g + 2, 20, 22, g + 5, 20, "tfmg:industrial_pipe")
    ladder(c, 21, g + 1, g + 7, 21, "west")
    k.fill(c, 22, g + 1, 21, 22, g + 6, 21, STEEL)
    pipe(c, [(28, g + 6, 24), (28, g + 6, 28)])
    pipe(c, [(28, g + 6, 19), (28, g + 6, 18)])
    # Cryogenic spheres with bund walls.
    for x, z, band in ((49, 31, "minecraft:orange_concrete"), (60, 31, YEL)):
        sphere_tank(c, x, z, g, 4.6, 2, WHITE, band)
    k.ring(c, 42, g + 1, 25, 66, 37, k.slab("minecraft:polished_tuff_slab"))
    pipe(c, [(49, g + 6, 24), (49, g + 6, 26)])
    pipe(c, [(59, g + 6, 24), (60, g + 6, 24), (60, g + 6, 26)])
    # Flare boom, cold for years.
    k.fill(c, 57, g, 11, 61, g, 15, TUFF)
    lattice(c, 59, 13, g + 1, g + 17, 2, 1, STEELSCAF, GUARD, 5)
    k.fill(c, 59, g + 1, 13, 59, g + 21, 13, "tfmg:industrial_pipe")
    eq(c, 59, g + 22, 13, "tfmg:flarestack")
    pipe(c, [(58, g + 6, 19), (58, g + 6, 16), (59, g + 6, 16), (59, g + 6, 14)])
    # Quonset habitat with ribs, brick firebreaks and an airlock to the yard.
    cz = 47
    hab = Hull(c).tube("x", 13, 36, g + 2, cz, 6, flat=g).tube("x", 13, 10, g + 2, cz, 6, 4.4, flat=g).tube("x", 36, 39, g + 2, cz, 6, 4.4, flat=g)
    hab.shell(lambda x, y, z: (TUFF if y <= g + 1 else BRICK if x in (18, 28) else "immersiveengineering:sheetmetal_steel" if x % 5 == 0 else
                               "minecraft:glass" if y in (g + 3, g + 4) and x % 5 in (2, 3) and x not in (18, 28) else YEL if y == g + 2 and z > cz else IRON))
    hab.deck(g, CONC)
    hab.bulkhead("x", 18, "minecraft:light_gray_concrete", (18, cz), g + 1, "west")
    hab.bulkhead("x", 28, "minecraft:light_gray_concrete", (28, cz), g + 1, "east")
    airlock(c, 23, g + 1, cz - 6, "north", 4, 2, 3, IRON, CONC, stripe=BLUE)
    k.fill(c, 22, g, 34, 24, g, 36, CONC)
    room(c, "control", 11, cz - 3, 17, cz + 3, g + 1, 4, [(18, cz)], rng, "yellow", "spruce")
    room(c, "workshop", 19, cz + 1, 27, cz + 5, g + 1, 4, [(18, cz), (28, cz)], rng, "yellow", "spruce")
    for x in (30, 33, 36):
        bunk(c, x, g + 1, cz + 3, "south", "yellow", "spruce")
    k.put(c, 31, g + 1, cz - 4, "minecraft:smoker", keep=True)
    k.put(c, 32, g + 1, cz - 4, "refurbished_furniture:spruce_table", keep=True)
    for x in (33, 34):
        k.put(c, x, g + 1, cz - 4, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 33, g + 1, cz - 1, "refurbished_furniture:spruce_table")
    k.put(c, 32, g + 1, cz - 1, S("refurbished_furniture:spruce_chair", facing="east", tucked=False))
    hang(c, 30, cz - 3, 36, cz + 1, g + 1)
    for i, b_ in enumerate(("ad_astra:oxygen_loader", "ad_astra:energizer", "mekanism:basic_energy_cube")):
        eq(c, 19 + i, g + 1, cz - 5, b_, facing="south")
    eq(c, 26, g + 1, cz - 5, "ad_astra:oxygen_distributor", face="floor", facing="south")
    eq(c, 27, g + 1, cz - 5, "ad_astra:compressor", facing="south")
    chest(c, 37, g + 1, cz - 1, "p19_space_titan_hab", "west")
    chest(c, 12, g + 1, cz + 4, "p19_space_titan_plant", "north", barrel=True)
    mast(c, 34, g + 9, cz, 9)
    for x in (15, 22):
        k.fill(c, x, g + 8, cz - 1, x + 2, g + 9, cz + 1, STEEL)
        k.put(c, x + 1, g + 10, cz, "factory_blocks:fan")
    # Loading pad with a boom that still hangs over the empty deck.
    pad(c, 55, g + 4, 48, 8, g, "minecraft:gray_concrete", TUFF, YEL, stairs="west", legs=BEAM, stair_block="minecraft:polished_tuff_stairs")
    k.fill(c, 48, g + 1, 38, 50, g + 1, 40, TUFF)
    k.fill(c, 49, g + 1, 39, 49, g + 11, 39, BEAM)
    line(c, (49, g + 11, 39), (55, g + 11, 45), YEL)
    k.fill(c, 55, g + 9, 45, 55, g + 10, 45, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, 55, g + 8, 45, S("rocketnautics:hose_anchor", facing="down"))
    for x in range(40, 47):
        for z in (cz, cz + 1, cz + 2):
            k.put(c, x, g, z, TUFF if noise(4, x, z, 2) > .35 else CONC)
    for x, z in ((41, 44), (42, 44), (42, 52)):
        k.put(c, x, g + 1, z, S("createdeco:brown_shipping_container", axis="x", large=False))
    for x, z in ((5, 40), (63, 20), (40, 57), (30, 5), (6, 6)):
        boulder(c, x, g + 1, z, 2, [HAZE, COB, HAZE], rng)
    # Drifts leaning on the west side of every slab.
    for x in range(6, 12):
        for z in range(9, 58):
            if noise(31, x, z, 3) > .58 and k.get(c, x, g, z) == THOLIN:
                k.put(c, x, g + 1, z, THOLIN, keep=True)
    return trim(c)
