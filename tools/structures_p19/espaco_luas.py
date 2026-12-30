"""Luas geladas e de metano: estação subglacial em Europa e extrator de hidrocarbonetos em Titã."""
import random

from structures_p19.espaco_kit import *

CRUST, RUST_ICE, DEEP = "adastraplanets:crust_ice", "adastraplanets:rusted_ice", "adastraplanets:deep_ice"
ABYSS = "adastraplanets:abyssal_rock"
PRISM, SLATE = "minecraft:dark_prismarine", "minecraft:polished_deepslate"
CYAN = "minecraft:cyan_stained_glass"


def ridge(c, g, pts, soil, crack, rng, h=3):
    """Crista de pressão: placas de gelo erguidas ao longo de uma linha quebrada."""
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        n = max(abs(x2 - x1), abs(z2 - z1))
        for i in range(n + 1):
            x, z = round(x1 + (x2 - x1) * i / n), round(z1 + (z2 - z1) * i / n)
            top = 1 + round(noise(8, x, z, 3) * h)
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    if k.get(c, x + u, g, z + v) in (soil, crack):
                        for y in range(g + 1, g + 1 + max(0, top - abs(u) - abs(v))):
                            k.put(c, x + u, y, z + v, crack if (x + y) % 4 == 0 else soil, keep=True)


@natural("p19_space_europa_drill", title="Estação subglacial de Europa", category="espaço", function="Perfuração do gelo e mergulho sob a crosta",
         era=8, organization="Abyssal Research", dimension="adastraplanets:europa", biomes=["adastraplanets:europa_ice_shell"],
         placement=place("land", 22, 96, 1, 44), validation="visual",
         floors=[("Doca do batiscafo", 5, 13, 8), ("Superfície", 22, 29, 25), ("Piso de perfuração", 30, 36, 32)],
         loot={"p19_space_europa_dock": table((3, [("ad_astra:ice_shard", 4), ("adastraplanets:frost_crystal_shard", 3), ("prismarine_crystals", 3), "adastraplanets:raw_abyssium", "create_submarine:pressure_goggles"]),
                                              (2, [("mekanism:hdpe_sheet", 2), ("immersiveengineering:wire_copper", 2), "ad_astra:steel_plate"])),
               "p19_space_europa_hab": table((3, [("bread", 3), ("dried_kelp", 4), ("cooked_cod", 3), "paper", "map"]),
                                             (1, [("ad_astra:gas_tank", 2), ("ad_astra:steel_rod", 3), "spyglass"]))},
         manual=["Chegar com traje completo: o casco não retém ar sem carregador e distribuidor alimentados.",
                 "Descer pelo poço de serviço com escada; o piso da doca fica 17 blocos abaixo do gelo.",
                 "O batiscafo é cênico. Montar um submarino próprio na piscina se quiser descer ao oceano."],
         recovery="Bombas, carregador de oxigênio, separador e computadores saem com picareta de ferro ou chave do mod, vazios. A coluna de perfuração é decorativa.")
