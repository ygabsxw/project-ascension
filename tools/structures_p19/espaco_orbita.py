"""Órbita: colônia em anel, campo de destroços em dois arranjos e usina solar de calhas."""
import random

from structures_p19.espaco_kit import *

LB, ORANGE, GRAY, AND = "minecraft:light_blue_concrete", "minecraft:orange_concrete", "minecraft:gray_concrete", "minecraft:polished_andesite"
ORB = dict(biomes=["ad_astra:orbit"], validation="visual")


# ------------------------------------------------------------------ ring colony

def pol(cx, cz, a, r):
    return round(cx + r * math.cos(math.radians(a))), round(cz + r * math.sin(math.radians(a)))


def inward(a):
    """Direção cardinal que aponta para o centro a partir do ângulo a."""
    a %= 360
    return "west" if a < 45 or a >= 315 else "north" if a < 135 else "east" if a < 225 else "south"


@natural("p19_space_orbit_ring", title="Colônia orbital em anel", category="espaço", function="Moradia permanente com estufa e doca central",
         era=9, organization="Atlas Aerospace", dimension="ad_astra:earth_orbit", placement=place("orbit", 118, 160, 1, 40),
         floors=[("Doca inferior", 3, 11, 5), ("Anel e núcleo", 12, 18, 14), ("Observatório do núcleo", 19, 27, 21)],
         loot={"p19_space_ring_home": table((3, [("bread", 4), ("carrot", 3), "paper", "book", "clock"]), (1, [("ad_astra:gas_tank", 2), ("ad_astra:cheese", 2)])),
               "p19_space_ring_stores": table((3, [("ad_astra:steel_plate", 3), ("ad_astra:desh_plate", 1), ("immersiveengineering:wire_copper", 3), "ad_astra:steel_cable"]),
                                              (2, [("wheat_seeds", 3), ("beetroot_seeds", 2), ("bone_meal", 3), ("ae2:quartz_glass", 1)]))},
         manual=["Entrada pela plataforma de atividade externa no extremo leste, no nível do piso do anel.",
                 "Quatro junções (comando, refeitório, clínica, oficina) e quatro arcos (dormitórios, estufa, convívio, depósito).",
                 "O anel é estático. A gravidade depende de gravity_normalizer instalado pelo jogador.",
                 "Volume de ar grande: usar um distribuidor por arco e manter as portas de junção fechadas."],
         recovery="Suporte à vida, computadores, bombas e baterias saem com picareta de ferro, vazios. A estufa perde as plantas se o arco despressurizar.", **ORB)
