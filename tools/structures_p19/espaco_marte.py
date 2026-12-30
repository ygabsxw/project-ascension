"""Marte: porto espacial em peças (plataforma, combustível, hangar, terminal) e mina de gelo polar."""
import random

from structures_p19.espaco_kit import *

SAND, STONE, COB, CONG = "ad_astra:mars_sand", "ad_astra:mars_stone", "ad_astra:mars_cobblestone", "ad_astra:conglomerate"
BRICK, POL = "ad_astra:mars_stone_bricks", "ad_astra:polished_mars_stone"
ORANGE, GRAY = "minecraft:orange_concrete", "minecraft:gray_concrete"
AND = "minecraft:polished_andesite"
G = 6
BIOMES = ["ad_astra:martian_wastelands", "ad_astra:martian_canyon_creek"]
GATE = "ascension:p19_space_mars_gate"
LOOT = "p19_space_mars_port"
LOOTS = {LOOT: table((3, [("ad_astra:steel_plate", 3), ("ad_astra:desh_nugget", 3), ("immersiveengineering:wire_steel", 2), "ad_astra:steel_rod"]),
                     (2, [("ad_astra:ice_shard", 3), ("ad_astra:fan", 1), ("ad_astra:gas_tank", 1)]))}
CREW = {"p19_space_mars_crew": table((3, [("bread", 4), ("potato", 3), "paper", "ad_astra:cheese", "map"]), (1, [("ad_astra:gas_tank", 2), "ad_astra:wrench"]))}
PORT = dict(era=8, organization="Atlas Aerospace", dimension="ad_astra:mars", biomes=BIOMES, validation="visual")


def base_ground(c, seed, margin=7):
    ground(c, G, SAND, under=STONE, seed=seed, margin=margin, patch=(COB, .8))


def road(c, a, b, rng, w=2, lights=True):
    """Pista pressionada de andesito com faixa branca; desgaste irregular nas bordas."""
    (x1, z1), (x2, z2) = a, b
    along = x1 != x2
    lo, hi = (min(x1, x2), max(x1, x2)) if along else (min(z1, z2), max(z1, z2))
    for i in range(lo, hi + 1):
        for t in range(-w - 1, w + 2):
            x, z = (i, z1 + t) if along else (x1 + t, i)
            if not k.inb(c, x, G, z) or abs(t) > w and rng.random() < .45:
                continue
            k.put(c, x, G, z, WHITE if t == 0 and i % 4 < 2 else AND if abs(t) <= w else COB)
            for y in range(G + 1, G + 5):
                if k.get(c, x, y, z) in (SAND, STONE, COB):
                    k.put(c, x, y, z, AIR)


def gate(c, side, x, z, pool=EMPTY):
    place_jigsaw(c, x, G + 1, z, {"north": "north_up", "south": "south_up", "east": "east_up", "west": "west_up"}[side], GATE, GATE,
                 pool if pool == EMPTY else "ascension:" + pool)


@natural("p19_space_mars_spaceport", title="Porto espacial de Marte", category="espaço", function="Lançamento, abastecimento e manutenção de foguetes",
         placement=place("land", G, 104, 3, 108), floors=[("Pátio da plataforma", 6, 11, 8), ("Mesa de lançamento", 12, 17, 13)],
         loot=LOOTS, pools={"p19_space_mars_fuel": [("p19_space_mars_fuel", 1)], "p19_space_mars_hangar": [("p19_space_mars_hangar", 1)],
                            "p19_space_mars_crew": [("p19_space_mars_crew", 1)]},
         manual=["Quatro peças ligadas por pista: plataforma, combustível a leste, hangar ao sul e terminal a oeste.",
                 "A torre e o braço são estruturais. O foguete partiu; a mesa aceita um ad_astra:launch_pad ou corpo do Cosmonautics montado pelo jogador.",
                 "Defletor de chamas voltado para o norte: não construir nada nessa faixa."],
         recovery="Âncoras de mangueira, computador e bomba saem com picareta de ferro, vazios.", **PORT)
