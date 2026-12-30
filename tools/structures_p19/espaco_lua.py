"""Lua: sítio do primeiro pouso com passarela de visita e radiobservatório na cratera da face oculta."""
import random

from structures_p19.espaco_kit import *

SAND, STONE, COB = "ad_astra:moon_sand", "ad_astra:moon_stone", "ad_astra:moon_cobblestone"
LOOSE, FRAG = "rocketnautics:lunar_loose_regolith", "rocketnautics:lunar_fragmented_rock"
MOONB = "ad_astra:moon_stone_bricks"
ROCKS = [STONE, COB, FRAG]


def trail(c, g, pts, state=COB, seed=7, twin=False):
    """Pegadas ou marcas de roda gravadas no regolito."""
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        n = max(abs(x2 - x1), abs(z2 - z1), 1)
        for i in range(n + 1):
            x, z = round(x1 + (x2 - x1) * i / n), round(z1 + (z2 - z1) * i / n)
            for w in ((-1, 1) if twin else (i % 2,)):
                a, b_ = (x + w, z) if abs(z2 - z1) >= abs(x2 - x1) else (x, z + w)
                if k.get(c, a, g, b_) in (SAND, LOOSE):
                    k.put(c, a, g, b_, state)


@natural("p19_space_lunar_heritage", title="Sítio do primeiro pouso", category="espaço", function="Memória de missão antiga com abrigo de visita",
         era=7, organization="Atlas Aerospace", dimension="ad_astra:moon", biomes=["ad_astra:lunar_wastelands"],
         placement=place("land", 6, 80, 1, 40), validation="visual", floors=[("Sítio e abrigo", 6, 11, 8)],
         loot={"p19_space_lunar_heritage": table((3, [("ad_astra:cheese", 3), ("paper", 3), ("ad_astra:desh_nugget", 3), "spyglass", "clock"]),
                                                 (1, [("ad_astra:gas_tank", 2), ("ad_astra:steel_plate", 3), "map"]))},
         manual=["Entrar pela passarela sul; o anel elevado existe para não pisar nas pegadas originais.",
                 "O estágio de descida ficou; o de subida partiu. O abrigo só retém ar com o carregador e o distribuidor ligados.",
                 "O jipe é cênico e não monta como veículo."],
         recovery="Carregador e distribuidor de oxigênio, rádio e computador saem com picareta de ferro. Recomenda-se deixar o módulo antigo no lugar.")