def orbit_ring():
    rng = random.Random(1961)
    c = canvas(65, 34, 65)
    m, cy, R, r = 32, 14, 27, 4
    H = Hull(c)
    for x in range(65):
        for z in range(65):
            d = math.hypot(x - m, z - m) - R
            for y in range(cy - 5, cy + 6):
                if math.hypot(d, y - cy) <= r + .35:
                    H.cells.add((x, y, z))
    # Hub drum, four spokes and the two axial docks.
    H.tube("y", 6, 22, m, m, 6).tube("y", 23, 27, m, m, 6, curve=lambda t: math.sqrt(1 - .75 * t * t)).tube("y", 5, 2, m, m, 5, 3)
    H.tube("x", m - R, m + R, 13, m, 2.6).tube("z", m - R, m + R, m, 13, 2.6)
    green = lambda x, z: x > m + 7 and z > m + 7  # noqa: E731

    def skin(x, y, z):
        d = math.hypot(x - m, z - m)
        a = math.degrees(math.atan2(z - m, x - m)) % 360
        if d < 7:
            return GLASS if y in (24, 25) else STEEL if y in (6, 12, 19) else LB if y == 18 else IRON if y > 22 or y < 6 else WHITE
        if d < R - 4.4:
            return STEEL if int(d) % 5 == 0 else ALU if y != 13 else GLASS if int(d) % 5 in (2, 3) else WHITE
        rib = a % 11.25 < 1.9 or a % 11.25 > 11.25 - .3
        if rib:
            return AND
        if green(x, z) and y >= cy + 2:
            return GLASS
        if d > R + 3 and y in (cy, cy + 1) and a % 11.25 > 3:
            return GLASS
        if d > R + 2 and y == cy - 2:
            return LB
        return ALU if y < cy - 2 else IRON if y >= cy + 3 else WHITE
    H.shell(skin)
    H.deck(12, PLATE, below=STEELSCAF, where=lambda x, z: math.hypot(x - m, z - m) > 7)
    H.deck(12, PLATE, where=lambda x, z: math.hypot(x - m, z - m) <= 7)
    H.deck(19, PLATE)
    H.deck(6, PLATE)
    H.deck(3, PLATE)
    # Bulkheads: each junction is closed by two axis-aligned walls with doors.
    f = 13
    for s in (-1, 1):
        for t in (-1, 1):
            for x, y, z in list(H.void):
                if y < f:
                    continue
                if x == m + s * 8 and (z - m) * t > R - 5:
                    k.put(c, x, y, z, WHITE)
                if z == m + s * 8 and (x - m) * t > R - 5:
                    k.put(c, x, y, z, WHITE)
            q = m + t * (R - 1)
            k.door(c, m + s * 8, f, q, DOOR, "east" if s < 0 else "west")
            k.put(c, m + s * 8, f + 2, q, BLUE)
            k.door(c, q, f, m + s * 8, DOOR, "south" if s < 0 else "north")
            k.put(c, q, f + 2, m + s * 8, BLUE)
    for s in (-1, 1):  # spoke doors at the hub
        for x, y, z in list(H.void):
            if y >= f and ((x == m + s * 7 and abs(z - m) < 3) or (z == m + s * 7 and abs(x - m) < 3)):
                k.put(c, x, y, z, PANEL)
        k.door(c, m + s * 7, f, m, DOOR, "west" if s < 0 else "east")
        k.door(c, m, f, m + s * 7, DOOR, "north" if s < 0 else "south")
    # Hub: ladder shaft through dock, concourse and observatory.
    k.fill(c, m, 4, m, m, 20, m, S("ad_astra:steel_pillar", axis="y"))
    ladder(c, m, 4, 19, m + 1, "south")
    k.put(c, m, 20, m + 1, AIR)
    for x, z in ((m - 1, m - 1), (m + 1, m - 1)):
        for y in (5, 11, 18):
            k.put(c, x, y, z, CEIL if not k.is_air(c, x, y + 1, z) else AIR)
    for a in (45, 135, 225, 315):
        x, z = pol(m, m, a, 4.4)
        k.bench(c, x, f, z, inward(a), 1, "birch")
        x, z = pol(m, m, a, 4.2)
        k.put(c, x, 20, z, "create:light_blue_seat")
        x, z = pol(m, m, a + 25, 4.6)
        k.put(c, x, f, z, S("minecraft:potted_azalea_bush"))
    eq(c, m + 3, 20, m - 3, "computercraft:computer_advanced", facing="south", state="off")
    k.put(c, m - 3, 20, m - 3, "supplementaries:globe")
    eq(c, m - 3, 7, m - 3, "ad_astra:energizer", facing="south")
    eq(c, m + 3, 7, m - 3, "ad_astra:oxygen_loader", facing="south")
    eq(c, m - 3, 7, m + 3, "mekanism:basic_chemical_tank", facing="north")
    eq(c, m + 3, 7, m + 3, "mekanism:basic_chemical_tank", facing="north")
    # Axial docks: collar rings, one capsule still berthed below, empty berth above.
    for y in (28, 29):
        disc(c, m, y, m, 3, STEEL if y == 28 else WHITE, 1.6)
    for d in H4:
        k.put(c, m + VEC[d][0] * 3, 30, m + VEC[d][1] * 3, LB)
        k.put(c, m + VEC[d][0] * 3, 0, m + VEC[d][1] * 3, ORANGE)
        k.put(c, m + VEC[d][0] * 3, 1, m + VEC[d][1] * 3, STEEL)
    # North junction: command. South: clinic. West: workshop. East: canteen and EVA lock.
    for x, z, fc in ((m - 3, m - R - 2, "south"), (m + 5, m - R - 2, "south")):
        console(c, x, f, z, fc, 3)
    rack(c, m - 5, f, m - R - 1, "south", 3)
    rack(c, m - 6, f, m - R - 1, "south", 3)
    k.put(c, m + 5, f, m - R + 2, "refurbished_furniture:birch_table")
    zc = m + R
    for x in (m - 6, m - 4, m + 4, m + 6):
        k.put(c, x, f, zc + 2, S("minecraft:white_bed", facing="south", part="head", occupied=False))
        k.put(c, x, f, zc + 1, S("minecraft:white_bed", facing="south", part="foot", occupied=False))
    k.put(c, m - 5, f, zc + 2, S("refurbished_furniture:birch_storage_cabinet", facing="north", hinge="left", open=False))
    k.put(c, m + 5, f, zc + 2, S("refurbished_furniture:white_basin", facing="north"))
    for i, b_ in enumerate(("minecraft:crafting_table", "minecraft:smithing_table", "create:depot", "minecraft:fletching_table")):
        k.put(c, m - R - 2, f, m - 5 + i, b_)
    for z in (m + 3, m + 4, m + 5):
        k.crate_stack(c, m - R - 2, f, z, rng, 2)
    xe = m + R
    for z in (m - 6, m - 5, m - 4):
        k.put(c, xe - 2, f, z, S(("refurbished_furniture:light_fridge", "refurbished_furniture:light_stove", "refurbished_furniture:white_kitchen_sink")[z - m + 6], facing="east", open=False, lit=False))
    for z in (m + 4, m + 6):
        k.put(c, xe + 1, f, z, "refurbished_furniture:birch_table")
        k.put(c, xe + 2, f, z, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
        k.put(c, xe, f, z, S("refurbished_furniture:birch_chair", facing="east", tucked=False))
    # EVA lock through the outer wall to a platform on the model edge.
    k.fill(c, xe + 2, f - 1, m - 2, 63, f + 3, m + 2, WHITE)
    k.fill(c, xe + 3, f, m - 1, 62, f + 2, m + 1, AIR)
    k.door(c, xe + 2, f, m, DOOR, "west")
    k.put(c, xe + 2, f + 2, m, GLASS)
    k.door(c, 63, f, m, DOOR, "east")
    k.put(c, 63, f + 2, m, GLASS)
    k.fill(c, 63, f + 3, m - 1, 63, f + 3, m + 1, BLUE)
    k.fill(c, 64, f - 1, m - 3, 64, f - 1, m + 3, GRATE)
    k.put(c, 64, f, m - 3, ALUFENCE)
    k.put(c, 64, f, m + 3, ALUFENCE)
    # Arcs. NE dormitory, NW stores and life support, SW common room, SE greenhouse.
    for a in range(290, 345, 9):
        fc = inward(a)
        dx, dz = VEC[OPP[fc]]
        for rr in (R + 2,):
            x, z = pol(m, m, a, rr)
            if all((x + dx * i, y, z + dz * i) in H.void and k.is_air(c, x + dx * i, y, z + dz * i) for i in (0, 1) for y in (f, f + 1, f + 2)):
                bunk(c, x, f, z, OPP[fc], "light_blue")
        x, z = pol(m, m, a + 4, R - 3)
        if (x, f, z) in H.void:
            k.put(c, x, f, z, S("minecraft:barrel", facing="up", open=False) if a % 2 else "factory_blocks:metalbox")
    for i, a in enumerate(range(198, 256, 6)):
        x, z = pol(m, m, a, R + 3)
        fc = inward(a)
        if (x, f, z) not in H.void:
            continue
        if i % 3 == 0:
            eq(c, x, f, z, ("ad_astra:oxygen_loader", "ad_astra:water_pump", "mekanism:electrolytic_separator", "ad_astra:energizer")[i // 3 % 4], facing=fc)
        else:
            k.put(c, x, f, z, S("createdeco:cyan_shipping_container", axis="x" if fc in ("east", "west") else "z", large=False))
            k.put(c, x, f + 1, z, "factory_blocks:metalbox" if i % 3 == 1 else AIR)
        x, z = pol(m, m, a + 2, R - 3)
        if (x, f, z) in H.void and i % 2:
            k.put(c, x, f, z, "immersiveengineering:capacitor_mv" if i < 5 else S("minecraft:barrel", facing="up", open=False))
            if i < 5:
                c.equipment.add("immersiveengineering:capacitor_mv")
    for i, a in enumerate(range(112, 160, 8)):
        x, z = pol(m, m, a, R + 2.6)
        if (x, f, z) in H.void:
            k.put(c, x, f, z, k.stair("minecraft:quartz_stairs", OPP[inward(a)]))
        x, z = pol(m, m, a + 4, R - 2.6)
        if (x, f, z) in H.void:
            s = ("minecraft:bookshelf", "minecraft:jukebox", "minecraft:potted_bamboo", "minecraft:bookshelf", "refurbished_furniture:birch_table", "minecraft:potted_fern")[i]
            k.put(c, x, f, z, s)
            if s.endswith("bookshelf"):
                k.put(c, x, f + 1, z, s)
        x, z = pol(m, m, a, R)
        k.put(c, x, f, z, "minecraft:light_blue_carpet")
    for (x, y, z) in list(H.void):
        if y != f or not green(x, z):
            continue
        d = math.hypot(x - m, z - m) - R
        if abs(d) < 1.05 or x <= m + 9 or z <= m + 9:
            continue
        a = math.degrees(math.atan2(z - m, x - m))
        if d < 0 and d > -1.6 or d > 0 and d < 1.6:
            pass
        wet = round(a) % 14 == 0
        k.put(c, x, f - 1, z, "minecraft:dirt")
        k.put(c, x, f, z, S("minecraft:water", level=0) if wet else S("minecraft:farmland", moisture=7))
        if wet:
            k.put(c, x, f + 1, z, S("minecraft:birch_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
        else:
            crop = ("wheat", "carrots", "potatoes")[int(a // 15) % 3]
            k.put(c, x, f + 1, z, S("minecraft:" + crop, age=rng.randint(3, 7)))
    for a in range(20, 72, 8):
        x, z = pol(m, m, a, R)
        k.put(c, x, cy + 4, z, BLUE)
    for a in range(0, 360, 12):  # ceiling lamps elsewhere
        x, z = pol(m, m, a, R)
        if not green(x, z) and k.is_air(c, x, cy + 3, z) and not k.is_air(c, x, cy + 4, z):
            k.put(c, x, cy + 3, z, CEIL)
    for a, rr, t, fc in ((300, R - 3, "p19_space_ring_home", None), (150, R - 3, "p19_space_ring_home", None), (228, R - 3, "p19_space_ring_stores", None)):
        x, z = pol(m, m, a, rr)
        for q in range(12):
            x, z = pol(m, m, a + q, rr)
            if (x, f, z) in H.void and (x, f + 1, z) in H.void and k.is_air(c, x, f + 1, z):
                chest(c, x, f, z, t, OPP[inward(a)])
                break
    chest(c, m - 3, 7, m, "p19_space_ring_stores", "east")
    chest(c, m + 13, f, m + 9 + 13, "p19_space_ring_stores", "north", barrel=True) if (m + 13, f, m + 22) in H.void and k.is_air(c, m + 13, f + 1, m + 22) else None
    # Outside: photovoltaic collars between spokes, radiators and navigation lights.
    for sx in (-1, 1):
        for sz in (-1, 1):
            ox, oz = m + sx * 13, m + sz * 13
            solar(c, ox - 4, 13, oz - 4, ox + 4, oz + 4, "x")
            line(c, (m + sx * 5, 13, m + sz * 5), (ox - sx * 5, 13, oz - sz * 5), ALUSCAF, keep=True)
    for s in (-1, 1):
        k.fill(c, m + s * 12, 16, m, m + s * 12, 24, m, QUARTZ)
        k.fill(c, m + s * 12, 17, m - 2, m + s * 12, 23, m + 2, k.slab("minecraft:smooth_quartz_slab"), keep=True)
        k.put(c, m + s * 12, 25, m, "minecraft:red_stained_glass" if s < 0 else "minecraft:lime_stained_glass")
    return c


# ------------------------------------------------------------------ debris field

def hulk(c, x1, x2, cy, cz, r, slope=(0, 0), seed=1, torn=(), stripe=ORANGE, deck=PLATE, gone=.0):
    """Trecho de casco inclinado ao longo de X. torn lista as pontas rasgadas ('w', 'e')."""
    H = Hull(c)
    for x in range(x1, x2 + 1):
        H.tube("x", x, x, cy + slope[0] * (x - x1), cz + slope[1] * (x - x1), r)
    ends = {p for p in H.cells if p[0] in (x1, x2)}
    H.shell(lambda x, y, z: STEEL if (x - x1) % 6 == 0 else stripe if (x - x1) % 6 == 3 and y > cy + slope[0] * (x - x1) + 1 else IRON if (x + y) % 3 else ALU)
    for x in range(x1, x2 + 1):
        y = round(cy + slope[0] * (x - x1)) - math.floor(r) + 2
        for (a, v, z) in {p for p in H.cells if p[0] == x}:
            if v == y and (a, v, z) not in H.skin or v == y and x in (x1, x2) and math.hypot(v - (cy + slope[0] * (x - x1)), z - (cz + slope[1] * (x - x1))) < r - .6:
                k.put(c, a, v, z, deck)
            elif v < y and (a, v, z) not in H.skin:
                k.put(c, a, v, z, STEELSCAF)
    for side, xx, s in (("w", x1, 1), ("e", x2, -1)):
        if side not in torn:
            continue
        for (x, y, z) in H.cells:
            d = (x - xx) * s
            t = math.atan2(z - cz, y - cy)
            keep = 1.6 + 2.6 * noise(seed, round(t * 6) + 20, 3, 2)
            fy = round(cy + slope[0] * (x - x1)) - math.floor(r) + 2
            if d < keep and y > fy or d == 0 and y != fy:
                k.put(c, x, y, z, AIR)
            elif d < keep + 1 and (x, y, z) in H.skin and y > fy and noise(seed + 2, y, z, 1.5) > .6:
                k.put(c, x, y, z, STEELSCAF)
    for (x, y, z) in H.skin:  # missing plates show the frame
        if noise(seed + 5, x + y, z + y, 2.4) < gone and y > cy + slope[0] * (x - x1) - r + 3 and (x - x1) % 6:
            k.put(c, x, y, z, AIR if noise(seed + 6, x, y + z, 2) > .35 else STEELSCAF)
    return H


def container(c, x, y, z, color, axis="x", n=3, open_=False, tilt=0):
    """Contêiner de 2x2 com n blocos de comprimento, cintas e cantoneiras."""
    for i in range(n):
        for u in (0, 1):
            for v in (0, 1):
                X, Z = (x + i, z + u) if axis == "x" else (x + u, z + i)
                Y = y + v + (i * tilt if tilt else 0)
                if open_ and i == n - 1:
                    continue
                k.put(c, X, Y, Z, S(f"createdeco:{color}_shipping_container", axis=axis, large=False))


def capsule(c, x, y, z, door="west"):
    """Cápsula de fuga cônica de 7 de diâmetro com escudo térmico, bancos e escotilha."""
    H = Hull(c).tube("y", y, y + 1, x, z, 3.4).tube("y", y + 2, y + 5, x, z, 3.2, 1.6)
    H.shell(lambda a, b_, d: "minecraft:black_concrete" if b_ == y else "minecraft:orange_concrete" if b_ == y + 2 else GLASS if b_ == y + 3 and (a == x or d == z) else IRON)
    dx, dz = VEC[door]
    k.fill(c, x + dx * 3, y + 1, z + dz * 3, x + dx * 3, y + 2, z + dz * 3, AIR)
    k.door(c, x + dx * 3, y + 1, z + dz * 3, DOOR, door)
    for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        if (x + u, y + 1, z + v) in H.void:
            k.put(c, x + u, y + 1, z + v, "create:orange_seat")
    k.put(c, x, y + 6, z, ORANGE)
    return H


DEBRIS_LOOT = {"p19_space_debris_cargo": table((3, [("ad_astra:steel_plate", 3), ("ad_astra:desh_nugget", 3), ("immersiveengineering:wire_steel", 2), ("iron_ingot", 3)]),
                                               (2, [("ad_astra:steel_cable", 2), ("computercraft:cable", 2), ("mekanism:alloy_infused", 1)])),
               "p19_space_debris_crew": table((2, [("bread", 3), "paper", "clock", "map"]), (1, [("ad_astra:gas_tank", 3), "ad_astra:wrench"]))}
DEBRIS = dict(era=7, organization="Ascension Industries", dimension="ad_astra:earth_orbit", floors=[("Casco", 6, 14, 10)], loot=DEBRIS_LOOT,
              manual=["Aproximar pelas bordas leste ou oeste: os dois trechos de casco têm convés até o limite.",
                      "O casco cedeu por fadiga depois de anos sem manutenção; a cápsula foi preparada e nunca solta.",
                      "Nada aqui está pressurizado."],
              recovery="Computador, tanques, bomba e âncoras de mangueira saem com picareta de ferro. Contêineres são chapas decorativas.", **ORB)


def freight_props(c, H, x, y, cz, fc, rng):
    k.put(c, x, y, cz - 2, S("minecraft:barrel", facing="up", open=False))
    k.put(c, x + 1, y, cz - 2, "factory_blocks:metalbox")
    k.crate_stack(c, x, y, cz + 2, rng, 2)


@natural("p19_space_orbit_debris", title="Destroços do cargueiro Rota 9", category="espaço", function="Cargueiro partido em dois com carga à deriva",
         placement=place("orbit", 104, 84, 1, 40), pool=[("p19_space_orbit_debris", 1), ("p19_space_orbit_debris_b", 1)], **DEBRIS)
def debris_a():
    rng = random.Random(1962)
    c = canvas(72, 30, 46)
    # Bow drifting nose-down on the west side, stern turned away on the east.
    bow = hulk(c, 0, 25, 11, 16, 5, (.12, .1), 3, ("e",), gone=.24)
    stern = hulk(c, 44, 64, 17, 29, 5, (-.14, -.12), 9, ("w",), gone=.2)
    # Bridge block grafted on the bow, windows forward.
    for x in range(3, 11):
        y0 = round(11 + .12 * x) + 5
        for z in range(13, 21):
            for y in range(y0, y0 + 4):
                rim = (x in (3, 10)) + (z in (13, 20))
                if rim == 2 or rim and y == y0 + 3 or y == y0 + 3 and x > 6 and rng.random() < .3:
                    continue  # chamfered corners and roof edge, roof torn aft
                if y > y0 or rim:
                    k.put(c, x, y, z, (GLASS2 if y == y0 + 2 and x < 8 else ORANGE if y == y0 and x > 6 else IRON if y == y0 + 3 else WHITE) if rim or y == y0 + 3 else AIR)
    k.fill(c, 5, 9, 19, 5, 19, 19, STEELSCAF, keep=True)
    for y in range(10, 18):
        k.put(c, 6, y, 18, S("minecraft:ladder", facing="west", waterlogged=False))
        k.put(c, 7, y, 18, STEEL)
    k.fill(c, 6, 18, 18, 6, 18, 18, AIR)
    k.put(c, 7, 17, 15, k.stair("minecraft:polished_andesite_stairs", "west", "top"))
    eq(c, 4, 17, 16, "computercraft:computer_normal", facing="east", state="off")
    eq(c, 4, 17, 15, "computercraft:monitor_normal", facing="east")
    k.put(c, 6, 17, 16, "create:orange_seat")
    for y in range(4, 18):  # cargo hatch drawn on the blunt bow
        for z in range(9, 24):
            d = math.hypot(y - 11, z - 16)
            if d < 5 and not k.is_air(c, 0, y, z):
                k.put(c, 0, y, z, ORANGE if 3.4 <= d < 4.4 else IRON if d < 3.4 and (y - 11) * (z - 16) else STEEL)
    k.put(c, 0, 8, 16, PLATE)
    # Crew bay near the break: lockers and a bunk left made.
    dy = lambda x: round(11 + .12 * x) - 2  # noqa: E731
    for x in (11, 13):
        z = round(16 + .1 * x) + 3
        k.put(c, x, dy(x), z, S("minecraft:orange_bed", facing="east", part="foot", occupied=False)) if dy(x) == dy(x + 1) else None
        if dy(x) == dy(x + 1):
            k.put(c, x + 1, dy(x), z, S("minecraft:orange_bed", facing="east", part="head", occupied=False))
    chest(c, 15, dy(15), 15, "p19_space_debris_crew", "south")
    rack(c, 9, dy(9), 14, "south", 3)
    k.crate_stack(c, 18, dy(18), 15, rng, 2)
    # Stern: tanks, pump, engine block and nozzles.
    sy = lambda x: round(17 - .14 * (x - 44)) - 2  # noqa: E731
    sz = lambda x: round(29 - .12 * (x - 44))  # noqa: E731
    for x in (50, 52):
        k.fill(c, x, sy(x), sz(x) + 3, x, sy(x) + 1, sz(x) + 3, S("create:fluid_tank", bottom=False, top=False, shape="plain"))
    eq(c, 55, sy(55), sz(55) + 2, "mekanism:electric_pump", facing="north")
    chest(c, 54, sy(54), sz(54) - 3, "p19_space_debris_cargo", "south")
    B = Hull(c).tube("x", 62, 66, 14, 27, 5.6)
    B.shell(lambda x, y, z: STEEL if x in (62, 66) else ORANGE if x == 64 else GRAY, STEEL)
    k.fill(c, 60, 12, 26, 64, 14, 27, AIR)
    for y, z in ((11, 27), (16, 24), (16, 30)):
        k.put(c, 67, y, z, S("rocketnautics:engine_pipes", facing="east", pipe_type="1"))
        bell(c, "x", 67, 1, y, z, 1.2, 2.3, 4)
    k.fill(c, 60, 11, 22, 71, 11, 22, GRATE)
    k.fill(c, 60, 11, 21, 71, 11, 21, STEELSCAF)
    k.fill(c, 60, 12, 23, 60, 12, 24, PLATE)
    k.fill(c, 60, 13, 22, 60, 15, 24, AIR)
    # The spine that joined both halves, bent and trailing cable.
    pts = [(24, 14, 19), (30, 17, 21), (36, 18, 25), (41, 17, 28)]
    for a, b_ in zip(pts, pts[1:]):
        line(c, a, b_, STEELSCAF)
        line(c, (a[0], a[1] - 2, a[2] + 2), (b_[0], b_[1] - 2, b_[2] + 2), STEELSCAF)
    strut(c, (36, 18, 25), (39, 11, 22), ALUFENCE)
    # Cargo train: ordered near the hull, dispersing with distance.
    for i, (x, y, z, col, ax, op) in enumerate(((27, 9, 13, "blue", "x", 0), (32, 7, 10, "brown", "z", 0), (37, 10, 14, "gray", "x", 1), (42, 5, 8, "green", "z", 0),
                                                 (31, 3, 26, "cyan", "x", 1), (45, 9, 38, "brown", "x", 0), (36, 24, 33, "blue", "z", 0), (52, 24, 16, "gray", "x", 1),
                                                 (22, 22, 30, "green", "x", 0), (57, 3, 12, "blue", "x", 0), (12, 3, 34, "cyan", "z", 0), (48, 1, 24, "brown", "z", 1))):
        container(c, x, y, z, col, ax, 4, bool(op))
        if op:
            k.put(c, x + 1, y, z + (3 if ax == "z" else 0), "factory_blocks:metalbox", keep=True)
    capsule(c, 20, 20, 39)
    strut(c, (20, 19, 36), (17, 14, 22), S("minecraft:iron_bars", waterlogged=False))
    for i in range(46):  # loose plates
        x, y, z = rng.randint(20, 60), rng.randint(1, 27), rng.randint(2, 43)
        if k.is_air(c, x, y, z):
            k.put(c, x, y, z, rng.choice([IRON, ALU, STEELSCAF, k.slab(RIM), k.slab(RIM, "top")]))
    return c


@piece("p19_space_orbit_debris_b", title="Destroços do cargueiro Rota 9, espinha aberta", category="espaço", function="Espinha partida com porões anulares e cápsula presa",
       **DEBRIS)
def debris_b():
    rng = random.Random(1963)
    c = canvas(58, 40, 62)
    # A long spine survives, running north-south; three ring holds hang around it at odd angles.
    for z in range(4, 55):
        x, y = 28 + round(3 * math.sin(z / 14)), 18 + round(z * .08)
        for u, v in ((0, 0), (3, 0), (0, 3), (3, 3)):
            k.put(c, x + u, y + v, z, STEELSCAF)
        if z % 5 == 0:
            for t in (1, 2):
                for u, v in ((t, 0), (t, 3), (0, t), (3, t)):
                    k.put(c, x + u, y + v, z, STEEL)
        k.put(c, x + 1, y, z, GRATE)
        k.put(c, x + 2, y, z, GRATE)
    for z0, L, tx, ty, r, gap, col in ((9, 9, 0, 0, 9, (20, 110), "blue"), (24, 8, 2, 1, 9, (200, 300), "brown"), (39, 9, -3, 3, 9, (60, 170), "cyan")):
        for z in range(z0, z0 + L):
            ox, oy = 30 + tx + round((z - z0) * .2), 20 + ty
            for u in range(-11, 12):
                for v in range(-11, 12):
                    d = math.hypot(u, v)
                    a = math.degrees(math.atan2(v, u)) % 360
                    if not r - .65 < d <= r + .35:
                        continue
                    lost = gap[0] < a < gap[1]
                    if lost and not (z in (z0, z0 + L - 1) and noise(3, a / 8, z, 2) > .35):
                        continue
                    k.put(c, ox + u, oy + v, z, STEEL if z in (z0, z0 + L - 1) or round(a) % 45 < 4 else ORANGE if z == z0 + L // 2 else IRON if (u + v) % 4 else ALU)
            if z in (z0 + 1, z0 + L - 2):
                for a in range(0, 360, 45):  # spokes to the spine
                    if gap[0] < a < gap[1]:
                        continue
                    line(c, (ox + round(3.5 * math.cos(math.radians(a))), oy + round(3.5 * math.sin(math.radians(a))), z),
                         (ox + round(8 * math.cos(math.radians(a))), oy + round(8 * math.sin(math.radians(a))), z), STEELSCAF, keep=True)
        for a in range(0, 360, 30):  # containers clamped on the inner face
            if gap[0] - 10 < a < gap[1] + 10:
                continue
            x, y = 30 + tx + 1 + round(6.4 * math.cos(math.radians(a))), 20 + ty + round(6.4 * math.sin(math.radians(a)))
            container(c, x - 1, y - 1, z0 + 2, col if a % 60 else "gray", "z", 4, a % 90 == 0)
    # Command pod torn free, still level, resting at the north edge with a platform.
    P = Hull(c).tube("z", 0, 10, 12, 12, 4.4, 5)
    P.tube("z", 11, 14, 12, 12, 5, 3)
    P.shell(lambda x, y, z: GLASS if z == 14 or y in (13, 14) and z in (4, 5, 7, 8) else STEEL if z in (0, 10) else ORANGE if y == 15 else WHITE)
    P.deck(10, PLATE, below=STEELSCAF)
    for (x, y, z) in P.cells:
        if z == 0 and y > 10 and math.hypot(x - 12, y - 12) < 3.6:
            k.put(c, x, y, z, AIR)
    k.fill(c, 10, 10, 0, 14, 10, 0, PLATE)
    console(c, 13, 11, 12, "north", 3)
    for x, z in ((10, 9), (14, 9)):
        k.put(c, x, 11, z, "create:orange_seat")
    bunk(c, 10, 11, 4, "west", "orange", "spruce")
    chest(c, 15, 11, 5, "p19_space_debris_crew", "west")
    rack(c, 15, 11, 3, "west", 2)
    chest(c, 9, 11, 7, "p19_space_debris_cargo", "east")
    # Engine sled dropped below the spine, tanks burst from their straps.
    k.fill(c, 34, 4, 44, 46, 5, 54, STEEL)
    k.fill(c, 35, 6, 45, 45, 8, 53, GRAY)
    k.fill(c, 34, 9, 44, 46, 9, 54, STEELSCAF)
    k.fill(c, 38, 9, 47, 42, 9, 51, ORANGE)
    for x in (37, 43):
        for y in (4, 8):
            k.put(c, x, y, 55, S("rocketnautics:thruster_mount", facing="south"))
            bell(c, "z", 55, 1, x, y, 1, 2.1, 4)
    for (x, y, z) in ((38, 14, 52), (46, 11, 40)):
        T = Hull(c).ball(x, y, z, 3.5)
        T.shell(lambda a, b_, d: "minecraft:light_blue_concrete" if b_ == y else WHITE)
        for a in range(-4, 5):
            for b_ in range(-4, 5):
                if a > 0 and b_ > 0 and noise(7, a, b_, 2) > .3:
                    for d in range(-4, 1):
                        if (x + a, y + b_, z + d) in T.skin:
                            k.put(c, x + a, y + b_, z + d, AIR)
    k.fill(c, 47, 8, 48, 57, 8, 50, GRATE)
    k.fill(c, 46, 9, 48, 46, 9, 50, STEELSCAF)
    eq(c, 44, 10, 46, "mekanism:electric_pump", facing="south")
    chest(c, 40, 10, 46, "p19_space_debris_cargo", "south")
    k.fill(c, 47, 8, 49, 57, 8, 49, STEEL)
    capsule(c, 46, 28, 14, "west")
    strut(c, (42, 29, 14), (33, 24, 14), S("minecraft:iron_bars", waterlogged=False))
    for x, y, z, col, ax in ((6, 26, 30, "green", "x"), (50, 20, 28, "brown", "z"), (8, 5, 46, "blue", "x"), (16, 33, 48, "gray", "z"), (52, 34, 40, "cyan", "x"), (22, 3, 24, "brown", "x")):
        container(c, x, y, z, col, ax, 4)
    for i in range(40):
        x, y, z = rng.randint(3, 54), rng.randint(1, 37), rng.randint(4, 58)
        if k.is_air(c, x, y, z):
            k.put(c, x, y, z, rng.choice([IRON, STEELSCAF, k.slab(RIM), "minecraft:orange_concrete"]))
    return c


# ------------------------------------------------------------------ solar plant

@natural("p19_space_orbit_solar_array", title="Usina solar orbital Hélio-2", category="espaço", function="Concentração solar em calhas e transmissão",
         era=7, organization="Helios Energy", dimension="ad_astra:earth_orbit", placement=place("orbit", 128, 92, 1, 40),
         floors=[("Túnel e casa de turbinas", 11, 17, 13), ("Sala do operador", 18, 23, 20)],
         loot={"p19_space_solar_plant": table((3, [("redstone", 3), ("immersiveengineering:wire_copper", 3), ("ae2:quartz_glass", 2), ("ad_astra:steel_plate", 2)]),
                                              (1, [("ad_astra:photovoltaic_etrium_cell", 1), ("immersiveengineering:coil_lv", 3)])),
               "p19_space_solar_crew": table((3, [("bread", 3), "paper", "clock", "spyglass", ("dried_kelp", 2)]), (1, ["ad_astra:gas_tank"]))},
         manual=["Doca no extremo sul, com porta dupla. Laranja marca linha quente, ciano marca retorno frio.",
                 "Espelhos e tubos focais são estruturais: a usina não gera energia sozinha.",
                 "Os seis painéis Ad Astra no topo são reais e podem alimentar o suporte à vida depois de religar o cabo."],
         recovery="Painéis solares, capacitores, computador e suporte à vida saem com picareta de ferro, sem carga.", **ORB)
def solar_array():
    rng = random.Random(1964)
    c = canvas(63, 32, 65)
    cx, cy = 31, 13
    # Pressurised spine, turbine drum and operator dome.
    H = Hull(c).tube("z", 6, 62, cx, cy, 3).tube("z", 6, 3, cx, cy, 3, curve=ogive)
    H.tube("y", 9, 17, cx, 32, 8).tube("y", 8, 7, cx, 32, 7, 5)
    H.tube("y", 18, 23, cx, 32, 5.4).tube("y", 24, 26, cx, 32, 5, 2.4)

    def skin(x, y, z):
        d = math.hypot(x - cx, z - 32)
        if d < 8.6:
            if y >= 18:
                return GLASS if y in (20, 21) and (x * 2 + z) % 5 else ORANGE if y == 23 else WHITE
            return "immersiveengineering:concrete_leaded" if y in (9, 17) else ORANGE if y == 15 and x < cx else "minecraft:cyan_concrete" if y == 15 else WHITE
        return "immersiveengineering:concrete_leaded" if z % 9 == 0 else GLASS if y == cy + 1 and abs(x - cx) == 3 and z % 9 in (3, 4, 5, 6) else WHITE if y > cy - 2 else ALU
    H.shell(skin)
    H.deck(11, "minecraft:light_gray_concrete", below=STEELSCAF)
    H.deck(18, "minecraft:light_gray_concrete")
    port(c, "south", cx, cy, 64, "orange", deep=2)
    k.fill(c, cx - 1, 12, 60, cx + 1, 13, 61, AIR)
    k.fill(c, cx - 2, 10, 64, cx + 2, 10, 64, GRATE)
    for z in (23, 41):
        H.bulkhead("z", z, "immersiveengineering:concrete", (cx, z), 12, "north" if z < 32 else "south")
    # Turbine drum: two casings, condenser, operator stair.
    for s in (-1, 1):
        k.fill(c, cx + s * 4, 12, 30, cx + s * 5, 14, 35, "mekanismgenerators:turbine_casing")
        k.fill(c, cx + s * 4, 15, 31, cx + s * 5, 15, 34, "mekanismgenerators:turbine_vent")
        k.fill(c, cx + s * 4, 13, 36, cx + s * 4, 13, 38, ORANGE if s < 0 else "minecraft:cyan_terracotta")
        k.fill(c, cx + s * 4, 13, 26, cx + s * 4, 13, 29, ORANGE if s < 0 else "minecraft:cyan_terracotta")
    for x in (cx - 3, cx + 3):
        eq(c, x, 12, 26, "immersiveengineering:capacitor_mv")
        eq(c, x, 13, 26, "immersiveengineering:capacitor_mv")
    k.fill(c, cx, 12, 33, cx, 18, 33, STEEL)
    ladder(c, cx, 12, 18, 32, "north")
    k.put(c, cx, 19, 32, AIR)
    k.fill(c, cx - 1, 12, 33, cx + 1, 12, 33, ORANGE)
    console(c, cx + 1, 19, 28, "south", 3)
    k.put(c, cx, 19, 30, "create:orange_seat")
    for a in (cx - 4, cx + 4):
        rack(c, a, 19, 31, "east", 3)
    eq(c, cx + 3, 19, 34, "ad_astra:energizer", facing="west")
    k.put(c, cx - 3, 19, 34, "refurbished_furniture:birch_table")
    k.put(c, cx - 2, 19, 35, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    chest(c, cx + 2, 19, 36, "p19_space_solar_plant", "north")
    k.put(c, cx, 23, 31, CEIL)
    # South tunnel: crew nook; north tunnel: exchanger gallery.
    eq(c, cx - 2, 12, 56, "ad_astra:oxygen_loader", facing="east")
    eq(c, cx + 2, 12, 56, "ad_astra:oxygen_distributor", face="floor", facing="west")
    for z in (45, 48):
        k.put(c, cx - 2, 12, z, S("minecraft:orange_bed", facing="south", part="foot", occupied=False))
        k.put(c, cx - 2, 12, z + 1, S("minecraft:orange_bed", facing="south", part="head", occupied=False))
    k.put(c, cx + 2, 12, 46, S("refurbished_furniture:light_stove", facing="west", lit=False, open=False))
    k.put(c, cx + 2, 12, 47, S("minecraft:barrel", facing="up", open=False))
    chest(c, cx + 2, 12, 50, "p19_space_solar_crew", "west")
    for z in range(9, 22, 3):
        k.fill(c, cx - 2, 12, z, cx - 2, 13, z, "tfmg:industrial_pipe")
        k.fill(c, cx + 2, 12, z, cx + 2, 13, z, "minecraft:cyan_terracotta")
    chest(c, cx, 12, 7, "p19_space_solar_plant", "south")
    hang(c, cx, 6, cx, 60, 12)
    # Parabolic troughs: two each side, mirrored steel on curved ribs, orange focal line.
    for s in (-1, 1):
        for n, (off, z1, z2) in enumerate(((13, 6, 27), (13, 37, 58), (25, 9, 27), (25, 37, 55))):
            ox = cx + s * off
            for z in range(z1, z2 + 1):
                rib = (z - z1) % 7 == 0 or z == z2
                for u in range(-5, 6):
                    y = 10 + round((abs(u) / 5) ** 2 * 5)
                    y2 = 10 + round((max(0, abs(u) - 1) / 5) ** 2 * 5)
                    for v in range(y2, y + 1):
                        k.put(c, ox + u, v, z, "immersiveengineering:storage_aluminum" if not rib else ALU)
                    if rib and abs(u) <= 3:
                        k.put(c, ox + u, y2 - 1, z, STEELSCAF, keep=True)
                    if abs(u) == 5:
                        k.put(c, ox + u, y + 1, z, k.slab("minecraft:smooth_quartz_slab"))
                k.put(c, ox, 16, z, ORANGE if (z - z1) % 7 else "minecraft:orange_terracotta")
                if rib:
                    for h in range(11, 16):
                        k.put(c, ox, h, z, ALUFENCE)
            line(c, (ox, 9, z1), (ox, 9, z2), STEELSCAF)
        # Cross booms and headers tie the troughs to the drum.
        for z in (30, 34):
            for x in range(cx + s * 8, cx + s * 28, s):
                k.put(c, x, 9, z, STEELSCAF)
                k.put(c, x, 12, z, STEELSCAF)
                if x % 4 == 0:
                    k.fill(c, x, 10, z, x, 11, z, ALUFENCE)
        k.fill(c, cx + s * 8, 14, 32, cx + s * 25, 14, 32, ORANGE)
        k.fill(c, cx + s * 8, 13, 31, cx + s * 25, 13, 31, "minecraft:cyan_terracotta")
        for off in (13, 25):
            ox = cx + s * off
            for z in range(28, 37):
                k.put(c, ox, 16, z, ORANGE)
            k.fill(c, ox, 14, 32, ox, 16, 32, ORANGE)
            for z in (29, 35):
                k.fill(c, ox, 9, z, ox, 9, z, STEELSCAF)
            line(c, (ox, 9, 27), (ox, 9, 37), STEELSCAF)
    # Radiator fan at the cold end, photovoltaic roof strip, beam antenna.
    for s in (-1, 1):
        for a in range(4, 11):  # two sloped wings of finned plate
            for z in range(3, 15):
                if z != 9:
                    k.fill(c, cx + s * a, 16 + a, z, cx + s * a, 17 + a, z, IRON if z in (3, 8, 10, 14) or a == 10 else QUARTZ if z % 2 else "minecraft:cyan_concrete")
            k.put(c, cx + s * a, 16 + a, 9, STEELSCAF)
            k.put(c, cx + s * a, 17 + a, 9, STEELSCAF)
        for z in (5, 12):
            strut(c, (cx + s * 2, 16, z), (cx + s * 4, 20, z), STEELSCAF, keep=True)
    for z in (18, 21, 24, 40, 43, 46):
        k.put(c, cx, 17, z, STEEL)
        eq(c, cx, 18, z, "ad_astra:solar_panel", facing="south")
    k.fill(c, cx, 27, 32, cx, 28, 32, STEEL)
    dish(c, cx, 28, 32, 3.4, 2, QUARTZ, ORANGE, feed=False)
    k.put(c, cx, 30, 32, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    return c
