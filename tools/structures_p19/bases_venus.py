"""Laboratório Atmosférico de Vênus: dois aeróstatos amarrados sobre um campo de coletores de chuva ácida.

a: balão de pressão achatado, torre central e gôndola em trevo; casamata com guincho e sala de análise.
b: dirigível no mastro de amarração, gôndola comprida e base em cunha de blindagem térmica.
Nos dois, os tubos dos coletores correm pelo chão até a sala de análise.
"""
from structures_p19.cidade_kit import Land, Vol, grow, mix, rect, round_, smooth
from structures_p19.espaco_kit import *
from structures_p19.espaco_kit import boulder as rock
from structures_p19.bases import template

LOOT = "p12_venus_lab"
G = 1
VSAND, VSTONE, VBRICK, VCOB = "ad_astra:venus_sand", "ad_astra:venus_stone", "ad_astra:venus_stone_bricks", "ad_astra:venus_cobblestone"
VPOL, VSS, VCHI, VSSB = "ad_astra:polished_venus_stone", "ad_astra:venus_sandstone", "ad_astra:chiseled_venus_stone_bricks", "ad_astra:venus_sandstone_bricks"
VSTAIR, VSLAB = "ad_astra:venus_stone_brick_stairs", "ad_astra:venus_stone_brick_slab"
CAL, CALSLAB, CALSTAIR = "ad_astra:calorite_plating", "ad_astra:calorite_plating_slab", "ad_astra:calorite_plating_stairs"
CU, CUT, CUX, CUW = "minecraft:waxed_copper_block", "minecraft:waxed_cut_copper", "minecraft:waxed_exposed_copper", "minecraft:waxed_weathered_copper"
CUTX = "minecraft:waxed_exposed_cut_copper"
CUSTAIR, CUSLAB = "minecraft:waxed_cut_copper_stairs", "minecraft:waxed_cut_copper_slab"
CUGRATE = S("minecraft:waxed_copper_grate", waterlogged=False)
BRASS = "create:brass_block"
CREAM, OCHRE, RUSSET, SEAM = "minecraft:smooth_sandstone", "minecraft:yellow_terracotta", "minecraft:orange_terracotta", "minecraft:brown_terracotta"
SMOKE, ACID = "minecraft:gray_stained_glass", "minecraft:lime_stained_glass"
CABLE = GUARD
PIER = "minecraft:polished_deepslate"
RAIL = S("createdeco:brass_mesh_fence")
SKIN_GAS = "minecraft:white_wool"
SOILS = [VSTONE, VCOB]


def rungs(c, x, y1, y2, z, facing):
    """Escada de mão com apoio garantido atrás e corpo livre."""
    for y in range(y1, y2 + 1):
        k.put(c, x, y, z, S("minecraft:ladder", facing=facing, waterlogged=False))
        k.protect(c, (x, y, z))


class Pipes:
    """Rede de tubos de latão: guarda as células e, no fim, liga cada uma às vizinhas."""

    def __init__(self, c):
        self.c, self.cells, self.ends = c, set(), set()

    def run(self, *pts):
        for a, b_ in zip(pts, pts[1:]):
            n = max(abs(q - p) for p, q in zip(a, b_)) or 1
            for i in range(n + 1):
                self.cells.add(tuple(round(p + (q - p) * i / n) for p, q in zip(a, b_)))
        return self

    def into(self, *cells):
        """Blocos onde o tubo encosta (calha, tanque, parede)."""
        self.ends |= set(cells)
        return self

    def lay(self):
        dirs = dict(east=(1, 0, 0), west=(-1, 0, 0), up=(0, 1, 0), down=(0, -1, 0), south=(0, 0, 1), north=(0, 0, -1))
        for p in self.cells:
            near = {d: tuple(a + b_ for a, b_ in zip(p, v)) in self.cells | self.ends for d, v in dirs.items()}
            k.put(self.c, *p, st("tfmg:brass_pipe", **near))
            k.protect(self.c, p)