def spaceport():
    rng = random.Random(1951)
    c = canvas(63, 58, 61)
    base_ground(c, 91, 8)
    dunes(c, G, SAND, seed=5, amp=2.2, scale=9, avoid=lambda x, z: 7 < x < 55 and 6 < z < 62 or abs(z - 32) < 6 or abs(x - 31) < 6)
    cx, cz, t = 31, 27, G + 6
    # Raised hexagonal table with buttresses and a flame trench cut to the north.
    for y in range(G, t + 1):
        r = 12 - (y - G) * .35
        for x in range(cx - 14, cx + 15):
            for z in range(cz - 14, cz + 15):
                d = max(abs(x - cx), abs(z - cz), (abs(x - cx) + abs(z - cz)) / 1.4)
                if d <= r:
                    k.put(c, x, y, z, AND if y == t and d > r - 1 or (x + z) % 7 == 0 and y < t else ORANGE if y == t - 1 and d > r - 1 else GRAY if y == t else BRICK)
    for z in range(3, cz + 3):
        h = 0 if z < cz - 3 else z - (cz - 3)
        for x in range(cx - 3, cx + 4):
            if k.is_air(c, x, G, z) and z < 6:
                continue
            for y in range(G - 2, t + 1):
                k.put(c, x, y, z, AIR if y > G - 2 + h else "minecraft:smooth_basalt")
            for y in range(max(0, G - 3), G - 1):
                k.put(c, x, y, z, "minecraft:smooth_basalt")
        for x in (cx - 4, cx + 4):
            if not k.is_air(c, x, G, z):
                for y in range(G - 2, max(G + 1, min(t, G + z - 12)) + 1):
                    k.put(c, x, y, z, BRICK)
    # Open launch ring with hold-down posts and blast grating over the trench.
    disc(c, cx, t, cz, 6, STEELSCAF, 3)
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 12, cz + 4):
            if math.hypot(x - cx, z - cz) > 3.3 and not k.is_air(c, x - 7 if x < cx else x + 7, t, z):
                k.put(c, x, t, z, GRATE)
    disc(c, cx, t, cz, 7, "factory_blocks:hazard", 6)
    for a in range(0, 360, 60):
        x, z = round(cx + 5 * math.cos(math.radians(a))), round(cz + 5 * math.sin(math.radians(a)))
        k.fill(c, x, t + 1, z, x, t + 2, z, STEEL)
    # Service gantry: braced tower, landings with stairs, swing arm and white room.
    gx, gz = cx + 11, cz + 1
    k.fill(c, gx - 3, G + 1, gz - 3, gx + 3, t, gz + 3, BRICK)
    k.fill(c, gx - 2, G + 1, gz - 2, gx + 2, t, gz + 2, STEEL)
    top = t + 35
    for y in range(t, top + 1):
        lv = (y - t) % 7
        for a in (-3, 3):
            for b_ in (-3, 3):
                k.put(c, gx + a, y, gz + b_, "create:industrial_iron_block")
        for w in range(-2, 3):
            if lv == 0:
                for p in ((w, -3), (w, 3), (-3, w), (3, w)):
                    k.put(c, gx + p[0], y, gz + p[1], STEELSCAF)
                for v in range(-2, 3):
                    k.put(c, gx + w, y, gz + v, GRATE)
            elif abs(w) == abs(lv - 3) and lv < 6:
                k.put(c, gx + 3, y, gz + w, GUARD)
                k.put(c, gx + w, y, gz + 3, GUARD)
            elif lv == 1:
                for p in ((w, -3), (w, 3), (3, w)):
                    k.put(c, gx + p[0], y, gz + p[1], GUARD)
    k.fill(c, gx + 1, G + 1, gz - 2, gx + 1, top, gz - 2, STEEL)
    ladder(c, gx + 1, G + 1, top, gz - 1, "south")
    for dz in range(4):  # door through the plinth to the ladder
        for y in (G + 1, G + 2):
            k.put(c, gx + 1, y, gz + dz, AIR)
    for y in (t + 14, t + 28):  # crew and umbilical arms stop short of the empty slot
        for x in range(cx + 4, gx - 2):
            for z in (gz - 2, gz - 1, gz):
                k.put(c, x, y, z, GRATE)
            k.put(c, x, y + 1, gz - 2, GUARD)
            k.put(c, x, y + 1, gz, GUARD)
            if y == t + 14:
                k.put(c, x, y + 3, gz - 2, STEELSCAF)
                k.put(c, x, y + 3, gz, STEELSCAF)
        k.fill(c, gx - 3, y + 1, gz - 1, gx - 3, y + 2, gz - 1, AIR)
    y = t + 14
    k.fill(c, cx + 3, y, gz - 3, cx + 6, y, gz + 1, PANEL)
    k.fill(c, cx + 3, y + 1, gz - 3, cx + 6, y + 4, gz + 1, WHITE)
    k.fill(c, cx + 3, y + 1, gz - 2, cx + 6, y + 3, gz, AIR)
    k.fill(c, cx + 4, y + 2, gz - 3, cx + 5, y + 2, gz - 3, GLASS)
    k.fill(c, cx + 4, y + 2, gz + 1, cx + 5, y + 2, gz + 1, GLASS)
    k.put(c, cx + 5, y + 4, gz - 1, BLUE)
    k.put(c, cx + 5, y + 1, gz, "create:white_seat")
    for yy in (t + 7, t + 21):
        pipe(c, [(gx - 3, yy + 1, gz + 2), (cx + 4, yy + 1, gz + 2)])
        k.put(c, cx + 3, yy + 1, gz + 2, S("rocketnautics:hose_anchor", facing="west"))
        c.equipment.add("rocketnautics:hose_anchor")
    k.fill(c, gx - 3, t + 1, gz + 2, gx - 3, t + 28, gz + 2, "tfmg:industrial_pipe")
    # Crane head and lightning masts.
    for x in range(cx - 2, gx + 6):
        k.put(c, x, top + 2, gz, ORANGE if x % 3 else STEEL)
        if x > cx:
            k.put(c, x, top + 1, gz, STEELSCAF, keep=True)
    k.fill(c, gx + 4, top, gz, gx + 5, top + 1, gz, STEEL)
    k.fill(c, cx - 1, top - 4, gz, cx - 1, top + 1, gz, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, cx - 1, top - 5, gz, "factory_blocks:hazard")
    k.fill(c, gx, top + 1, gz, gx, top + 5, gz, STEELSCAF)
    k.fill(c, gx, top + 6, gz, gx, top + 9, gz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for x, z in ((cx - 15, cz - 10), (cx - 15, cz + 12)):
        k.fill(c, x - 1, G, z - 1, x + 1, G, z + 1, AND)
        lattice(c, x, z, G + 1, G + 22, 1, 1, STEELSCAF, GUARD, 5)
        k.fill(c, x, G + 23, z, x, G + 26, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        k.fill(c, x - 1, G + 22, z - 1, x + 1, G + 22, z + 1, STEELSCAF)
    # Stairs up the table, control bunker under a berm, water deluge tank.
    flight(c, cx - 1, G + 1, cz + 15, "north", 6, "minecraft:polished_andesite_stairs", 3, None, AND)
    k.fill(c, cx - 1, t, cz + 8, cx + 1, t, cz + 9, GRAY)
    tx, tz = 13, 27
    for a in range(6):
        u, v = round(3 * math.cos(a * math.pi / 3)), round(3 * math.sin(a * math.pi / 3))
        k.fill(c, tx + u, G + 1, tz + v, tx + u, G + 9, tz + v, STEELSCAF)
    H = Hull(c).tube("y", G + 10, G + 15, tx, tz, 3.6).tube("y", G + 16, G + 17, tx, tz, 3, 1.4)
    H.shell(lambda x, y, z: ORANGE if y == G + 12 else IRON, None)
    pipe(c, [(tx, G + 9, tz), (tx, G + 2, tz), (cx - 11, G + 2, tz)])
    H = Hull(c).box(8, G, 44, 20, G + 5, 52)
    H.shell(lambda x, y, z: BRICK if (x in (8, 20) or z in (44, 52)) else AND)
    H.deck(G, AND)
    berm(c, H, SAND, G, 1, skip=lambda x, z: x > 19 or z < 43 and 10 < x < 18, seed=4)
    for x in range(11, 18):
        for zz in (42, 43):
            for yy in range(G + 1, G + 6):
                if k.get(c, x, yy, zz) == SAND:
                    k.put(c, x, yy, zz, AIR)
    k.fill(c, 11, G + 2, 44, 17, G + 3, 44, "minecraft:tinted_glass")
    airlock(c, 20, G + 1, 48, "east", 4, 2, 3, BRICK, AND)
    for x in range(11, 18):
        k.put(c, x, G + 1, 45, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
    for x, b_ in ((12, "computercraft:monitor_advanced"), (14, "computercraft:computer_advanced"), (16, "computercraft:monitor_advanced")):
        eq(c, x, G + 2, 45, b_, facing="south")
        k.put(c, x, G + 1, 47, "create:light_blue_seat")
    for x in (10, 11):
        rack(c, x, G + 1, 51, "north", 3)
    eq(c, 18, G + 1, 51, "ad_astra:oxygen_loader", facing="north")
    eq(c, 17, G + 1, 51, "ad_astra:oxygen_distributor", face="floor", facing="north")
    chest(c, 14, G + 1, 51, LOOT, "north")
    hang(c, 11, 47, 17, 50, G + 1)
    # Roads to the three sockets.
    road(c, (cx, 44), (cx, 60), rng)
    road(c, (24, 48), (62, 48), rng)
    road(c, (0, 40), (24, 40), rng)
    road(c, (24, 40), (24, 48), rng)
    for x, z in ((36, 52), (45, 45), (55, 52), (20, 37)):
        k.fill(c, x, G + 1, z, x, G + 3, z, ALUFENCE)
        k.put(c, x, G + 4, z, BLUE)
    gate(c, "east", 62, 48, "p19_space_mars_fuel")
    gate(c, "south", cx, 60, "p19_space_mars_hangar")
    gate(c, "west", 0, 40, "p19_space_mars_crew")
    rover(c, 45, G + 1, 53, "south")
    for y, z in ((G + 1, 52), (G + 1, 56), (G + 2, 52)):
        k.fill(c, 54, y, z, 55, y, z + 2, S("createdeco:brown_shipping_container" if z == 52 else "createdeco:blue_shipping_container", axis="z", large=False))
    for x, z, r in ((5, 10, 2), (56, 9, 2), (58, 36, 1), (4, 55, 2), (47, 58, 1)):
        boulder(c, x, ground_y(c, x, z) + 1, z, r, [STONE, COB, CONG], rng)
    return trim(c)


@piece("p19_space_mars_fuel", title="Processamento de combustível marciano", category="espaço", function="Extração de água e síntese de combustível", floors=[("Pátio de tanques", 6, 11, 8)],
       loot=LOOTS, manual=["Linha: bomba de água, eletrolisador, reator, refinaria, tanques. Todos vazios e sem tubos ligados."],
       recovery="Separador, refinaria, bomba e tanques saem com picareta de ferro ou configurador, vazios.", **PORT)
def fuel():
    rng = random.Random(1952)
    c = canvas(50, 30, 46)
    base_ground(c, 93, 7)
    road(c, (0, 23), (30, 23), rng)
    for x in range(5, 44):
        for z in range(6, 40):
            if noise(14, x, z, 6) * 5 < min(x - 5, z - 6, 43 - x, 39 - z) + 1 and abs(z - 23) > 3:
                k.put(c, x, G, z, AND if x % 8 and z % 8 else GRAY)
    sphere_tank(c, 38, 12, G, 5, 2, WHITE, "minecraft:light_blue_concrete")
    sphere_tank(c, 38, 33, G, 4, 2, WHITE, ORANGE)
    for i, z in enumerate((8, 13)):
        bullet(c, "x", 8, 22, G + 4, z, 2, ALU, "minecraft:light_blue_concrete" if i else ORANGE, G, BRICK)
    # Reactor house: three-bay process building with a sawtooth roof and an open skid.
    B = Hull(c).box(8, G, 29, 24, G + 6, 38)
    for i in range(3):
        for z in range(29, 39):
            for j in range(3):
                B.box(8 + i * 6 + j * 2, G + 7, z, min(24, 8 + i * 6 + 4), G + 7 + j, z)
    B.shell(lambda x, y, z: AND if y <= G + 1 else ORANGE if y == G + 5 and z in (29, 38) else GLASS if y in (G + 3,) and x % 4 in (1, 2) else STEEL if x in (8, 14, 20, 24) and z in (29, 38) else IRON)
    B.deck(G, AND)
    airlock(c, 16, G + 1, 29, "north", 3, 2, 3, IRON, AND)
    for i, b_ in enumerate(("ad_astra:water_pump", "mekanism:electrolytic_separator", "mekanism:chemical_infuser", "ad_astra:fuel_refinery", "mekanism:pressurized_reaction_chamber")):
        x = 10 + i * 3
        eq(c, x, G + 1, 36, b_, facing="north")
        k.put(c, x, G + 1, 37, STEEL)
        k.fill(c, x, G + 2, 37, x, G + 4, 37, "tfmg:industrial_pipe")
    k.fill(c, 9, G + 5, 37, 23, G + 5, 37, "tfmg:industrial_pipe")
    for z in (31, 32):
        eq(c, 10, G + 1, z, "mekanism:basic_fluid_tank")
    eq(c, 22, G + 1, 31, "ad_astra:energizer", facing="west")
    eq(c, 22, G + 1, 32, "ad_astra:oxygen_distributor", face="floor", facing="west")
    chest(c, 22, G + 1, 34, LOOT, "west")
    # Central condensate skid: two drums on a curb, header pipe and a control desk.
    k.fill(c, 13, G + 1, 32, 19, G + 1, 34, "minecraft:polished_andesite_slab", keep=True)
    for x in (13, 18):
        k.fill(c, x, G + 1, 32, x + 1, G + 3, 33, S("create:fluid_tank", bottom=False, top=False, shape="plain"))
    k.fill(c, 15, G + 3, 33, 17, G + 3, 33, "tfmg:industrial_pipe")
    k.put(c, 16, G + 2, 33, "minecraft:orange_concrete")
    k.put(c, 16, G + 1, 33, STEEL)
    hang(c, 10, 31, 22, 35, G + 1)
    # Cooling tower pair and the pipe bridge over the road.
    for x in (29, 33):
        H = Hull(c).tube("y", G + 1, G + 14, x, 24, 1.6)
        H.shell(lambda a, y, b_: ORANGE if y == G + 12 else STEEL if y % 4 == 0 else ALU, None)
        disc(c, x, G + 15, 24, 1.7, STEEL, .9)
    for x in (24, 27):
        for z in (17, 28):
            k.fill(c, x, G + 1, z, x, G + 7, z, STEELSCAF)
    for x in (24, 25, 27):
        k.fill(c, x, G + 8, 8, x, G + 8, 32, ("tfmg:industrial_pipe", STEELSCAF, "minecraft:orange_terracotta")[(24, 25, 27).index(x)])
    for x, z in ((24, 8), (27, 8)):
        k.fill(c, x, G + 4, z, x, G + 7, z, "tfmg:industrial_pipe")
        k.fill(c, 23, G + 4, z, x, G + 4, z, "tfmg:industrial_pipe")
    pipe(c, [(27, G + 8, 12), (32, G + 8, 12)])
    pipe(c, [(27, G + 8, 32), (34, G + 8, 32)])
    pipe(c, [(24, G + 8, 32), (24, G + 5, 32)])
    for x, z, r in ((46, 22, 2), (30, 42, 1), (4, 40, 1)):
        boulder(c, x, ground_y(c, x, z) + 1, z, r, [STONE, COB, CONG], rng)
    gate(c, "west", 0, 23)
    return trim(c)


@piece("p19_space_mars_hangar", title="Hangar de integração", category="espaço", function="Montagem de estágios e oficina", floors=[("Hangar", 6, 14, 8), ("Mezanino", 11, 17, 13)],
       loot=LOOTS, manual=["Nave central de 15 de altura livre com ponte rolante. O estágio sobre os berços é cênico e vazio."],
       recovery="Bancadas e guincho saem com chave do Create; computador com picareta.", **PORT)
def hangar():
    rng = random.Random(1953)
    c = canvas(49, 32, 60)
    base_ground(c, 95, 7)
    cx = 24
    road(c, (cx, 0), (cx, 16), rng)
    # Vaulted shed: elliptical arch, exposed ribs, tall leaf doors parted on the north.
    x0, x1, z0, z1 = 7, 41, 14, 50

    def arch(x):
        t = (x - cx) / 17.4
        return G + round(17 * math.sqrt(max(0, 1 - t * t)) ** .9)
    H = Hull(c)
    for x in range(x0, x1 + 1):
        H.box(x, G, z0, x, max(G + 2, arch(x)), z1)
    H.shell(lambda x, y, z: AND if y <= G + 2 else ORANGE if y == G + 3 and z not in (z0, z1) else
            (WHITE if y > G + 13 else STEEL if x % 6 == 0 else IRON) if z in (z0, z1) else
            GLASS if abs(x - cx) in (5, 6) and z % 6 in (2, 3, 4) else STEEL if z % 6 == 0 else IRON)
    H.deck(G, GRAY)
    for z in range(z0, z1 + 1, 6):  # outer ribs
        for x in range(x0 - 1, x1 + 2):
            y = arch(min(max(x, x0), x1))
            for v in range(y + 1 if x0 <= x <= x1 else G + 1, y + 2):
                k.put(c, x, v, z, STEEL)
    k.fill(c, cx - 8, G + 1, z0, cx + 8, G + 13, z0, AIR)
    for s in (-1, 1):  # door leaves slid open, left ajar on one side
        k.fill(c, cx + s * 9, G + 1, z0 - 1, cx + s * (14 if s < 0 else 12), G + 12, z0 - 1, IRON)
        for y in (G + 4, G + 8, G + 12):
            k.fill(c, cx + s * 9, y, z0 - 1, cx + s * (14 if s < 0 else 12), y, z0 - 1, STEEL)
    k.fill(c, cx + 5, G + 1, z0, cx + 8, G + 12, z0, IRON)
    k.fill(c, cx - 9, G + 13, z0 - 1, cx + 14, G + 13, z0 - 1, "factory_blocks:hazard")
    for z in range(z0 + 2, z1 - 1):
        for x in (cx - 6, cx + 6):
            k.put(c, x, G, z, "minecraft:yellow_concrete")
        k.put(c, cx, G, z, AND if z % 4 else WHITE)
    # Rocket stage on cradles, engine section still open.
    st_ = Hull(c).tube("z", 22, 41, cx, G + 5, 3)
    st_.shell(lambda x, y, z: STEEL if z in (22, 41) else ORANGE if z in (24, 39) else WHITE if z % 7 else IRON, STEELSCAF)
    bell(c, "z", 42, 1, cx, G + 5, 1, 2, 3)
    for z in (25, 32, 38):
        k.fill(c, cx - 3, G + 1, z, cx + 3, G + 1, z, STEEL)
        for x in (cx - 3, cx + 3):
            k.fill(c, x, G + 1, z, x, G + 3, z, ORANGE)
    for x in (cx - 2, cx + 2):
        k.put(c, x, G + 7, 30, GLASS)
    for s in (-1, 1):  # work platforms
        x = cx + s * 5
        k.fill(c, x, G + 4, 26, x + s, G + 4, 37, GRATE)
        k.fill(c, x + s, G + 5, 26, x + s, G + 5, 37, GUARD)
        for z in (26, 37):
            k.fill(c, x + s, G + 1, z, x + s, G + 3, z, STEELSCAF)
        k.fill(c, x, G + 1, 31, x, G + 3, 31, STEELSCAF)
        ladder(c, x, G + 1, G + 4, 30, "north")
    # Travelling crane.
    for x in (cx - 12, cx + 12):
        k.fill(c, x, G + 11, z0 + 2, x, G + 11, z1 - 2, "create:industrial_iron_block")
        for z in range(z0 + 3, z1 - 2, 6):
            k.fill(c, x, G + 1, z, x, G + 10, z, STEEL)
    k.fill(c, cx - 12, G + 12, 34, cx + 12, G + 12, 35, ORANGE)
    k.fill(c, cx - 1, G + 13, 34, cx + 1, G + 13, 35, STEEL)
    k.fill(c, cx, G + 9, 34, cx, G + 11, 34, S("minecraft:chain", axis="y", waterlogged=False))
    # West aisle workshops, east aisle stores, mezzanine office at the back.
    for z, b_ in ((18, "minecraft:smithing_table"), (19, "create:depot"), (21, "minecraft:crafting_table"), (24, "create:depot"), (27, "minecraft:grindstone"), (28, "minecraft:anvil")):
        k.put(c, x0 + 2, G + 1, z, S(b_, face="floor", facing="east") if "grind" in b_ else S(b_, facing="east") if "anvil" in b_ else b_)
    for z in (31, 33, 35):
        k.fill(c, x0 + 2, G + 1, z, x0 + 3, G + 2, z, S("createdeco:brown_shipping_container", axis="x", large=False))
    for z in range(18, 40, 3):
        k.crate_stack(c, x1 - 2, G + 1, z, rng, 3)
        k.put(c, x1 - 2, G + 1, z + 1, "factory_blocks:metalbox")
    k.fill(c, x0 + 2, G + 6, 43, x1 - 2, G + 6, z1 - 1, GRATE, keep=True)
    for x in range(x0 + 2, x1 - 1):
        k.put(c, x, G + 7, 43, GUARD, keep=True)
    for x in range(cx - 12, cx + 13, 8):
        k.fill(c, x, G + 1, 43, x, G + 5, 43, STEELSCAF)
    ladder(c, x1 - 4, G + 1, G + 6, 43, "north")
    k.fill(c, x1 - 4, G + 1, 44, x1 - 4, G + 5, 44, STEELSCAF)
    k.put(c, x1 - 4, G + 7, 43, AIR)
    k.fill(c, cx - 7, G + 7, 45, cx + 7, G + 11, 49, WHITE)
    k.fill(c, cx - 6, G + 7, 46, cx + 6, G + 10, 49, AIR)
    k.fill(c, cx - 6, G + 8, 45, cx + 6, G + 9, 45, GLASS)
    k.door(c, cx + 7, G + 7, 47, DOOR, "east")
    room(c, "office", cx - 6, 46, cx + 6, 49, G + 7, 4, [(cx + 7, 47)], rng, "light_blue")
    chest(c, cx + 4, G + 7, 49, LOOT, "north") if k.is_air(c, cx + 4, G + 7, 49) and k.is_air(c, cx + 4, G + 8, 49) else chest(c, cx + 5, G + 7, 46, LOOT, "south")
    chest(c, x0 + 3, G + 1, 40, LOOT, "east", barrel=True)
    eq(c, x0 + 3, G + 1, 41, "computercraft:computer_normal", facing="east", state="off")
    for z in range(z0 + 5, z1 - 6, 7):
        for x in (cx - 9, cx + 9):
            y = arch(x) - 1
            k.put(c, x, y, z, CEIL)
    k.fill(c, x1 + 2, G + 1, 26, x1 + 4, G + 3, 29, IRON)
    k.put(c, x1 + 3, G + 4, 27, "factory_blocks:fan")
    # South gable: office glazing, arched clerestory and a lean-to for the air plant.
    k.fill(c, cx - 6, G + 8, z1, cx + 6, G + 9, z1, GLASS)
    k.fill(c, cx - 7, G + 10, z1 + 1, cx + 7, G + 10, z1 + 1, k.slab(RIM, "bottom"))
    for x in range(x0 + 3, x1 - 2):
        top = arch(x)
        for y in range(G + 13, top - 1):
            if x % 6 and (y - G) % 4:
                k.put(c, x, y, z1, GLASS)
    for x in range(x0, x1 + 1, 6):
        k.fill(c, x if x > x0 else x0 + 1, G + 1, z1 + 1, x if x > x0 else x0 + 1, max(G + 3, arch(x) - 2), z1 + 1, STEEL)
    for i in range(4):
        k.fill(c, cx - 10, G + 6 - i // 2, z1 + 1 + i, cx + 11, G + 6 - i // 2, z1 + 1 + i, k.slab(RIM, "top" if i % 2 == 0 else "bottom"))
    k.fill(c, cx - 10, G, z1 + 1, cx + 11, G, z1 + 4, AND)
    for x in (cx - 10, cx - 3, cx + 4, cx + 11):
        k.fill(c, x, G + 1, z1 + 4, x, G + 4, z1 + 4, STEELSCAF)
    for x in (cx - 7, cx, cx + 7):
        k.fill(c, x, G + 1, z1 + 1, x + 1, G + 3, z1 + 2, WHITE)
        k.put(c, x, G + 4, z1 + 1, "factory_blocks:fan")
        k.put(c, x, G + 2, z1 + 2, "factory_blocks:fan")
        k.fill(c, x + 2, G + 1, z1 + 1, x + 2, G + 5, z1 + 1, "tfmg:industrial_pipe", keep=True)
    gate(c, "north", cx, 0)
    return trim(c)


@piece("p19_space_mars_crew", title="Terminal de tripulação", category="espaço", function="Embarque, alojamento e triagem", floors=[("Salão e quartos", 6, 11, 8)],
       loot=CREW, manual=["Dois domos ligados por galeria. Embarque pela eclusa leste, serviço pela eclusa sul do domo menor."],
       recovery="Suporte à vida, rádio e computador saem com picareta de ferro.", **PORT)
def crew():
    rng = random.Random(1954)
    c = canvas(52, 24, 40)
    base_ground(c, 97, 7)
    road(c, (42, 20), (51, 20), rng)
    ax, bx, cz = 30, 12, 20
    H = Hull(c).tube("y", G, G + 3, ax, cz, 9).ball(ax, G + 3, cz, 9, 7, ymin=G + 3)
    H.tube("y", G, G + 2, bx, cz, 7).ball(bx, G + 2, cz, 7, 6, ymin=G + 2)
    H.box(bx + 4, G, cz - 2, ax - 6, G + 4, cz + 2)

    def skin(x, y, z):
        o = ax if x > 20 else bx
        a = (math.degrees(math.atan2(z - cz, x - o)) + 360) % 45
        if y <= G + 1:
            return BRICK
        if y == G + 3:
            return ORANGE if o == bx else "minecraft:light_blue_concrete"
        if 18 < x < 22:
            return AND if x == 20 else WHITE
        if min(a, 45 - a) < 6:
            return IRON
        return GLASS if o == ax and y > G + 3 and (y < G + 8 or a > 0) else WHITE
    H.shell(skin)
    H.deck(G, AND)
    airlock(c, ax + 9, G + 1, cz, "east", 4, 2, 3, WHITE, AND)
    airlock(c, bx, G + 1, cz + 7, "south", 4, 2, 3, WHITE, AND)
    for x in range(bx - 1, bx + 2):
        k.fill(c, x, G, cz + 12, x, G, cz + 14, AND)
    for x, f in ((ax - 9, "west"),):
        k.fill(c, x, G + 1, cz - 1, x, G + 3, cz + 1, WHITE)
        k.door(c, x, G + 1, cz, DOOR, f)
    k.fill(c, bx + 7, G + 1, cz - 1, bx + 7, G + 3, cz + 1, WHITE)
    k.door(c, bx + 7, G + 1, cz, DOOR, "west")
    # Departure hall: paired benches, desk, kiosk, planter under glass, luggage row.
    k.fill(c, ax - 1, G + 1, cz - 1, ax + 1, G + 1, cz + 1, BRICK)
    k.put(c, ax, G + 1, cz, "minecraft:grass_block")
    k.put(c, ax, G + 2, cz, S("minecraft:azalea_leaves", persistent=True, distance=1, waterlogged=False))
    for x, z, f in ((ax - 4, cz - 5, "south"), (ax + 1, cz - 6, "south"), (ax - 4, cz + 5, "north"), (ax + 1, cz + 6, "north")):
        k.bench(c, x, G + 1, z, f, 3, "birch")
    k.fill(c, ax + 5, G + 1, cz + 3, ax + 5, G + 1, cz + 5, "minecraft:smooth_quartz")
    eq(c, ax + 5, G + 2, cz + 4, "computercraft:computer_normal", facing="west", state="off")
    k.put(c, ax + 6, G + 1, cz + 4, "create:light_blue_seat")
    eq(c, ax + 5, G + 1, cz - 4, "ad_astra:radio", facing="south_west")
    for i in range(4):
        k.put(c, ax - 6, G + 1, cz + 2 + i, S("minecraft:barrel", facing="up", open=False) if i % 2 else "refurbished_furniture:birch_table")
    eq(c, ax + 6, G + 1, cz - 3, "ad_astra:oxygen_loader", facing="west")
    eq(c, ax + 6, G + 1, cz - 2, "ad_astra:energizer", facing="west")
    eq(c, ax + 4, G + 1, cz - 5, "ad_astra:oxygen_distributor", face="floor", facing="south")
    k.put(c, ax, G + 9, cz, CEIL)
    chest(c, ax - 5, G + 1, cz - 4, "p19_space_mars_crew", "south")
    # Dorm dome: bunks around the wall, galley by the gallery.
    for x, z, f in ((bx - 4, cz - 2, "west"), (bx - 4, cz + 1, "west"), (bx - 2, cz - 4, "north"), (bx + 1, cz - 4, "north")):
        bunk(c, x, G + 1, z, f, "orange")
    k.put(c, bx + 4, G + 1, cz + 4, S("refurbished_furniture:light_stove", facing="west", lit=False, open=False))
    k.put(c, bx + 3, G + 1, cz + 5, S("refurbished_furniture:white_kitchen_sink", facing="north"))
    k.put(c, bx - 1, G + 1, cz, S("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False))
    k.put(c, bx, G + 1, cz, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    chest(c, bx + 4, G + 1, cz - 4, "p19_space_mars_crew", "west")
    k.put(c, bx, G + 7, cz, CEIL)
    for x, z, r in ((44, 34, 1), (22, 5, 2), (4, 6, 1), (25, 34, 1)):
        boulder(c, x, ground_y(c, x, z) + 1, z, r, [STONE, COB, CONG], rng)
    k.fill(c, 40, G + 1, 8, 40, G + 2, 8, STEELSCAF)
    solar(c, 36, G + 3, 5, 44, 11)
    mast(c, 21, G + 5, cz, 10)
    gate(c, "east", 51, 20)
    return trim(c)


@natural("p19_space_mars_ice_mine", title="Mina de gelo polar", category="espaço", function="Corte e fusão de gelo para água e oxigênio",
         era=8, organization="Ascension Industries", dimension="ad_astra:mars", biomes=["ad_astra:martian_polar_caps"],
         placement=place("land", 20, 96, 1, 44), validation="visual",
         floors=[("Galeria", 4, 9, 6), ("Bancada", 12, 17, 14), ("Superfície", 20, 26, 22)],
         loot={"p19_space_mars_ice": table((3, [("ad_astra:ice_shard", 5), ("packed_ice", 2), ("ad_astra:desh_nugget", 2), "iron_pickaxe"]),
                                           (2, [("ad_astra:steel_rod", 2), ("bread", 3), ("ad_astra:gas_tank", 1)]))},
         manual=["Cava em três bancadas com rampa; a galeria na base segue o veio de gelo azul.",
                 "A escavadeira de roda é estrutural. Para lavra automática, montar broca do Create na frente da galeria.",
                 "Fusão: gelo na correia, triturador, tanque, bomba, separador. Religar com energia própria."],
         recovery="Bombas, britador, separador e aquecedor saem com configurador ou picareta, vazios e frios.")
def ice_mine():
    rng = random.Random(1955)
    c = canvas(66, 50, 60)
    g = 20
    SNOW = "minecraft:snow_block"
    ground(c, g, SNOW, under="minecraft:packed_ice", seed=101, margin=9, patch=("minecraft:packed_ice", .78))
    for (x, y, z), v in list(c.blocks.items()):
        if v[0] == "minecraft:packed_ice" and y < g - 1:
            n = noise(9, x + y * 2, z - y, 5)
            k.put(c, x, y, z, STONE if y < 7 and n > .4 else "minecraft:blue_ice" if n > .72 else CONG if n < .16 else "minecraft:packed_ice")
    dunes(c, g, SNOW, seed=6, amp=2.6, scale=9, avoid=lambda x, z: 8 < x < 58 and 7 < z < 53)
    # Stepped pit, irregular benches and a spiral ramp.
    px, pz = 23, 28
    ring_ = [(16, g), (12, g - 6), (8, g - 12)]
    for x in range(c.sx):
        for z in range(c.sz):
            d = math.hypot((x - px) / 1.05, z - pz) + (noise(13, x, z, 5) - .5) * 3
            for r, top in ring_:
                if d < r:
                    for y in range(top - 5, top + 1):
                        k.put(c, x, y, z, AIR)
    floor_y = {0: g - 6, 1: g - 12, 2: g - 18}
    for x in range(c.sx):  # snow dust on ledges
        for z in range(c.sz):
            if math.hypot(x - px, z - pz) < 18:
                y = ground_y(c, x, z)
                if y < g and noise(3, x, z, 3) > .45:
                    k.put(c, x, y, z, SNOW)
    # Ramp: 18 steps around the west wall.
    for i in range(0, 19):
        a = math.radians(-60 - i * 15)
        rad_ = 17.5 - i * .42
        y = g - i
        for w in (-1.3, 0, 1.3, 2.4):
            x, z = round(px + (rad_ + w) * math.cos(a)), round(pz + (rad_ + w) * math.sin(a))
            for q in range(-1, 2):
                b_ = math.radians(-60 - i * 15 + q * 5)
                x, z = round(px + (rad_ + w) * math.cos(b_)), round(pz + (rad_ + w) * math.sin(b_))
                k.put(c, x, y, z, CONG)
                k.fill(c, x, max(0, y - 2), z, x, y - 1, z, CONG, keep=True)
                for h in range(1, 5):
                    k.put(c, x, y + h, z, AIR)
    # Gallery following the blue vein, timbered with steel sets.
    fy = 3
    for x in range(px, px + 32):
        zc = pz + round(3 * math.sin((x - px) / 7))
        for z in range(zc - 2, zc + 3):
            for y in range(fy, fy + 5):
                k.put(c, x, y, z, AIR if y > fy and (abs(z - zc) < 2 or y < fy + 4) else COB if y == fy else k.get(c, x, y, z) if not k.is_air(c, x, y, z) else AIR)
            if k.is_air(c, x, fy + 5, z):
                k.put(c, x, fy + 5, z, "minecraft:blue_ice") if x > px + 8 else None
        for z in (zc - 3, zc + 3):
            if x > px + 8 and (x * 7 + z) % 5 < 3:
                k.fill(c, x, fy + 1, z, x, fy + 3, z, "ad_astra:mars_ice_shard_ore" if (x + z) % 9 == 0 else "minecraft:blue_ice")
        k.put(c, x, fy, zc, STEEL if x % 2 else COB)
        if x > px + 8 and (x - px) % 5 == 0:
            for z in (zc - 2, zc + 2):
                k.fill(c, x, fy + 1, z, x, fy + 3, z, "create:industrial_iron_block")
            k.fill(c, x, fy + 4, zc - 2, x, fy + 4, zc + 2, "create:industrial_iron_block")
            k.put(c, x, fy + 3, zc, S("minecraft:lantern", hanging=True, waterlogged=False))
    ex, ezz = px + 31, pz + round(3 * math.sin(31 / 7))
    for y in (fy + 1, fy + 2):
        for z in (ezz - 1, ezz, ezz + 1):
            k.put(c, ex, y, z, S("create:mechanical_drill", facing="east", waterlogged=False))
    k.fill(c, ex - 1, fy + 1, ezz - 1, ex - 1, fy + 2, ezz + 1, STEEL)
    k.put(c, ex - 2, fy + 1, ezz, "create:industrial_iron_block")
    chest(c, ex - 5, fy + 1, ezz + 1, "p19_space_mars_ice", "north")
    for i in range(3):
        k.put(c, ex - 9 + i * 2, fy + 1, ezz - 1, ["minecraft:blue_ice", "minecraft:packed_ice", "minecraft:blue_ice"][i])
    # Bucket-wheel excavator parked on the first bench, boom over the pit.
    wx, wz, wy = 38, 13, g + 1
    k.fill(c, wx - 4, g, wz - 4, wx + 6, g, wz + 4, CONG)
    for z in (wz - 3, wz + 2):
        k.fill(c, wx - 3, wy, z, wx + 4, wy + 1, z + 1, "minecraft:black_concrete")
        k.fill(c, wx - 2, wy, z, wx + 3, wy, z + 1, STEEL)
    k.fill(c, wx - 2, wy + 2, wz - 2, wx + 3, wy + 3, wz + 2, "minecraft:yellow_concrete")
    k.fill(c, wx - 1, wy + 4, wz - 1, wx + 2, wy + 7, wz + 1, "minecraft:yellow_concrete")
    k.fill(c, wx - 2, wy + 5, wz + 1, wx, wy + 7, wz + 3, STEEL)
    k.fill(c, wx - 2, wy + 6, wz + 2, wx - 2, wy + 7, wz + 3, GLASS)
    line(c, (wx - 1, wy + 6, wz), (px + 4, wy + 1, pz - 8), "minecraft:yellow_concrete")
    line(c, (wx - 1, wy + 8, wz), (px + 4, wy + 3, pz - 8), STEELSCAF)
    k.fill(c, wx, wy + 8, wz, wx, wy + 13, wz, STEELSCAF)
    line(c, (wx, wy + 13, wz), (px + 7, wy + 4, pz - 9), S("minecraft:iron_bars", waterlogged=False))
    line(c, (wx + 2, wy + 7, wz), (wx + 10, wy + 8, wz), STEELSCAF)
    line(c, (wx, wy + 13, wz), (wx + 10, wy + 9, wz), S("minecraft:iron_bars", waterlogged=False))
    k.fill(c, wx + 9, wy + 6, wz - 1, wx + 11, wy + 8, wz + 1, GRAY)
    qx, qy, qz = px + 3, wy + 1, pz - 9
    for u in range(-4, 5):
        for v in range(-4, 5):
            d = math.hypot(u, v)
            a = math.degrees(math.atan2(v, u)) % 45
            if 2.6 < d <= 3.6 or d <= 1.2 or d < 3 and min(a, 45 - a) * d < 26:
                k.put(c, qx + u, qy + v, qz, "minecraft:yellow_concrete" if d > 2.6 else STEEL)
            elif 3.6 < d <= 4.6 and a < 18:
                k.put(c, qx + u, qy + v, qz, STEEL)
                k.put(c, qx + u, qy + v, qz + 1, STEEL)
    # Conveyor up from the pit to the melt house, on trestles.
    cx0, cz0 = px + 6, pz + 7
    for i in range(0, 25):
        x, y, z = cx0 + round(i * .75), g - 11 + round(i * .75), cz0 + round(i * .1)
        k.put(c, x, y, z, STEEL)
        k.put(c, x, y, z + 1, STEEL)
        for w in (-1, 2):
            k.put(c, x, y, z + w, k.slab(RIM, "top"))
            k.put(c, x, y + 1, z + w, GUARD) if i % 3 == 0 else None
        if i % 6 == 2:
            for w in (-1, 2):
                for h in range(y - 1, -1, -1):
                    if not k.is_air(c, x, h, z + w):
                        break
                    k.put(c, x, h, z + w, STEELSCAF)
        if i % 4 == 1:
            k.put(c, x, y + 1, z, "minecraft:packed_ice")
    # Melt house: stepped shed with boiler drum and stack.
    B = Hull(c).box(46, g, 30, 58, g + 6, 42).box(48, g + 7, 32, 56, g + 9, 40)
    B.shell(lambda x, y, z: "minecraft:polished_tuff" if y <= g + 1 else "minecraft:yellow_concrete" if y == g + 5 else GLASS if y == g + 8 and (x + z) % 3 else STEEL if (x in (46, 52, 58) and z in (30, 42)) or (z in (30, 36, 42) and x in (46, 58)) else IRON)
    B.deck(g, "minecraft:polished_tuff")
    k.fill(c, 46, g + 2, 34, 46, g + 5, 37, AIR)
    k.fill(c, 47, g + 4, 35, 48, g + 4, 36, STEEL)
    k.fill(c, 45, g + 1, 33, 45, g + 1, 38, AIR)
    airlock(c, 52, g + 1, 30, "north", 4, 2, 3, IRON, "minecraft:polished_tuff")
    bullet(c, "z", 33, 40, 55, g + 3, 1.8, ALU, "minecraft:yellow_concrete", g, "minecraft:polished_tuff")
    k.fill(c, 55, g + 6, 40, 55, g + 17, 40, STEEL)
    for y in (g + 12, g + 17):
        disc(c, 55, y, 40, 1.2, STEELSCAF, .5)
    for x, z, b_, f in ((48, 40, "mekanism:crusher", "north"), (50, 40, "mekanism:electric_pump", "north"), (52, 40, "mekanism:electrolytic_separator", "north"),
                        (48, 32, "mekanismgenerators:heat_generator", "south"), (57, 32, "ad_astra:oxygen_loader", "west"), (57, 31, "ad_astra:oxygen_distributor", None)):
        eq(c, x, g + 1, z, b_, **(dict(facing=f) if f else dict(face="floor", facing="west")))
    pipe(c, [(48, g + 2, 41), (48, g + 4, 41), (53, g + 4, 41), (53, g + 4, 38)])
    for x in (49, 50):
        eq(c, x, g + 1, 32, "mekanism:basic_fluid_tank")
    chest(c, 47, g + 1, 39, "p19_space_mars_ice", "east")
    hang(c, 49, 33, 53, 39, g + 1)
    # Foreman's cabin on the pit edge, ice blocks ready to ship, snow fence.
    H = Hull(c).tube("x", 12, 22, g + 2, 50, 3, flat=g)
    H.shell(lambda x, y, z: "minecraft:polished_tuff" if y <= g else "minecraft:yellow_concrete" if x in (12, 22) and y > g + 3 else GLASS if y == g + 3 and x in (15, 16, 18, 19) else IRON)
    H.deck(g, "minecraft:polished_tuff")
    k.door(c, 17, g + 1, 47, DOOR, "north")
    k.fill(c, 17, g + 1, 48, 17, g + 2, 48, AIR)
    k.fill(c, 16, g, 45, 18, g, 46, CONG)
    bunk(c, 14, g + 1, 51, "west", "yellow", "spruce")
    k.put(c, 20, g + 1, 51, S("refurbished_furniture:spruce_desk" if "refurbished_furniture:spruce_desk" in states() else "refurbished_furniture:spruce_table"))
    k.put(c, 20, g + 2, 51, k.lantern(False))
    k.put(c, 19, g + 1, 51, "create:yellow_seat")
    chest(c, 21, g + 1, 49, "p19_space_mars_ice", "west", barrel=True)
    for x in range(38, 44, 2):
        for z in (47, 49):
            k.fill(c, x, g + 1, z, x, g + 1 + (x + z) % 2, z, "minecraft:packed_ice")
    k.fill(c, 37, g, 46, 44, g, 50, CONG)
    return trim(c)