def lunar_heritage():
    rng = random.Random(1941)
    c = canvas(62, 24, 58)
    g = 6
    ground(c, g, SAND, under=STONE, seed=71, margin=9, patch=(LOOSE, .7))
    crater(c, 12, 14, g, 6, 4, SAND, STONE, 1.6, 3)
    crater(c, 50, 46, g, 4, 3, LOOSE, STONE, 1.4, 8)
    crater(c, 47, 8, g, 3, 2, SAND, STONE, 1, 9)
    mx, mz = 30, 24
    # Descent stage left behind: gold foil, scorched nozzle, empty top deck and folded ladder.
    disc(c, mx, g, mz, 5, FRAG)
    disc(c, mx, g, mz, 2.4, "rocketnautics:lunar_aged_basalt")
    D = Hull(c).tube("y", g + 3, g + 6, mx, mz, 4, octagon=True)
    D.shell(lambda x, y, z: IRON if y == g + 6 else FOIL if (x * 2 + y + z) % 6 else "createdeco:industrial_iron_sheet_metal", STEELSCAF)
    bell(c, "y", g + 2, -1, mx, mz, .8, 1.5, 2)
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        line(c, (mx + 3 * dx, g + 5, mz + 3 * dz), (mx + 7 * dx, g + 1, mz + 7 * dz), ALUSCAF)
        for u in (-1, 0, 1):
            for v in (-1, 0, 1):
                if abs(u) + abs(v) < 2:
                    k.put(c, mx + 7 * dx + u, g + 1, mz + 7 * dz + v, k.slab(RIM) if u or v else IRON)
    k.fill(c, mx - 1, g + 7, mz - 1, mx + 1, g + 7, mz + 1, k.slab(RIM))
    for x in (mx - 2, mx + 2):
        k.put(c, x, g + 7, mz - 2, STEEL)
    k.put(c, mx + 3, g + 7, mz, FOIL)
    k.fill(c, mx, g + 1, mz + 5, mx, g + 6, mz + 5, ALUSCAF)
    ladder(c, mx, g + 1, g + 6, mz + 6, "south")
    # Flag, camera on a tripod, sample scoop and the first prints.
    for h, half in ((1, "lower"), (2, "upper")):
        k.put(c, mx + 9, g + h, mz + 7, S("ad_astra:white_flag", facing="south", half=half, waterlogged=False))
    k.put(c, mx + 4, g + 1, mz + 13, ALUFENCE)
    k.put(c, mx + 4, g + 2, mz + 13, S("minecraft:observer", facing="north", powered=False))
    trail(c, g, [(mx, mz + 8), (mx + 3, mz + 9), (mx + 8, mz + 8)])
    trail(c, g, [(mx + 1, mz + 8), (mx + 4, mz + 12)])
    trail(c, g, [(mx - 3, mz + 9), (mx - 10, mz + 3), (mx - 13, mz - 5)])
    trail(c, g, [(mx + 8, mz + 2), (mx + 15, mz - 4)])
    # Rover parked at the end of its tracks, facing the crater it never returned to.
    trail(c, g, [(mx - 8, mz + 10), (mx - 11, mz), (mx - 9, mz - 11), (mx - 2, mz - 15)], COB, twin=True)
    rover(c, mx - 1, g + 1, mz - 15, "east")
    # Experiment package: central station with cables to four instruments and a retroreflector.
    ex, ez = mx + 16, mz - 5
    k.fill(c, ex, g + 1, ez, ex + 1, g + 1, ez + 1, FOIL)
    k.put(c, ex, g + 2, ez, ALUFENCE)
    k.put(c, ex, g + 3, ez, k.slab("minecraft:smooth_quartz_slab"))
    for (u, v, s) in ((6, -5, "advancedperipherals:environment_detector"), (-5, -7, PANEL), (7, 4, "minecraft:observer"), (-4, 6, FOIL)):
        for a in range(1, max(abs(u), abs(v))):
            x, z = ex + round(u * a / max(abs(u), abs(v))), ez + round(v * a / max(abs(u), abs(v)))
            if k.get(c, x, g, z) in (SAND, LOOSE):
                k.put(c, x, g, z, "minecraft:orange_concrete" if a % 3 == 1 else COB)
        y = ground_y(c, ex + u, ez + v) + 1
        if ":" in s and s.startswith("advanced"):
            eq(c, ex + u, y, ez + v, s)
        else:
            k.put(c, ex + u, y, ez + v, s if s != "minecraft:observer" else S(s, facing="up", powered=False))
    for u in (0, 1, 2):  # tilted reflector
        k.put(c, ex - 9, g + 1, ez + 10 + u, k.stair("minecraft:quartz_stairs", "west"))
        k.put(c, ex - 8, g + 1, ez + 10 + u, "minecraft:light_blue_stained_glass")
    # Raised visitors' walk: an arc around the site, with a gap where work stopped.
    dk = g + 2
    for a in range(20, 206):
        r = 19.5
        for w in (-1, 0, 1):
            x, z = round(mx + (r + w) * math.cos(math.radians(a))), round(mz + (r * .98 + w) * math.sin(math.radians(a)))
            if a < 196 or w == 0:
                k.put(c, x, dk, z, GRATE)
            for y in range(dk + 1, dk + 4):
                k.put(c, x, y, z, AIR)
        for w in (-2, 2):
            x, z = round(mx + (r + w) * math.cos(math.radians(a))), round(mz + (r * .98 + w) * math.sin(math.radians(a)))
            if a < 192 and k.get(c, x, dk, z) != GRATE[0]:
                k.put(c, x, dk, z, STEEL)
                k.put(c, x, dk + 1, z, ALUFENCE, keep=True)
                if a % 18 == 0:
                    for y in range(g - 1, dk):
                        k.put(c, x, y, z, STEELSCAF)
                    k.put(c, x, dk + 1, z, IRON)
                    k.put(c, x, dk + 2, z, BLUE)
    for i in range(5):  # stacked grating and posts at the unfinished end
        k.put(c, 9 + i % 2, g + 1 + i // 2, 14 + i % 3, GRATE)
    # Visit shelter: glazed half dome on a masonry drum, opening on the walk to the south.
    sx, sz = mx, 48
    disc(c, sx, g, sz, 8, MOONB)
    dr = Hull(c).tube("y", g, g + 3, sx, sz, 7).ball(sx, g + 4, sz, 7, 5, ymin=g + 4)
    ribs = lambda x, z: abs((math.degrees(math.atan2(z - sz, x - sx)) + 360 + 22.5) % 45 - 22.5) < 6  # noqa: E731
    dr.shell(lambda x, y, z: MOONB if y <= g + 2 else WHITE if y == g + 3 or ribs(x, z) or y >= g + 9 else GLASS)
    dr.deck(g, "minecraft:polished_diorite")
    airlock(c, sx - 7, g + 1, sz, "west", 4, 2, 3, WHITE, MOONB)
    for x in range(sx - 14, sx - 11):
        for z in (sz - 1, sz, sz + 1):
            k.put(c, x, g, z, MOONB)
    # Stairs link the apron with the walk.
    for i in range(2):
        for z in (sz - 1, sz):
            k.put(c, sx - 14 - i, g + 1 + i, z - 4, AIR)
    for w in (-1, 0, 1):
        x = sx - 13 + w
        for z in range(sz - 8, sz - 1):
            for y in range(g + 1, g + 5):
                k.put(c, x, y, z, AIR)
            k.put(c, x, g, z, MOONB)
        k.put(c, x, g + 1, sz - 5, k.stair("minecraft:polished_andesite_stairs", "north"))
        k.put(c, x, g + 2, sz - 6, k.stair("minecraft:polished_andesite_stairs", "north"))
        k.put(c, x, g + 1, sz - 6, STEEL)
        for z in range(sz - 9, sz - 6):
            k.put(c, x, dk, z, GRATE)
            k.put(c, x, dk + 1, z, AIR)
            k.put(c, x, g + 1, z, STEELSCAF)
    # Exhibit: benches toward the site, samples under glass, globe, guide's desk.
    for x in range(sx - 3, sx + 4, 2):
        k.put(c, x, g + 1, sz - 2, k.stair("minecraft:quartz_stairs", "south"))
    for x, s in ((sx - 4, STONE), (sx - 2, "ad_astra:moon_desh_ore"), (sx, "ad_astra:moon_ice_shard_ore"), (sx + 2, FRAG)):
        k.put(c, x, g + 1, sz + 4, "minecraft:smooth_quartz")
        k.put(c, x, g + 2, sz + 4, s)
    k.put(c, sx + 4, g + 1, sz + 3, "minecraft:smooth_quartz")
    k.put(c, sx + 4, g + 2, sz + 3, S("ad_astra:earth_globe", powered=False, waterlogged=False))
    eq(c, sx + 5, g + 1, sz - 1, "ad_astra:oxygen_loader", facing="west")
    eq(c, sx + 5, g + 1, sz + 1, "ad_astra:oxygen_distributor", face="floor", facing="west")
    eq(c, sx + 5, g + 1, sz, "computercraft:computer_normal", facing="west", state="off")
    eq(c, sx + 4, g + 1, sz - 3, "ad_astra:radio", facing="south_west")
    chest(c, sx - 5, g + 1, sz + 3, "p19_space_lunar_heritage", "east")
    k.put(c, sx, g + 8, sz, CEIL)
    k.put(c, sx, g + 1, sz, "minecraft:light_blue_carpet")
    # Outside: solar table, waste crates in a row and loose rocks.
    k.fill(c, sx + 12, g + 1, sz + 1, sx + 12, g + 2, sz + 1, STEELSCAF)
    solar(c, sx + 9, g + 3, sz - 1, sx + 15, sz + 3)
    for i in range(3):
        k.put(c, sx + 9 + i * 2, g + 1, sz - 4, S("minecraft:barrel", facing="up", open=False))
    chest(c, sx + 15, g + 1, sz - 4, "p19_space_lunar_heritage", "south")
    for x, z, r in ((6, 34, 2), (56, 30, 2), (40, 5, 1), (20, 5, 1), (55, 18, 1), (22, 38, 1)):
        boulder(c, x, g + 1, z, r, ROCKS, rng)
    for x, z in ((17, 44), (45, 34), (35, 8), (8, 26), (51, 36)):
        y = ground_y(c, x, z) + 1
        k.put(c, x, y, z, rng.choice(["rocketnautics:lunar_rock_smooth", "rocketnautics:lunar_rock_spiky", "rocketnautics:lunar_rock_tall"]), keep=True)
    return trim(c)


@natural("p19_space_lunar_farside", title="Radiobservatório da face oculta", category="espaço", function="Radioastronomia em cratera e correlação de sinais",
         era=7, organization="Ascension Directorate", dimension="ad_astra:moon", biomes=["ad_astra:lunar_wastelands"],
         placement=place("land", 12, 96, 1, 50), validation="visual", floors=[("Habitat semienterrado", 9, 15, 11), ("Antena", 5, 15, 13)],
         loot={"p19_space_lunar_farside": table((3, [("paper", 4), ("redstone", 3), ("computercraft:cable", 2), ("ae2:quartz_glass", 2), "spyglass"]),
                                                (2, [("ad_astra:desh_nugget", 3), ("ad_astra:steel_cable", 2), ("mekanism:alloy_infused", 1)])),
               "p19_space_lunar_farside_hab": table((3, [("bread", 3), ("dried_kelp", 2), "ad_astra:cheese", "book", "clock"]), (1, ["ad_astra:gas_tank", "ad_astra:wrench"]))},
         manual=["Acesso pela rampa sul, abaixo do talude. A sala de observação olha para a cratera.",
                 "A antena de 34 blocos é estrutural. Para uso com ComputerCraft, instalar modem sem fio no foco e cabo até a sala de correlação.",
                 "Ligar oxigênio e energia antes de tirar o capacete; o corredor é um único volume de ar."],
         recovery="Computadores, modem, unidades de energia e suporte à vida saem com picareta de ferro, desligados e sem dados.")
def lunar_farside():
    rng = random.Random(1942)
    c = canvas(76, 44, 78)
    g, cx, cz = 12, 38, 30
    ground(c, g, SAND, under=STONE, seed=83, margin=10, patch=(LOOSE, .72))
    crater(c, cx, cz, g, 21, 9, SAND, STONE, 2.6, 4)
    crater(c, 11, 62, g, 5, 4, LOOSE, STONE, 1.5, 6)
    # Spherical mesh reflector lying on the bowl, with panel rings and a service gap.
    R, base = 17, g - 8
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            d = math.hypot(x - cx, z - cz)
            if d > R + .35:
                continue
            y = base + round((d / R) ** 2 * 7)
            y2 = base + round((max(0, d - 1) / R) ** 2 * 7)
            a = math.degrees(math.atan2(z - cz, x - cx)) % 30
            s = IRON if d > R - .7 or abs(d - 9) < .5 else ALU if min(a, 30 - a) * math.pi / 180 * d < .55 else QUARTZ
            for v in range(y2, y + 1):
                k.put(c, x, v, z, s)
            for v in range(y + 1, g + 1):
                k.put(c, x, v, z, AIR)
            if d > R - 1:  # rim legs down to the crater floor
                for v in range(y - 1, y - 5, -1):
                    k.put(c, x, v, z, STEELSCAF, keep=True) if (x + z) % 5 == 0 else None
    k.fill(c, cx - 1, base, cz - 1, cx + 1, base, cz + 1, STEEL)
    # Three towers, suspension cables and the receiver platform hanging over the focus.
    fy = g + 13
    for a in (90 + 60, 270, 30):
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
        tx, tz = round(cx + 24 * u), round(cz + 24 * v)
        gy = ground_y(c, tx, tz)
        k.fill(c, tx - 3, gy - 1, tz - 3, tx + 3, gy + 1, tz + 3, MOONB)
        lattice(c, tx, tz, gy + 2, g + 24, 2, 1, STEELSCAF, GUARD, 5)
        k.fill(c, tx - 1, g + 25, tz - 1, tx + 1, g + 25, tz + 1, "create:industrial_iron_block")
        k.put(c, tx, g + 26, tz, "minecraft:red_stained_glass")
        line(c, (tx, g + 24, tz), (round(cx + 4 * u), fy + 2, round(cz + 4 * v)), ALUFENCE, keep=True)
        bx, bz = round(cx + 34 * u), round(cz + 34 * v)
        if k.inb(c, bx, g, bz) and not k.is_air(c, bx, g, bz):
            by = ground_y(c, bx, bz)
            k.put(c, bx, by + 1, bz, MOONB)
            line(c, (tx, g + 24, tz), (bx, by + 1, bz), ALUFENCE, keep=True)
    disc(c, cx, fy + 2, cz, 4.4, STEELSCAF, 3)
    disc(c, cx, fy + 1, cz, 4.4, GRATE)
    disc(c, cx, fy + 2, cz, 1.2, IRON)
    for i in range(5):
        disc(c, cx, fy - i, cz, 2.6 - i * .45, WHITE if i % 2 == 0 else "minecraft:orange_concrete")
    k.put(c, cx, fy - 5, cz, S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))
    eq(c, cx + 1, fy + 2, cz + 2, "computercraft:wireless_modem_advanced", facing="down", on=False)
    # Semi-buried habitat along the south rim: one gallery, two cross chambers.
    hz, f = 62, g - 3
    H = Hull(c).tube("x", 17, 59, g, hz, 5).tube("x", 17, 14, g, hz, 5, curve=ogive).tube("x", 59, 62, g, hz, 5, curve=ogive)
    H.tube("z", 58, 53, cx, g, 4.6, 4.4)
    H.shell(lambda x, y, z: "minecraft:deepslate_bricks" if y <= f + 1 else "minecraft:polished_andesite" if x % 6 == 0 else
            GLASS if z <= 54 and y in (g, g + 1, g + 2) and abs(x - cx) < 4 else "minecraft:light_gray_concrete")
    H.deck(f, "minecraft:polished_andesite", below="minecraft:deepslate_bricks")
    berm(c, H, SAND, g, 1, skip=lambda x, z: z < 56 and abs(x - cx) < 7, seed=5)
    for x in range(cx - 6, cx + 7):  # sunken forecourt keeps the observation window clear
        for z in range(48, 54):
            if math.hypot((x - cx) / 6.4, (z - 54) / 6) < 1:
                for y in range(f + 1, g + 9):
                    if k.get(c, x, y, z) in (SAND, LOOSE, STONE, FRAG, COB):
                        k.put(c, x, y, z, AIR)
                k.put(c, x, f, z, LOOSE)
    H.glaze(lambda x, y, z: z == 53 and y in (g - 1, g, g + 1, g + 2) and abs(x - cx) < 4, GLASS)
    for x, face in ((25, "west"), (32, "west"), (44, "east"), (52, "east")):
        H.bulkhead("x", x, "minecraft:light_gray_concrete", (x, hz), f + 1, face)
        k.put(c, x, f + 3, hz, "minecraft:cyan_concrete" if x < cx else "minecraft:orange_concrete")
    # Entrance ramp and double-door airlock on the south side.
    ax, az = airlock(c, cx, f + 1, hz + 4, "south", 4, 2, 3, "minecraft:deepslate_bricks", "minecraft:polished_andesite")
    for i in range(1, 9):
        z = az + i
        fl = min(g, f + max(0, i - 3))
        for x in range(cx - 1, cx + 2):
            for y in range(fl + 1, g + 6):
                k.put(c, x, y, z, AIR)
            k.put(c, x, fl, z, k.stair("minecraft:polished_andesite_stairs", "south") if 4 <= i <= 6 else "minecraft:polished_andesite")
        for x in (cx - 2, cx + 2):
            for y in range(f, g + (2 if i < 6 else 1)):
                k.put(c, x, y, z, "minecraft:deepslate_bricks")
    for x in (cx - 2, cx + 2):
        k.put(c, x, g + 2, az + 1, BLUE)
    # Observation room in the cross chamber: consoles under the window, chairs still pulled in.
    for i in range(-3, 4):
        k.put(c, cx + i, f + 1, 54, k.stair("minecraft:polished_andesite_stairs", "north", "top"))
        if i % 3 == 0:
            eq(c, cx + i, f + 2, 54, "computercraft:monitor_advanced", facing="south")
    for i in (-2, 0, 2):
        k.put(c, cx + i, f + 1, 56, "create:cyan_seat")
    # Middle bay: lounge between the doors; service equipment on the back wall.
    eq(c, cx - 4, f + 1, hz + 3, "ad_astra:oxygen_loader", facing="north")
    eq(c, cx - 5, f + 1, hz + 3, "ad_astra:energizer", facing="north")
    eq(c, cx + 4, f + 1, hz + 3, "ad_astra:oxygen_distributor", face="floor", facing="north")
    k.put(c, cx + 5, f + 1, hz + 3, S("minecraft:barrel", facing="up", open=False))
    room(c, "server", 26, hz - 3, 31, hz + 3, f + 1, 4, [(25, hz), (32, hz)], rng, "cyan")
    room(c, "control", 16, hz - 3, 24, hz + 3, f + 1, 4, [(25, hz)], rng, "cyan")
    room(c, "cafe", 45, hz - 3, 51, hz + 3, f + 1, 4, [(44, hz), (52, hz)], rng, "cyan", "spruce")
    for x in (54, 57):
        for face, z in (("north", hz - 2), ("south", hz + 2)):
            bunk(c, x, f + 1, z, face, "cyan", "spruce")
    k.put(c, 60, f + 1, hz, S("minecraft:barrel", facing="up", open=False))
    hang(c, 53, hz, 60, hz, f + 1)
    hang(c, 34, hz, 43, hz, f + 1)
    chest(c, 59, f + 1, hz + 1, "p19_space_lunar_farside_hab", "west")
    chest(c, 15, f + 1, hz, "p19_space_lunar_farside", "east")
    chest(c, cx + 5, f + 1, hz - 3, "p19_space_lunar_farside", "west", barrel=True)
    # Surface: vents through the berm, solar field, tracks and rocks.
    for x in (21, 48, 57):
        y = ground_y(c, x, hz)
        k.fill(c, x, y + 1, hz, x, y + 2, hz, STEEL)
        k.put(c, x, y + 3, hz, "factory_blocks:vent")
    for x in (58, 66):
        k.fill(c, x, g + 1, 53, x, g + 2, 53, STEELSCAF)
        solar(c, x - 3, g + 3, 50, x + 3, 56, "z")
    trail(c, g, [(cx, 76), (52, 73), (66, 66), (66, 58)], COB, twin=True)
    rover(c, 60, g + 1, 71, "east")
    for x, z, r in ((8, 40, 2), (68, 40, 2), (20, 72, 2), (70, 20, 1), (7, 20, 2), (50, 5, 1), (28, 50, 1)):
        boulder(c, x, ground_y(c, x, z) + 1, z, r, ROCKS, rng)
    return trim(c)