def europa_drill():
    rng = random.Random(1921)
    c = canvas(62, 66, 50)
    g, cx, cz = 22, 30, 19
    ground(c, g, CRUST, under=RUST_ICE, seed=41, margin=8, patch=(RUST_ICE, .74))
    for (x, y, z), v in list(c.blocks.items()):
        if v[0] == RUST_ICE and y < 9:
            k.put(c, x, y, z, ABYSS if y < 6 or noise(3, x + y, z, 3) > .5 else DEEP)
    ridge(c, g, [(3, 40), (14, 44), (26, 46), (38, 44)], CRUST, RUST_ICE, rng, 4)
    ridge(c, g, [(50, 46), (57, 36), (58, 27)], CRUST, RUST_ICE, rng, 3)
    # Subglacial dock: two joined drums, moon pool and bathyscaphe under a travelling crane.
    dock = Hull(c)
    dock.tube("y", 5, 12, cx, cz, 8).tube("y", 5, 13, cx, cz + 13, 10)
    dock.tube("y", 13, 15, cx, cz + 13, 9, 5)
    dock.tube("y", 13, 21, cx, cz, 4)
    dock.shell(lambda x, y, z: SLATE if y % 4 == 1 or (x - cx) % 6 == 0 else PRISM)
    dock.deck(5, SLATE)
    dock.deck(6, SLATE)
    pz = cz + 14
    k.fill(c, cx - 5, 1, pz - 5, cx + 5, 6, pz + 5, PRISM)
    k.fill(c, cx - 4, 2, pz - 4, cx + 4, 6, pz + 4, S("minecraft:water", level=0))
    k.fill(c, cx - 4, 1, pz - 4, cx + 4, 1, pz + 4, "create:industrial_iron_block")
    k.ring(c, cx - 5, 6, pz - 5, cx + 5, pz + 5, "factory_blocks:hazard")
    sub = Hull(c)
    sub.tube("z", pz - 2, pz + 3, cx, 6, 1.7).tube("z", pz - 2, pz - 4, cx, 6, 1.7, curve=ogive)
    sub.shell(lambda x, y, z: CYAN if z <= pz - 2 and y >= 6 else "minecraft:yellow_concrete" if y > 5 else STEEL)
    k.put(c, cx, 8, pz + 1, STEEL)
    k.put(c, cx, 9, pz + 1, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
    for s in (-2, 2):
        k.put(c, cx + s, 5, pz + 3, STEEL)
        k.put(c, cx + s, 6, pz - 1, S("minecraft:lightning_rod", facing="north", powered=False, waterlogged=False))
    for x in (cx - 3, cx + 3):
        k.fill(c, x, 13, pz - 8, x, 13, pz + 6, "create:industrial_iron_block")
    k.fill(c, cx - 3, 12, pz, cx + 3, 12, pz, "factory_blocks:hazard")
    k.fill(c, cx, 9, pz, cx, 11, pz, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, cx, 9, pz, STEEL)
    for x, z, f in ((cx - 8, cz + 11, "east"), (cx + 8, cz + 11, "west")):
        console(c, x, 7, z, f, 3)
    for z in (cz + 17, cz + 18, cz + 19):
        rack(c, cx - 7, 7, z, "east")
        k.crate_stack(c, cx + 8, 7, z, rng, 2)
    chest(c, cx + 6, 7, cz + 19, "p19_space_europa_dock", "north")
    chest(c, cx - 5, 7, cz + 5, "p19_space_europa_dock", "east", barrel=True)
    eq(c, cx - 7, 7, cz - 1, "mekanism:electric_pump", facing="east")
    eq(c, cx - 7, 7, cz + 1, "mekanism:electrolytic_separator", facing="east")
    eq(c, cx - 6, 7, cz + 3, "mekanism:basic_fluid_tank")
    eq(c, cx + 7, 7, cz - 1, "ad_astra:water_pump", facing="west")
    eq(c, cx + 7, 7, cz + 1, "ad_astra:cryo_freezer", facing="west")
    for x in (cx - 7, cx + 7):
        pipe(c, [(x, 8, cz - 1), (x, 11, cz - 1)])
    for x, z in ((cx - 4, cz - 4), (cx + 4, cz - 4), (cx - 4, cz + 4), (cx + 4, cz + 4), (cx - 6, cz + 20), (cx + 6, cz + 20), (cx - 8, cz + 14), (cx + 8, cz + 14)):
        for y in (12, 11):
            if k.is_air(c, x, y, z) and not k.is_air(c, x, y + 1, z):
                k.put(c, x, y, z, LAMP)
    # Surface wellhead hall around the shaft.
    hall = Hull(c).tube("y", g, g + 6, cx, cz, 9)
    hall.tube("y", g + 7, g + 9, cx, cz, 8.4, 5.5)
    hall.shell(lambda x, y, z: (PRISM if y <= g + 1 else BLUE if y == g + 6 and (x + z) % 4 == 0 else SLATE if y == g + 6 else
                                ALU if y > g + 6 else CYAN if y in (g + 3, g + 4) and (x * 3 + z) % 7 < 3 else WHITE))
    for a in range(12):  # external ribs
        u, v = round(9.9 * math.cos(a * math.pi / 6)), round(9.9 * math.sin(a * math.pi / 6))
        k.fill(c, cx + u, g + 1, cz + v, cx + u, g + 6, cz + v, SLATE)
    hall.deck(g, SLATE)
    hall.deck(g + 9, PANEL)
    disc(c, cx, g, cz, 3, AIR)
    disc(c, cx, g + 1, cz, 4, GUARD, 3.4)
    k.put(c, cx - 4, g + 1, cz, AIR)
    k.fill(c, cx, 1, cz, cx, g + 40, cz, S("ad_astra:steel_pillar", axis="y"))
    for y in range(3, g + 40, 7):
        k.put(c, cx, y, cz, "factory_blocks:hazard")
    disc(c, cx, 6, cz, 2, "factory_blocks:hazard", .5)
    k.fill(c, cx - 4, 7, cz, cx - 4, g, cz, SLATE)
    ladder(c, cx - 3, 7, g, cz, "east")
    k.put(c, cx - 3, g + 1, cz, AIR)
    # Drill floor on the roof, doghouse and derrick.
    f = g + 10
    disc(c, cx, f, cz, 7.5, GRATE)
    disc(c, cx, f + 1, cz, 7.5, GUARD, 6.8)
    k.put(c, cx, f, cz, "factory_blocks:hazard")
    lattice(c, cx, cz, f, f + 32, 5, 2)
    k.fill(c, cx - 2, f + 32, cz - 2, cx + 2, f + 32, cz + 2, STEELSCAF)
    k.fill(c, cx - 1, f + 33, cz - 1, cx + 1, f + 33, cz + 1, "create:industrial_iron_block")
    k.fill(c, cx - 1, f + 18, cz - 1, cx + 1, f + 20, cz + 1, "minecraft:yellow_concrete")
    k.put(c, cx, f + 34, cz, "minecraft:red_stained_glass")
    for s in (-1, 1):
        k.fill(c, cx + s, f + 21, cz, cx + s, f + 32, cz, S("minecraft:chain", axis="y", waterlogged=False))
    k.fill(c, cx - 4, f + 1, cz + 3, cx + 1, f + 4, cz + 6, WHITE)
    k.fill(c, cx - 3, f + 1, cz + 4, cx, f + 3, cz + 5, AIR)
    k.fill(c, cx - 3, f + 2, cz + 3, cx - 1, f + 2, cz + 3, CYAN)
    k.door(c, cx + 1, f + 1, cz + 4, DOOR, "east")
    console(c, cx - 3, f + 1, cz + 5, "north", 3)
    k.fill(c, cx + 7, g + 1, cz + 3, cx + 7, f, cz + 3, STEEL)
    ladder(c, cx + 6, g + 1, f, cz + 3, "west")
    k.put(c, cx + 6, f + 1, cz + 3, AIR)
    for i, (z, fc) in enumerate(((cz - 6, "south"),)):
        for x in range(cx - 3, cx + 4, 2):
            eq(c, x, g + 1, z, ("mekanism:basic_energy_cube", "ad_astra:oxygen_loader", "ad_astra:energizer", "ad_astra:compressor")[(x - cx + 3) // 2], facing=fc)
    eq(c, cx + 6, g + 1, cz - 4, "ad_astra:oxygen_distributor", face="floor", facing="west")
    for x, z in ((cx - 5, cz + 5), (cx + 3, cz + 7), (cx - 6, cz + 4)):
        k.crate_stack(c, x, g + 1, z, rng, 2)
    for x, z in ((cx - 5, cz), (cx + 5, cz + 1), (cx + 1, cz - 5), (cx, cz + 6)):
        k.put(c, x, g + 8, z, LAMP)
    # Habitat tube half sunk in the ice, joined to the hall.
    hx = 11
    hab = Hull(c).tube("z", 9, 36, hx, g + 3, 5).tube("z", 9, 5, hx, g + 3, 5, curve=ogive).tube("z", 36, 40, hx, g + 3, 5, curve=ogive)
    hab.cells |= Hull(c).box(hx + 4, g, cz - 2, cx - 8, g + 4, cz + 2).cells
    hab.shell(lambda x, y, z: (PRISM if y < g + 1 else SLATE if z % 7 == 1 else
                               CYAN if y in (g + 3, g + 4) and z % 7 in (3, 4, 5) and x < hx else WHITE if y < g + 6 else ALU))
    hab.deck(g, SLATE, below=PRISM)
    for y in range(g + 1, g + 4):
        k.fill(c, cx - 9, y, cz - 1, cx - 7, y, cz + 1, AIR)
    k.door(c, cx - 9, g + 1, cz, DOOR, "east")
    k.fill(c, cx - 9, g + 1, cz - 1, cx - 9, g + 3, cz - 1, WHITE)
    k.fill(c, cx - 9, g + 1, cz + 1, cx - 9, g + 3, cz + 1, WHITE)
    k.put(c, cx - 9, g + 3, cz, BLUE)
    hab.bulkhead("z", 15, WHITE, (hx, 15), g + 1, "north")
    hab.bulkhead("z", 27, WHITE, (hx, 27), g + 1, "south")
    room(c, "control", hx - 3, 8, hx + 3, 14, g + 1, 4, [(hx, 15)], rng, "cyan", "dark_oak")
    k.fill(c, hx + 1, g + 1, 23, hx + 3, g + 1, 23, "minecraft:smooth_quartz")
    room(c, "cafe", hx - 4, 16, hx + 1, 26, g + 1, 4, [(hx, 15), (hx, 27), (hx + 5, 19)], rng, "cyan", "dark_oak")
    for z in (29, 32, 35):
        bunk(c, hx - 2, g + 1, z, "west", "cyan", "dark_oak")
        bunk(c, hx + 2, g + 1, z, "east", "cyan", "dark_oak")
        k.put(c, hx - 4, g + 1, z + 1, S("minecraft:barrel", facing="up", open=False), keep=True)
    for z in (30, 34):
        k.put(c, hx, g + 7, z, LAMP)
    chest(c, hx + 3, g + 1, 25, "p19_space_europa_hab", "west")
    chest(c, hx, g + 1, 37, "p19_space_europa_hab", "north")
    # Airlock, apron, landing pad, tank farm and mast.
    ax, az = airlock(c, cx + 9, g + 1, cz, "east", 5, 2, 3, WHITE, SLATE)
    pad(c, 50, g + 4, 9, 7, g, SLATE, "minecraft:polished_andesite", stairs="south")
    for x in range(ax + 1, 52):
        for z in (cz - 1, cz, cz + 1):
            if k.get(c, x, g, z) == CRUST or k.get(c, x, g, z) == RUST_ICE:
                k.put(c, x, g, z, "minecraft:gravel" if noise(6, x, z, 2) > .55 else SLATE)
    for i, x in enumerate((44, 50)):
        bullet(c, "z", 27, 38, x, g + 4, 2.4, ALU, SLATE, g)
        pipe(c, [(x, g + 4, 26), (x, g + 1, 26)])
    pipe(c, [(39, g + 1, 26), (50, g + 1, 26)])
    pipe(c, [(39, g + 1, 26), (39, g + 1, cz + 3), (39, g + 3, cz + 3), (38, g + 3, cz + 3)])
    k.fill(c, 46, g + 1, 30, 48, g + 1, 35, SLATE)
    eq(c, 47, g + 2, 31, "ad_astra:coal_generator", facing="north")
    eq(c, 47, g + 2, 33, "immersiveengineering:capacitor_mv")
    mast(c, 20, g + 1, 33, 15)
    k.fill(c, 19, g + 1, 32, 21, g + 1, 34, SLATE)
    k.put(c, 20, g + 1, 33, SLATE)
    for x, z in ((24, 40), (56, 20), (6, 46), (36, 40)):
        boulder(c, x, g + 1, z, 2, [CRUST, RUST_ICE, DEEP], rng)
    k.put(c, 27, g + 1, 41, S("adastraplanets:frost_crystal_cluster", facing="up", waterlogged=False), keep=True)
    # Core samples laid out in order, last one only half cut.
    k.fill(c, 34, g + 1, 33, 40, g + 1, 33, SLATE)
    for i in range(6):
        k.fill(c, 34 + i, g + 2, 33, 34 + i, g + 2, 33 - (i < 5), [CRUST, RUST_ICE, DEEP, "minecraft:blue_ice", ABYSS, ABYSS][i])
    return trim(c)
