"""Órbita: estação modular em cruz tridimensional, com asas de libélula, e cargueiro catamarã à deriva."""
import random

from structures_p19.espaco_kit import *
from structures_p19.bases import template

LOOT = "p12_orbital"
GOLD = "createdeco:brass_sheet_metal"
COPPER = "immersiveengineering:sheetmetal_copper"
PALE = "immersiveengineering:sheetmetal_colored_white"
MID = "immersiveengineering:sheetmetal_colored_light_gray"
PIPES = "factory_blocks:large_pipes"
YELLOW = "immersiveengineering:sheetmetal_colored_yellow"
OXIDE = "immersiveengineering:sheetmetal_colored_red"
CASING = "tfmg:heavy_machinery_casing"
PLATES = "factory_blocks:large_plating"
RUST = "factory_blocks:rust"
HAZARD = "factory_blocks:hazard"
RED = "minecraft:red_concrete"
LBLUE = "minecraft:light_blue_concrete"
BLACK = "minecraft:black_concrete"
CELL_SLAB = "immersiveengineering:slab_sheetmetal_colored_blue"
CELL_DARK = "immersiveengineering:slab_sheetmetal_colored_black"
RIM_SLAB = "immersiveengineering:slab_sheetmetal_copper"


# ------------------------------------------------------------------ peças comuns

