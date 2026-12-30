"""Mineração de nódulos no leito: coletor sobre esteiras, tremonha, elevador de canecas, silo, tubo de içamento e habitat de esferas."""
from structures_p19.mar_comum import *

SLUG = "p19_sea_nodule_mine"
G = 4                       # leito
F = 11                      # convés seco do habitat
ORANGE = "immersiveengineering:sheetmetal_colored_orange"
WHITE = "minecraft:white_concrete"
SLATE, GLASS = "minecraft:polished_deepslate", "minecraft:light_blue_stained_glass"
SCAF = S("immersiveengineering:steel_scaffolding_standard", waterlogged=False)
PIPE = "factory_blocks:large_pipes"
NOD = S("minecraft:blackstone_slab", type="bottom", waterlogged=True)
A, B, C = (44, 16, 7), (28, 14, 5), (45, 31, 5)      # esferas: centro x, z e raio
CY = 14
SILO = (46, 48, 6)
LOOT = {SLUG: table((3, [("raw_copper", 4), ("raw_iron", 3), ("create:raw_zinc", 3), ("bread", 3), ("dried_kelp", 3)]),
                    (1, [("create:copper_backtank", 1), ("create:copper_diving_helmet", 1), ("create:copper_diving_boots", 1), ("lantern", 2)])),
        SLUG + "_lab": table((3, [("raw_copper", 4), ("raw_iron", 4), ("glass_bottle", 3), ("create:raw_zinc", 4)]),
                             (1, [("create:electron_tube", 3), ("create:precision_mechanism", 1), ("prismarine_crystals", 4)]))}


