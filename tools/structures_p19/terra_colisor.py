"""Colisor Hélios: pavilhão em rastros de partícula, poço do detector e anel subterrâneo em três peças."""
from structures_p19.terra_util import *

WHITE, CONC, LEAD, ORANGE, CYAN = "minecraft:white_concrete", "immersiveengineering:concrete", "immersiveengineering:concrete_leaded", "minecraft:orange_concrete", "minecraft:cyan_concrete"
STEEL, BARS, SKY = "immersiveengineering:sheetmetal_steel", "minecraft:iron_bars", "minecraft:light_blue_stained_glass"
STRIP = S("simplylight:illuminant_panel", facing="down")
LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False)
GATE = "ascension:p19_helios_ring_"
R, BEAM, FLOOR = 22, 21, 3          # ring axis, beam radius, walking slab
LOOT = {
    "p19_helios_control": table((2, [("paper", 4), ("clock", 1), ("bread", 3), ("computercraft:disk", 3), ("book", 2)]),
                                (2, [("immersiveengineering:component_electronic", 3), ("create:electron_tube", 3), ("mekanism:basic_control_circuit", 2)])),
    "p19_helios_ring": table((3, [("copper_ingot", 4), ("iron_ingot", 3), ("redstone", 3), ("immersiveengineering:wirecoil_copper", 3)]),
                             (2, [("create:copper_sheet", 3), ("immersiveengineering:component_steel", 2), ("quartz", 3), ("glowstone_dust", 2)])),
    "p19_helios_source": table((2, [("copper_ingot", 3), ("gold_ingot", 2), ("glass_bottle", 2)]), (2, [("mekanism:alloy_infused", 2), ("immersiveengineering:component_electronic_adv", 1), ("amethyst_shard", 2)]))}
COMMON = dict(category="ciencia", organization="Helios Energy", era=6, validation="visual",
              recovery="Bobinas, terminais e bombas saem com picareta ou martelo de engenharia. Ímãs e detector são cenário de concreto e cobre.")


def beamline(c, rx, rz, skip=None):
    """Trecho do anel que cabe no canvas: túnel, ímãs do lado de dentro e passeio do lado de fora."""
    y = FLOOR
    for x in range(c.sx):
        for z in range(c.sz):
            d = math.hypot(x - rx, z - rz)
            o = d - R
            if abs(o) > 3.5 or skip and skip(x, z):
                continue
            a = math.atan2(z - rz, x - rx) * R
            s = int(a + 700) % 16
            wall = abs(o) > 2.55
            for v in range(y - 1, y + 7):
                inner = not wall and y < v < y + 6 and not (v == y + 5 and abs(o) > 1.7)
                k.put(c, x, v, z, AIR if inner else CONC if s % 8 else LEAD)
            if wall:
                continue
            k.put(c, x, y, z, "minecraft:light_gray_concrete" if o > .3 else CONC)
            if .2 < o <= 1:
                k.put(c, x, y, z, ORANGE if s < 9 else CYAN if 10 < s < 13 else "minecraft:light_gray_concrete")
            b = abs(d - BEAM)
            if b <= .75:
                k.put(c, x, y + 3, z, "create:industrial_iron_block")
            if b <= 1.35:
                if s < 9:                         # dipole, white shell with an orange waist
                    for v in (2, 3, 4):
                        k.put(c, x, y + v, z, ORANGE if v == 3 and b > .75 or s in (0, 8) else WHITE)
                    if s in (1, 7):
                        k.put(c, x, y + 1, z, STEEL)
                elif 10 < s < 13:                 # quadrupole with copper windings
                    for v in (2, 3, 4):
                        k.put(c, x, y + v, z, CYAN if v == 3 or b < .75 else "create:copper_casing")
                    k.put(c, x, y + 1, z, STEEL)
            if o < -1.7:                          # cable tray on the inner wall
                k.put(c, x, y + 5, z, "factory_blocks:cables") if s % 8 else None
            if s == 5 and .8 < o < 2:
                k.put(c, x, y + 5, z, STRIP)