def tray(c, land, x1, z1, w, y, P, trunk):
    """Coletor de chuva ácida: duas abas de cerâmica inclinadas para uma calha central de vidro (x1..x1+w-1, z1..z1+6).
    O tubo sai da ponta oeste da calha, desce e segue até a linha z = trunk."""
    zc = z1 + 3
    for x in range(x1, x1 + w):
        side = x in (x1, x1 + w - 1)
        k.put(c, x, y, zc, CUTX if side else ACID), k.put(c, x, y - 1, zc, k.slab(CUSLAB, "top"))
        for j in (1, 2, 3):
            for z in (zc - j, zc + j):
                k.put(c, x, y + 1 + j // 3, z, k.slab(CUSLAB if side or j == 3 else "minecraft:smooth_quartz_slab", "top" if j == 2 else "bottom"))
                if j == 1:
                    k.put(c, x, y, z, k.slab(CUSLAB, "top"))
    for x in (x1, x1 + w - 1):
        for z, top in ((z1, y + 1), (zc, y - 1), (z1 + 6, y + 1)):
            k.fill(c, x, 0 if (x, z) not in land.h else land.top(x, z) + 1, z, x, top, z, S("minecraft:polished_deepslate_wall"))
    X = x1 - 1
    P.run((X, y, zc), (X, G + 1, zc), (X, G + 1, trunk)).into((x1, y, zc))


def gauge(c, land, x, z, h=3):
    """Pluviômetro de ácido: tubo graduado de vidro em suporte de cobre."""
    y = land.top(x, z)
    k.put(c, x, y + 1, z, CUTX)
    for i in range(h):
        k.put(c, x, y + 2 + i, z, ACID if i == 0 else "minecraft:glass")
    k.put(c, x, y + 2 + h, z, k.slab(CUSLAB))


def anemometer(c, x, y, z, arm=2):
    """Rotor de copos: eixo, quatro braços e conchas."""
    k.put(c, x, y, z, CUT)
    for d in H4:
        dx, dz = VEC[d]
        for a in range(1, arm + 1):
            k.put(c, x + dx * a, y, z + dz * a, k.slab(RIM))
        a = arm
        px, pz = VEC[CW[d]]
        k.put(c, x + dx * a + px, y, z + dz * a + pz, k.stair(CUSTAIR, d))


def anchor(c, land, x, z, top, r=1):
    """Bloco de amarração: sapata de pedra, chapa de calorita e olhal."""
    y = land.top(x, z)
    disc(c, x, y, z, r + 1, VBRICK), disc(c, x, y + 1, z, r, VPOL), k.put(c, x, y + 2, z, CAL)
    strut(c, (x, y + 3, z), top, CABLE, True)


def bag(c, hull, cx, cy, cz, rx, ry, rz):
    """Célula de gás: bolsa fechada que acompanha o envelope a um bloco dele, com diafragmas internos."""
    H = Hull(c).ball(cx, cy, cz, rx, ry, rz)
    H.cells = {p for p in H.cells if all((p[0] + a, p[1] + b_, p[2] + d) in hull.void for a, b_, d in N6)}
    for x, y, z in H.cells:
        skin = any((x + a, y + b_, z + d) not in H.cells for a, b_, d in N6)
        if skin or (y - cy) % 2 == 0:
            k.put(c, x, y, z, "minecraft:light_gray_wool" if (x - cx) % 4 == 0 and skin else SKIN_GAS)
    for x, y, z in H.cells:  # rede de tirantes sobre a bolsa
        if (x, y + 1, z) not in H.cells and y > cy and (x + z) % 2 == 0:
            k.fill(c, x, y + 1, z, x, y + 2, z, CABLE, keep=True)
    return H


def desert(c, seed, shapes, pads, hill):
    surf = mix(seed + 1, (VCOB, .74), (VSTONE, .58), (VSS, .7), VSAND)
    land = Land(c, G, seed, shapes, hill, pads, surf, VSS, VSTONE, amp=7, ease=5, clear=8)
    trim(c)
    return land


# ----------------------------------------------------------------------------- mobília e instrumentos

BULB = S("minecraft:waxed_copper_bulb", lit=True, powered=False)
CHAIR = "refurbished_furniture:birch_chair"
WEST_EAST = {"north": "north", "south": "north", "east": "east", "west": "east"}
BASE = dict(connection="single", hinge="left", shape="default", face="floor", open="false", powered="false", lit="false", waterlogged="false", open_state="full",
            tucked="false", occupied="false", light_level="0", books="4", pieces="3", horizontal="single", has_book="false", on="false", written="true",
            north="false", south="false", east="false", west="false", bottom="true", top="true", state="off", dial="radial", on_floor="true", inverted="false")
ALIAS = dict(B="refurbished_furniture:white_kitchen_cabinetry", W="refurbished_furniture:white_kitchen_drawer", G="refurbished_furniture:light_gray_kitchen_cabinetry",
             H="refurbished_furniture:light_gray_kitchen_drawer", Q=QUARTZ, M="factory_blocks:metalbox", PC="*computercraft:computer_normal", TV="refurbished_furniture:television",
             JAR="cluttered:assorted_glass_jars", VIAL="cluttered:vial_stand", BOX="cluttered:cardboard_box_open", BAG="cluttered:briefcase_blank", BOOK="cluttered:book_open",
             CRATE="immersiveengineering:crate", PRN="*computercraft:printer", BREW="minecraft:brewing_stand", AIR=AIR)


def item(c, x, y, z, f, spec, **props):
    """Pilha de blocos "a|b|c" virada para f. Asterisco marca máquina de verdade (eq, vazia e desligada)."""
    for i, name in enumerate(spec.split("|")):
        name = ALIAS.get(name, name)
        real, name = name.startswith("*"), name.lstrip("*")
        known = states()[name]
        q = {a: v for a, v in BASE.items() if a in known and v in known[a]}
        if name.startswith("computercraft:monitor"):
            q.update(orientation="north", state="none")
        if "facing" in known:
            q["facing"] = f if f in known["facing"] else WEST_EAST[f]
        if name.endswith("wardrobe"):
            q["connection"] = "bottom" if i == 0 else "top"
        q.update({a: v for a, v in props.items() if a in known})
        if real:
            eq(c, x, y + i, z, name, **q)
            c.machines = getattr(c, "machines", 0) + 1
        else:
            k.put(c, x, y + i, z, (name, {a: str(v).lower() for a, v in q.items()}))


def room_cells(c, x1, z1, x2, z2, y):
    return {(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if k.is_air(c, x, y, z) and k.is_air(c, x, y + 1, z) and not k.is_air(c, x, y - 1, z)}


def fit(c, cells, y, side, specs, start=0):
    """Encosta specs, em ordem, nas células do cômodo que têm parede em side. None deixa um vão."""
    dx, dz = VEC[side]
    line_ = sorted(p for p in cells if (p[0] + dx, p[1] + dz) not in cells and not k.is_air(c, p[0] + dx, y, p[1] + dz))
    for (x, z), spec in zip(line_[start:], specs):
        if spec and (x, y, z) not in k.protected(c) and k.is_air(c, x, y, z):
            item(c, x, y, z, OPP[side], spec)


def doorway(c, x, y, z, facing, block=DOOR):
    """Porta comum com uma célula livre e protegida de cada lado."""
    dx, dz = VEC[facing]
    k.door(c, x, y, z, block, facing)
    for s in (-1, 1):
        for v in (y, y + 1):
            k.put(c, x + s * dx, v, z + s * dz, AIR)
            k.protect(c, (x + s * dx, v, z + s * dz))


def screen(c, cells, y1, y2, low, high, glass=None):
    """Divisória só onde há ar: rodapé low, corpo high e, se pedido, faixa de vidro na altura dos olhos."""
    for x, z in cells:
        for y in range(y1, y2 + 1):
            k.put(c, x, y, z, low if y == y1 else glass if glass and y == y1 + 1 and (x + z) % 3 else high, keep=True)


def lamps(c, cells, y, step=3):
    """Luminária presa no teto real, em malha."""
    for x, z in cells:
        if x % step == 1 and z % step == 1 and k.is_air(c, x, y + 1, z):
            v = y + 1
            while v < c.sy - 1 and k.is_air(c, x, v + 1, z):
                v += 1
            if v >= y + 2 and v < c.sy - 1:
                k.put(c, x, v, z, CEIL)


def sconce(c, x, y, z, f):
    """Luminária de parede acesa, virada para f; só entra em célula de ar com bloco atrás."""
    dx, dz = VEC[OPP[f]]
    if k.is_air(c, x, y, z) and not k.is_air(c, x + dx, y, z + dz):
        k.put(c, x, y, z, S("ad_astra:small_white_industrial_lamp", face="wall", facing=f))


def regulator(c, x, y, z, f, gauge_, bag_cell, steps):
    """Posto de célula de gás: tubo que sai da bolsa, gabinete e mostrador."""
    dx, dz = VEC[OPP[f]]
    item(c, x, y, z, f, "M|" + gauge_)
    P = Pipes(c)
    P.run((x + dx, y, z + dz), (x + dx * steps, y, z + dz * steps)).into((x, y, z), (x + dx * (steps + 1), y, z + dz * (steps + 1)))
    P.lay()


# ----------------------------------------------------------------------------- a · balão amarrado

def balloon(c, cx, cy, cz, R, ry, gores=16):
    """Envelope achatado de gomos: devolve o casco (Hull com pele e vão) e o raio em cada (ângulo, y)."""
    def rad(t, y):
        v = 1 - (abs(y - cy) / (ry + .6)) ** 2.4
        return R * math.sqrt(max(0, v)) * (1 - .062 * (1 - abs(math.sin(gores * t / 2)) ** .7))
    H = Hull(c)
    n = math.ceil(R) + 1
    for y in range(cy - ry, cy + ry + 1):
        for a in range(-n, n + 1):
            for b_ in range(-n, n + 1):
                if math.hypot(a, b_) <= rad(math.atan2(b_, a), y) + .3:
                    H.cells.add((cx + a, y, cz + b_))

    def paint(x, y, z):
        a, b_ = x - cx, z - cz
        d, t = math.hypot(a, b_), math.atan2(b_, a) % math.tau
        g = t / math.tau * gores
        if y == cy + ry and d < 3.6:
            return CUT
        if min(g % 1, 1 - g % 1) * math.tau / gores * d < .55 and d > 4:
            return SEAM
        odd = int(g) % 2
        if y < cy - 2:
            return RUSSET if odd else "minecraft:white_terracotta"
        return OCHRE if odd else CREAM
    H.shell(paint)
    return H, rad


def inside_a(c, land, H, cx, cy, cz, F, D):
    """Casamata (análise, guincho, suporte de vida, alojamento), gôndola em trevo e postos do balão."""
    y = G + 1
    # --- casemate partitions
    screen(c, [(45, z) for z in range(39, 53)], y, 5, PANEL, WHITE), screen(c, [(x, z) for z in (44, 49) for x in range(46, 53)], y, 5, PANEL, WHITE)
    doorway(c, 45, y, 42, "east"), doorway(c, 49, y, 44, "south"), doorway(c, 49, y, 49, "south"), doorway(c, 45, y, 50, "east")
    # Analysis room: the acid main feeds a tank, an overhead manifold and one graduated column per collector.
    lab = room_cells(c, 37, 39, 44, 52, y)
    P = Pipes(c)
    P.run((38, 5, 45), (38, 5, 39), (41, 5, 39)).into((38, 5, 46))
    for i, x in enumerate((38, 39, 40, 41)):
        k.put(c, x, y, 39, CUTX)
        for v in (3, 4):
            k.put(c, x, v, 39, ACID if v == 3 or i % 2 == 0 else "minecraft:glass")
        P.into((x, 4, 39))
    P.lay()
    for z, m in ((39, CU), (40, CUX), (41, CUW)):  # corrosion series, from new copper to eaten copper
        item(c, 44, y, z, "west", "B"), k.put(c, 44, y + 1, z, m)
    item(c, 43, y, 39, "south", "B"), k.put(c, 43, y + 1, 39, "minecraft:waxed_oxidized_copper")
    for x in range(37, 40):  # tiled gutter under the tank and the manifold
        for z in range(44, 48):
            k.put(c, x, G, z, "minecraft:lime_terracotta")
    for z in range(39, 44):
        k.put(c, 38, G, z, "minecraft:lime_terracotta")
    for x in range(39, 42):
        k.put(c, x, G, 39, "minecraft:lime_terracotta")
    for (x, z), t in {(40, 43): "B|BREW", (41, 43): "B|VIAL", (42, 43): "B|BOOK", (40, 44): "B|JAR", (41, 44): "B|PC", (42, 44): "B|VIAL"}.items():
        item(c, x, y, z, "north" if z == 43 else "south", t)
    item(c, 41, y, 42, "south", CHAIR), item(c, 41, y, 45, "north", CHAIR)
    item(c, 40, y, 47, "north", "*mekanism:electric_pump"), item(c, 41, y, 47, "north", "refurbished_furniture:white_kitchen_sink")
    for z, t in ((44, "*mekanism:chemical_oxidizer"), (45, "*mekanism:chemical_infuser"), (46, "B|PRN"), (47, "B|TV"), (48, "mcwfurnitures:birch_drawer|JAR")):
        item(c, 44, y, z, "west", t)
    lamps(c, lab, y)
    for cells, state in ((lab, QUARTZ), (room_cells(c, 46, 39, 52, 43, y), PIER), (room_cells(c, 46, 45, 52, 48, y), PLATE), (room_cells(c, 46, 50, 52, 52, y), "minecraft:birch_planks")):
        for x, z in cells:
            if k.get(c, x, G, z) == VPOL:
                k.put(c, x, G, z, state)
    # Winch control: motor, gearbox and shaft that rise to the drum on the roof.
    hoist = room_cells(c, 46, 39, 52, 43, y)
    item(c, 48, y, 40, "south", "*create:gearbox", axis="x"), item(c, 47, y, 40, "east", "*tfmg:electric_motor"), item(c, 46, y, 40, "south", "*immersiveengineering:capacitor_lv")
    for v in (3, 4, 5):
        k.put(c, 48, v, 40, S("create:large_cogwheel" if v == 3 else "create:shaft", axis="y", waterlogged=False))
    k.fill(c, 46, y, 39, 49, y, 39, "factory_blocks:hazard"), item(c, 49, y, 40, "south", "*create:stressometer")
    fit(c, hoist, y, "east", ["M|*create:factory_gauge", "B|TV", "M|simulated:throttle_lever", "B|PC", "CRATE|CRATE"])
    item(c, 51, y, 41, "east", CHAIR)
    lamps(c, hoist, y)
    # Life support.
    air = room_cells(c, 46, 45, 52, 48, y)
    fit(c, air, y, "west", ["*mekanism:basic_chemical_tank", "*mekanism:electrolytic_separator", "*ad_astra:water_pump", "*mekanism:basic_fluid_tank"])
    fit(c, air, y, "east", ["*ad_astra:oxygen_distributor", "*ad_astra:oxygen_loader", "*ad_astra:energizer", "factory_blocks:circuit|factory_blocks:vent"])
    for x in range(46, 53):
        k.put(c, x, 5, 48, CUT if x % 3 == 0 else CUX, keep=True)
    lamps(c, air, y)
    # Short lodging: two bunks made up, lockers emptied, luggage by the door.
    for x in (50, 52):
        bunk(c, x, y, 51, "south", "orange", "birch")
    item(c, 51, y, 52, "north", "mcwfurnitures:birch_drawer|supplementaries:hourglass"), item(c, 48, y, 52, "north", "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe")
    item(c, 47, y, 52, "north", "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe"), item(c, 46, y, 52, "north", "BAG")
    k.put(c, 47, 5, 51, CEIL), k.put(c, 51, 5, 50, CEIL)
    # --- gondola: bulkheads at the four necks
    f = F + 1
    for dx, dz, face in ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north")):
        x, z = cx + 7 * dx, cz + 7 * dz
        screen(c, [(x + dz * w, z + dx * w) for w in range(-4, 5)], f, f + 2, PANEL, CUT, "minecraft:glass_pane")
        doorway(c, x, f, z, face)
    for x, z in ((cx + a, cz - 14 + b_) for a in range(-3, 4) for b_ in range(0, 3)):  # full wall by the chest
        if not k.is_air(c, x, f, z) and k.get(c, x, f, z) != "minecraft:chest":
            k.fill(c, x, f, z, x, f + 2, z, CU)
    # North, spectrometry: beam from the laser through the vials to the detector.
    for z, a, b_ in ((14, "B|*simulated:laser_sensor", "B|TV"), (15, "B|VIAL", "B|PC"), (16, "B|VIAL", "B|PRN"), (17, "B|*simulated:optical_sensor", "*mekanism:chemical_crystallizer")):
        item(c, cx - 2, f, z, "east", a), item(c, cx + 2, f, z, "west", b_)
    k.put(c, cx - 2, f + 1, 14, S("simulated:laser_sensor", facing="south", target="floor", powered=False)), k.put(c, cx - 2, f + 1, 17, S("simulated:optical_sensor", facing="north", target="floor", powered=False))
    item(c, cx + 1, f, 15, "east", CHAIR)
    # East, meteorology, with the door to the veranda and the probes.
    for x, a, b_ in ((cx + 8, "B|*create_submarine:barometer", "B|*ad_astra:radio"), (cx + 9, "B|TV", "B|supplementaries:globe_sepia"), (cx + 10, "B|PC", "minecraft:cartography_table"),
                     (cx + 11, "*modular_machinery_reborn:weather_sensor", "B|BOOK"), (cx + 12, "B|*simulated:altitude_sensor", "*mekanism:basic_energy_cube")):
        item(c, x, f, cz - 2, "south", a), item(c, x, f, cz + 2, "north", b_)
    item(c, cx + 10, f, cz - 1, "north", CHAIR)
    # West, pantry: clean counter on one side, bench table on the other.
    for x, a in ((cx - 8, "refurbished_furniture:light_fridge|refurbished_furniture:light_freezer"), (cx - 9, "W|JAR"), (cx - 10, "refurbished_furniture:white_kitchen_sink"), (cx - 11, "refurbished_furniture:light_stove"), (cx - 12, "W|refurbished_furniture:light_microwave")):
        item(c, x, f, cz - 2, "south", a)
    for x, a in ((cx - 8, "create:orange_seat"), (cx - 9, "refurbished_furniture:birch_table|handcrafted:white_crockery_combo"), (cx - 10, "create:orange_seat"), (cx - 11, "BOX|BOX"), (cx - 12, "supplementaries:sack")):
        item(c, x, f, cz + 2, "north", a)
    # South, rest: two bunks, a sofa at the window, shelf.
    for x in (cx - 2, cx + 2):
        bunk(c, x, f, cz + 11, "south", "white", "birch")
        item(c, x, f, cz + 10, "east" if x < cx else "west", "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe")
        item(c, x, f, cz + 8, "east" if x < cx else "west", "mcwfurnitures:birch_bookshelf" if x < cx else "mcwfurnitures:birch_drawer|supplementaries:clock_block")
    item(c, cx, f, cz + 13, "north", "refurbished_furniture:orange_sofa")
    for a, b_, t, face in ((-3, -10, "W|JAR", "east"), (3, -10, "W|JAR", "west"), (-3, 10, "CRATE|BOX", "east"), (3, 10, "CRATE|BOX", "west"), (10, -3, "M|JAR", "south"), (10, 3, "M|BOX", "north"), (-10, -3, "W|JAR", "south"), (-10, 3, "CRATE|BOX", "north")):
        if k.is_air(c, cx + a, f, cz + b_):
            item(c, cx + a, f, cz + b_, face, t)
    for a, b_ in ((3, 0), (-3, 0), (0, -3)):
        k.put(c, cx + a, 5, cz + b_, BULB)
    # Hub: suits hung up and boxes ready beside the stair.
    for a, b_, t, d in ((5, 3, "*create:copper_backtank", "west"), (5, -3, "BOX|BOX", "west"), (-5, 3, "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe", "east"), (-5, -3, "BOX|BAG", "east"),
                        (3, 5, "CRATE", "north"), (-3, 5, "M|supplementaries:book_pile", "north"), (3, -5, "*simulated:navigation_table", "south"), (-3, -5, "M|BOOK", "south")):
        item(c, cx + a, f, cz + b_, d, t)
    for a, b_ in ((10, 0), (-10, 0), (0, 10), (0, -10), (4, 4), (-4, 4), (4, -4), (-4, -4)):
        if k.is_air(c, cx + a, f + 2, cz + b_):
            k.put(c, cx + a, f + 2, cz + b_, CEIL)
    k.put(c, cx - 1, f + 2, cz + 1, CEIL)
    # --- balloon: cell regulators, instruments on the crossing, ballast in the belly
    d = D + 1
    for a, z, face in ((8, 1, "north"), (-8, 1, "north"), (8, -1, "south"), (-8, -1, "south")):
        x = cx + a
        item(c, x, d, cz + z, face, "M|*create_submarine:barometer" if a > 0 else "M|*tfmg:voltmeter")
        P = Pipes(c)
        P.run((x, d, cz + 2 * z), (x, d, cz + 2 * z)).into((x, d, cz + z), (x, d, cz + 3 * z)), P.lay()
        k.put(c, x, d + 1, cz + 2 * z, AIR)
    for a, b_, t, face in ((3, 3, "M|*simulated:altitude_sensor", "west"), (-3, 3, "B|PC", "east"), (3, -3, "CRATE|BOX", "west"), (-3, -3, "M|TV", "east"), (0, -4, "BOX", "south")):
        item(c, cx + a, d, cz + b_, face, t)
    for a in range(-17, 18):
        for x, z in ((cx + a, cz + 1), (cx + a, cz - 1), (cx + 1, cz + a), (cx - 1, cz + a)):
            if abs(a) > 4 and abs(a) % 5 == 1 and (x, D, z) in H.void:
                k.put(c, x, D, z, BULB)
    b = cy - 7 + 1
    for a, b_, t in ((3, 5, "supplementaries:sack"), (4, 5, "supplementaries:sack"), (-4, 5, "CRATE"), (-5, 5, "CRATE|CRATE"), (5, -4, "supplementaries:sack"), (5, 0, "*mekanism:electric_pump")):
        item(c, cx + a, b, cz + b_, "north", t)
    for a, b_ in ((5, 3), (-5, 3), (5, -3), (-5, -3)):
        k.put(c, cx + a, b - 1, cz + b_, BULB)
    # Envelope lamps: shaft foot, copper trunk above the deck, and the hull at the axes and the diagonals.
    for a, b_, y_, face in ((3, 0, 17, "east"), (-3, 0, 17, "west"), (1, 3, 17, "south"), (0, -3, 17, "north"), (1, 0, 23, "east"), (-1, 0, 23, "west"), (0, 1, 23, "south")):
        sconce(c, cx + a, y_, cz + b_, face)
    for dx, dz, face in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south"), (1, 1, "west"), (-1, 1, "east"), (1, -1, "west"), (-1, -1, "east")):
        n = max(i for i in range(20) if (cx + dx * i, 18, cz + dz * i) in H.void)
        x, z = cx + dx * n, cz + dz * n
        while dx and (x + dx, 18, z) in H.void:
            x += dx
        sconce(c, x, 18, z, face)


@template("venus_atmospheric_lab_f19a", floors=[("Campo e casamata", 1, 6, 3), ("Gôndola", 8, 13, 10), ("Balão", 14, 29, 21)])
def modelo_a():
    rng = random.Random(1941)
    c = canvas(59, 30, 59)
    cx, cz, cy, R = 26, 25, 21, 19.5
    land = desert(c, 401, [(1, 1, 57, 57, 17), (-4, 30, 36, 59, 12), (26, 26, 59, 60, 14)],
                  [(cx - 15, cz - 15, cx + 15, cz + 15, G, 5), (3, 36, 36, 56, G, 2), (34, 36, 56, 55, G, 2), (42, 4, 53, 14, G, 3)],
                  lambda x, z: 8 * noise(17, x, z, 8) - 1.8)
    H, rad = balloon(c, cx, cy, cz, R, 7)
    # Load belt: copper hoop with calorite lugs at every seam.
    for y in (cy - 1, cy):
        ring_ = {(x, z) for x, v, z in H.cells if v == y}
        for x, z in grow(ring_, 1) - ring_:
            k.put(c, x, y, z, CUT if y == cy else CUX)
    # Gondola: round hub and four lobes, with a hanging veranda all around.
    F = 8
    hub = round_(cx, cz, 7)
    lobes = [(cx + 10, cz), (cx - 10, cz), (cx, cz + 10), (cx, cz - 10)]
    plan = set(hub)
    for x, z in lobes:
        plan |= round_(x, z, 4)
    walk = grow(plan, 2) - plan
    inner = {p for p in plan if all((p[0] + a, p[1] + b_) in plan for a in (-1, 0, 1) for b_ in (-1, 0, 1))}
    for x, z in walk:
        k.put(c, x, F, z, CUGRATE)
        if any((x + a, z + b_) not in walk | plan for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            k.put(c, x, F + 1, z, RAIL)
            k.put(c, x, F, z, CUT)
    for x, z in plan:
        edge = (x, z) not in inner
        k.put(c, x, F, z, CUT if edge else "ad_astra:iron_plating")
        for y in range(F + 1, F + 4):
            t = math.atan2(z - cz, x - cx)
            post = (x * 3 + z * 5) % 7 == 0 or abs(x - cx) == abs(z - cz) or round(math.hypot(x - cx, z - cz)) == 7
            k.put(c, x, y, z, AIR if not edge else "createdeco:brass_sheet_metal" if y == F + 1 or post else SMOKE)
        k.put(c, x, F + 4, z, CUT if edge else PANEL)
    for n, y, s in ((1, F - 1, CUTX), (3, F - 2, "createdeco:brass_sheet_metal")):  # keel fairing
        low = set(plan)
        for _ in range(n):
            low = {p for p in low if all((p[0] + a, p[1] + b_) in low for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        for x, z in low:
            k.put(c, x, y, z, s)
        if n == 1:
            for x, z in low:
                k.put(c, x, F + 5, z, CUTX, keep=True)
    for x, z in {p for p in plan if p not in inner}:  # roof frame up to the envelope
        if (x + z) % 3 == 0:
            for y in range(F + 5, cy):
                if (x, y, z) in H.cells:
                    break
                k.put(c, x, y, z, CABLE, keep=True)
    # Central tower: lattice, winding stair, copper trunk with ladder up to the crown.
    disc(c, cx, G, cz, 6, VBRICK), disc(c, cx, G, cz, 4.4, VPOL)
    k.fill(c, cx - 2, F - 2, cz - 2, cx + 2, F - 1, cz + 2, AIR)
    k.fill(c, cx - 2, F + 1, cz - 2, cx + 2, F + 3, cz + 2, AIR)
    for y in range(G + 1, F):
        for a in range(-3, 4):
            for b_ in range(-3, 4):
                m = max(abs(a), abs(b_))
                if m != 3:
                    continue
                x, z = cx + a, cz + b_
                if abs(a) == abs(b_):
                    k.put(c, x, y, z, CUT)
                elif y == 5 or y == F - 1:
                    k.put(c, x, y, z, STEEL)
                elif min(abs(a), abs(b_)) == (abs(y - 5) % 3) and not (b_ == 3 and y < 5):
                    k.put(c, x, y, z, GUARD)
    for a in range(-3, 4):
        for b_ in range(-3, 4):
            if max(abs(a), abs(b_)) == 3:
                k.fill(c, cx + a, F + 1, cz + b_, cx + a, F + 3, cz + b_, PANEL if abs(a) == abs(b_) else WHITE)
    for z, f in ((cz - 3, "north"), (cz + 3, "south")):
        k.door(c, cx, F + 1, z, DOOR, f)
    E, N, W = "east", "north", "west"
    steps = [(-1, 2, 2, E), (0, 2, 3, E), (1, 2, 4, E), (2, 2, 4, None), (2, 1, 5, N), (2, 0, 6, N), (2, -1, 7, N), (2, -2, 7, None), (1, -2, 8, W)]
    for a, b_, y, f in steps:
        for v in range(y + 1, y + 4):
            k.put(c, cx + a, v, cz + b_, AIR)
        k.put(c, cx + a, y, cz + b_, k.stair("minecraft:polished_deepslate_stairs", f) if f else "minecraft:polished_deepslate")
    k.fill(c, cx, F, cz - 2, cx - 2, F, cz - 2, PLATE)
    for b_ in (-1, 0, 1):
        k.put(c, cx + 1, F + 1, cz + b_, RAIL)
    k.put(c, cx + 2, F + 1, cz + 2, RAIL)
    k.fill(c, cx, G + 1, cz, cx, 28, cz, CU)
    # Balloon interior: shaft, crossed catwalks, four gas cells, crown hatch.
    D = 19
    for y in range(F + 5, D):
        for a in range(-2, 3):
            for b_ in range(-2, 3):
                if max(abs(a), abs(b_)) == 2:
                    k.put(c, cx + a, y, cz + b_, PANEL if abs(a) == abs(b_) else ALU)
                elif a or b_:
                    k.put(c, cx + a, y, cz + b_, AIR)
    disc(c, cx, D, cz, 4.4, GRATE)
    for a in range(-19, 20):
        for w in (-1, 0, 1):
            for x, z in ((cx + a, cz + w), (cx + w, cz + a)):
                if (x, D, z) in H.void:
                    k.put(c, x, D, z, GRATE)
                    if abs(w) == 1 and abs(a) > 4:
                        k.put(c, x, D + 1, z, RAIL)
    for i, (a, b_) in enumerate(((8, 8), (-8, 8), (-8, -8), (8, -8))):
        bag(c, H, cx + a, cy, cz + b_, 5.6, 6, 5.6)
    k.fill(c, cx, F + 1, cz - 1, cx, 28, cz - 1, AIR)
    rungs(c, cx, G + 1, 28, cz - 1, "north")
    k.fill(c, cx - 1, F, cz, cx - 1, F, cz, PLATE)
    rungs(c, cx, cy - 7 + 1, D, cz + 3, "south")
    disc(c, cx, 29, cz, 4, RAIL, 3.5)
    k.put(c, cx, 29, cz, BRASS)
    for s, side in ((1, "east"), (-1, "west")):  # belt balconies
        for a in range(17, 24):
            for w in range(-2, 3):
                x, z = cx + s * a, cz + w
                if (x, D, z) not in H.void:
                    k.put(c, x, D, z, CUGRATE if (x, D, z) not in H.cells else CUT)
                    if (x, D, z) not in H.cells and a > 19:
                        k.fill(c, x, D + 1, z, x, D + 3, z, AIR)
                        if abs(w) == 2 or a == 23:
                            k.put(c, x, D + 1, z, RAIL)
        doorx = next(cx + s * a for a in range(23, 10, -1) if (cx + s * a, D + 1, cz) in H.cells)
        for a in range(-3, 4):
            if (doorx + s * a, D + 1, cz) not in H.void or a >= 0:
                k.fill(c, doorx + s * a, D + 1, cz, doorx + s * a, D + 2, cz, AIR)
        k.door(c, doorx, D + 1, cz, DOOR, side)
    for s, side in ((1, "east"), (-1, "west")):  # lobe doors to the veranda
        x = cx + s * 14
        k.fill(c, x, F + 1, cz - 1, x, F + 3, cz + 1, CUT), k.door(c, x, F + 1, cz, DOOR, side)
        k.fill(c, x + s, F + 1, cz, x + s, F + 2, cz, AIR)
    # Suspension lines from the belt to the veranda, tethers from the belt to the ground.
    for i in range(12):
        t = (i + .5) * math.tau / 12
        x, z = cx + 15.5 * math.cos(t), cz + 15.5 * math.sin(t)
        x, z = min(((p[0], p[1]) for p in walk), key=lambda p: math.hypot(p[0] - x, p[1] - z))
        q = (round(cx + 18 * math.cos(t)), 17, round(cz + 18 * math.sin(t)))
        strut(c, (x, F + 1, z), q, ALUFENCE, True)
    for t, r in ((22.5, 24), (67.5, 24), (112.5, 24), (157.5, 24), (202.5, 24), (247.5, 24), (292.5, 24), (337.5, 24)):
        t = math.radians(t)
        x, z = round(cx + r * math.cos(t)), round(cz + r * math.sin(t))
        lug = (round(cx + 20.4 * math.cos(t)), cy - 2, round(cz + 20.4 * math.sin(t)))
        if x > 34 and z > 36:
            continue
        anchor(c, land, x, z, lug)
        k.fill(c, lug[0], cy - 1, lug[2], lug[0], cy, lug[2], CAL)
    # Probes hanging from the veranda.
    for x, z, dx, dz in ((cx + 17, cz, 1, 0), (cx - 17, cz, -1, 0), (cx, cz - 17, 0, -1), (cx, cz + 17, 0, 1)):
        for a in range(4):
            k.put(c, x + dx * a, F, z + dz * a, CUT if a == 3 else CUTX)
        X, Z = x + dx * 3, z + dz * 3
        k.fill(c, X, F - 2, Z, X, F - 1, Z, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, X, F - 3, Z, "minecraft:waxed_copper_bulb"), k.put(c, X, F - 4, Z, S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))
    # Casemate: venusian stone, battered skirt, slit windows; analysis room to the west, winch motor to the east.
    base = rect(36, 38, 53, 48, 2) | rect(41, 48, 53, 53, 2)
    skirt = grow(base, 1) - base
    for x, z in skirt:
        k.fill(c, x, 0, z, x, G, z, PIER)
    V = Vol(c, base, G, [5], lambda x, y, z: VSTONE if (x * 7 + y * 3 + z * 5) % 11 == 0 else VBRICK, VPOL, PIER, band=VCHI)
    T = V.top
    V.outline(G + 1, lambda s: k.stair("minecraft:polished_deepslate_stairs", OPP[s])), V.outline(T, lambda s: k.stair(CUSTAIR, OPP[s], "top"))
    for side in H4:
        for run in V.runs(side):
            n = len(run) - 1
            for i, (x, z) in enumerate(run if n > 3 else ()):
                X, Z = x + VEC[side][0], z + VEC[side][1]
                if i % 4 == 0 or i == n:
                    k.fill(c, X, G + 1, Z, X, T - 1, Z, PIER)
                elif i % 4 == 2 and side != "west":
                    k.fill(c, x, G + 3, z, x, G + 4, z, SMOKE)
    for x, z in V.edge:
        k.put(c, x, T + 1, z, k.slab(CUSLAB))
    airlock(c, 36, G + 1, 43, "west", 4, 2, 3, VSSB, VPOL, CUT, BLUE)
    k.fill(c, 37, G + 1, 43, 37, G + 2, 43, AIR)
    for x, z in ((51, 46), (51, 50)):  # roof vents
        k.fill(c, x - 1, T + 1, z - 1, x, T + 1, z, STEEL), k.fill(c, x - 1, T + 2, z - 1, x, T + 2, z, "factory_blocks:fan")
    k.fill(c, 43, T, 48, 48, T, 51, SMOKE), k.fill(c, 43, T + 1, 47, 48, T + 1, 47, k.slab(CUSLAB)), k.fill(c, 43, T + 1, 52, 48, T + 1, 52, k.slab(CUSLAB))
    k.put(c, 55, G, 41, VPOL), rungs(c, 55, G + 1, T, 41, "east"), k.fill(c, 54, G + 1, 41, 54, T, 41, PIER), k.put(c, 53, T + 1, 41, AIR)
    # Winch on the roof: drum between stone cheeks, main tether to the belt.
    for x in (42, 48):
        for i, (z1, z2) in enumerate(((39, 45), (40, 44), (41, 43))):
            k.fill(c, x, T + 1 + i, z1, x, T + 1 + i, z2, VBRICK)
        k.put(c, x, T + 2, 42, BRASS)
    for x in range(43, 48):
        for y in range(3):
            for z in range(3):
                if y != 1 or z != 1:
                    k.put(c, x, T + 1 + y, 41 + z, CAL if x in (43, 47) else CUT if (x + y) % 2 else CUX)
                else:
                    k.put(c, x, T + 2, 42, STEEL)
    k.fill(c, 49, T + 1, 41, 50, T + 2, 43, STEEL), k.put(c, 49, T + 3, 42, "factory_blocks:fan")
    t = math.radians(45)
    lug = (round(cx + 20.4 * math.cos(t)), cy - 2, round(cz + 20.4 * math.sin(t)))
    strut(c, (45, T + 3, 41), lug, STEEL, True), k.fill(c, lug[0], cy - 1, lug[2], lug[0], cy, lug[2], CAL)
    # Acid-rain collectors and the pipe that leads to the analysis room.
    P = Pipes(c)
    for x, z in ((6, 48), (15, 48), (24, 48), (6, 37)):
        tray(c, land, x, z, 7, G + 2, P, 46)
    P.run((5, G + 1, 46), (37, G + 1, 46)).into((38, G + 1, 46))
    k.fill(c, 38, G + 1, 46, 39, G + 3, 47, ACID), k.fill(c, 38, G + 4, 46, 39, G + 4, 47, CUT)
    lane = {(x, 46) for x in range(5, 35)} | {(5, z) for z in range(40, 52)}
    land.paint(lane, VPOL)
    land.path([(9, 44), (22, 44), (30, 43)], VBRICK, 1), land.path([(cx - 1, 43), (cx - 1, 29)], VBRICK, 1)
    P.lay()
    chest(c, 42, G + 1, 52, LOOT, "north"), chest(c, cx, F + 1, cz - 13, LOOT, "south")
    inside_a(c, land, H, cx, cy, cz, F, D)
    # Lift-gas store to the north-east with the inflation hose to the balloon.
    for z in (7, 11):
        bullet(c, "x", 42, 53, G + 3, z, 1.6, ALU, CUT, G, VBRICK)
    k.fill(c, 41, G + 1, 7, 41, G + 3, 11, CUT)
    strut(c, (40, G + 1, 9), (38, G + 1, 11), CUX), strut(c, (38, G + 1, 11), (37, cy - 2, 12), CUX, True)
    for x, z in ((33, 49), (34, 52), (36, 51), (17, 41)):
        if (x, z) in land.h:
            gauge(c, land, x, z)
    for x, z, r in ((55, 26, 2), (6, 8, 2), (52, 33, 1), (22, 3, 1), (3, 24, 1), (55, 20, 1)):
        rock(c, x, land.top(x, z), z, r, SOILS, rng)
    return c


# ----------------------------------------------------------------------------- b · dirigível no mastro

def inside_b(c, W, H, cy, cz, F, Dk, ax, az):
    """Cunha com corredor em T, ponte de pilotagem e laboratório na gôndola, registrador na torre e postos da quilha."""
    y = G + 1
    line_z = lambda z, a, b_: [(x, z) for x in range(a, b_ + 1) if W.get((x, z), 0) >= 6 and k.is_air(c, x, y, z)]  # noqa: E731
    line_x = lambda x, a, b_: [(x, z) for z in range(a, b_ + 1) if W.get((x, z), 0) >= 6 and k.is_air(c, x, y, z)]  # noqa: E731
    for cells in (line_z(32, 14, 46), line_z(35, 14, 46), line_x(28, 36, 42), line_x(32, 36, 42), line_x(25, 22, 31), line_x(35, 22, 31)):
        for x, z in cells:
            for v in range(y, W[x, z]):
                k.put(c, x, v, z, CUT if v == y + 3 else VSSB if v == y else CREAM, keep=True)
    for x, z, f in ((28, 38, "west"), (32, 38, "east"), (21, 32, "north"), (30, 32, "north"), (39, 32, "north")):
        doorway(c, x, y, z, f)
    k.fill(c, 29, y, 35, 31, y + 2, 35, AIR), k.fill(c, 29, y + 3, 35, 31, y + 3, 35, CUT)
    under = lambda *q: {t for t in room_cells(c, *q, y) if W.get(t, 0) >= 6}  # noqa: E731
    hall, lab, shop = under(14, 33, 46, 34) | under(29, 36, 31, 42), under(14, 36, 27, 42), under(33, 36, 46, 42)
    dorm, mess, press = under(14, 20, 24, 31), under(26, 20, 34, 31), under(36, 20, 46, 31)
    tile = lambda x, z: "minecraft:white_terracotta" if (x + z) % 2 else CUTX  # noqa: E731
    for cells, state in ((lab, QUARTZ), (shop, PIER), (dorm, "minecraft:birch_planks"), (mess, tile), (press, PLATE)):
        for x, z in cells:
            k.put(c, x, G, z, state(x, z) if callable(state) else state)
    # Acid analysis: settling tank in the middle, three neutralising cells, and the rain record as a chart of glass columns.
    wx = min(x for x, z in lab)
    P = Pipes(c)
    P.run((23, y, 39), (22, y, 39), (22, y, 37)).into((24, y, 39), (22, y, 36))
    P.lay()
    for x, z in ((22, 39), (22, 38), (22, 37), (23, 39), (25, 41), (25, 42)):
        k.put(c, x, G, z, "minecraft:lime_terracotta")
    for x in range(23, 28):
        for z in range(38, 42):
            k.put(c, x, G, z, "minecraft:lime_terracotta")
    for x in (21, 22, 23):
        k.put(c, x, y, 36, CUTX), k.put(c, x, y + 1, 36, ACID), k.put(c, x, y + 2, 36, "minecraft:glass"), k.put(c, x, y + 3, 36, CUTX)
    for i, z in enumerate(range(37, 42)):  # one column per reading, each taller than the last
        k.put(c, wx, y, z, QUARTZ)
        for v in range(3):
            k.put(c, wx, y + 1 + v, z, ACID if v <= (0, 1, 0, 1, 2)[i] else "minecraft:glass")
    for (x, z), (t, f) in {(24, 36): ("*mekanism:chemical_washer", "south"), (25, 36): ("*mekanism:chemical_dissolution_chamber", "south"), (26, 36): ("G|PC", "south"), (27, 36): ("G|TV", "south"),
                           (27, 40): ("*mekanism:electric_pump", "west"), (27, 41): ("G|VIAL", "west"), (27, 42): ("refurbished_furniture:light_gray_kitchen_sink", "west"),
                           (20, 36): ("G|BREW", "south"), (19, 36): ("G|VIAL", "south"), (18, 36): ("G|JAR", "south"), (22, 42): ("G|BOOK", "north"), (23, 42): ("G|PRN", "north")}.items():
        item(c, x, y, z, f, t)
    item(c, 26, y, 37, "north", CHAIR), item(c, 22, y, 41, "south", CHAIR)
    # Engine workshop: turbine on the stand, spare propeller on the wall, hoist over the bay.
    for x in (36, 37, 38):
        k.put(c, x, y, 40, STEELSCAF)
    item(c, 36, y + 1, 40, "west", "*tfmg:regular_engine", engine_state="single", shaft_facing="west"), item(c, 37, y + 1, 40, "west", "*create:gearbox", axis="z"), item(c, 38, y + 1, 40, "east", "*tfmg:generator")
    item(c, 37, 7, 40, "north", "*create:rope_pulley", axis="x"), k.fill(c, 37, 5, 40, 37, 6, 40, S("minecraft:chain", axis="y", waterlogged=False))
    fit(c, shop, y, "north", ["refurbished_furniture:workbench", "minecraft:smithing_table", "*create:depot", "G|JAR", "M|*create:speedometer", "CRATE|CRATE", "CRATE", "*immersiveengineering:capacitor_mv"], 1)
    item(c, 36, y + 2, 36, "south", "*create:mechanical_press")
    fit(c, shop, y, "south", ["minecraft:grindstone", "minecraft:anvil", None, "supplementaries:sack", "BOX|BOX", "G|supplementaries:book_pile"], 1)
    for a, b_ in ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)):
        k.put(c, 32, y + 3 + b_, 40 + a, ALU if a else BRASS)
    item(c, wx, y, 36, "south", "CRATE")
    # Dormitory.
    zn = min(z for x, z in dorm if x == 21)
    for x in (18, 20, 22, 24):
        if (x, zn) in dorm:
            bunk(c, x, y, zn + 1, "north", "brown" if x % 4 else "orange", "birch")
            item(c, x - 1, y, zn, "south", "mcwfurnitures:birch_drawer|another_furniture:white_lamp", base=True)
    fit(c, dorm, y, "east", [None] * 3 + ["mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe"] * 4)
    fit(c, dorm, y, "south", ["mcwfurnitures:birch_bookshelf", "BAG", None, None, None, "BOX|BOX"])
    k.fill(c, 19, y, zn + 4, 22, y, zn + 5, "minecraft:orange_carpet", keep=True)
    # Kitchen and mess.
    zn = min(z for x, z in mess if x == 30)
    for x, t in zip(range(26, 35), ("refurbished_furniture:light_fridge|refurbished_furniture:light_freezer", "H", "H|refurbished_furniture:light_microwave", "refurbished_furniture:light_stove", "H|JAR", "refurbished_furniture:light_gray_kitchen_sink", "H|refurbished_furniture:light_toaster", "H", "BOX|BOX")):
        item(c, x, y, zn, "south", t)
    for x in (28, 29, 30, 31, 32):
        item(c, x, y, zn + 4, "north", "refurbished_furniture:birch_table" + ("|handcrafted:white_crockery_combo" if x == 32 else "|supplementaries:lunch_basket" if x == 28 else ""), east=str(x < 32).lower(), west=str(x > 28).lower())
        if x % 2 == 0:
            item(c, x, y, zn + 3, "south", CHAIR, tucked="true"), item(c, x, y, zn + 5, "north", CHAIR, tucked="true")
    item(c, 26, y, 31, "north", "supplementaries:sack"), item(c, 34, y, 31, "north", "M|supplementaries:clock_block")
    # Pressure room: glazed decompression booth and the gas plant.
    zn = min(z for x, z in press if x == 39)
    for x in range(36, 40):
        for z in range(zn, zn + 4):
            if x == 39 or z == zn + 3:
                k.fill(c, x, y, z, x, y + 3, z, CUT if (x, z) == (39, zn + 3) else "minecraft:glass", keep=True)
    doorway(c, 39, y, zn + 1, "east"), item(c, 36, y, zn, "south", "create:orange_seat"), item(c, 37, y, zn, "south", "create:orange_seat")
    k.put(c, 36, y, zn + 2, "ad_astra:vent"), item(c, 36, y + 1, zn + 2, "east", "*create_submarine:copper_pressurizer")
    fit(c, press, y, "east", ["*ad_astra:oxygen_distributor", "*ad_astra:compressor", "*mekanism:electrolytic_separator", "*mekanism:rotary_condensentrator", "*mekanism:basic_chemical_tank", "*mekanism:basic_energy_cube"])
    fit(c, press, y, "west", [None] * 4 + ["M|*tfmg:voltmeter", "factory_blocks:circuit|factory_blocks:vent", "*ad_astra:water_pump"][:3])
    item(c, 42, y, 31, "north", "*create:copper_backtank"), item(c, 41, y, 31, "north", "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe")
    # Hall: boxes by the airlock, order board.
    item(c, 29, y, 42, "north", "BOX|BOX"), item(c, 31, y, 42, "north", "BOX|BAG"), item(c, min(x for x, z in hall), y, 34, "east", "CRATE")
    for cells in (hall, lab, shop, dorm, mess, press):
        lamps(c, cells, y)
    k.put(c, 26, W[26, 42] - 1, 42, CEIL), k.put(c, 43, W[43, 42] - 1, 42, CEIL)
    # --- gondola: bridge forward, lock amidships, cloud samples aft
    f = F + 1
    for x, face in ((28, "west"), (34, "east")):
        screen(c, [(x, z) for z in range(cz - 2, cz + 3)], f, f + 2, PANEL, CUT, "minecraft:glass_pane"), doorway(c, x, f, cz, face)
    item(c, 21, f, cz, "east", "simulated:steering_wheel"), item(c, 22, f, cz, "west", CHAIR)
    for x, z, t, face in ((21, cz - 1, "M|simulated:throttle_lever", "east"), (21, cz + 1, "M|*simulated:altitude_sensor", "east"), (22, cz - 2, "G|TV", "south"), (23, cz - 2, "G|PC", "south"), (24, cz - 2, "G|*create_submarine:barometer", "south"),
                          (22, cz + 2, "G|TV", "north"), (23, cz + 2, "*simulated:navigation_table", "north"), (24, cz + 2, "G|supplementaries:globe_sepia", "north"), (26, cz - 2, "G|*ad_astra:radio", "south"), (26, cz + 2, "G|BOOK", "north"),
                          (29, cz - 2, "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe", "south"), (30, cz - 2, "mcwfurnitures:birch_wardrobe|mcwfurnitures:birch_wardrobe", "south"), (32, cz - 2, "*create:copper_backtank", "south"), (33, cz - 2, "BOX|BAG", "south"),
                          (35, cz + 2, "G|VIAL", "north"), (36, cz + 2, "*ad_astra:cryo_freezer", "north"), (37, cz + 2, "G|BREW", "north"), (38, cz + 2, "G|PC", "north"), (39, cz + 2, "G|VIAL", "north"), (35, cz - 2, "G|JAR", "south"), (41, cz + 2, "BOX", "north")):
        item(c, x, f, z, face, t)
    for x in range(36, 41):  # full wall behind the chest
        k.fill(c, x, f, cz - 3, x, f + 2, cz - 3, CU)
    chest(c, 38, f, cz - 2, LOOT, "south")
    k.fill(c, 42, f, cz - 1, 42, f, cz + 1, QUARTZ), k.put(c, 42, f + 1, cz, ACID), item(c, 42, f + 1, cz - 1, "west", "VIAL"), item(c, 42, f + 1, cz + 1, "west", "VIAL")
    for x in (24, 31, 37):
        k.put(c, x, f + 2, cz, CEIL)
    # --- keel: regulator per gas cell, ballast aft, emergency bulbs in the deck
    d = Dk + 1
    for i, x in enumerate((21, 27, 33, 39)):
        zz = cz + (2 if i % 2 else -2)
        if (x, d, zz) in H.void:
            item(c, x, d, zz, "north" if i % 2 else "south", "M|" + ("*tfmg:voltmeter" if i % 2 else "*create_submarine:barometer"))
    for x in range(19, 48, 4):
        for z in (cz - 1, cz + 1):
            if (x, Dk, z) in H.void:
                k.put(c, x, Dk, z, BULB)
    for x in range(18, 49, 6):  # one lamp per side on every ring frame
        for s, face in ((1, "north"), (-1, "south")):
            zz = max(q for q in range(9) if (x, d + 2, cz + s * q) in H.void)
            sconce(c, x, d + 2, cz + s * zz, face)
    sconce(c, 11, 20, cz - 1, "south"), sconce(c, 11, 20, cz + 1, "north")
    for x, z, t in ((44, cz - 1, "supplementaries:sack"), (45, cz - 1, "supplementaries:sack"), (45, cz + 1, "CRATE"), (46, cz + 1, "*simulated:velocity_sensor")):
        if (x, d, z) in H.void:
            item(c, x, d, z, "west", t)
    # --- anemometer tower: recorder under a small hood
    for z, t in ((az - 1, "M|PC"), (az, "M|PRN"), (az + 1, "*modular_machinery_reborn:weather_sensor")):
        item(c, ax + 2, 19, z, "west", t)
    for x in (ax + 1, ax + 2):
        for z in (az - 1, az, az + 1):
            k.put(c, x, 21, z, k.slab(CUSLAB))
    k.put(c, ax, 21, az, BULB), k.put(c, 11, 21, cz, BULB)


@template("venus_atmospheric_lab_f19b", floors=[("Cunha", 1, 7, 3), ("Gôndola", 8, 13, 10), ("Quilha do dirigível", 14, 29, 20)])
def modelo_b():
    rng = random.Random(1942)
    c = canvas(59, 30, 59)
    cy, cz, X0, X1, R = 21, 20, 12, 57, 7.6
    # Wedge height field: rises from north to south, hipped at both ends, sheer to the south.
    wx1, wx2, wz1, wz2 = 13, 47, 9, 43

    def wedge(x, z):
        if not (wz1 <= z <= wz2):
            return 0
        half = (wx2 - wx1) / 2 * (.42 + .58 * smooth((z - wz1) / 22))
        e = half - abs(x - (wx1 + wx2) / 2)
        if e < 0:
            return 0
        return min(G + 1 + (z - wz1) * 6.4 / 25, G + 1.4 + e * 1.3, 8)
    land = desert(c, 433, [(1, 1, 57, 57, 17), (0, 28, 40, 58, 14), (24, 2, 58, 34, 14)],
                  [(8, 8, 50, 46, G, 5), (1, 14, 12, 26, G, 4), (1, 36, 12, 57, G, 2), (4, 44, 52, 57, G, 2), (46, 38, 56, 50, G, 3)],
                  lambda x, z: 8 * noise(23, x, z, 8) - 1.8)
    W = {(x, z): round(wedge(x, z)) for x in range(59) for z in range(59) if wedge(x, z) > 0}
    for (x, z), h in W.items():
        rim = any((x + a, z + b_) not in W for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        rib = (x - 30) % 6 == 0
        for y in range(G, h):
            hollow = h >= 6 and not rim and all(W.get((x + a, z + b_), 0) >= 6 for a in (-1, 0, 1) for b_ in (-1, 0, 1)) and G < y < h
            k.put(c, x, y, z, AIR if hollow else VPOL if y == G else VSSB if rib and rim else VBRICK)
        flat = h == 8
        north = W.get((x, z - 1), 0)
        if flat:
            s = VPOL if (x + z) % 2 else VBRICK
        elif rim:
            s = CUT
        elif rib:
            s = PIER
        elif north < h:
            s = k.stair(CALSTAIR, "south")
        else:
            s = CAL
        k.put(c, x, h, z, s)
    south = sorted(x for x, z in W if z == wz2)
    for x in south:  # sheer facade: copper cornice, piers and slit windows
        k.put(c, x, 8, wz2 + 1, k.stair(CUSTAIR, "north", "top")), k.put(c, x, 9, wz2, k.slab(CUSLAB))
        if (x - 30) % 6 == 0:
            k.fill(c, x, G + 1, wz2 + 1, x, 7, wz2 + 1, PIER), k.fill(c, x, G + 1, wz2 + 2, x, G + 3, wz2 + 2, PIER)
            k.put(c, x, G + 4, wz2 + 2, k.stair("minecraft:polished_deepslate_stairs", "north"))
        elif (x - 30) % 6 in (2, 3, 4) and south[0] + 2 < x < south[-1] - 2:
            k.fill(c, x, G + 3, wz2, x, G + 4, wz2, SMOKE), k.put(c, x, G + 2, wz2 + 1, k.stair(VSTAIR, "north", "top")), k.put(c, x, G + 5, wz2 + 1, k.slab(CUSLAB, "top"))
    return_edge = [(x, z) for (x, z), h in W.items() if h == 8 and any(W.get((x + a, z + b_), 0) < 8 for a, b_ in ((1, 0), (-1, 0), (0, -1), (0, 1)))]
    for x, z in return_edge:
        k.put(c, x, 9, z, RAIL)

    # Envelope: long hull with ring frames, cream back, ochre flank, russet belly, copper nose.
    def rad(x):
        if x < X0 + 11:
            return R * math.sqrt(max(0, 1 - ((X0 + 11.4 - x) / 11.6) ** 2))
        if x > 33:
            t = (x - 33) / (X1 - 33)
            return R * (1 - .8 * t ** 1.9)
        return R
    H = Hull(c)
    for x in range(X0, X1 + 1):
        r = rad(x)
        for a in range(-9, 10):
            for b_ in range(-9, 10):
                if math.hypot(a, b_) <= r + .3:
                    H.cells.add((x, cy + a, cz + b_))
    frames = set(range(18, 56, 6))

    def paint(x, y, z):
        if x < X0 + 4:
            return CUT if (x + y + z) % 3 else CUX
        if x in frames:
            return SEAM
        a = math.degrees(math.atan2(y - cy, abs(z - cz) + .01))
        return CREAM if a > 28 else OCHRE if a > -28 else RUSSET
    H.shell(paint)
    for x in range(X0 + 5, 52):  # copper keel strake and side battens
        ys = [y for (X, y, z) in H.skin if X == x and z == cz]
        k.put(c, x, max(ys), cz, CUT)
    # Tail fins in a cross, with rudders of brass.
    for x in range(44, 59):
        reach = 8 if x >= 50 else 3 + (x - 44)
        for q in range(1, reach + 1):
            st_ = CUT if q == reach or x in (44, 58) else BRASS if x == 55 else OCHRE if x < 55 else CREAM
            for p in ((x, cy + q, cz), (x, cy - q, cz), (x, cy, cz + q), (x, cy, cz - q)):
                if p not in H.cells and p[1] <= 29:
                    k.put(c, *p, st_)
    # Mooring mast: tapering lattice, cone head and boarding sleeve.
    mx = 6
    disc(c, mx, G, cz, 5, VBRICK), disc(c, mx, G + 1, cz, 4, VPOL)
    lattice(c, mx, cz, G + 2, 17, 3, 2, STEELSCAF, GUARD, 5, tight=True)
    disc(c, mx, 17, cz, 3.6, CUGRATE), disc(c, mx, 18, cz, 3.6, RAIL, 3)
    k.fill(c, mx, G + 2, cz, mx, 26, cz, CU)
    for y in range(18, 27):
        r = 1.5 if y > 22 else 0
        if y in (22, 23):
            disc(c, mx, y, cz, 2.2 if y == 22 else 1.5, CUT)
    k.fill(c, mx, 24, cz, mx, 25, cz, CUT), k.fill(c, mx, 26, cz, mx, 28, cz, S("minecraft:polished_deepslate_wall")), k.put(c, mx, 29, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    rungs(c, mx - 1, G + 2, 17, cz, "west")
    for y in range(G + 2, 17):
        k.put(c, mx - 2, y, cz, AIR)
    for a in (-2, -1):  # landing holes
        k.put(c, mx + a, G + 1, cz, VPOL)
    for x in range(8, 15):  # sleeve
        for z in range(cz - 2, cz + 3):
            for y in range(17, 22):
                shell = abs(z - cz) == 2 or y in (17, 21)
                if (x, y, z) in H.cells and (x, y, z) not in H.skin and not (y == 17):
                    continue
                if shell:
                    if abs(z - cz) == 2 and y in (17, 21):
                        continue
                    k.put(c, x, y, z, CUT if x in (8, 11, 14) else CUX if y in (17, 21) else SMOKE if y == 19 else CUX)
                else:
                    k.put(c, x, y, z, AIR)
    k.fill(c, 8, 18, cz - 1, 8, 20, cz + 1, CUT), k.door(c, 8, 18, cz, DOOR, "east")
    # Keel corridor and gas cells.
    Dk = 15
    for x, y, z in sorted(H.void):
        if y == (17 if x < 17 else Dk) and x < 50:
            k.put(c, x, y, z, GRATE if abs(z - cz) <= 1 else ALU)
    for i, y in ((17, 17), (18, 16)):
        for z in (cz - 1, cz, cz + 1):
            k.put(c, i, y, z, k.stair("minecraft:polished_deepslate_stairs", "west"))
    for i, x in enumerate((21, 27, 33, 39)):
        bag(c, H, x, cy + 2, cz, 2.6, 6, 6.5)
    # Long gondola slung under the keel.
    F = 8
    gx1, gx2 = 19, 43
    plan = {(x, z) for x in range(gx1, gx2 + 1) for z in range(cz - 4, cz + 5)
            if max(0, gx1 + 3 - x, x - (gx2 - 3)) ** 2 * 1.6 + (z - cz) ** 2 <= 13 + 2.4}
    edge = {p for p in plan if any((p[0] + a, p[1] + b_) not in plan for a in (-1, 0, 1) for b_ in (-1, 0, 1))}
    for x, z in plan:
        e = (x, z) in edge
        post = (x - gx1) % 4 == 0
        k.put(c, x, F, z, CUT if e else PLATE)
        for y in range(F + 1, F + 4):
            k.put(c, x, y, z, AIR if not e else "createdeco:brass_sheet_metal" if y == F + 1 or post else SMOKE)
        k.put(c, x, F + 4, z, CUT if e else PANEL)
        for y in range(F + 5, cy):
            if (x, y, z) in H.cells:
                break
            if e and (x - gx1) % 2 == 0 or not e:
                k.put(c, x, y, z, CUTX if not e else CABLE)
        if not e:
            k.put(c, x, F - 1, z, CUTX)
    # Engine nacelles on outriggers, one per side.
    for s in (-1, 1):
        z, y = cz + s * 9, 14
        for x in range(33, 41):
            for a in (-1, 0, 1):
                for b_ in (-1, 0, 1):
                    if abs(a) + abs(b_) < 2 and (33 < x < 40 or a == b_ == 0):
                        k.put(c, x, y + a, z + b_, CUT if x in (34, 39) else "createdeco:brass_sheet_metal")
        for a in (-2, -1, 1, 2):
            k.put(c, 41, y + a, z + a, ALU), k.put(c, 41, y - a, z + a, ALU)
        k.put(c, 41, y, z, BRASS)
        for x in (35, 38):
            strut(c, (x, y, z - s), (x, y + 3, cz + s * 5), STEEL, True)
    # Bridge from the wedge terrace to the gondola.
    zt = min(z for (x, z), h in W.items() if h == 8 and x == 31)
    for z in range(cz + 4, zt + 1):
        for a in range(-2, 3):
            k.put(c, 31 + a, F, z, CUGRATE if abs(a) < 2 else CUT)
            k.fill(c, 31 + a, F + 1, z, 31 + a, F + 3, z, AIR)
            if abs(a) == 2:
                k.put(c, 31 + a, F + 1, z, RAIL)
    zd = max(z for x, z in plan if x == 31)
    k.fill(c, 30, F + 1, zd, 32, F + 3, zd, CUT), k.door(c, 31, F + 1, zd, DOOR, "north")
    k.fill(c, 31, F + 1, zd + 1, 31, F + 2, zd + 1, AIR)
    for a in (-2, 2):
        for z in range(zd + 3, zt, 5):
            for y in range(F - 1, G, -1):
                if not k.is_air(c, 31 + a, y, z):
                    break
                k.put(c, 31 + a, y, z, STEELSCAF)
    # Ladder from the gondola to the keel corridor.
    k.fill(c, 41, F + 1, cz, 41, Dk + 1, cz, CU)
    k.fill(c, 40, F + 4, cz, 40, Dk, cz, AIR)
    rungs(c, 40, F + 1, Dk, cz, "west")
    # Handling lines.
    for x, z, y in ((18, cz + 9, 17), (18, cz - 13, 17), (30, cz - 14, 17), (42, cz - 14, 17), (53, cz - 9, 18), (54, cz + 10, 18)):
        s = 1 if z > cz else -1
        zz = next(q for q in range(9, 0, -1) if (x, y, cz + s * q) in H.cells)
        if (x, z) in W:
            continue
        anchor(c, land, x, z, (x, y, cz + s * (zz + 1)))
    # Terrace stair and main airlock on the south face.
    airlock(c, 30, G + 1, wz2, "south", 4, 2, 3, VSSB, VPOL, CUT, BLUE)
    k.fill(c, 30, G + 1, wz2 - 1, 30, G + 2, wz2 - 1, AIR)
    k.fill(c, 43, G + 1, 40, 43, 8, 40, CU, keep=True), k.put(c, 43, 8, 40, CU)
    k.fill(c, 42, G + 1, 40, 42, 8, 40, AIR), rungs(c, 42, G + 1, 8, 40, "west")
    k.fill(c, 41, G + 1, 40, 41, 4, 40, AIR)
    # Anemometer tower.
    ax, az = 52, 46
    disc(c, ax, G, az, 5, VBRICK), lattice(c, ax, az, G + 1, 17, 3, 2, STEELSCAF, GUARD, 5, tight=True)
    disc(c, ax, 18, az, 3.4, CUGRATE), disc(c, ax, 19, az, 3.4, RAIL, 2.9)
    k.fill(c, ax, G + 1, az, ax, 26, az, CU), rungs(c, ax - 1, G + 1, 18, az, "west")
    anemometer(c, ax, 27, az, 3), anemometer(c, ax, 23, az, 2)
    for y, d in ((14, "west"), (10, "south")):
        dx, dz = VEC[d]
        for a in range(3, 6):
            k.put(c, ax + dx * a, y, az + dz * a, CUT)
        k.put(c, ax + dx * 5, y + 1, az + dz * 5, S("supplementaries:wind_vane", wind_strength=0, waterlogged=False)), k.put(c, ax + dx * 5, y - 1, az + dz * 5, S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))
    # Collectors and pipe to the analysis room.
    P = Pipes(c)
    for x, z in ((5, 49), (14, 49), (22, 50), (4, 37)):
        tray(c, land, x, z, 7 if x < 22 else 6, G + 2, P, 47)
    P.run((3, G + 1, 47), (25, G + 1, 47), (25, G + 1, 41)).into((25, G + 1, 40))
    k.fill(c, 24, G + 1, 39, 26, G + 3, 40, ACID), k.fill(c, 24, G + 4, 39, 26, G + 4, 40, CUT)
    land.paint({(x, 47) for x in range(3, 26)} | {(3, z) for z in range(40, 47)}, VPOL)
    land.path([(9, 45), (22, 45)], VBRICK, 1), land.path([(24, 48), (30, 49)], VBRICK, 1)
    P.lay()
    chest(c, 20, G + 1, 42, LOOT, "north")
    inside_b(c, W, H, cy, cz, F, Dk, ax, az)
    # Terrace: radiator fins and ventilation; lift-gas tank and hose to the north-east.
    for x in (20, 22, 24, 26):
        k.fill(c, x, 9, 37, x, 11, 41, CUTX), k.fill(c, x, 12, 37, x, 12, 41, k.slab(CUSLAB))
    k.fill(c, 19, 9, 36, 27, 9, 36, STEEL), k.fill(c, 36, 9, 38, 38, 10, 40, STEEL), k.fill(c, 36, 11, 38, 38, 11, 40, "factory_blocks:fan")
    bullet(c, "x", 43, 54, G + 3, 6, 2, ALU, CUT, G, PIER)
    strut(c, (48, G + 1, 9), (48, G + 1, 12), CUX), strut(c, (48, G + 1, 12), (48, cy - 5, cz - 3), CUX, True)
    for x, z in ((36, 50), (39, 52), (42, 50), (45, 53), (48, 54)):
        gauge(c, land, x, z)
    for x, z, r in ((22, 5, 2), (6, 6, 2), (54, 34, 1), (3, 32, 1), (24, 4, 1)):
        rock(c, x, land.top(x, z), z, r, SOILS, rng)
    return c