def sphere(cx, cy, cz, r):
    return lambda x, y, z: (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= (r + .4) ** 2


@natural(SLUG, title="Mina de nódulos", category="indústria", function="coleta e içamento de nódulos polimetálicos", era=5,
         organization="Abyssal Research", biomes=DEEP + TRENCH, placement=place("seabed", G, 56, 2, 92), loot=LOOT,
         floors=[("Poço e vestiário", 11, 15, 14), ("Controle", 16, 21, 18)],
         manual=["Entre por baixo da esfera maior, pelo poço sob as pernas. As três esferas são secas e ligadas por túneis.",
                 "O fluxo vai do coletor à tremonha pela mangueira, sobe pelo elevador de canecas até o silo e segue para o tubo de içamento.",
                 "Coletor, elevador e bombas são cenário parado. Para produzir, monte sua própria linha no lugar deles.",
                 "Não quebre vidro nem chapa das esferas: a água entra."],
         recovery="Leve bombas, compressor, difusor, computador e sonar com chave ou picareta de ferro. O silo guarda minério de níquel no meio dos nódulos.", validation="visual")
def nodule_mine():
    """Fluxo legível no chão: faixa colhida, coletor, tremonha, elevador inclinado, silo, tubo vertical."""
    c = canvas(66, 48, 58)
    rng = random.Random(1905)
    habitat(c, rng)
    silo(c, rng)
    elevator(c, rng)
    riser(c)
    field = lanes(c, rng)
    collector(c, 13, 17)
    hose(c)
    yard(c, rng)
    apron(c, G, 1905, 7, 1, ("minecraft:clay", "minecraft:gravel", "minecraft:gravel", "minecraft:light_gray_concrete_powder"), "minecraft:stone",
          foot=footprint(c, G, G + 3) | field, spots={(A[0] + a, A[1] + e) for a in range(-9, 10) for e in range(-9, 10)} | {(x, 1) for x in range(38, 48)} | {(x, z) for x in range(40, 47) for z in range(0, 9)})
    k.weather(c, rng, .08, vegetation=False, roof_holes=False, glass_loss=0, debris=False, lights_off=0, cobwebs=False)
    rehang(c)
    k.finish(c)
    reef(c, rng, (0, 0, 0, 65, G + 2, 57), .12, CORALS_DEAD, kelp_p=0, pickle_p=.02, fan_p=.01, grass_p=0, coralize_p=0, lichen_p=.03)
    soak(c)
    seal_report(c, SLUG)
    c.finished = True
    return c


# ----------------------------------------------------------------------------- habitat

def habitat(c, rng):
    """Três esferas de pressão sobre tripés, ligadas por túneis de vidro. Poço de mergulho sob a maior."""
    balls = [sphere(x, CY, z, r) for x, z, r in (A, B, C)]

    def tube(x, y, z):
        if 31 <= x <= 39 and abs(z - 15) <= 2 and F <= y <= F + 4:
            return abs(z - 15) + abs(y - F - 2) < 4
        return 21 <= z <= 28 and abs(x - 44) <= 2 and F <= y <= F + 4 and abs(x - 44) + abs(y - F - 2) < 4
    pred = lambda x, y, z: any(b_(x, y, z) for b_ in balls) or tube(x, y, z)

    def plate(x, y, z):
        i = next((n for n, b_ in enumerate(balls) if b_(x, y, z)), None)
        if i is None:
            return STEEL if y in (F, F + 4) else GLASS if (x + z) % 4 else YELLOW
        cx, cz, r = (A, B, C)[i]
        a = math.degrees(math.atan2(z - cz, x - cx)) % 45
        if y == CY:
            return ORANGE
        if min(a, 45 - a) * math.pi / 180 * math.hypot(x - cx, z - cz) < .55 or y >= CY + r:
            return STEEL
        if i == 0 and z < cz - 3 and CY + 2 <= y <= CY + 5 or i and CY + 1 <= y <= CY + 2:
            return GLASS
        return WHITE if y > CY else "minecraft:light_gray_concrete"
    core = skin(c, (20, 5, 7, 53, 23, 38), pred, plate)
    below(c, core, F, SLATE)
    level(c, core, F, lambda x, z: "minecraft:polished_andesite" if (x + z) % 5 else "immersiveengineering:concrete_tile")
    ax, az, ar = A
    level(c, core, F + 5, lambda x, z: "minecraft:dark_oak_planks" if math.hypot(x - ax, z - az) <= 7.5 else None,
          {(x, z) for x in range(66) for z in range(58) if math.hypot(x - ax, z - az) > 7.5} | {(ax - 3, z) for z in range(az - 1, az + 3)})
    for x in range(ax - 2, ax + 3):  # poço
        for z in range(az - 2, az + 3):
            rim = max(abs(x - ax), abs(z - az)) == 2
            if rim:
                k.fill(c, x, F - 4, z, x, F - 1, z, STEEL)
                k.put(c, x, F, z, "minecraft:yellow_concrete" if (x + z) % 2 else "minecraft:black_concrete")
            else:
                k.fill(c, x, G + 1, z, x, F, z, WATER)
    k.fill(c, ax, F - 6, az + 1, ax, F, az + 1, S("minecraft:ladder", facing="north", waterlogged=True))
    for cx, cz, r in (A, B, C):  # tripés com sapata
        n = 6 if r == 7 else 4
        for i in range(n):
            t = math.tau * i / n + math.pi / n
            d = r - .6
            top = CY - round(math.sqrt(max(0, r * r - d * d))) + 1
            x1, z1 = cx + d * math.cos(t), cz + d * math.sin(t)
            x2, z2 = cx + (r + 1.8) * math.cos(t), cz + (r + 1.8) * math.sin(t)
            line(c, (round(x1), top + 1, round(z1)), (round(x2), G + 1, round(z2)), STEEL, keep=True)
            for a in (-1, 0, 1):
                for e in (-1, 0, 1):
                    if abs(a) + abs(e) < 2:
                        k.put(c, round(x2) + a, G, round(z2) + e, SLATE)
        k.put(c, cx, CY + r + 1, cz, "minecraft:red_concrete")
        k.put(c, cx, CY + r + 2, cz, LANT)
    y = F + 1
    # Portas entre esferas
    for x, z, ax_ in ((38, 15, "x"), (32, 15, "x"), (44, 22, "z"), (44, 27, "z")):
        for a in range(-2, 3):
            for v in range(F, F + 5):
                p = (x, v, z + a) if ax_ == "x" else (x + a, v, z)
                if p in core or not k.is_air(c, *p):
                    k.put(c, *p, STEEL)
        k.door(c, x, y, z, "mcwdoors:metal_reinforced_door", "west" if ax_ == "x" else "south")
    # Vestiário e compressor em volta do poço
    flight(c, ax - 3, y, az + 2, "north", 5, "minecraft:polished_deepslate_stairs", support=STEEL)
    for z in (az - 1, az, az + 1):
        eq(c, ax + 5, y, z, "create:copper_backtank", facing="west")
    for x in (ax + 1, ax + 2):
        k.put(c, x, y, az - 5, S("mcwfurnitures:dark_oak_wardrobe", facing="south", hinge="left", connection="bottom"))
        k.put(c, x, y + 1, az - 5, S("mcwfurnitures:dark_oak_wardrobe", facing="south", hinge="left", connection="top"))
    eq(c, ax, y, az - 5, "pneumaticcraft:air_compressor", facing="south")
    eq(c, ax - 1, y, az - 5, "create_submarine:oxygene_diffuser")
    eq(c, ax - 2, y, az - 5, "create_submarine:iron_pressurizer")
    chest(c, ax + 4, y, az + 3, SLUG, "west")
    k.put(c, ax + 3, y, az + 4, k.stair("minecraft:dark_oak_stairs", "south"))
    # Controle no andar de cima, voltado para o campo
    u = F + 6
    for x in range(ax - 3, ax + 4):
        k.put(c, x, u, az - 5, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:metalbox")
    for x, s_ in ((ax - 2, S("refurbished_furniture:television", facing="south", powered=False)), (ax, S("refurbished_furniture:computer", facing="south", powered=False)),
                  (ax + 2, S("refurbished_furniture:television", facing="south", powered=False))):
        k.put(c, x, u + 1, az - 5, s_)
    eq(c, ax + 1, u + 1, az - 5, "computercraft:computer_normal", facing="south")
    eq(c, ax - 1, u + 1, az - 5, "create_submarine:sonar", face="floor", facing="south")
    for x in (ax - 1, ax + 1):
        k.put(c, x, u, az - 4, S("refurbished_furniture:dark_oak_chair", facing="north", tucked=False))
    k.put(c, ax + 5, u, az + 1, "minecraft:cartography_table")
    k.put(c, ax + 5, u, az, S("mcwfurnitures:dark_oak_modern_desk", facing="east", connection="single"))
    k.put(c, ax + 5, u + 1, az, S("cluttered:book_open", facing="west", waterlogged=False))
    for x in (ax - 1, ax, ax + 1):
        k.put(c, x, u, az + 5, S("another_furniture:gray_sofa", facing="north", type=("left", "middle", "right")[x - ax + 1]))
    chest(c, ax + 4, u, az + 3, SLUG + "_lab", "west", barrel=True)
    for z in range(az - 1, az + 3):
        k.put(c, ax - 2, u, z, RAIL)
    k.put(c, ax, F + 5, az, LANT)
    # Alojamento: dois beliches, copa e mesa
    bx, bz, _ = B
    rm = Room(c, bx - 4, bz - 4, bx + 4, bz + 4, y, 4, rng=rng)
    bed(rm, bx - 2, bz - 3, "west", "orange")
    bed(rm, bx - 2, bz + 3, "west", "orange")
    k.put(c, bx - 4, y, bz - 1, S("refurbished_furniture:light_stove", facing="east", open=False))
    k.put(c, bx - 4, y, bz, S("refurbished_furniture:gray_kitchen_sink", facing="east"))
    k.put(c, bx - 4, y, bz + 1, S("refurbished_furniture:gray_kitchen_drawer", facing="east", open=False))
    k.put(c, bx + 1, y, bz + 4, S("refurbished_furniture:white_toilet", facing="north"))
    k.put(c, bx, y, bz - 1, S("refurbished_furniture:dark_oak_table", north=False, south=False, east=False, west=False))
    k.put(c, bx, y, bz - 2, k.stair("minecraft:dark_oak_stairs", "north"))
    chest(c, bx + 1, y, bz - 4, SLUG, "south", barrel=True)
    # Laboratório de ensaio de nódulos
    lx, lz, _ = C
    for z in range(lz - 2, lz + 3):
        k.put(c, lx + 4, y, z, "minecraft:smooth_quartz")
    eq(c, lx + 4, y + 1, lz - 1, "create:millstone")
    k.put(c, lx + 4, y + 1, lz, S("cluttered:assorted_glass_jars", facing="west", waterlogged=False))
    k.put(c, lx + 4, y + 1, lz + 2, S("refurbished_furniture:computer", facing="west", powered=False))
    k.put(c, lx + 3, y, lz + 2, "refurbished_furniture:light_blue_stool")
    for x in range(lx - 2, lx + 2):
        k.put(c, x, y, lz + 4, "minecraft:smooth_quartz")
    eq(c, lx - 2, y + 1, lz + 4, "create:depot")
    k.put(c, lx, y + 1, lz + 4, S("minecraft:blackstone_slab", type="bottom", waterlogged=False))
    k.put(c, lx + 1, y + 1, lz + 4, S("supplementaries:jar"))
    eq(c, lx - 4, y, lz + 1, "create:basin")
    k.put(c, lx - 4, y, lz, "minecraft:blackstone")
    chest(c, lx - 4, y, lz - 1, SLUG + "_lab", "east")
    for x, z in ((bx, bz), (lx, lz)):
        k.put(c, x, CY + 5, z, LANT)
    k.put(c, ax, CY + 7, az, LANT)


# ----------------------------------------------------------------------------- linha de minério

def silo(c, rng):
    """Silo cilíndrico com fundo cônico, monte de nódulos dentro, anéis, passarela e casa de roldanas."""
    x0, z0, r = SILO
    y1, y2 = G + 10, G + 26
    cylinder(c, x0, y1, y2, z0, r, WHITE, inside=WATER, band=STEEL, every=5)
    for y in range(y1, y2 + 1):  # faixa laranja e régua de nível
        for x in range(x0 - r, x0 + r + 1):
            for z in range(z0 - r, z0 + r + 1):
                d = math.hypot(x - x0, z - z0)
                if r - .65 < d <= r + .4 and y in (y2 - 2, y2 - 3):
                    k.put(c, x, y, z, ORANGE)
        k.put(c, x0, y, z0 + r, GLASS if y % 5 else STEEL)
    for i in range(6):  # cone
        disc(c, x0, y1 - 1 - i, z0, r - i, STEEL, r - i - 1.4)
        disc(c, x0, y1 - 1 - i, z0, r - i - 1.4, "minecraft:blackstone")
    for y in range(y1, y1 + 10):  # monte inclinado
        for x in range(x0 - r, x0 + r + 1):
            for z in range(z0 - r, z0 + r + 1):
                if k.get(c, x, y, z) == WATER and y < y1 + 9 - .8 * math.hypot(x - x0 + 2, z - z0) - 1.5 * noise(8, x, z, 3):
                    k.put(c, x, y, z, "immersiveengineering:deepslate_ore_nickel" if rng.random() < .02 else "minecraft:blackstone" if rng.random() < .75 else "minecraft:gilded_blackstone" if False else "minecraft:cobbled_deepslate")
    for i, rr in enumerate((r, r - 1.6, r - 3.4)):
        disc(c, x0, y2 + 1 + i, z0, rr, WHITE if i else STEEL)
    for i in range(6):  # pernas com contraventamento
        t = math.tau * i / 6 + math.pi / 6
        x, z = round(x0 + r * math.cos(t)), round(z0 + r * math.sin(t))
        k.fill(c, x, G + 1, z, x, y1 + 1, z, STEEL)
        for a in (-1, 0, 1):
            for e in (-1, 0, 1):
                k.put(c, x + a, G, z + e, SLATE)
        t2 = t + math.tau / 6
        xb, zb = round(x0 + r * math.cos(t2)), round(z0 + r * math.sin(t2))
        line(c, (x, G + 2, z), (xb, y1 - 2, zb), SCAF, keep=True)
    ry = y2 - 6
    for x in range(x0 - r - 2, x0 + r + 3):  # passarela em anel
        for z in range(z0 - r - 2, z0 + r + 3):
            d = math.hypot(x - x0, z - z0)
            if r + .4 < d <= r + 2.3:
                k.put(c, x, ry, z, GRATE)
                if d > r + 1.5:
                    k.put(c, x, ry + 1, z, RAIL)
    k.fill(c, x0 + 5, G + 1, z0 + 5, x0 + 5, ry, z0 + 5, S("minecraft:ladder", facing="south", waterlogged=True)) if False else None
    # Casa de roldanas sobre o topo
    top = y2 + 4
    for x in range(x0 - 4, x0 + 2):
        for z in range(z0 - 2, z0 + 3):
            for v in range(top, top + 5):
                if x in (x0 - 4, x0 + 1) or z in (z0 - 2, z0 + 2) or v == top + 4:
                    k.put(c, x, v, z, YELLOW if v in (top, top + 4) else GRATE if (x + v) % 2 else STEEL)
    k.fill(c, x0 - 5, top, z0 - 1, x0 - 4, top + 2, z0 + 1, None) if False else None
    for z in (z0 - 3, z0 + 3):
        eq(c, x0 - 1, top + 2, z, "createaddition:electric_motor", facing="south" if z < z0 else "north")
        k.put(c, x0 - 1, top + 1, z, STEEL)
        k.put(c, x0 - 1, top, z, STEEL)
        disc(c, x0 - 1, top - 1, z, 1, STEEL)
    k.fill(c, x0 - 4, y2 + 1, z0 - 1, x0 + 1, top - 1, z0 + 1, STEEL)
    k.put(c, x0 - 2, top + 5, z0, LANT)


def elevator(c, rng):
    """Elevador de canecas inclinado: longarinas, banzo superior, correia e dois cavaletes."""
    z0 = SILO[1]
    a, b_ = (12, G + 5), (42, G + 32)
    n = b_[0] - a[0]
    for i in range(n + 1):
        x = a[0] + i
        y = round(a[1] + (b_[1] - a[1]) * i / n)
        prev = round(a[1] + (b_[1] - a[1]) * max(0, i - 1) / n)
        for z in (z0 - 2, z0 + 2):
            k.fill(c, x, prev, z, x, y, z, YELLOW)
            k.fill(c, x, prev + 4, z, x, y + 4, z, STEEL)
            if i % 4 == 0:
                k.fill(c, x, y + 1, z, x, y + 3, z, SCAF)
        k.fill(c, x, y - 1 if y != prev else y, z0 - 1, x, y, z0 + 1, GRATE)
        for z in range(z0 - 1, z0 + 2):
            if i % 3 == 0:
                k.put(c, x, y + 1, z, "minecraft:polished_blackstone" if z == z0 else S("minecraft:polished_blackstone_stairs", facing="west", half="bottom", shape="straight", waterlogged=True))
            elif rng.random() < .3:
                k.put(c, x, y + 1, z, NOD)
        if i % 4 == 0:
            k.fill(c, x, y + 5, z0 - 1, x, y + 5, z0 + 1, STEEL)
            k.put(c, x, y + 4, z0 - 1, STEEL)
            k.put(c, x, y + 4, z0 + 1, STEEL)
    for x in (22, 32):  # cavaletes em A
        y = round(a[1] + (b_[1] - a[1]) * (x - a[0]) / n)
        for s in (-1, 1):
            line(c, (x, y - 1, z0 + 2 * s), (x, G, z0 + s * (2 + (y - G) // 4)), STEEL)
            k.fill(c, x - 1, G, z0 + s * (2 + (y - G) // 4) - 1, x + 1, G, z0 + s * (2 + (y - G) // 4) + 1, SLATE)
        for v in range(G + 5, y - 2, 6):
            w = 2 + (y - v) // 4
            k.fill(c, x, v, z0 - w, x, v, z0 + w, SCAF, )
    # Tremonha: tronco de pirâmide sobre moldura, boca de grade
    hx, hz = 9, z0
    for i in range(5):
        r = 1 + i
        for x in range(hx - r, hx + r + 1):
            for z in range(hz - r, hz + r + 1):
                m = max(abs(x - hx), abs(z - hz))
                if m == r:
                    k.put(c, x, G + 3 + i, z, ORANGE if i == 4 else STEEL)
                elif i < 4:
                    k.put(c, x, G + 3 + i, z, "minecraft:blackstone" if m or i else "minecraft:cobbled_deepslate")
                elif rng.random() < .55:
                    k.put(c, x, G + 3 + i, z, NOD)
    for x in (hx - 5, hx + 5):
        for z in (hz - 5, hz + 5):
            k.fill(c, x, G, z, x, G + 7, z, STEEL)
    for x in (hx - 5, hx + 5):
        k.fill(c, x, G + 5, hz - 4, x, G + 5, hz + 4, SCAF, )
    k.fill(c, hx - 1, G + 1, hz - 1, hx + 3, G + 2, hz + 1, STEEL)
    k.fill(c, hx + 4, G + 1, hz - 2, hx + 4, G + 4, hz + 2, YELLOW)
    k.fill(c, hx + 2, G + 3, hz - 1, hx + 3, G + 4, hz + 1, STEEL)


def riser(c):
    """Saída do silo, bomba de polpa e tubo de içamento com flutuadores, guiado por torre de base."""
    x0, z0, r = SILO
    rx = x0 + 13
    k.fill(c, x0, G + 1, z0, x0, G + 4, z0, "create:industrial_iron_block")
    for x in range(x0 + 1, rx + 1):
        k.put(c, x, G + 2, z0, PIPE)
        if x % 3 == 0:
            k.put(c, x, G + 1, z0, STEEL)
    k.fill(c, x0 + 5, G + 1, z0 - 1, x0 + 7, G + 1, z0 + 1, "create:industrial_iron_block")
    for z in (z0 - 1, z0 + 1):
        eq(c, x0 + 6, G + 2, z, "create:mechanical_pump", facing="east", waterlogged=True)
        k.put(c, x0 + 6, G + 3, z, "create:industrial_iron_block")
    k.put(c, x0 + 6, G + 3, z0, st("create:copper_valve_handle", facing="up", waterlogged=True))
    k.fill(c, rx, G + 2, z0, rx, 47, z0, PIPE)
    for a in (-2, 2):
        for e in (-2, 2):
            k.fill(c, rx + a, G, z0 + e, rx + a, G + 13, z0 + e, STEEL)
            line(c, (rx + a, G + 13, z0 + e), (rx, G + 17, z0), SCAF, keep=True)
    for y in (G + 1, G + 7, G + 13):
        for a in range(-2, 3):
            for e in range(-2, 3):
                if max(abs(a), abs(e)) == 2:
                    k.put(c, rx + a, y, z0 + e, YELLOW if y == G + 13 else STEEL)
                elif 0 in (a, e) and (a or e) and y > G + 1:
                    k.put(c, rx + a, y, z0 + e, SCAF)
    for y in (24, 25, 26, 32, 33, 34, 40, 41, 42):  # flutuadores
        for a in range(-2, 3):
            for e in range(-2, 3):
                if (a or e) and abs(a) + abs(e) < (3 if y % 8 in (0, 2) else 4):
                    k.put(c, rx + a, y, z0 + e, ORANGE if y % 8 != 1 else WHITE)
    for i in range(3):
        k.put(c, rx, 29 + 8 * i, z0, STEEL) if 29 + 8 * i < 48 else None


# ----------------------------------------------------------------------------- campo e coletor

def lanes(c, rng):
    """Campo de nódulos em faixas: ao norte e a oeste ainda cheio, na trilha do coletor já raspado e marcado."""
    cells = set()
    for x in range(1, 26):
        for z in range(1, 42):
            n = noise(31, x, z, 6)
            edge = min(x, z, 41 - z + 3) + 8 * n - 3.5
            if edge < 3 or x > 20 + 4 * n and z > 4:
                continue
            cells.add((x, z))
            done_ = 9 <= x <= 17 and z > 14 or 1 <= x <= 7 and z > 22
            lane = (x - 9) if x >= 9 else (x - 0)
            if done_:
                mark = lane % 8 in (0, 1, 7)
                k.put(c, x, G, z, "minecraft:gray_concrete_powder" if mark and z % 2 else "minecraft:clay" if not mark else "minecraft:gravel")
                if rng.random() < .015:
                    k.put(c, x, G + 1, z, NOD)
            else:
                k.put(c, x, G, z, "minecraft:clay" if noise(33, x, z, 3) < .6 else "minecraft:light_gray_concrete_powder")
                q = rng.random()
                if q < .42:
                    k.put(c, x, G + 1, z, NOD)
                elif q < .47:
                    k.put(c, x, G + 1, z, "minecraft:blackstone")
                elif q < .478:
                    k.put(c, x, G + 1, z, "immersiveengineering:deepslate_ore_nickel")
            k.fill(c, x, 1 + (edge < 5), z, x, G - 1, z, "minecraft:stone")
    return cells


def collector(c, cx, z0):
    """Coletor sobre esteiras: rolos arredondados, cabeçote de sucção na frente (norte), tanque, flutuador e braço de luz."""
    y = G + 1
    L = 15
    for s in (-1, 1):  # esteiras de três blocos de altura
        for w in (3, 4):
            x = cx + s * w
            for i in range(L):
                for v in range(4):
                    if i in (0, L - 1) and v in (0, 3):
                        continue
                    outer = v in (0, 3) or i in (0, L - 1) or i in (1, L - 2) and v in (0, 3)
                    k.put(c, x, y + v, z0 + i, "minecraft:polished_blackstone_bricks" if outer else ("create:industrial_iron_block" if i % 3 == 1 else "minecraft:gray_concrete") if w == 4 else STEEL)
            for v in (0, 3):
                for i, f in ((0, "south"), (L - 1, "north")):
                    k.put(c, x, y + v, z0 + i, S("minecraft:polished_blackstone_brick_stairs", facing=f, half="bottom" if v else "top", shape="straight", waterlogged=True))
    k.fill(c, cx - 2, y + 1, z0 + 1, cx + 2, y + 3, z0 + L - 2, STEEL)
    for i in range(L - 2):  # carenagem
        z = z0 + 1 + i
        for x in range(cx - 4, cx + 5):
            k.put(c, x, y + 4, z, YELLOW if abs(x - cx) < 4 else S("minecraft:smooth_stone_slab", type="bottom", waterlogged=True))
    for i in range(7):  # flutuador laranja arredondado
        z = z0 + 6 + i
        for x in range(cx - 3, cx + 4):
            for v in range(3):
                if abs(x - cx) == 3 and (v == 2 or i in (0, 6)) or v == 2 and i in (0, 6):
                    continue
                k.put(c, x, y + 5 + v, z, ORANGE if v or x % 2 else WHITE)
    for z in (z0 + 7, z0 + 11):
        k.put(c, cx, y + 8, z, "create:industrial_iron_block")
    # Braços e cabeçote
    for s in (-1, 1):
        line(c, (cx + 2 * s, y + 4, z0 + 1), (cx + 2 * s, y + 2, z0 - 3), YELLOW)
    for x in range(cx - 5, cx + 6):
        k.put(c, x, y + 2, z0 - 3, YELLOW)
        k.put(c, x, y + 1, z0 - 3, STEEL)
        k.put(c, x, y + 1, z0 - 4, S("create:industrial_iron_block") if x % 2 else GRATE)
        k.put(c, x, y, z0 - 4, S("minecraft:polished_blackstone_stairs", facing="south", half="top", shape="straight", waterlogged=True) if x % 2 else GRATE)
        k.put(c, x, y + 2, z0 - 4, k.stair("minecraft:polished_deepslate_stairs", "south"))
    for x in (cx - 1, cx, cx + 1):
        k.put(c, x, y + 3, z0 - 2, PIPE)
        k.put(c, x, y + 4, z0 - 1, PIPE)
        k.put(c, x, y + 4, z0, PIPE)
        k.put(c, x, y + 5, z0 + 1, PIPE)
        k.fill(c, x, y + 5, z0 + 2, x, y + 5, z0 + 5, PIPE)
    k.fill(c, cx, y + 3, z0 - 3, cx, y + 3, z0 - 3, PIPE)
    k.fill(c, cx, y + 4, z0 - 2, cx, y + 4, z0 - 2, PIPE)
    for x in (cx - 3, cx + 3):  # mastro com luz e câmera
        k.fill(c, x, y + 5, z0 + 2, x, y + 8, z0 + 2, SCAF)
        k.put(c, x, y + 9, z0 + 2, YELLOW)
        k.put(c, x, y + 9, z0 + 1, LANT)
    k.fill(c, cx - 2, y + 9, z0 + 2, cx + 2, y + 9, z0 + 2, STEEL)
    for x in (cx - 1, cx + 1):  # propulsores de popa
        eq(c, x, y + 3, z0 + L - 1, "create_submarine:water_thruster", facing="south")


def hose(c):
    """Mangueira em S da popa do coletor até a tremonha, com colares de flutuação e correntes de fundo."""
    pts = [(13, G + 5, 31), (13, G + 9, 33), (14, G + 14, 36), (13, G + 17, 39), (11, G + 17, 42), (9, G + 14, 45), (9, G + 9, 48)]
    path = []
    for p, q in zip(pts, pts[1:]):
        n = max(abs(a - b_) for a, b_ in zip(p, q))
        path += [tuple(round(a + (b_ - a) * i / n) for a, b_ in zip(p, q)) for i in range(n)]
    for i, (x, y, z) in enumerate(path + [pts[-1]]):
        k.put(c, x, y, z, "minecraft:black_concrete")
        k.put(c, x, y - 1, z, "minecraft:gray_concrete", keep=True)
        if i % 6 == 3:
            for a, d, e in N6:
                k.put(c, x + a, y + d, z + e, ORANGE, keep=True)
    k.fill(c, 13, G + 4, 29, 13, G + 5, 31, PIPE)
    for a in range(-1, 2):
        for e in range(-1, 2):
            k.put(c, 9 + a, G + 8, 48 + e, STEEL)
    for x, z in ((4, 43), (14, 53)):
        line(c, (x, G + 7, z), (9 + (-1 if x < 9 else 1), G + 8, 48 + (-1 if z < 48 else 1)), SCAF, keep=True)


def yard(c, rng):
    """Pátio de serviço: cabeçote reserva, tubos no berço, transponder e poste de luz."""
    for z in range(38, 43):
        for i, x in enumerate((29, 30, 31)):
            k.put(c, x, G + 1, z, PIPE)
            if i < 2:
                k.put(c, x, G + 2, z, PIPE)
    for x in (28, 32):
        k.fill(c, x, G + 1, 39, x, G + 2, 39, YELLOW)
        k.fill(c, x, G + 1, 42, x, G + 2, 42, YELLOW)
    for x in range(27, 34):
        for z in range(37, 44):
            k.put(c, x, G, z, "minecraft:gravel" if (x + z) % 3 else "minecraft:clay")
    for x, z in ((27, 29), (36, 36), (21, 6), (3, 12)):  # postes com luz
        k.fill(c, x, G, z, x, G + 6, z, STEEL)
        k.put(c, x, G + 7, z, YELLOW)
        k.put(c, x, G + 8, z, LANT)
        for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.put(c, x + a, G, z + e, SLATE)
            k.put(c, x + a, G + 1, z + e, k.stair("minecraft:polished_deepslate_stairs", {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(a, e)]))
    for x, z in ((34, 28), (35, 28), (34, 29)):  # caixas de amostra
        k.put(c, x, G, z, "minecraft:gravel")
        k.put(c, x, G + 1, z, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 35, G, 29, "minecraft:gravel")
    chest(c, 35, G + 1, 29, SLUG + "_lab", "north", waterlogged=True)