def swirl(x, z, cx, cz, k0=2.4, r0=13):
    dx, dz = x - cx, z - cz
    r = math.hypot(dx, dz)
    return r, (math.degrees(math.atan2(dz, dx)) - k0 * (r - r0)) % 360


def against(c, cells, y, rng, items, chance=.75, free=()):
    """Mobilia as células encostadas na parede da sala curva. items: função(facing) -> estado, ou (estado, em cima)."""
    out = []
    for x, z in sorted(cells):
        if (x, z) in free or not k.is_air(c, x, y, z) or (x, y, z) in k.protected(c):
            continue
        walls = [d for d in H4 if k.full_block(k.get(c, x + VEC[d][0], y, z + VEC[d][1])) and (x + VEC[d][0], z + VEC[d][1]) not in cells]
        if len(walls) == 0 or rng.random() > chance:
            continue
        got = items(OPP[walls[0]])
        low, high = got if isinstance(got, list) else (got, None)
        k.put(c, x, y, z, low)
        if high and k.is_air(c, x, y + 1, z):
            k.put(c, x, y + 1, z, high)
        out.append((x, z))
    return out


def desk(f):
    return st("mcwfurnitures:birch_modern_desk", facing="east" if f in ("east", "west") else "north", connection="single")


@natural("p19_helios_collider", title="Colisor Hélios", function="Laboratório de partículas com detector visitável",
         biomes=["minecraft:plains", "minecraft:savanna_plateau", "minecraft:desert", "minecraft:meadow", "biomesoplenty:grassland", "biomesoplenty:dryland",
                 "regions_unexplored:steppe", "regions_unexplored:prairie"],
         placement=place("land", 25, 80, 3, 112), loot=LOOT,
         pools={"p19_helios_ring": [("p19_helios_ring", 1)], "p19_helios_injector": [("p19_helios_injector", 1)]},
         floors=[("Fundo do poço e anel", 3, 9, 5), ("Rampa do poço", 10, 24, 17), ("Pavilhão", 25, 33, 29)],
         manual=["A rampa desce uma volta completa até o detector. O anel fecha a volta: qualquer lado do túnel retorna ao poço.",
                 "Faixa laranja no piso acompanha ímã de curva. Faixa ciano acompanha ímã de foco.",
                 "Nada acelera partículas aqui. Terminais, bobinas e bombas são reais, desligados e sem rede."], **COMMON)