def halves(c, cells):
    """Grava uma superfície em meios blocos: cells = {(x, meia_altura, z): laje}. Duas metades viram laje dupla."""
    got = {}
    for (x, h, z), s in cells.items():
        got.setdefault((x, h // 2, z), {})[h % 2] = s
    for (x, y, z), v in got.items():
        s = v.get(1) or v[0]
        k.put(c, x, y, z, k.slab(s, "double" if len(v) == 2 else "top" if 1 in v else "bottom"), keep=True)


def wing(c, x0, y0, z0, sgn, n, w1, w2, rise, sweep, tilt=0.0, every=7, lost=None, start=0):
    """Asa solar inclinada em gomos: longarina de treliça por baixo, gomos com moldura de cobre e vão entre eles.
    rise e sweep são por bloco de comprimento; tilt inclina a corda. lost(i, v) apaga células."""
    cells, spar = {}, []
    hy = lambda i, v: 2 * (y0 + rise * i + tilt * v)  # noqa: E731
    for i in range(start, n + 1):
        x, zc = x0 + sgn * i, z0 + sweep * i
        w = (w1 + (w2 - w1) * i / n) / 2
        spar.append((x, round(y0 + rise * i - .8), round(zc)))
        p = i % every
        if p == every - 1:
            continue
        for z in range(math.ceil(zc - w), math.floor(zc + w) + 1):
            v = z - zc
            if lost and lost(i, v):
                continue
            edge = p == 0 or z - 1 < zc - w or z + 1 > zc + w
            s = RIM_SLAB if edge else CELL_DARK if round(v) % 5 == 2 else CELL_SLAB
            h0, h1 = round(hy(i - 1, v)) if p else round(hy(i, v)), round(hy(i, v))
            lo, hi = (h0 + 1, h1) if h1 > h0 else (h1, h0 - 1) if h1 < h0 else (h1, h1)
            for h in range(lo, hi + 1):
                cells[(x, h, z)] = s
    for a, b in zip(spar, spar[1:]):
        strut(c, a, b, ALUSCAF)
    halves(c, cells)
    return spar


def paint(c, H, test, state):
    for p in H.skin:
        if test(*p):
            k.put(c, *p, state)


def bulk(H, axis, a, door, y, facing, lo, hi):
    """Antepara com porta só na faixa de altura lo..hi, para não cortar outro módulo no mesmo plano."""
    i = "xyz".index(axis)
    for q in H.void:
        if q[i] == a and lo <= q[1] <= hi and k.is_air(H.c, *q):
            k.put(H.c, *q, PANEL)
    k.door(H.c, door[0], y, door[1], DOOR, facing)


def ball(c, x, y, z, r, wall, band=None):
    H = Hull(c).ball(x, y, z, r)
    for p in H.cells:
        k.put(c, *p, band if band and p[1] == round(y) else wall, keep=True)


# ------------------------------------------------------------------ mobília

RF = "refurbished_furniture:"
SHELF = "supplementaries:item_shelf"


def P(c, x, y, z, state):
    """Mobília só ocupa ar: nunca fura casco, porta ou escada. O que não coube fica em c.negado."""
    if k.is_air(c, x, y, z) and (x, y, z) not in k.protected(c):
        return k.put(c, x, y, z, state)
    c.negado = getattr(c, "negado", []) + [(x, y, z, state if isinstance(state, str) else state[0])]


def E(c, x, y, z, block, facing=None, **props):
    """Máquina real, vazia e desligada, em célula livre."""
    if not k.is_air(c, x, y, z):
        c.negado = getattr(c, "negado", []) + [(x, y, z, block)]
        return
    eq(c, x, y, z, block, **({"facing": facing} if facing else {}), **props)


def F(name, facing, **props):
    """Móvel do Refurbished Furniture ou parecido, fechado e apagado."""
    known = states()[name if ":" in name else RF + name]
    off = {a: False for a in ("open", "lit", "powered", "left", "right") if a in known}
    return S(name if ":" in name else RF + name, facing=facing, **{**off, **({"hinge": "left"} if "hinge" in known else {}), **props})


def tables(c, y, cells, wood="birch"):
    """Mesa contínua: cada tampo conhece os vizinhos."""
    cells = set(cells)
    for x, z in cells:
        P(c, x, y, z, S(f"{RF}{wood}_table", **{d: (x + VEC[d][0], z + VEC[d][1]) in cells for d in H4}))


def chair(c, x, y, z, facing, wood="birch"):
    """Cadeira encostada à mesa: a tripulação arrumou antes de sair."""
    P(c, x, y, z, S(f"{RF}{wood}_chair", facing=facing, tucked=True))


def desk(c, x, y, z, facing, top=None, top_facing=None):
    """Bancada de meia altura com aparelho por cima. facing é para onde o operador fica."""
    P(c, x, y, z, k.stair("minecraft:polished_andesite_stairs", OPP[facing], "top"))
    if top:
        if top.split(":")[0] in ("computercraft", "ad_astra", "simulated", "mekanism"):
            E(c, x, y + 1, z, top, **({"facing": top_facing or facing} if "facing" in states()[top] else {}))
        else:
            P(c, x, y + 1, z, F(top, top_facing or facing) if "facing" in states().get(top if ":" in top else RF + top, {}) else top)


def suit(c, x, y, z, visor="minecraft:orange_stained_glass"):
    """Traje de atividade externa pendurado: pernas, tronco e capacete."""
    P(c, x, y, z, "minecraft:light_gray_wool")
    P(c, x, y + 1, z, "minecraft:white_wool")
    P(c, x, y + 2, z, visor)


def bags(c, cells, y):
    """Bagagem fechada, em fila, à espera de um embarque que não a levou."""
    kinds = (F("light_blue_cooler", "north"), S("create:gray_toolbox", facing="north", waterlogged=False), S(RF + "birch_crate", open=False), S("minecraft:barrel", facing="up", open=False))
    for i, (x, z) in enumerate(cells):
        P(c, x, y, z, kinds[i % 4])


def lamp(c, *cells):
    for x, y, z in cells:
        hang(c, x, z, x, z, y)


def floor(c, y, x1, z1, x2, z2, state, alt=None):
    """Troca o piso de chapa por revestimento da sala; alt faz xadrez. Escadas e balizas ficam."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if k.get(c, x, y, z) in (PLATE, STEEL):
                k.put(c, x, y, z, alt if alt and (x + z) % 2 else state)


# ------------------------------------------------------------------ estação

@template("orbital_derelict_station_f19", floors=[("Entrada entre os painéis e porão", 3, 9, 5), ("Convés principal", 10, 19, 12), ("Torre de comando", 20, 27, 22)])
def station():
    rng = random.Random(2101)
    c = canvas(75, 31, 75)
    m, f = 37, 11
    H = Hull(c)
    H.ball(m, 14, m, 6.3)                                              # nó central
    H.tube("z", 28, 32, m, 12, 2.3).tube("z", 18, 27, m, 13, 4.2)       # comando, ao norte
    H.ball(m, 13, 14, 5.2, 5.2, 5.6)                                   # cúpula de observação
    H.tube("z", 42, 47, m, 12, 2.3)                                    # abdome: laboratório em gomos
    for z in range(46, 60):
        H.tube("z", z, z, m, 14, (4.4, 5.6, 5.8, 5.8, 5.6)[(z - 46) % 5] if z < 59 else 4.4)
    H.tube("z", 60, 61, m, 13, 3.3).tube("z", 62, 67, m, 13, 4.3).tube("z", 68, 70, m, 13, 3.7, 2.2)
    H.tube("x", 28, 32, 12, m, 2.3).tube("x", 20, 28, 13, m, 3.7)       # alojamento, a oeste
    H.tube("x", 42, 45, 12, m, 2.3).tube("x", 45, 52, 13, m, 4.6)       # eclusa, a leste
    H.tube("y", 19, 27, m, m, 3.5).tube("y", 9, 2, m, m, 3.9)           # torre e porão
    H.tube("z", 40, 46, m, 5, 2.3)                                     # eclusa da entrada, ao sul do porão

    def skin(x, y, z):
        dx, dz = x - m, z - m
        if math.hypot(dx, dz, y - 14) < 7:
            if abs(math.hypot(dx, dz) - 6) < 1.2 and y in (13, 14, 15) and abs(abs(dx) - abs(dz)) < 2:
                return GLASS if y == 14 else GOLD
            return STEEL if y in (11, 17) else GOLD
        if y > 19:
            return STEEL if y in (20, 27) else GLASS if y == 24 and (dx * dz) else LBLUE if y == 26 else PALE
        if y < 8 and dz > 3 and abs(dx) < 3:
            return HAZARD if z == 46 else STEEL
        if y < 9 and abs(dx) < 5 and abs(dz) < 5:
            return STEEL if y in (2, 5, 8) else CASING if y > 5 else PLATES
        if z < 17:
            a = round(math.degrees(math.atan2(y - 13, dx))) % 60
            return STEEL if a < 14 or z in (15, 16) else GLASS
        if z < 32 and abs(dx) < 6:
            return STEEL if z in (18, 27) or z > 27 else LBLUE if z == 25 else GLASS if y == 14 and z in (21, 22) and abs(dx) > 3 else WHITE if (z + y) % 5 else PALE
        if z > 59:
            return STEEL if z in (60, 61, 62, 67) else GOLD if z < 67 else MID
        if z > 42:
            if z < 46:
                return STEEL
            g = (z - 46) % 5
            return CASING if g == 0 else GLASS if y in (14, 15) and abs(dx) > 4 and g in (2, 3) else MID if g in (1, 4) else ALU
        if x < 32:
            return STEEL if x in (20, 28) or x > 28 else GLASS if y == 14 and x in (22, 23, 25, 26) and abs(dz) > 2 else "minecraft:green_terracotta" if x == 24 else "minecraft:light_gray_concrete"
        return STEEL if x < 46 or x == 52 else HAZARD if x == 49 else ALU
    H.shell(skin)
    H.deck(10, PLATE, below=STEELSCAF, where=lambda x, z: math.hypot(x - m, z - m) > 5.6)
    H.deck(10, PLATE)
    H.deck(20, PLATE)
    H.deck(3, PLATE, below=STEELSCAF)

    # Antepara com porta em cada garganta e tronco de escada pelo eixo vertical.
    for ax, a, door, fc in (("z", 30, (m, 30), "north"), ("z", 44, (m, 44), "south"), ("x", 30, (30, m), "west"),
                            ("x", 44, (44, m), "east"), ("z", 60, (m, 60), "south")):
        bulk(H, ax, a, door, f, fc, 11, 19)
    k.fill(c, 35, 4, 36, 35, 20, 36, S("ad_astra:steel_pillar", axis="y"))
    ladder(c, 36, 4, 20, 36, "east")

    # Entrada principal na camada 3 (Y=148): passarela funda sob o abdome, entre dois painéis solares em funil.
    k.fill(c, 36, 4, 46, 38, 6, 46, STEEL)
    k.door(c, m, 4, 46, DOOR, "south")
    k.put(c, m, 6, 46, BLUE)
    k.fill(c, 36, 4, 40, 38, 6, 45, AIR)
    k.fill(c, 35, 7, 41, 39, 8, 46, STEELSCAF, keep=True)               # berço que prende a eclusa ao nó
    bulk(H, "z", 41, (m, 41), 4, "south", 4, 7)
    for z in range(47, 75):
        w = 1 if z < 66 else min(4, z - 64)
        for x in range(m - w - 1, m + w + 2):
            rim = abs(x - m) == w + 1
            k.put(c, x, 3, z, (HAZARD if z % 2 else STEEL) if rim and z > 64 else STEELSCAF if rim else WHITE if z in (69, 72) and abs(x - m) < 3 else GRATE if z < 66 else "minecraft:gray_concrete")
            if rim and z < 66:
                k.put(c, x, 4, z, ALUFENCE)
        k.put(c, m, 2, z, STEELSCAF)
        if z in (50, 58, 66, 71):
            k.put(c, m - w - 1, 3, z, BLUE)
            k.put(c, m + w + 1, 3, z, BLUE)
        for s in (-1, 1):
            if z == 57:
                strut(c, (m + s * 2, 3, z), (m + s * 2, 9, z), STEELSCAF, keep=True)
            if z < 52:
                continue
            x = m + s * (4 + round((z - 52) * .3))
            q = (z - 52) % 6
            for y in range(1, 12):
                edge = y in (1, 11) or q == 0 or z == 74
                k.put(c, x, y, z, COPPER if edge else STEELSCAF if y == 3 else "immersiveengineering:sheetmetal_colored_black" if y == 6 else "immersiveengineering:sheetmetal_colored_blue")
            if q == 0 or z == 74:
                k.put(c, x, 12, z, BLUE)
                strut(c, (m + s * 2, 3, z), (x, 3, z), STEELSCAF, keep=True)

    # Eclusa leste: porta externa, passarela aberta e plataforma de pouso até a borda.
    k.fill(c, 52, 10, 36, 52, 13, 38, STEEL)
    k.fill(c, 51, 11, 36, 51, 13, 38, AIR)
    k.door(c, 52, f, m, DOOR, "east")
    k.put(c, 52, 13, m, BLUE)
    H.bulkhead("x", 48, PANEL, (48, m), f, "east")
    for x in range(53, 66):
        k.fill(c, x, 10, 36, x, 10, 38, GRATE)
        k.put(c, x, 9, m, STEELSCAF)
        for z in (35, 39):
            k.put(c, x, 10, z, STEELSCAF)
            k.put(c, x, 11, z, ALUFENCE)
            if x % 4 == 0:
                k.put(c, x, 9, z, STEELSCAF)
                k.put(c, x, 9, z + (1 if z < m else -1), STEELSCAF)
    cx = 69
    for x in range(63, 75):
        for z in range(30, 45):
            u, v = x - cx, z - m
            d = max(abs(u), abs(v), (abs(u) + abs(v)) / 1.4)
            if d > 6.4 or u > 5:
                continue
            rim = d > 5.4
            s = HAZARD if rim else WHITE if abs(d - 3.4) < .5 or u == 0 and abs(v) < 2 or v == 0 and abs(u) < 2 else "minecraft:gray_concrete"
            k.put(c, x, 10, z, s)
            if d < 4.6:
                k.put(c, x, 9, z, STEELSCAF if (x + z) % 2 or d > 3.6 else STEEL)
    for x, z in ((65, 33), (65, 41), (73, 33), (73, 41)):
        k.put(c, x, 10, z, BLUE)
    for z in (35, 39):
        k.fill(c, 63, 11, z, 65, 11, z, AIR)

    # Nave de resgate, acoplada de popa no alojamento.
    R = Hull(c).tube("x", 9, 16, 13, m, 3.2).tube("x", 8, 3, 13, m, 3.1, .8)
    R.shell(lambda x, y, z: BLACK if y < 11 else GLASS2 if x in (6, 7) and y > 13 else RED if x in (10, 11) or y == 13 and x > 7 else STEEL if x == 16 else WHITE)
    k.fill(c, 17, 11, 36, 20, 13, 38, AIR)
    for x in (17, 18, 19):
        for y in range(10, 15):
            for z in range(35, 40):
                e = max(abs(y - 12), abs(z - m))
                if e == 2 and not (abs(y - 12) == 2 and abs(z - m) == 2):
                    k.put(c, x, y, z, STEEL if x != 18 else HAZARD)
    k.fill(c, 16, 11, 36, 16, 13, 38, PANEL)
    k.fill(c, 20, 11, 36, 20, 13, 38, PANEL)
    k.door(c, 16, f, m, DOOR, "west")
    k.door(c, 20, f, m, DOOR, "west")
    k.fill(c, 8, 10, m, 15, 10, m, PLATE)
    for s in (-1, 1):
        for i, x in enumerate(range(8, 17)):   # asa em delta e deriva
            for w in range(3, min(8, 4 + i // 2 + 1)):
                k.put(c, x, 12, m + s * w, k.slab("minecraft:smooth_quartz_slab" if w < 7 else "minecraft:red_nether_brick_slab"), keep=True)
        for i in range(4):
            k.fill(c, 13 + i, 12, m + s * 8, 16, 12 + i, m + s * 8, RED if i > 1 else WHITE)
        k.fill(c, 12, 14, m + s * 4, 16, 15, m + s * 4, STEEL)          # motor de cada flanco
        k.put(c, 17, 14, m + s * 4, DARK)
        k.put(c, 17, 15, m + s * 4, DARK)

    # Quatro asas em quatro planos. A de sudeste dobrou na articulação e perdeu gomos.
    for x, y, z in ((33, 14, 22), (41, 14, 22), (30, 13, 53), (44, 13, 53)):
        k.fill(c, x - 1, y - 1, z - 1, x + 1, y + 1, z + 1, CASING, keep=True)
    wing(c, 32, 15.5, 21, -1, 27, 11, 8, .4, -.3, -.42, every=9)                  # noroeste, erguida
    wing(c, 29, 12.6, 54, -1, 27, 14, 12, -.34, .2, -.14, every=9)               # sudoeste, para baixo
    # nordeste: plano vertical
    for i in range(0, 30):
        x, z = 42 + i, 22 - round(.3 * i)
        yc = 16 + round(.12 * i)
        hh = 6 if i < 24 else 5
        k.put(c, x, yc, z, ALUSCAF)
        if i and z != 22 - round(.3 * (i - 1)):
            k.put(c, x, yc, z + 1, ALUSCAF)
        p = i % 7
        if i < 3 or p == 2:
            continue
        for y in range(yc - hh, yc + hh + 1):
            if y == yc:
                continue
            edge = p == 3 or abs(y - yc) == hh
            k.put(c, x, y, z, COPPER if edge else "immersiveengineering:sheetmetal_colored_black" if (y - yc) % 3 == 0 else "immersiveengineering:sheetmetal_colored_blue")
    # sudeste: gomos inteiros, rasgo e ponta caída
    tear = lambda i, v: i > 7 and noise(41, i, v + 20, 2.1) > .8 - .05 * (i - 7)  # noqa: E731
    wing(c, 45, 13.4, 53, 1, 13, 14, 14, .1, .12, .1, lost=tear)
    tip = [(58, 14, 55), (60, 9, 56), (61, 5, 57)]
    for a, b in zip(tip, tip[1:]):
        strut(c, a, b, ALUSCAF)
    for i, y in enumerate(range(13, 3, -1)):                            # gomo dobrado para baixo
        x = 58 + i // 3
        for z in range(50, 62):
            if noise(17, y * 1.7, z, 2.2) > (.42 if i < 3 else .74):
                continue
            edge = i == 9 or z in (50, 61)
            k.put(c, x, y, z, COPPER if edge else "immersiveengineering:sheetmetal_colored_blue" if z % 4 else "immersiveengineering:sheetmetal_colored_black", keep=True)
    wing(c, 61, 4.6, 57, 1, 12, 12, 9, -.16, .25, .2, lost=lambda i, v: i > 8 and noise(5, i, v + 9, 2) > .55)
    for x, y, z in ((66, 9, 60), (64, 12, 63), (70, 7, 53)):            # lascas da asa
        k.put(c, x, y, z, k.slab(CELL_SLAB))
        k.put(c, x + 1, y, z, k.slab(RIM_SLAB))

    # Antenas da cabeça, braços de captura sob o corpo, propulsor de cauda e tanques da garganta.
    for pts, r in ((((34, 17, 20), (30, 22, 11), (24, 25, 3)), 2), (((40, 17, 20), (45, 21, 12), (47, 27, 5)), 1)):
        for a, b in zip(pts, pts[1:]):
            strut(c, a, b, ALUFENCE, keep=True)
        x, y, z = pts[-1]
        disc(c, x, y, z, r, IRON)
        k.put(c, x, y + 1, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for pts in (((33, 10, 24), (27, 9, 26), (24, 2, 27)), ((41, 10, 24), (48, 8, 25), (52, 1, 27)),
                ((32, 11, 49), (26, 8, 47), (22, 1, 46)), ((42, 11, 49), (49, 7, 47), (54, 2, 45))):
        for a, b in zip(pts, pts[1:]):
            strut(c, a, b, STEELSCAF, keep=True)
        k.put(c, *pts[1], YELLOW)
        x, y, z = pts[-1]
        k.fill(c, x - 1, y, z - 1, x + 1, y, z + 1, DARK)
        k.put(c, x, y, z, YELLOW)
    bell(c, "z", 71, 1, m, 13, 1.4, 3.1, 4)
    for s in (-1, 1):
        for y in (10, 16):
            ball(c, m + s * 4, y, 44, 1.6, WHITE if y > 12 else COPPER)
        k.fill(c, m + s * 3, 12, 43, m + s * 5, 14, 45, STEELSCAF, keep=True)
        k.fill(c, m + s * 5, 13, 64, m + s * 5, 13, 65, STEEL)
        for i in range(6):                                              # radiadores da cauda
            for z in range(62, 68):
                k.put(c, m + s * (5 + i), 14 + i, z, k.slab("minecraft:smooth_quartz_slab" if z not in (62, 67) else RIM), keep=True)
                k.put(c, m + s * (5 + i), 13 + i, z, k.slab("minecraft:smooth_quartz_slab" if z not in (62, 67) else RIM, "top"), keep=True)
    disc(c, m, 28, m, 2, STEEL)
    dish(c, m, 28, m, 4.2, 2, QUARTZ, IRON, feed=False)
    k.put(c, m, 29, m, PANEL)
    k.put(c, m, 30, m, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    disc(c, m, 1, m, 2.4, STEEL, 1)
    disc(c, m, 0, m, 1.4, DARK, .5)

    # Varanda técnica no alto do nó: anel gradeado em volta da torre, com porta. Fecha o vão que sobrava ali.
    disc(c, m, 20, m, 5.2, GRATE, 3.86, keep=True)
    for x in range(m - 6, m + 7):
        for z in range(m - 6, m + 7):
            if 4.6 < math.hypot(x - m, z - m) <= 5.55:
                k.put(c, x, 20, z, GRATE, keep=True)
                k.put(c, x, 21, z, ALUFENCE, keep=True)
    k.door(c, 40, 21, m, DOOR, "east")

    station_rooms(c, rng)
    return c


def station_rooms(c, rng):
    """Interior: nó, comando médico, cúpula, laboratório, cauda, alojamento, nave, eclusas, torre e porão."""
    m, f = 37, 11
    birch = S("minecraft:barrel", facing="up", open=False)
    floor(c, 10, 33, 18, 41, 27, "minecraft:light_gray_concrete")
    floor(c, 10, 32, 47, 42, 59, "minecraft:light_gray_concrete", "minecraft:white_concrete")
    floor(c, 10, 20, 34, 28, 40, "minecraft:birch_planks")
    floor(c, 20, 34, 34, 40, 40, "minecraft:polished_andesite")
    for x in range(33, 42):
        for z in range(33, 42):
            if 2.4 < math.hypot(x - m, z - m) < 3.6 and k.get(c, x, 10, z) == PLATE:
                k.put(c, x, 10, z, "minecraft:polished_andesite")
    # Nó: mesa de encontro no centro, consoles a nordeste, convívio a sudoeste, quadro de estado a sudeste.
    tables(c, f, ((37, 37), (38, 37), (37, 38), (38, 38)))
    for x, z, d in ((39, 37, "west"), (39, 38, "west"), (37, 39, "north"), (38, 39, "north"), (36, 38, "east"), (38, 36, "south")):
        chair(c, x, f, z, d)
    P(c, 38, f + 1, 37, S("supplementaries:globe", facing="north", powered=False, rotation="0", waterlogged=False))
    P(c, 37, f + 1, 38, S("handcrafted:white_cup", facing="north", pieces="6", waterlogged=False))   # louça recolhida num canto só
    desk(c, 40, f, 33, "south", "computercraft:monitor_normal")
    desk(c, 39, f, 33, "south", "computercraft:computer_normal")
    P(c, 40, f, 34, S("create:light_blue_seat", waterlogged=False))
    for z in (40, 41):
        rack(c, 40, f, z, "west", 3)
    P(c, 34, f, 41, F("white_sofa", "north", shape="default"))
    P(c, 35, f, 41, F("white_sofa", "north", shape="default"))
    P(c, 33, f, 40, "minecraft:potted_bamboo")
    P(c, 34, f, 33, "minecraft:bookshelf")
    P(c, 34, f + 1, 33, "minecraft:bookshelf")
    E(c, 33, f, 34, "ad_astra:energizer", "east")
    for x, z in ((39, 40), (39, 34), (34, 39)):                         # pendentes no vão alto
        k.fill(c, x, 16, z, x, 19, z, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
        k.put(c, x, 15, z, LAMP)

    # Módulo norte: posto médico a leste, mesa de observação da Terra a oeste.
    P(c, 40, f, 20, S("minecraft:white_bed", facing="north", part="foot", occupied=False))
    P(c, 40, f, 19, S("minecraft:white_bed", facing="north", part="head", occupied=False))
    P(c, 40, f, 22, F("white_basin", "west"))
    P(c, 40, f, 23, F("birch_storage_cabinet", "west"))
    E(c, 40, f, 24, "mekanism:basic_chemical_tank", "west")
    P(c, 40, f, 26, F("birch_storage_cabinet", "west"))
    P(c, 34, f, 19, "minecraft:cartography_table")
    for z, t in ((20, "computercraft:monitor_normal"), (21, "computercraft:computer_normal"), (22, "computercraft:printer")):
        desk(c, 34, f, z, "east", t)
    P(c, 35, f, 21, S("create:light_blue_seat", waterlogged=False))
    P(c, 34, f, 24, "minecraft:bookshelf")
    P(c, 34, f, 25, "minecraft:bookshelf")
    P(c, 34, f + 1, 24, S("supplementaries:hourglass", facing="up", light_level="0", waterlogged=False))
    # Cúpula: arco de assentos voltado para fora e luneta no meio.
    for x, z in ((34, 14), (34, 12), (35, 11), (39, 11), (40, 12), (40, 14)):
        P(c, x, f, z, S("create:light_blue_seat", waterlogged=False))
    P(c, m, f, 11, ALUFENCE)
    P(c, m, f + 1, 11, S("minecraft:end_rod", facing="north"))
    P(c, m, f, 14, S(RF + "birch_table", north=False, south=False, east=False, west=False))
    P(c, m, f + 1, 14, S("supplementaries:globe_sepia", facing="north", powered=False, rotation="1", waterlogged=False))
    for x in (34, 40):
        P(c, x, f, 16, "minecraft:potted_fern")

    # Laboratório, gomo 1: química e materiais.
    P(c, 34, f, 47, F("white_kitchen_sink", "east"))
    E(c, 33, f, 48, "mekanism:enrichment_chamber", "east")
    E(c, 33, f, 49, "mekanism:chemical_oxidizer", "east")
    for z in (48, 49):
        P(c, 33, f + 1, z, S("supplementaries:jar", facing="east", light_level="0", waterlogged=False))
        desk(c, 41, f, z, "west")
        P(c, 41, f + 1, z, S("minecraft:brewing_stand", has_bottle_0=False, has_bottle_1=False, has_bottle_2=False))
    P(c, 40, f, 47, "minecraft:cauldron")
    P(c, 40, f, 50, F("birch_storage_cabinet", "west"))
    rack(c, 34, f, 50, "east", 2)
    # Gomo 2: botânica. A água fica fechada no nicho da parede e alcança as duas bandejas.
    for x, w, crop in ((34, 33, ("wheat", "carrots")), (40, 41, ("potatoes", "wheat"))):
        k.put(c, w, f, 54, S("minecraft:water", level=0))
        k.put(c, w, f + 1, 54, S("minecraft:birch_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
        for i, z in enumerate((52, 53, 54, 55)):
            k.put(c, x, f, z, S("minecraft:farmland", moisture=7))
            k.put(c, x, f + 1, z, S("minecraft:" + crop[i // 2], age=rng.randint(4, 7)))
    P(c, 35, f, 56, S("minecraft:composter", level="0"))
    # Gomo 3: eletrônica.
    for z, t in ((57, "computercraft:computer_advanced"), (58, "computercraft:disk_drive")):
        desk(c, 34, f, z, "east", t)
    P(c, 35, f, 57, S("create:light_blue_seat", waterlogged=False))
    E(c, 40, f, 57, "mekanism:formulaic_assemblicator", "west")
    E(c, 40, f, 58, "immersiveengineering:logic_unit", "west")
    # Cauda: amostras frias a oeste, água e baterias a leste, arca no fundo.
    E(c, 34, f, 62, "ad_astra:cryo_freezer", "east")
    P(c, 34, f, 63, F("light_freezer", "east"))
    for z in (64, 65, 66):
        P(c, 34, f, z, birch)
        P(c, 34, f + 1, z, S("supplementaries:jar", facing="east", light_level="0", waterlogged=False) if z != 65 else S(RF + "birch_crate", open=False))
    E(c, 40, f, 62, "mekanism:electric_pump", "west")
    E(c, 40, f, 63, "mekanism:basic_fluid_tank")
    E(c, 40, f + 1, 63, "mekanism:basic_fluid_tank")
    E(c, 40, f, 65, "immersiveengineering:capacitor_mv")
    E(c, 40, f, 66, "immersiveengineering:capacitor_mv")
    k.fill(c, 35, f, 68, 39, f + 2, 68, PIPES, keep=True)
    k.fill(c, 36, f, 68, 38, f + 1, 68, PANEL)
    chest(c, m, f, 67, LOOT, "north")

    # Alojamento: três beliches feitos ao norte, copa ao sul.
    for x, col in ((21, "light_blue"), (23, "white"), (25, "light_blue")):
        bunk(c, x, f, 35, "east", col)
    for x, n in ((21, "birch_storage_cabinet"), (22, "light_fridge"), (23, "white_kitchen_drawer"), (24, "white_kitchen_sink"), (25, "light_stove"), (26, "white_kitchen_drawer")):
        P(c, x, f, 39, F(n, "north"))
    P(c, 23, f + 1, 39, F("light_microwave", "north"))
    P(c, 26, f + 1, 39, S("handcrafted:white_plate", facing="north", pieces="6", waterlogged=False))
    for x in (22, 23, 24):
        P(c, x, f + 2, 39, F("white_kitchen_storage_cabinet", "north"))
    tables(c, f, ((27, 39), (27, 35)))
    chair(c, 27, f, 38, "south")
    chair(c, 27, f, 36, "north")
    # Nave de resgate: piloto, maca, armário. O manche ficou destravado.
    for z in (36, 38):
        desk(c, 8, f, z, "east", "computercraft:monitor_normal")
    P(c, 8, f, m, k.stair("minecraft:polished_andesite_stairs", "west", "top"))
    E(c, 8, f + 1, m, "simulated:throttle_lever", "east", face="floor")
    P(c, 9, f, m, S("create:red_seat", waterlogged=False))
    chest(c, 10, f, 36, LOOT, "south")
    P(c, 10, f, 38, F("birch_storage_cabinet", "north"))
    for x, part in ((14, "head"), (15, "foot")):
        P(c, x, f, 38, S("minecraft:white_bed", facing="west", part=part, occupied=False))
    for x in (13, 14):
        P(c, x, f, 36, S("create:red_seat", waterlogged=False))
    E(c, 15, f, 36, "mekanism:basic_chemical_tank", "south")

    # Vestiário e câmara da eclusa leste. Um gancho está vazio.
    for x, z in ((46, 34), (47, 34), (46, 40)):
        suit(c, x, f, z)
    P(c, 47, f + 2, 40, S(SHELF, facing="north", waterlogged=False))
    P(c, 47, f, 40, S("create:light_blue_seat", waterlogged=False))
    E(c, 49, f, 34, "ad_astra:oxygen_loader", "south")
    E(c, 51, f, 34, "ad_astra:oxygen_sensor", "south")
    E(c, 49, f, 40, "ad_astra:oxygen_distributor", "north", face="floor")
    P(c, 51, f, 40, birch)
    # Eclusa da entrada principal: bagagem fechada em fila junto à parede.
    bags(c, ((36, 42), (36, 43), (36, 44)), 4)
    k.put(c, m, 7, 43, BLUE)

    # Torre: comando e comunicações.
    for x, t in ((39, "computercraft:monitor_normal"), (38, "computercraft:computer_advanced"), (37, "computercraft:monitor_normal")):
        desk(c, x, 21, 35, "south", t)
    P(c, 38, 21, 36, S("create:light_blue_seat", waterlogged=False))
    E(c, 35, 21, 37, "ad_astra:radio", "east")
    rack(c, 35, 21, 38, "east", 3)
    desk(c, 35, 21, 39, "north", "computercraft:speaker")
    P(c, 36, 21, 39, S("minecraft:lectern", facing="north", has_book=False, powered=False))
    P(c, 37, 21, 39, S("create:light_blue_seat", waterlogged=False))
    k.put(c, 37, 23, 40, S("supplementaries:clock_block", facing="north", hour="0", two_faced=False, waterlogged=False))
    chest(c, 39, 21, 39, LOOT, "west")
    k.fill(c, 39, 24, 36, 39, 26, 36, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
    k.put(c, 39, 24, 36, LAMP)

    # Porão: suporte de vida a leste e ao norte, energia a oeste, carga amarrada ao sul.
    E(c, 37, 4, 34, "ad_astra:oxygen_loader", "south")
    E(c, 38, 4, 34, "ad_astra:water_pump", "south")
    k.fill(c, 36, 4, 34, 36, 8, 34, PIPES, keep=True)
    chest(c, 39, 4, 35, LOOT, "west")
    E(c, 40, 4, 36, "mekanism:basic_fluid_tank")
    E(c, 40, 5, 36, "mekanism:basic_fluid_tank")
    E(c, 40, 4, 37, "mekanism:electrolytic_separator", "west")
    E(c, 40, 4, 38, "mekanism:basic_chemical_tank", "west")
    E(c, 34, 4, 37, "immersiveengineering:capacitor_hv")
    E(c, 34, 4, 38, "ad_astra:gravity_normalizer", "east", face="floor")
    for x in (35, 39):
        P(c, x, 4, 39, birch)
        P(c, x, 5, 39, S(RF + "birch_crate", open=False))
        P(c, x, 4, 40, birch)
        P(c, x, 6, 39, S("minecraft:iron_bars", waterlogged=False))

    lamp(c, *[(m, f, z) for z in (13, 20, 25, 49, 54, 58, 65)], *[(x, f, m) for x in (11, 14, 23, 26, 46, 50)],
         (m, f, m), (38, 21, 38), (37, 21, 36), (m, 4, m), (38, 4, 39))


# ------------------------------------------------------------------ cargueiro

def hull_cells(c, x1, x2, cz, bow=11):
    """Casco de navio: quilha em V, costado reto, borda recolhida e proa em cunha que sobe."""
    H = Hull(c)
    prof = {4: 2, 5: 3, 6: 4, 14: 5, 15: 4}
    for x in range(x1, x2 + 1):
        t = min(1, (x - x1 + 1) / bow)
        low = 4 + round((1 - t) ** 1.5 * 8)
        for y in range(low, 16):
            w = prof.get(y, 5) if t == 1 else min(prof.get(y, 5), prof.get(4 + max(0, y - low), 5)) * t ** .7
            for z in range(-round(w), round(w) + 1):
                H.cells.add((x, y, cz + z))
    return H


def box(c, x, y, z, color, n=10, h=4, w=4, vault=False):
    """Contêiner oco n × h × w de chapa ondulada estática, com cantoneiras de aço. Devolve o miolo. vault=True usa o cofre
    do Create, que tem entidade, inventário e tick por bloco: só para as pilhas pequenas que valem o resgate."""
    s = S(f"createdeco:{color}_shipping_container", axis="x", large=False) if vault else \
        S(f"dndecor:{color}_sheet_metal", axis="y", north=False, south=False, east=False, west=False)
    core = []
    for i in range(n):
        for v in range(h):
            for u in range(w):
                edge = (i in (0, n - 1)) + (v in (0, h - 1)) + (u in (0, w - 1))
                k.put(c, x + i, y + v, z + u, AIR if not edge else DARK if edge == 3 else s)
                if not edge:
                    core.append((x + i, y + v, z + u))
    return core


def corrugate(c):
    """Emenda as chapas onduladas: o estado do pilar conectado precisa vir pronto no NBT."""
    for (x, y, z), (name, _, nbt) in list(c.blocks.items()):
        if name.startswith("dndecor:") and name.endswith("_sheet_metal"):
            k.put(c, x, y, z, S(name, axis="y", **{d: k.get(c, x + a, y, z + b) == name for d, a, b in (
                ("north", 0, -1), ("south", 0, 1), ("east", 1, 0), ("west", -1, 0))}), nbt)


@template("orbital_derelict_freighter_f19", floors=[("Doca de proa e porões", 3, 9, 8), ("Convés e passarelas", 10, 15, 12), ("Superestrutura e pórtico", 15, 19, 18), ("Ponte", 20, 26, 22)])
def freighter():
    rng = random.Random(2102)
    c = canvas(75, 31, 49)
    f, za, zb = 11, 9, 39
    A, B = hull_cells(c, 2, 65, za), hull_cells(c, 1, 65, zb)

    def plating(seed):
        def skin(x, y, z):
            q = noise(seed, x + z, y * 1.6, 3.4)
            if x >= 62:
                return DARK if x != 64 else COPPER
            if y <= 6:
                return RUST if q > .74 else OXIDE
            if x % 9 == 4:
                return CASING
            if y in (12, 13) and 14 < x < 60 and x % 9 not in (3, 5):
                return PALE
            if y == 14 or y == 15 and 14 < x < 60 and x % 9 in (0, 8):
                return MID
            return RUST if q > .8 else PLATES if (x // 3 + y // 2) % 3 == 0 else STEEL
        return skin
    for H, s in ((A, 3), (B, 8)):
        H.shell(plating(s))
        H.deck(6, PLATE, below=STEELSCAF)
        H.deck(10, PLATE)
        for (x, y, z) in list(H.skin):                                   # verdugo saliente em torno do costado
            if y == 10 and x < 62:
                for d in (-1, 1):
                    if (x, y, z + d) not in H.cells:
                        k.put(c, x, y, z + d, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"), keep=True)

    # Doca de proa rebaixada, camada 3 (Y=148): pouso até a borda oeste, entre dois radiadores em funil.
    for x in range(0, 12):
        for z in range(16, 33):
            u, v = x - 5, z - 24
            half = 8 - max(0, x - 5) // 2
            cut = max(0, 3 - x) + max(0, abs(v) - half + 3)
            if abs(v) > half or cut > 4:
                continue
            d = max(abs(u), abs(v), (abs(u) + abs(v)) / 1.4)
            rim = x == 0 or abs(v) == half or cut == 4
            k.put(c, x, 3, z, HAZARD if rim else WHITE if abs(d - 4) < .5 or u == 0 and abs(v) < 2 or v == 0 and abs(u) < 2 else "minecraft:gray_concrete")
            if x % 3 == 1 or v == 0:
                k.put(c, x, 2, z, STEELSCAF)
    for z in (19, 29):
        k.put(c, 2, 3, z, BLUE)
        k.put(c, 9, 3, z, BLUE)
    lock = Hull(c)
    for y in range(3, 10):
        w = 4 if 4 <= y <= 8 else 3
        lock.box(12, y, 24 - w, 23, y, 24 + w)

    # Travessas: viga-caixão de três de largura com pórtico por cima; passarela central ligando todas.
    beams = (11, 24, 37, 50, 61)
    for a in beams:
        for z in range(15, 34):
            k.fill(c, a, 10, z, a + 2, 10, z, PLATE)
            for x in (a, a + 2):
                k.put(c, x, 7, z, STEEL)
                k.put(c, x, 9 if z % 3 else 8, z, STEELSCAF)
                k.put(c, x, 8 if z % 3 else 9, z, STEELSCAF if z % 3 == 0 else AIR)
                if not 22 < z < 26:
                    k.put(c, x, 11, z, GUARD)
            k.put(c, a + 1, 15, z, STEEL)
        for cz, s in ((za, 1), (zb, -1)):
            z = cz + s * 5
            k.door(c, a + 1, f, z, DOOR, "south" if s < 0 else "north")
            for x in (a, a + 2):
                k.fill(c, x, 11, z, x, 13, z, HAZARD)
            k.put(c, a + 1, 13, z, BLUE)
            k.fill(c, a, 11, z + s, a + 2, 14, z + s, STEELSCAF)        # colar da travessa no costado
            k.fill(c, a + 1, 11, z + s, a + 1, 12, z + s, AIR)
    for x in range(10, 64):
        for z in (23, 24, 25):
            k.put(c, x, 10, z, GRATE if x % 13 not in (11, 12, 0) else PLATE)
        if not any(a <= x <= a + 2 for a in beams) and x > 10:
            for z in (23, 25):
                k.put(c, x, 11, z, GUARD)
            k.put(c, x, 9, 24, STEELSCAF)
    k.put(c, 37, 10, 24, STEEL)
    k.fill(c, 10, 10, 23, 10, 11, 25, GUARD)

    # Eclusa central pendurada na passarela: da doca de proa sobe-se por dentro até as travessas.
    lock.shell(lambda x, y, z: HAZARD if x == 12 and abs(z - 24) > 2 else STEEL if x in (12, 17, 23) or y in (3, 9) else GLASS2 if y == 6 and abs(z - 24) == 4 and x % 5 in (0, 4) else CASING)
    for (x, y, z) in lock.void:
        if y == 4 and abs(z - 24) == 3:
            k.put(c, x, y, z, STEELSCAF)
    k.fill(c, 12, 4, 23, 12, 6, 25, STEEL)
    k.door(c, 12, 4, 24, DOOR, "west")
    k.put(c, 12, 6, 24, BLUE)
    lock.bulkhead("x", 17, PANEL, (17, 24), 4, "west")
    k.fill(c, 22, 4, 24, 22, 10, 24, S("ad_astra:steel_pillar", axis="y"))
    ladder(c, 21, 4, 10, 24, "west")
    k.fill(c, 21, 11, 24, 21, 12, 24, AIR)
    for s in (-1, 1):                                                   # radiadores em funil dos dois lados da doca
        for x in range(0, 13):
            z = 24 + s * (9 - (x > 5) - (x > 9))
            for y in range(1, 13):
                edge = y in (1, 12) or x in (0, 6, 12)
                k.put(c, x, y, z, COPPER if edge else STEELSCAF if y == 3 else "minecraft:smooth_quartz" if y % 2 else MID)
            if x in (0, 6, 12):
                k.put(c, x, 13, z, BLUE)
                strut(c, (x, 3, 24 + s * 6), (x, 3, z), STEELSCAF, keep=True)
        for x in (7, 11):                                               # tirantes até os cascos
            for y in (5, 11):
                strut(c, (x, y, 24 + s * 8), (x, y, 24 + s * 13), STEELSCAF, keep=True)

    # Carga: trilhos no nível da passarela, contêineres acima e abaixo, com vagas vazias.
    for z in (17, 31):
        k.fill(c, 14, 10, z, 49, 10, z, STEELSCAF, keep=True)
    for z in (20, 28):
        k.fill(c, 14, 10, z, 49, 10, z, STEELSCAF, keep=True)
    cores = []
    for x, y, z, col in ((14, 6, 15, "blue"), (14, 11, 15, "red"), (14, 6, 30, "orange"), (14, 11, 30, "cyan"),
                         (27, 6, 15, "yellow"), (27, 6, 26, "red"), (27, 11, 30, "yellow"), (27, 6, 30, "blue"),
                         (40, 6, 19, "orange"), (40, 11, 15, "green"), (40, 6, 30, "red"), (40, 6, 15, "blue"),
                         (14, 15, 15, "blue"), (14, 15, 30, "orange"), (27, 15, 26, "red"), (27, 15, 30, "blue"), (40, 15, 15, "orange")):
        cores += box(c, x, y, z, col)
    # Três contêineres abertos: verde e cinza dão para a passarela, o amarelo para a terceira travessa.
    for x, z, col in ((27, 26, "green"), (27, 19, "gray"), (40, 30, "yellow")):
        box(c, x, 11, z, col)
    for z in (22, 26):
        k.fill(c, 31, 12, z, 32, 13, z, AIR)
        k.fill(c, 31, 11, 24 + (z - 24) // 2, 32, 11, 24 + (z - 24) // 2, AIR)
    k.fill(c, 40, 12, 31, 40, 13, 32, AIR)
    k.fill(c, 39, 11, 31, 39, 11, 32, AIR)
    # Tanques de propelente na última baia.
    for z in (18, 30):
        T = Hull(c).ball(56, 11, z, 3.6)
        T.shell(lambda x, y, z: STEEL if x == 56 else COPPER if y == 11 else IRON, MID)
        for x in (54, 58):
            for q in (22, 26):
                strut(c, (x, 9, q), (x, 9, z), STEELSCAF, keep=True)

    # Casco sul aberto: chapas retiradas do costado de fora e do teto; cavernas e longarinas à mostra.
    for (x, y, z) in list(B.skin):
        side = z > zb + 1 and y > 5 or y >= 14
        e = 1.8 * noise(23, y * 2, z, 2.5)
        if side and 19 + e < x < 45 - e:
            rib = (x - 20) % 4 == 0
            k.put(c, x, y, z, MID if rib else STEELSCAF if y == 13 and z > zb else AIR)
            if rib and z > zb + 1:
                k.put(c, x, y, z - 1, STEELSCAF, keep=y != 10 and y != 6)
    for (x, y, z) in B.skin:                                            # forro claro da parede que sobrou
        if 19 < x < 45 and z < zb - 1 and 7 <= y <= 13 and (x, y, z + 1) in B.void:
            k.put(c, x, y, z + 1, "minecraft:light_gray_concrete" if x % 4 else MID)
    for x in (25, 38):                                                  # o forro não tampa as portas das travessas
        k.fill(c, x, 11, zb - 4, x, 12, zb - 4, AIR)
    for x in range(20, 45):                                             # convés recuado: o porão aparece
        k.fill(c, x, 6, zb - 2, x, 6, zb + 3, "minecraft:light_gray_concrete")
        k.put(c, x, 10, zb + 6, AIR)                                    # sem verdugo no vão
        if x % 4:
            k.fill(c, x, 10, zb + 2, x, 10, zb + 4, AIR)
        k.put(c, x, 11, zb + 1, GUARD)
    for x, z, col, h in ((21, zb + 2, "yellow", 2), (25, zb + 2, "red", 3), (33, zb + 2, "blue", 3), (41, zb + 2, "orange", 2)):
        box(c, x, 7, z, col, 3, h, 2, vault=h == 3)                     # cofres de verdade: 20 blocos
    for x, y, z in ((30, 9, 47), (36, 13, 47), (25, 6, 47)):            # chapas soltas ao lado do rasgo
        k.put(c, x, y, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))
        k.put(c, x + 1, y, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))

    # Superestrutura no casco norte: bloco de serviço, ponte em balanço sobre a carga, chaminé e mastro.
    S1 = Hull(c).box(18, 15, 5, 33, 20, 13)
    S1.shell(lambda x, y, z: STEEL if y == 15 or x in (18, 33) and z in (5, 13) else GLASS2 if y == 18 and (x + z) % 3 and x < 32 else MID if y < 18 else PALE)
    S1.deck(15, PLATE)
    S2 = Hull(c)
    for y in range(20, 27):
        o = (0, 0, 1, 2, 2, 1, 0)[y - 20]
        S2.box(17 - o, y, 3, 29, y, 19 + (o > 0))
    S2.shell(lambda x, y, z: STEEL if y == 20 else GLASS2 if y in (22, 23, 24) and (z % 4 != 3 if x < 18 else x % 4 != 1) else LBLUE if y == 25 and x < 18 else PALE)
    S2.deck(20, PLATE)
    for x, fc in ((18, "west"), (33, "east")):                          # saídas para o convés de cima
        k.door(c, x, 16, 9, DOOR, fc)
    for x in (19, 27):
        strut(c, (x, 19, 14), (x, 16, 13), STEEL, keep=True)
        strut(c, (x, 19, 18), (x, 14, 14), STEELSCAF, keep=True)
    k.fill(c, 30, 21, 6, 33, 21, 12, STEELSCAF)
    k.fill(c, 31, 21, 7, 33, 25, 10, CASING)
    k.fill(c, 31, 24, 7, 33, 24, 10, OXIDE)
    k.fill(c, 26, 27, 9, 26, 29, 9, STEELSCAF)
    k.fill(c, 26, 29, 6, 26, 29, 12, PALE)
    k.put(c, 26, 30, 9, "minecraft:red_stained_glass")
    dish(c, 21, 27, 15, 2.4, 1, PALE, IRON, feed=False)
    k.fill(c, 19, 27, 5, 28, 27, 11, MID)                               # teto escalonado e respiros
    k.fill(c, 21, 28, 6, 22, 28, 9, PIPES)
    for x, z in ((40, za), (50, za), (56, za), (13, za), (14, zb), (48, zb)):   # tampas de escotilha no teto dos cascos
        k.fill(c, x - 2, 16, z - 1, x + 1, 16, z + 1, MID)
        k.fill(c, x - 1, 16, z, x, 16, z, HAZARD)
    ladder(c, 30, 11, 20, 12, "west")
    k.fill(c, 31, 11, 12, 31, 20, 12, STEEL)
    k.fill(c, 28, 21, 12, 29, 22, 12, AIR)
    k.fill(c, 30, 21, 11, 30, 23, 13, PALE)
    k.fill(c, 30, 20, 12, 30, 22, 12, AIR)
    k.put(c, 30, 20, 12, S("minecraft:ladder", facing="west", waterlogged=False))
    k.put(c, 30, 23, 12, PALE)
    k.fill(c, 31, 21, 12, 31, 23, 12, PALE)

    # Pórtico rolante amarelo, com um contêiner ainda no gancho sobre a vaga vazia.
    for x in (44, 47):
        for z in (za + 2, zb - 2):
            k.fill(c, x, 16, z, x, 22, z, YELLOW)
        k.fill(c, x, 23, 5, x, 23, 43, YELLOW)
        for z in range(6, 43, 4):
            k.put(c, x, 24, z, STEELSCAF)
    for z in (za + 2, zb - 2):
        k.fill(c, 43, 16, z, 48, 16, z, DARK)
        k.fill(c, 44, 19 if z < 24 else 21, z, 47, 19 if z < 24 else 21, z, YELLOW)
    for z in (5, 43):
        k.fill(c, 45, 23, z, 46, 23, z, YELLOW)
    k.fill(c, 44, 24, 25, 47, 25, 28, CASING)
    k.fill(c, 45, 22, 26, 46, 23, 27, DARK)
    for x, z in ((43, 25), (48, 28), (43, 28), (48, 25)):
        k.fill(c, x, 21, z, x, 21, z, STEELSCAF)
    k.fill(c, 43, 21, 26, 48, 21, 27, STEELSCAF)
    k.fill(c, 43, 21, 25, 48, 21, 28, STEELSCAF)
    cores += box(c, 41, 17, 25, "red")
    # Cabine do operador, presa às pernas sul do pórtico; sobe-se do teto do casco por entre elas.
    for x in range(43, 49):
        for z in range(32, 37):
            for y in range(17, 22):
                rim = (x in (43, 48)) + (z in (32, 36)) + (y in (17, 21))
                if rim:
                    k.put(c, x, y, z, YELLOW if rim > 1 else PLATE if y == 17 else GLASS2 if y in (19, 20) and z < 36 else MID)
                else:
                    k.put(c, x, y, z, AIR)
    k.fill(c, 45, 16, 37, 46, 20, 37, AIR)
    k.fill(c, 45, 16, 36, 45, 17, 36, STEEL)
    ladder(c, 45, 16, 17, 37, "south")
    k.fill(c, 46, 16, 37, 46, 17, 37, STEEL)
    k.door(c, 46, 18, 36, DOOR, "south")

    # Popa: praça de máquinas, dois sinos gigantes nos cascos, dois menores no quadro central e aletas de calor.
    for cz in (za, zb):
        bell(c, "x", 66, 1, 10, cz, 2.6, 6, 9, DARK, COPPER)
        k.fill(c, 66, 9, cz - 1, 68, 11, cz + 1, PIPES)
        for y, z in ((5, cz - 3), (5, cz + 3), (15, cz - 3), (15, cz + 3)):
            k.fill(c, 60, y, z, 66, y, z, PIPES)
    k.fill(c, 61, 7, 15, 64, 13, 33, CASING, keep=True)
    k.fill(c, 61, 11, 16, 63, 12, 32, AIR)
    k.fill(c, 62, 11, 15, 62, 12, 33, AIR)
    k.fill(c, 61, 14, 15, 64, 14, 33, STEEL)
    k.fill(c, 60, 11, 23, 60, 13, 25, HAZARD)
    k.fill(c, 60, 11, 24, 60, 12, 24, AIR)
    k.door(c, 60, f, 24, DOOR, "west")
    for z in (19, 29):
        bell(c, "x", 65, 1, 10, z, 1.6, 3.8, 10, DARK, COPPER)
        k.fill(c, 65, 10, z, 66, 10, z, PIPES)
    for z, x1, h in ((zb - 3, 50, 9), (zb + 3, 50, 7)):                 # radiadores verticais, só no casco sul
        for x in range(x1, 62):
            for y in range(16, 16 + h):
                if y == 16 and (x - x1) % 4 or x - x1 < (y - 16) // 2:
                    continue
                k.put(c, x, y, z, COPPER if y == 15 + h else STEELSCAF if (x - x1) % 4 == 0 else MID)
    # Escadas do convés ao porão nos dois cascos.
    for x, z in ((16, za - 3), (56, za - 3), (15, zb - 3), (55, zb - 3)):
        k.fill(c, x + 1, 7, z, x + 1, 9, z, STEEL)
        ladder(c, x, 7, 10, z, "west")

    freighter_rooms(c, A, B, rng)
    for p in cores:                                                     # contêiner fechado é oco: nada de escora por dentro
        k.put(c, *p, AIR)
    corrugate(c)
    return c


def partition(c, H, axis, a, y1, y2, doors=(), zone=None, state=PALE):
    """Divisória leve dentro do casco. doors = [(x, z, pés)] com porta comum."""
    i = "xyz".index(axis)
    for q in H.void:
        if q[i] == a and y1 <= q[1] <= y2 and k.is_air(c, *q) and q not in k.protected(c) and (zone is None or zone(q[0], q[2])):
            k.put(c, *q, state)
    for x, z, y in doors:
        k.door(c, x, y, z, DOOR, "west" if axis == "x" else "south")


def lashed(c, x, y, z, n, h, rng):
    """Pilha de caixas amarrada: rede de grades por cima e cinta nas pontas."""
    for i in range(n):
        for v in range(h):
            P(c, x + i, y + v, z, rng.choice((S("minecraft:barrel", facing="up", open=False), "immersiveengineering:crate", "factory_blocks:metalbox", S(RF + "birch_crate", open=False))))
        P(c, x + i, y + h, z, S("minecraft:iron_bars", waterlogged=False))


def freighter_rooms(c, A, B, rng):
    """Interior: doca, casco norte habitável, casco sul de carga, superestrutura, ponte, pórtico e praça de máquinas."""
    f, za, zb = 11, 9, 39
    barrel = S("minecraft:barrel", facing="up", open=False)
    seat = lambda col="light_blue": S(f"create:{col}_seat", waterlogged=False)  # noqa: E731

    floor(c, 10, 19, 5, 32, 10, "minecraft:spruce_planks")
    floor(c, 10, 34, 5, 44, 10, "minecraft:light_gray_concrete", "minecraft:white_concrete")
    floor(c, 10, 46, 5, 53, 10, "minecraft:polished_andesite")
    floor(c, 10, 2, 35, 17, 43, "minecraft:spruce_planks")
    floor(c, 15, 19, 6, 25, 12, "minecraft:spruce_planks")
    floor(c, 15, 27, 6, 32, 12, "minecraft:light_gray_concrete", "minecraft:white_concrete")
    floor(c, 20, 18, 4, 28, 18, "minecraft:gray_concrete", "minecraft:polished_andesite")
    # Eclusa central da doca: trajes e bagagem fechada, com a saída livre.
    for x, z in ((18, 26), (19, 26), (18, 22)):
        suit(c, x, 5, z) if not k.is_air(c, x, 4, z) else suit(c, x, 4, z)
    P(c, 19, 4, 22, seat("orange"))
    P(c, 19, 6, 22, S(SHELF, facing="south", waterlogged=False))
    E(c, 14, 4, 26, "ad_astra:oxygen_loader", "north")
    E(c, 15, 4, 26, "ad_astra:oxygen_distributor", "north", face="floor")
    bags(c, ((13, 22), (14, 22), (15, 22), (16, 22)), 4)

    # ---- casco norte, convés: corredor junto ao costado interno e salas para o lado de fora
    room_zone = lambda x, z: 15 <= x <= 53 and z <= 11  # noqa: E731
    partition(c, A, "z", 11, 11, 14, ((16, 11, f), (20, 11, f), (25, 11, f), (32, 11, f), (35, 11, f), (41, 11, f), (49, 11, f)), room_zone)
    for x in (18, 23, 28, 33, 37, 45):
        partition(c, A, "x", x, 11, 14, (), lambda x, z: z < 11)
    for x in (14, 54):
        partition(c, A, "x", x, 11, 14, ((x, 12, f),), None, STEEL)
    # Vestíbulo de proa
    for x in (9, 10):
        P(c, x, f, 6, F("birch_storage_cabinet", "south"))
    suit(c, 11, f, 6)
    P(c, 6, f, 8, seat("gray"))
    P(c, 6, f, 10, seat("gray"))
    P(c, 13, f, 6, "minecraft:potted_bamboo")
    P(c, 5, f, za, S("minecraft:bell", attachment="floor", facing="west", powered=False))
    # Patamar da escada: pia e armário
    P(c, 15, f, 9, F("white_basin", "east"))
    P(c, 17, f, 9, F("birch_storage_cabinet", "west"))
    # Cabines: duas da tripulação, uma do capitão
    for x, col in ((19, "orange"), (24, "gray")):
        bunk(c, x + 1, f, 5, "east", col, "spruce")
        P(c, x + 3, f, 5, F("birch_storage_cabinet", "south"))
        P(c, x, f, 8, F("birch_desk", "east"))
        P(c, x, f + 1, 8, S("minecraft:white_candle", candles="1", lit=False, waterlogged=False))
        chair(c, x + 1, f, 8, "west")
        P(c, x + 3, f, 9, F("birch_storage_cabinet", "west"))
    P(c, 29, f, 6, S("minecraft:blue_bed", facing="north", part="foot", occupied=False))
    P(c, 29, f, 5, S("minecraft:blue_bed", facing="north", part="head", occupied=False))
    tables(c, f, ((31, 5), (32, 5)))
    chair(c, 31, f, 6, "north")
    P(c, 32, f + 1, 5, S("supplementaries:globe_sepia", facing="south", powered=False, rotation="0", waterlogged=False))
    P(c, 32, f, 7, "minecraft:bookshelf")
    P(c, 32, f + 1, 7, "minecraft:bookshelf")
    P(c, 29, f, 9, F("birch_storage_cabinet", "east"))
    # Banheiro
    P(c, 34, f, 6, F("white_toilet", "east"))
    P(c, 34, f, 8, F("white_basin", "east"))
    P(c, 36, f, 5, F("white_bath", "south", type="head"))
    P(c, 36, f, 6, F("white_bath", "south", type="bottom"))
    # Cozinha e refeitório: louça empilhada, cadeiras encostadas
    for x, n in ((38, "light_fridge"), (39, "white_kitchen_drawer"), (40, "white_kitchen_sink"), (41, "white_kitchen_drawer"), (42, "light_stove"), (43, "white_kitchen_drawer"), (44, "light_freezer")):
        P(c, x, f, 5, F(n, "south"))
    P(c, 39, f + 1, 5, S("handcrafted:white_plate", facing="south", pieces="6", waterlogged=False))
    P(c, 43, f + 1, 5, F("light_microwave", "south"))
    P(c, 42, f + 2, 5, F("light_range_hood", "south"))
    for x in (39, 40, 41):
        P(c, x, f + 2, 5, F("white_kitchen_storage_cabinet", "south"))
    tables(c, f, [(x, z) for x in (40, 41, 42) for z in (8,)])
    for x in (40, 42):
        chair(c, x, f, 7, "south")
        chair(c, x, f, 9, "north")
    P(c, 40, f + 1, 8, S("handcrafted:white_cup", facing="south", pieces="6", waterlogged=False))
    P(c, 38, f, 9, F("television", "east"))
    # Oficina: bancada corrida, ferramentas na parede e uma peça de reserva no berço
    for x, b_ in ((46, "minecraft:smithing_table"), (47, F("workbench", "south")), (48, S("minecraft:stonecutter", facing="south")), (49, S("minecraft:grindstone", face="floor", facing="south")), (50, "minecraft:crafting_table")):
        P(c, x, f, 5, b_)
    for x in range(46, 51):
        P(c, x, f + 2, 5, S(SHELF, facing="south", waterlogged=False))
    E(c, 52, f, 5, "mekanism:precision_sawmill", "south")
    E(c, 53, f, 5, "mekanism:energized_smelter", "south")
    P(c, 53, f, 7, S("immersiveengineering:toolbox_block", facing="west"))
    P(c, 47, f, 8, k.slab(RIM, "top"))
    P(c, 48, f, 8, k.slab(RIM, "top"))
    E(c, 47, f + 1, 8, "rocketnautics:rcs_thruster", "west")
    P(c, 46, f, 9, barrel)
    rack(c, 53, f, 9, "west", 3)
    P(c, 24, f, 13, S("minecraft:potted_fern"))

    # Costado externo: vigias das cabines, linha de tubos com braçadeiras, respiros e degraus de manutenção
    for x in (20, 21, 25, 26, 30, 31, 40, 41, 43, 47, 49, 51):
        k.put(c, x, 12, 4, GLASS)
    for x in range(19, 58):
        k.put(c, x, 8, 3, STEEL if x % 9 == 4 else PIPES)
    for x in (22, 31, 40, 49, 58):
        k.fill(c, x, 7, 3, x, 13, 3, CASING)
    for x in (27, 36, 45, 54):
        k.fill(c, x, 11, 3, x + 1, 11, 3, "factory_blocks:vent")
    for x in (24, 33, 42, 51):
        k.put(c, x, 14, 3, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"), keep=True)
    for y in range(6, 15):
        k.put(c, 16, y, 3, S("minecraft:ladder", facing="north", waterlogged=False))
    k.fill(c, 13, 12, 3, 14, 13, 3, LBLUE)                              # luz de posição e faixa da Atlas
    k.put(c, 12, 12, 3, BLUE)

    # ---- praças de máquinas nos dois cascos, corredor entre motores
    for cz, near in ((za, 5), (zb, 43)):
        s = 1 if cz == za else -1
        k.fill(c, 58, 11, cz - 2, 64, 13, cz + 2, DARK, keep=True)       # cabeça do motor
        for x in (60, 63):
            for (u, v) in ((-2, 11), (-2, 12), (-2, 13), (2, 11), (2, 12), (2, 13), (0, 13), (-1, 13), (1, 13)):
                k.put(c, x, v, cz + u, COPPER)
        k.fill(c, 58, 11, cz - 1, 58, 12, cz + 1, "factory_blocks:fan")
        k.put(c, 58, 13, cz, HAZARD)
        E(c, 59, 11, near, "immersiveengineering:capacitor_hv")
        P(c, 61, 11, near, CASING)
        E(c, 63, 11, near, "mekanism:basic_fluid_tank")
        E(c, 64, 11, near, "mekanism:electric_pump", "west")
        P(c, 61, 12, near, PIPES)
        k.fill(c, 60, 14, cz, 60, 14, cz + 2 * s, PIPES, keep=True)
    for z, t in ((8, "computercraft:monitor_normal"), (9, "computercraft:computer_normal"), (10, "computercraft:monitor_normal")):
        desk(c, 55, f, z, "east", t)
    P(c, 56, f, 9, seat("orange"))
    for z in (16, 17, 20, 21, 27, 28, 31, 32):                          # linhas entre os motores centrais
        k.fill(c, 63, 11, z, 63, 12, z, PIPES)
    for z in (18, 30):
        E(c, 63, 11, z, "mekanism:basic_chemical_tank", "west")
    for z in (17, 24, 31):
        k.put(c, 62, 13, z, BLUE)

    # ---- casco norte, porão: mantimentos, água, reserva elétrica
    for x in (22, 42):
        partition(c, A, "x", x, 7, 9, ((x, 9, 7),), None, STEEL)
    for x, n in ((11, 2), (14, 2), (18, 3)):
        lashed(c, x, 7, 12, n, 2 if x != 14 else 1, rng)
    lashed(c, 19, 7, 6, 2, 2, rng)
    for x1, wall in ((25, IRON), (32, ALU)):
        k.fill(c, x1, 7, 5, x1 + 4, 9, 7, wall, keep=True)
        for x in (x1, x1 + 2, x1 + 4):
            for y in (7, 8, 9):
                k.put(c, x, y, 7, COPPER if x == x1 + 2 else STEEL)
    E(c, 30, 7, 6, "mekanism:electric_pump", "south")
    E(c, 38, 7, 6, "ad_astra:water_pump", "south")
    k.fill(c, 30, 8, 5, 39, 8, 5, PIPES, keep=True)
    k.fill(c, 24, 7, 13, 40, 7, 13, PIPES, keep=True)
    for x in (46, 49):
        E(c, x, 7, 6, "immersiveengineering:capacitor_mv")
        P(c, x, 8, 6, "factory_blocks:circuit")
    E(c, 52, 7, 6, "mekanism:basic_energy_cube", "south")
    lashed(c, 45, 7, 12, 4, 1, rng)
    lashed(c, 58, 7, 12, 4, 2, rng)

    # ---- casco sul, convés: escritório de carga, passarela do porão aberto, bombas, geradores
    partition(c, B, "x", 18, 11, 14, ((18, 38, f),), None, STEEL)
    partition(c, B, "x", 46, 11, 14, ((46, 38, f),), None, STEEL)
    partition(c, B, "x", 54, 11, 14, ((54, 38, f),), None, STEEL)
    tables(c, f, ((8, 38), (8, 39), (9, 38), (9, 39)))
    for x, z, d in ((7, 38, "east"), (7, 39, "east"), (10, 39, "west")):
        chair(c, x, f, z, d)
    P(c, 8, f + 1, 38, S("minecraft:white_candle", candles="1", lit=False, waterlogged=False))
    for x in (12, 13, 14):
        P(c, x, f, 42, F("birch_storage_cabinet", "north"))
    desk(c, 15, f, 42, "north", "computercraft:computer_normal")
    desk(c, 16, f, 42, "north", "computercraft:printer")
    P(c, 15, f, 41, seat("orange"))
    P(c, 17, f, 40, S("minecraft:lectern", facing="west", has_book=False, powered=False))
    for z in (41, 42):
        P(c, 47, f, z, PIPES)
        P(c, 47, f + 1, z, PIPES)
    E(c, 48, f, 42, "mekanism:rotary_condensentrator", "north")
    E(c, 49, f, 42, "mekanism:basic_chemical_tank", "north")
    k.fill(c, 51, 11, 42, 51, 14, 42, STEEL)                            # escada do teto, para o pórtico
    k.put(c, 51, 15, 42, STEEL)
    ladder(c, 51, 11, 15, 41, "north")
    k.fill(c, 51, 16, 41, 51, 17, 41, AIR)
    P(c, 53, f, 42, F("birch_storage_cabinet", "north"))
    lashed(c, 48, f, 35, 2, 1, rng)
    lashed(c, 53, f, 35, 1, 2, rng)

    # ---- casco sul, porão em cavernas: carga amarrada, lastro e amarras
    partition(c, B, "x", 18, 7, 9, ((18, 38, 7),), None, STEEL)
    partition(c, B, "x", 46, 7, 9, ((46, 38, 7),), None, STEEL)
    for x, n, h in ((21, 3, 2), (29, 3, 1), (34, 2, 2)):
        lashed(c, x, 7, 36, n, h, rng)
    for x1, h in ((21, 2), (25, 3), (33, 3), (41, 2)):  # cintas das caixas até o piso
        k.fill(c, x1 + 1, 7, 40, x1 + 1, 6 + h, 40, S("minecraft:iron_bars", waterlogged=False), keep=True)
    chest(c, 40, 7, 36, LOOT, "south")
    for x in (7, 9, 11):
        k.fill(c, x, 7, 41, x, 9, 41, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
        P(c, x, 7, 42 if x > 9 else 40, DARK)
    lashed(c, 11, 7, 36, 3, 1, rng)
    for x in (49, 52):
        k.fill(c, x, 7, 41, x + 1, 9, 43, IRON, keep=True)
        k.fill(c, x, 8, 41, x + 1, 8, 41, COPPER)
    lashed(c, 58, 7, 42, 4, 1, rng)

    # ---- superestrutura: sala da tripulação e enfermaria
    for z in range(6, 13):
        for y in range(16, 20):
            k.put(c, 26, y, z, PALE, keep=True)
    k.door(c, 26, 16, 9, DOOR, "west")
    for x in (20, 21, 22):
        P(c, x, 16, 6, F("white_sofa", "south", shape="left" if x == 20 else "right" if x == 22 else "middle"))
    tables(c, 16, ((21, 11), (22, 11)))
    for x in (21, 22):
        chair(c, x, 16, 12, "north")
        chair(c, x, 16, 10, "south")
    P(c, 24, 16, 6, F("television", "south"))
    P(c, 25, 16, 12, "minecraft:bookshelf")
    P(c, 24, 16, 12, "minecraft:bookshelf")
    P(c, 19, 16, 12, "minecraft:potted_bamboo")
    for x in (28, 31):
        P(c, x, 16, 7, S("minecraft:white_bed", facing="north", part="foot", occupied=False))
        P(c, x, 16, 6, S("minecraft:white_bed", facing="north", part="head", occupied=False))
    P(c, 27, 16, 12, F("birch_storage_cabinet", "north"))
    P(c, 28, 16, 12, F("white_basin", "north"))
    P(c, 29, 16, 6, F("birch_storage_cabinet", "south"))
    P(c, 32, 16, 6, F("birch_storage_cabinet", "west"))

    # ---- ponte: timão no eixo, dois painéis, mesa de carga, rádio a estibordo
    for z, t in ((7, None), (8, "computercraft:computer_advanced"), (9, "computercraft:monitor_normal"),
                 (13, "computercraft:monitor_normal"), (14, "computercraft:computer_normal"), (15, None)):
        desk(c, 18, 21, z, "east", t)
    for z in (10, 12, 6, 16):
        desk(c, 18, 21, z, "east")
    desk(c, 18, 21, 11, "east", "simulated:navigation_table", "up")
    E(c, 18, 22, 10, "simulated:throttle_lever", "east", face="floor")
    E(c, 19, 21, 11, "simulated:steering_wheel", "east", on_floor=True)
    for z in (8, 14):
        P(c, 19, 21, z, seat())
    P(c, 21, 21, 11, seat())
    tables(c, 21, [(x, z) for x in (23, 24, 25) for z in (14, 15)], "dark_oak")
    P(c, 23, 22, 14, S("minecraft:white_candle", candles="1", lit=False, waterlogged=False))
    P(c, 25, 22, 15, S("supplementaries:globe", facing="west", powered=False, rotation="0", waterlogged=False))
    P(c, 24, 21, 13, S(RF + "white_stool"))
    P(c, 26, 21, 14, S(RF + "white_stool"))
    P(c, 22, 21, 15, S(RF + "white_stool"))
    for x, t in ((24, "ad_astra:radio"), (25, "computercraft:computer_normal"), (26, None)):
        desk(c, x, 21, 18, "north", t)
    P(c, 25, 21, 17, seat())
    rack(c, 28, 21, 18, "west", 3)
    rack(c, 28, 21, 17, "west", 3)
    P(c, 28, 21, 15, "minecraft:cartography_table")
    for x in (21, 22, 23):
        P(c, x, 21, 4, F("white_sofa", "south", shape="left" if x == 21 else "right" if x == 23 else "middle"))
    P(c, 19, 21, 4, "minecraft:potted_bamboo")
    P(c, 28, 21, 8, "minecraft:bookshelf")
    P(c, 28, 22, 8, "minecraft:bookshelf")
    k.put(c, 29, 23, 9, S("supplementaries:clock_block", facing="west", hour="0", two_faced=False, waterlogged=False))
    P(c, 22, 21, 9, S("minecraft:lectern", facing="west", has_book=False, powered=False))   # diário de bordo recolhido
    for z in (6, 16):
        P(c, 21, 21, z, seat("gray"))
    chest(c, 27, 21, 5, LOOT, "south")

    # ---- cabine do pórtico
    for x, t in ((44, "computercraft:monitor_normal"), (45, None), (46, None), (47, None)):
        desk(c, x, 18, 33, "south", t)
    E(c, 46, 19, 33, "simulated:throttle_lever", "south", face="floor")
    P(c, 45, 18, 34, seat("yellow"))
    P(c, 47, 18, 35, F("birch_storage_cabinet", "west"))
    k.put(c, 45, 21, 34, BLUE)

    # ---- contêineres abertos: peças (verde), rações (cinza), máquinas embaladas (amarelo)
    chest(c, 28, 12, 28, LOOT, "north")
    for x in (29, 34, 35):
        P(c, x, 12, 28, "immersiveengineering:crate" if x != 34 else barrel)
    P(c, 35, 13, 28, S("create:orange_toolbox", facing="north", waterlogged=False))
    P(c, 35, 12, 27, COPPER)
    E(c, 28, 12, 20, "ad_astra:cryo_freezer", "east")
    P(c, 28, 12, 21, F("light_freezer", "east"))
    for x in (30, 31, 32, 33, 34, 35):
        P(c, x, 12, 20, S(RF + "birch_crate", open=False) if x % 2 else "minecraft:dried_kelp_block")
        if x % 3:
            P(c, x, 13, 20, S("supplementaries:jar", facing="south", light_level="0", waterlogged=False))
    P(c, 35, 12, 21, barrel)
    for x, b_ in ((44, "mekanism:crusher"), (47, "ad_astra:compressor")):
        E(c, x, 12, 31, b_, "south")
        for u in (-1, 1):
            P(c, x + u, 12, 31, S("minecraft:iron_bars", waterlogged=False))
            P(c, x + u, 13, 31, S("minecraft:iron_bars", waterlogged=False))
        P(c, x, 13, 31, S("minecraft:iron_bars", waterlogged=False))
    P(c, 48, 12, 32, barrel)
    for x, y, z in ((32, 14, 27), (32, 14, 21), (44, 14, 32)):
        k.put(c, x, y, z, BLUE)

    for x in (19, 32, 45, 57):                                          # balizas no piso da passarela
        k.put(c, x, 10, 24, BLUE)

    # ---- luz em toda sala
    lamp(c, (8, f, za), (11, f, 9), (16, f, 8), (20, f, 8), (25, f, 8), (30, f, 8), (35, f, 7), (39, f, 8), (43, f, 8), (47, f, 8), (51, f, 8), (56, f, 8), (59, f, 12), (63, f, 12),
         *[(x, f, 12) for x in (19, 27, 36, 44, 52)], (8, f, zb), (14, f, zb), (48, f, zb), (52, f, zb), (56, f, zb), (59, f, 36), (63, f, 36))
    lamp(c, *[(x, 7, za) for x in (10, 14, 19, 26, 32, 38, 46, 52, 58, 63)], *[(x, 7, zb) for x in (7, 13, 20, 26, 32, 38, 43, 50, 56, 62)])
    lamp(c, (22, 16, 8), (29, 16, 9), (32, 16, 10), (20, 21, 7), (20, 21, 15), (25, 21, 9), (25, 21, 16), (15, 4, 24), (19, 4, 24))