def collider():
    rng = random.Random(299792)
    c = canvas(61, 43, 53)
    g, cx, cz = 25, 30, 14
    rx, rz = cx, cz - R
    ground(c, g, "minecraft:grass_block", seed=299, margin=7, patch=("minecraft:coarse_dirt", .82))
    hollow(c, g - 3)
    # --- shaft lining, floor and tunnel mouths
    for y in range(1, g + 1):
        disc(c, cx, y, cz, 9.3, AIR if y > FLOOR else CONC)
        disc(c, cx, y, cz, 11, LEAD if y % 7 == 3 else CONC, 9.65)
    beamline(c, rx, rz, lambda x, z: math.hypot(x - cx, z - cz) < 9.6)
    for y in (4, 5, 6, 7, 8):                    # clear the lining where the ring crosses it
        for x in range(61):
            for z in range(4, 24):
                if 9 < math.hypot(x - cx, z - cz) < 11.6 and abs(math.hypot(x - rx, z - rz) - R) < 2.5 and not (y == 8 and abs(math.hypot(x - rx, z - rz) - R) > 1.7):
                    b = abs(math.hypot(x - rx, z - rz) - BEAM)
                    k.put(c, x, y, z, "create:industrial_iron_block" if b <= .75 and y == 6 else AIR)
    # Floor pattern: four quadrants of the target, orange line to the ramp.
    disc(c, cx, FLOOR, cz, 9.3, "minecraft:light_gray_concrete")
    disc(c, cx, FLOOR, cz, 7, ORANGE, 6.4)
    # --- detector: layered barrel on the beam axis, front quarter cut open, end caps slid back
    dz0 = cz - 1
    for x in range(cx - 9, cx + 10):
        a = abs(x - cx)
        for y in range(1, 11):
            for z in range(dz0 - 5, dz0 + 6):
                d = math.hypot(y - 6, z - dz0)
                if d < .6:
                    k.put(c, x, y, z, "create:industrial_iron_block")
                elif a <= 5 and d <= 4.45:
                    cut = z > dz0 and y > 5 and d > (1.7 if a <= 1 else 2.7 if a == 2 else 3.6 if a == 3 else 9)
                    k.put(c, x, y, z, AIR if cut else "minecraft:cyan_stained_glass" if d <= 1.7 else ORANGE if d <= 2.7 else "create:copper_casing" if d <= 3.6 else STEEL if a % 5 == 0 else WHITE)
                elif a in (7, 8) and 1 < d <= 4.2:
                    k.put(c, x, y, z, (ORANGE if 2.2 < d < 3.2 else WHITE) if a == 7 else STEEL)
        if a <= 8 and a != 6:
            for z in (dz0 - 4, dz0 + 4):
                k.fill(c, x, 3, z, x, 4, z, STEEL)
    for a in (-6, 6):
        for z in (dz0 - 2, dz0 + 2):             # rails that carry the end caps
            k.put(c, cx + a, 3, z, STEEL)
    for x in (cx - 3, cx + 3):
        eq(c, x, 4, dz0 + 6, "immersiveengineering:coil_hv")
        k.put(c, x, 5, dz0 + 6, STEEL)
    for i, x in enumerate(range(cx - 2, cx + 3)):
        k.put(c, x, 4, cz - 8, desk("south") if i % 2 == 0 else STEEL)
    eq(c, cx - 2, 5, cz - 8, "computercraft:computer_normal", facing="south", state="off")
    eq(c, cx + 2, 5, cz - 8, "computercraft:monitor_normal", facing="south", orientation="north", state=states()["computercraft:monitor_normal"]["state"][-1])
    chest(c, cx + 5, 4, cz + 6, "p19_helios_ring", "north")
    # --- ramp: one full turn against the wall, half a block at a time
    steps = (g - FLOOR) * 2
    turn = 341 / steps
    for x in range(cx - 11, cx + 12):
        for z in range(cz - 11, cz + 12):
            r = math.hypot(x - cx, z - cz)
            if not 6.7 < r <= 9.65:
                continue
            ang = (90 - math.degrees(math.atan2(z - cz, x - cx))) % 360
            i = int(ang / turn)
            if i >= steps:
                continue
            y = FLOOR + 1 + i // 2
            inner = r < 7.55
            if inner:
                k.put(c, x, y, z, STEEL)
                k.put(c, x, y + 1, z, BARS)
                if i % 2:
                    k.put(c, x, y + 1, z, BARS)
            else:
                k.put(c, x, y, z, "minecraft:smooth_quartz" if i % 2 else k.slab("minecraft:smooth_quartz_slab"))
                k.put(c, x, y - 1, z, k.slab("minecraft:smooth_quartz_slab", "top"), keep=True) if i > 5 else None
                k.protect(c, *[(x, y + v, z) for v in range(1, 4)])
            if r > 8.8 and i % 5 == 2 and i > 8:
                k.put(c, x, y - 2, z, STRIP, keep=True)
    # --- drum: ring gallery, glass between fins, thin disc roof with an oculus
    disc(c, cx, g, cz, 13, WHITE, 9.65)
    disc(c, cx, g, cz, 12.4, "minecraft:light_gray_concrete", 10.6)
    disc(c, cx, g - 1, cz, 13, CONC, 9.65)
    for y in range(g + 1, g + 9):
        disc(c, cx, y, cz, 12.2, AIR)
    for x in range(cx - 14, cx + 15):
        for z in range(cz - 14, cz + 15):
            r = math.hypot(x - cx, z - cz)
            ang = math.degrees(math.atan2(z - cz, x - cx)) % 360
            if 12.35 < r <= 13.35:
                rib = min(ang % 18, 18 - ang % 18) < 2.6
                for v in range(1, 9):
                    k.put(c, x, g + v, z, WHITE if rib or v == 8 else CONC if v == 1 else SKY)
            elif 13.35 < r <= 14.35 and min(ang % 18, 18 - ang % 18) < 2.3:
                k.fill(c, x, g, z, x, g + 8, z, WHITE)
            elif 9.65 < r <= 10.55 and not 88 < ang < 128:
                k.put(c, x, g + 1, z, BARS)
    disc(c, cx, g + 9, cz, 15, WHITE, 6.4)
    disc(c, cx, g + 9, cz, 15, ORANGE, 14.5)
    disc(c, cx, g + 10, cz, 12, k.slab("minecraft:smooth_quartz_slab"), 6.4)
    dome(c, cx, g + 10, cz, 7, 4, SKY, WHITE, 8, AIR)
    disc(c, cx, g + 9, cz, 5.6, AIR)
    k.fill(c, cx - 12, g + 7, cz - 1, cx + 12, g + 7, cz - 1, "minecraft:orange_concrete")   # crane over the shaft
    k.fill(c, cx - 12, g + 7, cz + 1, cx + 12, g + 7, cz + 1, "minecraft:orange_concrete")
    k.fill(c, cx + 3, g + 7, cz - 1, cx + 5, g + 7, cz + 1, STEEL)
    k.fill(c, cx + 4, g + 1, cz, cx + 4, g + 6, cz, S("minecraft:chain", axis="y", waterlogged=False))
    k.put(c, cx + 4, g, cz, "create:industrial_iron_block")
    for i in range(10):
        a = i * math.tau / 10
        k.put(c, cx + round(math.cos(a) * 11.4), g + 8, cz + round(math.sin(a) * 11.4), LAMP)

    # --- two wings bent like tracks leaving the collision
    def wing(lo, hi, rmax):
        return {(x, z) for x in range(1, 60) for z in range(1, 52) for r, p in [swirl(x, z, cx, cz)] if 13.35 < r <= rmax and lo <= p <= hi}
    A, B = wing(118, 172, 24), wing(12, 66, 25)
    for cells, rmax in ((A, 24), (B, 25)):
        for x, z in cells:
            r, p = swirl(x, z, cx, cz)
            top = g + 7 - int((r - 13) * .2)
            edge = any((x + dx, z + dz) not in cells for dx, dz in VEC.values()) and r > 14
            k.fill(c, x, g - 1, z, x, g - 1, z, CONC)
            k.put(c, x, g, z, "minecraft:light_gray_concrete")
            if edge:
                end = r > rmax - 1.1
                k.fill(c, x, g + 1, z, x, top + (0 if end else 1), z, WHITE)
                if end or int(r) % 4 in (1, 2):
                    k.fill(c, x, g + 2, z, x, top - 1, z, SKY)
                k.put(c, x, g + 1, z, CONC)
            else:
                k.fill(c, x, g + 1, z, x, top - 1, z, AIR)
            if not edge or r > rmax - 1.1:
                k.put(c, x, top, z, ORANGE if abs(p - (145 if cells is A else 39)) < 2.4 else WHITE if edge else "minecraft:light_gray_concrete")
    # Blades run past the wings and dive into the lawn.
    for p0, r1, r2 in ((118, 24, 31), (172, 24, 28), (12, 25, 31), (66, 25, 33), (92, 14, 24), (212, 14, 22), (330, 14, 21)):
        for i in range((r2 - r1) * 3 + 1):
            r = r1 + i / 3
            a = math.radians(p0 + 2.4 * (r - 13))
            x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            h = max(1, round((6 if r1 > 20 else 7) * (1 - (r - r1) / (r2 - r1 + 1))))
            if k.get(c, x, g, z) != AIR and (x, g, z) in c.blocks and not ((x, z) in A or (x, z) in B):
                k.fill(c, x, g, z, x, g + h, z, WHITE)
                k.put(c, x, g + h, z, ORANGE)
    # Doorways from the drum into the wings and out to the forecourt.
    def pierce(p, width=5, h=3, r1=11.7, r2=15):
        for x, z in [(x, z) for x in range(61) for z in range(53)]:
            r, q = swirl(x, z, cx, cz)
            if r1 < r < r2 and abs(q - p) <= width:
                k.fill(c, x, g + 1, z, x, g + h, z, AIR)
                k.put(c, x, g, z, "minecraft:light_gray_concrete")
                k.protect(c, *[(x, g + v, z) for v in range(1, 4)])
    pierce(145)
    pierce(39)
    pierce(98, 7, 4)
    disc(c, cx, g + 1, cz, 10.4, BARS, 9.7, keep=True)
    for x in range(cx - 11, cx + 12):            # reopen the rail at the head of the ramp
        for z in range(cz, cz + 12):
            ang = math.degrees(math.atan2(z - cz, x - cx)) % 360
            if 9.6 < math.hypot(x - cx, z - cz) <= 10.75 and 96 < ang < 128:
                k.put(c, x, g + 1, z, AIR)
                k.protect(c, (x, g + 1, z), (x, g + 2, z))
    # Wing A: control room up to the partition, data and samples behind it.
    part = {(x, z) for x, z in A if 19.5 < swirl(x, z, cx, cz)[0] <= 20.5}
    for x, z in part:
        q = swirl(x, z, cx, cz)[1]
        if k.is_air(c, x, g + 1, z):
            for v in range(1, 7):
                if k.is_air(c, x, g + v, z):
                    k.put(c, x, g + v, z, WHITE if v in (1, 4, 5, 6) or abs(q - 145) > 12 else SKY)
            if abs(q - 145) < 5:
                k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
                k.protect(c, *[(x, g + v, z) for v in range(1, 4)])
    ctl = {p for p in A if swirl(*p, cx, cz)[0] <= 19.5}
    dat = {p for p in A if 20.5 < swirl(*p, cx, cz)[0]}
    for x, z in ctl:                             # two arcs of consoles look at the shaft
        r, q = swirl(x, z, cx, cz)
        if 16.4 < r <= 17.3 and 4 < abs(q - 145) < 20 and k.is_air(c, x, g + 1, z):
            k.put(c, x, g + 1, z, desk("east"))
            if (x + z) % 2 == 0:
                eq(c, x, g + 2, z, "computercraft:computer_normal", facing="west", state="off")
        elif 17.9 < r <= 18.6 and 6 < abs(q - 145) < 19 and k.is_air(c, x, g + 1, z) and (x + z) % 2:
            k.put(c, x, g + 1, z, st("refurbished_furniture:birch_chair", facing="east", tucked=False))
    against(c, ctl, g + 1, rng, lambda f: rng.choice([[STEEL, S("minecraft:potted_fern")], ["minecraft:bookshelf", "minecraft:bookshelf"], [desk(f), None]]), .5)
    against(c, dat, g + 1, rng, lambda f: rng.choice([["refinedstorage:machine_casing", "refinedstorage:machine_casing"], [S("minecraft:iron_block"), "immersiveengineering:coil_lv"], [desk(f), S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False)], [desk(f), None]]), .85)
    # Wing B: cryogenics and power for the ring.
    for x, z in B:
        r, q = swirl(x, z, cx, cz)
        if abs(q - 39) > 11 and k.is_air(c, x, g + 1, z) and int(r) in (17, 18, 21, 22):
            tall = 3 if int(r) in (17, 18) else 2
            k.fill(c, x, g + 1, z, x, g + tall, z, "create:copper_casing" if q < 39 else CYAN)
    against(c, B, g + 1, rng, lambda f: rng.choice([[STEEL, "immersiveengineering:coil_mv"], ["create:copper_casing", None], [STEEL, "factory_blocks:cables"]]), .5)
    for cells, tab in ((ctl, "p19_helios_control"), (dat, "p19_helios_control"), (B, "p19_helios_ring")):
        spot = [p for p in sorted(cells) if k.is_air(c, p[0], g + 1, p[1]) and (p[0], g + 1, p[1]) not in k.protected(c) and any(k.full_block(k.get(c, p[0] + d[0], g + 1, p[1] + d[1])) for d in VEC.values())
                and any(k.is_air(c, p[0] + d[0], g + 1, p[1] + d[1]) for d in VEC.values())]
        x, z = spot[len(spot) // 2]
        f = next(d for d in H4 if k.is_air(c, x + VEC[d][0], g + 1, z + VEC[d][1]))
        chest(c, x, g + 1, z, tab, f)
    spots = [p for p in sorted(B) if k.is_air(c, p[0], g + 1, p[1]) and (p[0], g + 1, p[1]) not in k.protected(c) and abs(swirl(*p, cx, cz)[1] - 39) > 9]
    for x, z in spots[::max(1, len(spots) // 4)][:4]:
        eq(c, x, g + 1, z, "create:mechanical_pump", facing="up")
        k.put(c, x, g + 2, z, "create:copper_casing")
    for cells in (ctl, dat, B):                  # lamps under the roof, on a loose grid
        for x, z in cells:
            r = swirl(x, z, cx, cz)[0]
            top = g + 7 - int((r - 13) * .2)
            if x % 4 == 1 and z % 4 == 2 and k.is_air(c, x, top - 1, z):
                k.put(c, x, top - 1, z, STRIP)

    # --- forecourt: tracks drawn in the paving, two cryogenic dewars behind wing B
    for x in range(61):
        for z in range(53):
            if (x, z) in A or (x, z) in B or k.get(c, x, g, z) not in ("minecraft:grass_block", "minecraft:coarse_dirt"):
                continue
            r, q = swirl(x, z, cx, cz)
            if r > 13 and (70 < q < 114 or 13 < r < 15.6):
                q2 = (math.degrees(math.atan2(z - cz, x - cx)) - 5 * (r - 13)) % 360
                k.put(c, x, g, z, ORANGE if abs(q - 98) < 38 / r else CYAN if abs(q2 - 62) < 40 / r else "minecraft:smooth_stone" if noise(5, x, z, 3) < .75 else CONC)
    for x, z in ((49, 9), (54, 14)):
        if k.get(c, x, g, z) != AIR:
            disc(c, x, g, z, 3, CONC)
            cylinder(c, x, g + 1, g + 8, z, 2, WHITE, WHITE, ORANGE, 7)
            disc(c, x, g + 9, z, 1, WHITE)
    pipe(c, [(47, g + 3, 9), (44, g + 3, 9), (44, g + 3, 11)], "create:fluid_pipe", ("east", "south"))
    pipe(c, [(52, g + 2, 14), (45, g + 2, 14)], "create:fluid_pipe", ("east", "west"))
    k.street_lamp(c, 38, g, 40, lit=False), k.street_lamp(c, 24, g, 44, lit=False)
    for x, z, t in ((8, 10, "birch"), (52, 44, "birch"), (12, 46, "birch"), (55, 27, "birch")):
        if k.get(c, x, g, z) == "minecraft:grass_block":
            k.tree(c, x, g + 1, z, t, rng)
    socket(c, cx - 21, FLOOR + 1, 0, "north", GATE + "south", pool="ascension:p19_helios_ring")
    k.scatter_plants(c, 1, 1, 59, 51, rng, .12, None, g + 1)
    wash(c, rng, .04, (0, g, 0, 60, 42, 52))
    tidy(c)
    return c


@piece("p19_helios_ring", title="Anel do colisor", function="Arco do acelerador com linha de transferência", biomes=(), loot={},
       floors=[("Túnel do anel", 2, 9, 5)], manual=["O passeio fica do lado de fora da curva. A linha de transferência sai a leste, para o injetor."], **COMMON)
def ring_piece():
    rng = random.Random(27)
    c = canvas(51, 11, 34)
    rx, rz, y = 25, 26, FLOOR
    # Transfer line, tangent to the east point of the ring.
    for z in range(0, 27):
        for x in range(42, 50):
            o = x - 45.5
            wall = abs(o) > 2.6
            for v in range(y - 1, y + 7):
                inner = not wall and y < v < y + 6 and not (v == y + 5 and abs(o) > 2)
                k.put(c, x, v, z, AIR if inner else LEAD if z % 8 == 0 else CONC)
            if not wall:
                k.put(c, x, y, z, "minecraft:light_gray_concrete")
                if x == 46:
                    k.put(c, x, y, z, ORANGE)
        k.put(c, 44, y + 3, z, "create:industrial_iron_block")
        if z % 7 in (2, 3, 4):
            k.fill(c, 43, y + 2, z, 45, y + 4, z, CYAN if z % 7 == 3 else "create:copper_casing")
            k.put(c, 44, y + 1, z, STEEL)
        k.put(c, 43, y + 5, z, "factory_blocks:cables", keep=False) if z % 5 else None
        if z % 6 == 3:
            k.put(c, 47, y + 5, z, STRIP)
    beamline(c, rx, rz)
    for z in range(14, 27):                      # open the wall between line and ring where they merge
        for x in range(41, 50):
            o = math.hypot(x - rx, z - rz) - R
            if abs(x - 45.5) < 2.6 and o > -2.4:
                for v in range(y + 1, y + 5):
                    if k.get(c, x, v, z) in (CONC, LEAD):
                        k.put(c, x, v, z, AIR)
                k.put(c, x, y, z, ORANGE if x == 46 else "minecraft:light_gray_concrete") if k.is_air(c, x, y + 1, z) else None
    # Alcoves on the outer wall: sensor racks, a bench and an emergency store.
    for a, kind in ((205, 0), (245, 1), (290, 2), (325, 0)):
        t = math.radians(a)
        for w in range(-2, 3):
            for d in range(24, 27):
                x = round(rx + math.cos(t) * d - math.sin(t) * w)
                z = round(rz + math.sin(t) * d + math.cos(t) * w)
                if not (0 < x < 50 and 0 < z < 33):
                    continue
                back = d == 26
                k.fill(c, x, y - 1, z, x, y + 5, z, CONC)
                k.put(c, x, y, z, "minecraft:light_gray_concrete")
                k.fill(c, x, y + 1, z, x, y + 3, z, AIR)
                if back and abs(w) < 3:
                    k.fill(c, x, y + 1, z, x, y + 3, z, LEAD)
                elif d == 25:
                    if kind == 0:
                        k.put(c, x, y + 1, z, STEEL)
                        k.put(c, x, y + 2, z, "factory_blocks:circuit")
                    elif kind == 1 and w in (-1, 0, 1):
                        k.put(c, x, y + 1, z, k.slab("minecraft:smooth_quartz_slab", "top"))
                    elif kind == 2 and w in (-1, 1):
                        k.put(c, x, y + 1, z, BARREL)
    x, z = round(rx + math.cos(math.radians(290)) * 25), round(rz + math.sin(math.radians(290)) * 25)
    chest(c, x, y + 1, z, "p19_helios_ring", "south")
    seal(c, CONC, y, y + 6)
    socket(c, 4, y + 1, 33, "south", name=GATE + "south")
    socket(c, 47, y + 1, 0, "north", GATE + "injector", pool="ascension:p19_helios_injector")
    return c


@piece("p19_helios_injector", title="Injetor linear", function="Fonte e acelerador linear do colisor", biomes=(), loot={},
       floors=[("Injetor", 2, 12, 5)], manual=["A torre de bobinas é decorativa: não gera alta tensão. O túnel termina na sala da fonte."], **COMMON)
def injector():
    rng = random.Random(8)
    c = canvas(17, 14, 41)
    y = FLOOR
    # South half: line on the west, gallery for the amplifiers on the east, glass between them.
    shell(c, 0, y - 1, 13, 7, y + 6, 40, CONC, None, CONC)
    k.fill(c, 1, y, 13, 6, y, 40, "minecraft:light_gray_concrete")
    k.fill(c, 1, y + 1, 40, 6, y + 4, 40, AIR)
    k.fill(c, 1, y + 5, 40, 6, y + 5, 40, CONC)
    shell(c, 7, y - 1, 14, 14, y + 6, 36, CONC, None, CONC)
    k.fill(c, 8, y, 15, 13, y, 35, "minecraft:light_gray_concrete")
    k.fill(c, 4, y, 13, 4, y, 40, ORANGE)
    for z in range(13, 41):
        k.put(c, 2, y + 3, z, "create:industrial_iron_block")
        s = z % 4
        if s in (0, 1, 2):                       # cavities: copper discs, white tank between them
            for x in (1, 2, 3):
                for v in (2, 3, 4):
                    if (x, v) != (2, 3):
                        k.put(c, x, y + v, z, "create:copper_casing" if s == 1 else WHITE)
            if s == 1:
                k.put(c, 2, y + 1, z, STEEL)
        if z % 8 == 0:
            k.fill(c, 0, y - 1, z, 0, y + 6, z, LEAD)
        if z % 5 == 0:
            k.put(c, 5, y + 5, z, STRIP)
    for z in range(17, 35):
        if z % 6 not in (0, 1):
            k.fill(c, 7, y + 2, z, 7, y + 3, z, "minecraft:cyan_stained_glass")
    for z in range(17, 34, 4):                   # amplifiers: steel cabinet, coil, feed over the glass
        k.fill(c, 12, y + 1, z, 13, y + 3, z + 1, WHITE)
        k.fill(c, 12, y + 2, z, 12, y + 2, z + 1, ORANGE)
        eq(c, 12, y + 4, z, "immersiveengineering:coil_mv")
        pipe(c, [(11, y + 4, z), (8, y + 4, z)], "create:fluid_pipe", ("east", "west"))
        k.put(c, 7, y + 4, z, "create:copper_casing")
        k.put(c, 10, y + 5, z + 2, STRIP)
    k.fill(c, 7, y + 1, 26, 7, y + 2, 26, AIR)
    k.fill(c, 7, y + 3, 26, 7, y + 3, 26, CONC)
    k.door(c, 7, y + 1, 26, "mcwdoors:metal_windowed_door", "east")
    k.protect(c, (6, y + 1, 26), (8, y + 1, 26))
    # North: source hall, taller, with a stack of coils inside a cage.
    shell(c, 0, y - 1, 0, 16, 13, 13, LEAD, None, CONC)
    k.fill(c, 1, y, 1, 15, y, 12, "minecraft:light_gray_concrete")
    for x in range(0, 17, 4):
        k.fill(c, x, y, 0, x, 12, 0, WHITE), k.fill(c, x, y, 13, x, 12, 13, WHITE)
    k.fill(c, 4, y + 1, 13, 6, y + 4, 13, AIR)
    k.fill(c, 4, y, 9, 4, y, 13, ORANGE)
    k.fill(c, 2, y + 3, 6, 2, y + 3, 13, "create:industrial_iron_block")
    k.fill(c, 1, y + 1, 4, 3, y + 5, 6, WHITE)
    k.fill(c, 1, y + 3, 4, 3, y + 3, 6, ORANGE)
    k.put(c, 2, y + 1, 9, STEEL), k.put(c, 2, y + 2, 9, STEEL)
    tx, tz = 11, 6
    disc(c, tx, y, tz, 4, ORANGE, 3.4)
    for v in range(1, 9):
        disc(c, tx, y + v, tz, 1.6 if v % 2 else 1, "create:copper_casing" if v % 2 else "immersiveengineering:concrete")
    for v in (2, 4, 6, 8):
        eq(c, tx, y + v, tz, "immersiveengineering:coil_hv")
    disc(c, tx, y + 9, tz, 2, WHITE)
    line(c, (4, y + 5, 5), (tx - 2, y + 9, tz), "create:industrial_iron_block")
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            if max(abs(dx), abs(dz)) == 4 and not (dz == 4 and dx in (-1, 0)) and 0 < tx + dx < 16 and 0 < tz + dz < 13:
                k.put(c, tx + dx, y + 1, tz + dz, BARS)
    k.put(c, 14, y + 1, 12, STEEL), k.put(c, 13, y + 1, 12, desk("north")), k.put(c, 12, y + 1, 12, desk("north"))
    eq(c, 13, y + 2, 12, "computercraft:computer_normal", facing="north", state="off")
    k.put(c, 13, y + 1, 11, st("refurbished_furniture:birch_chair", facing="south", tucked=False))
    chest(c, 1, y + 1, 11, "p19_helios_source", "east")
    k.put(c, 1, y + 1, 12, BARREL)
    for x, z in ((4, 3), (4, 10), (11, 11), (8, 3)):
        k.fill(c, x, 11, z, x, 12, z, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, x, 10, z, LAMP)
    socket(c, 5, y + 1, 40, "south", name=GATE + "injector")
    return c
