"""Biosfera marciana (Atlas Aerospace): ecossistema fechado, floresta e horta sob vidro de arestas retas.

a: pirâmide escalonada com floresta em patamares, pirâmide de cultivo, pulmão facetado e moradia de tijolo.
b: prisma em A encaixado no talude, anfiteatro agrícola, espelho-d'água e torre de captação de umidade.
"""
import math
import random
import re

from structures_p19.espaco_kit import *
from structures_p19.cidade_kit import Land, Vol, rect, smooth, wall as divide
from structures_p19.bases import template
from structures_p12.vistoria import passable

SAND, STONE, COB = "ad_astra:mars_sand", "ad_astra:mars_stone", "ad_astra:mars_cobblestone"
BRICK, POL, CHIS = "ad_astra:mars_stone_bricks", "ad_astra:polished_mars_stone", "ad_astra:chiseled_mars_stone_bricks"
BSTAIR, BSLAB, BWALL = "ad_astra:mars_stone_brick_stairs", "ad_astra:mars_stone_brick_slab", "ad_astra:mars_stone_brick_wall"
PILLAR = S("ad_astra:mars_pillar", axis="y")
CLEAR, LIME = "minecraft:glass", "minecraft:lime_stained_glass"
WOOD = "minecraft:birch_planks"
MOSS, GRASS, PODZOL, FARM = "minecraft:moss_block", "minecraft:grass_block", "minecraft:podzol", S("minecraft:farmland", moisture=7)
GROW = "simplylight:illuminant_magenta_block_on"
WATER = S("minecraft:water", level=0)
G = 2
LOOT = "p12_martian_garden"
WILD = re.compile(r":(fern|large_fern|short_grass|azalea|flowering_azalea|allium|blue_orchid)$")


def leaf(name):
    return S(name, distance=1, persistent=True, waterlogged=False)


JUNGLE, AZALEA, BLOOM, OAK, SPRUCE = (leaf("minecraft:" + n) for n in (
    "jungle_leaves", "azalea_leaves", "flowering_azalea_leaves", "oak_leaves", "spruce_leaves"))


def wave(u, amp):
    """Onda triangular 0..amp: diagonais em W da treliça."""
    return abs((u + amp) % (2 * amp) - amp)


def canopy(c, x, y, z, r, h, kinds, rng):
    """Copa achatada; só ocupa ar de c.inside, então encosta no vidro sem furar a casca."""
    n = math.ceil(r)
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            for v in range(-h, h + 1):
                if (x + a, y + v, z + b) in c.inside and math.hypot(a, b, v * r / (h + .6)) <= r + .2 - rng.random() * .7:
                    k.put(c, x + a, y + v, z + b, kinds[0] if rng.random() < .72 else rng.choice(kinds), keep=True)


def giant(c, x, y, z, h, r, kinds, rng, log="minecraft:jungle_log", buttress=True):
    """Árvore de dossel: tronco, sapopemas e copa em duas camadas."""
    for v in range(y, y + h):
        if (x, v, z) in c.inside:
            k.put(c, x, v, z, S(log, axis="y"))
    if buttress:
        for d in H4:
            dx, dz = VEC[d]
            if not k.is_air(c, x + dx, y - 1, z + dz):
                k.put(c, x + dx, y, z + dz, S(log, axis="y"), keep=True)
    canopy(c, x, y + h - 1, z, r, 2, kinds, rng)
    if h > 8:
        canopy(c, x + rng.choice((-1, 1)), y + h - 5, z + rng.choice((-1, 1)), r * .7, 1, kinds, rng)


def strata(c, land, seed):
    """Faixas de rocha nas encostas expostas."""
    for (x, z), top in land.h.items():
        low = min(land.h.get((x + a, z + b), 0) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for y in range(low, top + 1):
            if top - low < 2 or y == top and top - low < 3 or k.get(c, x, y, z) not in (SAND, STONE, COB):
                continue
            n = (y + round(noise(seed, x, z, 9) * 3)) % 5
            k.put(c, x, y, z, "minecraft:terracotta" if n == 0 else COB if n == 3 else "minecraft:orange_terracotta" if n == 1 and y > G else STONE)


def lily(c, x, z):
    """Vitória-régia só na beira, encostada na margem."""
    if any(k.get(c, x + a, G, z + b) not in ("minecraft:water", "minecraft:air") for a in (-1, 0, 1) for b in (-1, 0, 1)):
        k.put(c, x, G + 1, z, "minecraft:lily_pad")


def bed(c, x1, z1, x2, z2, y, rng, kinds, water=5):
    """Canteiro de solo úmido no nível y, com cultura em y+1 e furos de irrigação cobertos."""
    along = x2 - x1 >= z2 - z1
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            i = x - x1 if along else z - z1
            if i % water == water // 2 and (z - z1 if along else x - x1) == (z2 - z1 if along else x2 - x1) // 2:
                k.put(c, x, y, z, WATER)
                k.put(c, x, y + 1, z, S("minecraft:birch_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
            else:
                kind = kinds[(i // water) % len(kinds)]
                top = 3 if kind == "beetroots" else 7
                k.put(c, x, y, z, FARM)
                k.put(c, x, y + 1, z, S("minecraft:" + kind, age=rng.randint(top - 2, top)))


def bench(c, x, y, z, facing, tops):
    """Bancada de propagação: um painel de tijolo claro atrás e tampos de trabalho; facing olha para quem usa.
    tops: lista de blocos (None deixa livre, 'chest' põe a arca)."""
    dx, dz = VEC[facing]
    px, pz = VEC[CW[facing]]
    for i, t in enumerate(tops):
        X, Z = x + px * i, z + pz * i
        k.fill(c, X - dx, y, Z - dz, X - dx, y + 2, Z - dz, WHITE)
        k.put(c, X - dx, y + 3, Z - dz, k.slab("minecraft:birch_slab"))
        if t == "chest":
            k.put(c, X - dx, y + 1, Z - dz, LAMP)  # luz da bancada; a placa de identidade vai para o lado, longe da tampa
            chest(c, X, y, Z, LOOT, facing)
        elif t:
            k.put(c, X, y, Z, t)


def machine(c, x, y, z, block, **props):
    """Máquina vazia e desligada; c.machines guarda onde ficou cada uma."""
    eq(c, x, y, z, block, **props)
    c.machines = getattr(c, "machines", []) + [((x, y, z), block)]


def cloche(c, x, y, z, facing):
    machine(c, x, y, z, "immersiveengineering:cloche", facing=facing, multiblockslave=False)
    k.put(c, x, y + 1, z, S("immersiveengineering:cloche", facing=facing, multiblockslave=True))


def counter(c, x, y, z, item, base="minecraft:smooth_quartz"):
    """Tampo de bancada com um objeto em cima."""
    k.put(c, x, y, z, base)
    if item:
        k.put(c, x, y + 1, z, item)


def cups(facing="north"):
    return S("handcrafted:white_cup", facing=facing, pieces="2", waterlogged=False)


def jars(facing="north"):
    return S("cluttered:assorted_glass_jars", facing=facing, waterlogged=False)


def book(facing="north"):
    return S("cluttered:book_open", facing=facing, waterlogged=False)


def table_row(c, x1, x2, z, y, wood="birch"):
    """Mesa corrida ao longo de X com cadeiras recolhidas dos dois lados."""
    for x in range(x1, x2 + 1):
        k.put(c, x, y, z, S(f"refurbished_furniture:{wood}_table", north=False, south=False, east=x < x2, west=x > x1))
        for s, f in ((-1, "south"), (1, "north")):
            k.put(c, x, y, z + s, S(f"refurbished_furniture:{wood}_chair", facing=f, tucked=True), keep=True)


def finish_ground(c):
    """Água só em fonte contida e nada que caia sem apoio: o último bloco de cada coluna é pedra."""
    for (x, y, z), b_ in list(c.blocks.items()):
        if b_[0] == "minecraft:water":
            for a, v, d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                q = (x + a, y + v, z + d)
                name = k.get(c, *q)
                if name != "minecraft:water" and (k.is_air(c, *q) or passable(name)):
                    k.put(c, *q, "minecraft:mossy_cobblestone")
    for (x, y, z), b_ in sorted(c.blocks.items()):
        if WILD.search(b_[0]) and k.get(c, x, y - 1, z) not in k.SOIL + (b_[0],):
            k.put(c, x, y, z, AIR)  # moita que perdeu o solo para um caminho
        if b_[0] == SAND and (y == 0 or passable(k.get(c, x, y - 1, z))):
            k.put(c, x, y, z, STONE)
    return trim(c)


# ------------------------------------------------------------------------------ a: pirâmides

def pyramid(c, H, cx, cz, prof):
    for y, r in prof.items():
        H.box(cx - r, y, cz - r, cx + r, y, cz + r)


def pyramid_skin(cx, cz, prof, tiers, waves, curb):
    """Pele de uma pirâmide escalonada. tiers: [(base, topo)]; waves: [(vão, fase)] do W de cada degrau; curb: última fiada de tijolo."""
    def wall(x, y, z):
        dx, dz = x - cx, z - cz
        r = prof.get(y, 0)
        h = max(abs(dx), abs(dz))
        u = dz if abs(dx) == h else dx
        if y <= curb:
            return PILLAR if h == r and abs(u) % 8 == 0 else BRICK
        i = next(i for i, t in enumerate(tiers) if t[0] <= y <= t[1])
        (lo, hi), (amp, phase) = tiers[i], waves[i]
        lo = max(lo, curb + 1)
        if abs(dx) == abs(dz) or y == hi and h == r or not amp and h == r and u == 0:
            return WHITE
        if h == r and amp and abs(wave(u + phase, amp) * (hi - lo) / amp - (y - lo)) <= .6:
            return WHITE
        return LIME if y == hi else CLEAR
    return wall


def profile(y0, steps):
    """steps: lista de (altura do trecho reto, meia largura, [recuos em 45 graus])."""
    out, tiers, y = {}, [], y0
    for n, r, slope in steps:
        lo = y
        for q in [r] * n + slope:
            out[y] = q
            y += 1
        tiers.append((lo, y - 1))
    return out, tiers


@template("mars_biosphere_f19a", floors=[("Térreo", 2, 6, 5), ("Segundo piso e patamares", 7, 14, 9), ("Passarela do dossel", 15, 20, 17), ("Ninho de observação", 21, 27, 24)])
def biosphere_a():
    rng = random.Random(1961)
    c = canvas(59, 30, 59)
    P, Q = (22, 22), (48, 16)
    land = Land(c, G, 611, [(2, 2, 42, 42, 8), (36, 5, 58, 28, 7), (3, 36, 36, 57, 6), (34, 24, 57, 57, 9)],
                hill=lambda x, z: (9 if x < 38 and z < 44 else 4) * noise(17, x, z, 7) - 1,
                pads=[(6, 6, 39, 39, G, .5), (40, 10, 55, 36, G, 1), (6, 38, 54, 54, G, 1)],
                surf=lambda x, z, y: COB if noise(23, x, z, 5) > .74 else SAND, sub=STONE, rock=STONE, steep=STONE, amp=5, ease=2.5)
    strata(c, land, 31)

    # Casca: quatro degraus de vidro sobre meio-fio de tijolo, treliça branca em W.
    prof, tiers = profile(G, [(6, 16, [15, 14]), (4, 12, [11, 10]), (4, 8, [7, 6]), (4, 4, [3, 2])])
    H = Hull(c)
    pyramid(c, H, *P, prof)
    H.shell(pyramid_skin(*P, prof, tiers, [(8, 0), (6, 0), (8, 8), (0, 0)], G + 2))
    px, pz = P
    c.inside = H.void
    for (lo, hi), nxt in zip(tiers, tiers[1:]):  # mãos-francesas nos nós de cada recuo
        r = prof[hi]
        for u in (-8, 0, 8):
            if abs(u) > prof[nxt[0]] - 2:
                continue
            for d in H4:
                dx, dz = VEC[d]
                for y, q in ((hi + 1, r), (hi + 1, r - 1), (hi + 2, r - 1)):
                    X, Z = px + dx * q + (0 if dx else u), pz + dz * q + (0 if dz else u)
                    k.put(c, X, y, Z, QUARTZ if (y, q) == (hi + 1, r - 1) else k.stair("minecraft:smooth_quartz_stairs", OPP[d]))
    for d in H4:  # contrafortes do meio-fio
        dx, dz = VEC[d]
        for u in (-16, -8, 0, 8, 16):
            X, Z = px + dx * 17 + (0 if dx else u), pz + dz * 17 + (0 if dz else u)
            k.put(c, X, G + 1, Z, BRICK)
            k.put(c, X, G + 2, Z, k.stair(BSTAIR, OPP[d]))
    top = tiers[-1][1]
    k.fill(c, px - 1, top + 1, pz - 1, px + 1, top + 1, pz + 1, WHITE)
    k.put(c, px, top + 2, pz, BLUE)
    for d in H4:
        k.put(c, px + VEC[d][0], top + 2, pz + VEC[d][1], k.slab("minecraft:smooth_quartz_slab"))

    # Morro da floresta: quatro patamares, muros de arrimo, nascente e riacho até o lago.
    hx, hz = 18, 19

    def level(x, z):
        a, b_ = abs(x - hx), abs(z - hz)
        d = max(a, b_, (a + b_) / 1.4) + (noise(8, x, z, 4) - .5) * .5
        return 11 if d <= 3.4 else 8 if d <= 6.6 else 5 if d <= 9.7 else G
    inner = {(x, z) for x in range(px - 15, px + 16) for z in range(pz - 15, pz + 16)}
    for x, z in inner:
        lv = level(x, z)
        soil = MOSS if noise(5, x, z, 3) > .42 else PODZOL if noise(6, x, z, 3) > .62 else GRASS
        low = min(level(x + a, z + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for y in range(G, lv):
            k.put(c, x, y, z, (BRICK if (x + y) % 5 else COB) if y > low else "minecraft:dirt" if y == lv - 1 else STONE)
        k.put(c, x, lv, z, soil)
    pond = {(x, z) for x in range(27, 37) for z in range(12, 25) if math.hypot((x - 32) / 1.15, z - 18.5) + noise(3, x, z, 3) < 4.8}
    for x, z in pond:
        if level(x, z) == G:
            k.put(c, x, G, z, WATER)
            k.put(c, x, G - 1, z, "minecraft:clay" if (x + z) % 3 else STONE)
    x, lv = hx + 1, level(hx + 1, hz)
    for x in range(hx + 1, 31):
        now = level(x, hz)
        if now < lv:  # degrau do riacho: lâmina de vidro azul fecha o canal de cima, sem água corrente
            for y in range(now + 1, lv + 1):
                k.put(c, x, y, hz, GLASS)
                for z in (hz - 1, hz + 1):
                    k.put(c, x, min(y, lv - 1), z, "minecraft:mossy_cobblestone")
        lv = now
        k.put(c, x, now, hz, WATER)
        k.put(c, x, now - 1, hz, STONE)
        for z in (hz - 1, hz + 1):
            if k.get(c, x, now, z) in (MOSS, GRASS, PODZOL):
                k.put(c, x, now, z, MOSS)
    k.put(c, hx, hz and level(hx, hz) + 1, hz, "minecraft:mossy_cobblestone")

    # Trilhas: anel junto ao vidro, travessas até as portas e escadaria do morro.
    trail = {(x, z) for x, z in inner if max(abs(x - px), abs(z - pz)) == 12 and level(x, z) == G}
    trail |= {(x, z) for x in range(33, 38) for z in (28, 29, 30)} | {(x, z) for x in (15, 16, 17) for z in range(33, 38)}
    trail |= {(x, z) for x in range(17, 20) for z in range(29, 35)} | {(x, z) for x in range(34, 38) for z in (15, 16, 17)}
    for x, z in trail - {p for p in pond if p[0] != 34}:
        k.put(c, x, G, z, WOOD if (x, z) in pond else POL)
        for y in (G + 1, G + 2):
            k.protect(c, (x, y, z))
    south = {y: max(z for z in range(hz, pz + 15) if level(hx, z) >= y) for y in (5, 8, 11)}
    z = south[5] + 3
    flight(c, hx, G + 1, z, "north", 9, "minecraft:birch_stairs", 2, None, WOOD)
    for x in (hx, hx + 1):
        for zz in range(z - 9, south[11] - 3, -1):
            if level(x, zz) == 11 and (x, zz) != (hx + 1, hz):
                k.put(c, x, 11, zz, WOOD)
    walk = {(x, zz) for x in (hx, hx + 1) for zz in range(hz + 1, 36)}

    # Vegetação: moitas contra o vidro, estrato médio e dossel que enche os degraus de cima.
    green = [JUNGLE, JUNGLE, AZALEA, BLOOM, OAK]
    free = lambda x, z: (x, z) not in trail and (x, z) not in pond and (x, z) not in walk and z != hz  # noqa: E731
    for x, z, h, r in ((8, 9, 6, 3), (8, 35, 7, 3.2), (24, 35, 8, 3.5), (36, 35, 6, 2.6), (35, 9, 6, 3), (22, 8, 9, 3.4), (30, 33, 10, 3.6),
                       (27, 9, 8, 3), (9, 27, 8, 3), (31, 25, 11, 3.6), (12, 33, 9, 3.4), (35, 24, 6, 2.5), (8, 20, 7, 2.6)):
        giant(c, x, level(x, z) + 1, z, h, r, green, rng, buttress=h > 7)
    for x, z, h, r in ((24, 13, 9, 3.6), (13, 24, 8, 3.5), (12, 14, 8, 3.2), (24, 25, 12, 4), (16, 13, 7, 3), (27, 22, 9, 3)):
        giant(c, x, level(x, z) + 1, z, h, r, green, rng)
    giant(c, px, level(px, pz) + 1, pz, 24 - level(px, pz) - 1, 3.6, green, rng)
    giant(c, 20, level(20, 16) + 1, 16, 7, 3.2, green, rng)
    canopy(c, px, 18, pz, 6.2, 2, green, rng)
    for x, z in sorted(inner):
        if not free(x, z):
            continue
        e = max(abs(x - px), abs(z - pz))
        y = level(x, z) + 1
        if e >= 14 and rng.random() < .62:
            k.put(c, x, y, z, rng.choice(green), keep=True)
            for v in range(1, rng.randint(1, 4)):
                k.put(c, x, y + v, z, rng.choice(green), keep=True)
        elif rng.random() < .34:
            k.plant(c, x, y, z, rng.choice(["minecraft:fern", "minecraft:large_fern", "minecraft:short_grass", "minecraft:azalea", "minecraft:flowering_azalea",
                                            "minecraft:fern", "minecraft:allium", "minecraft:large_fern", "minecraft:blue_orchid"]))
    for x, z in sorted(pond):
        if rng.random() < .16 and k.is_air(c, x, G + 1, z):
            lily(c, x, z)

    engine_hill(c, level, rng)
    canopy_walk(c, px, pz, level, rng)

    # Pirâmide de cultivo.
    qx, qz = Q
    prof2, tiers2 = profile(G, [(5, 7, [6, 5]), (3, 3, [2, 1])])
    H2 = Hull(c)
    pyramid(c, H2, *Q, prof2)
    H2.shell(pyramid_skin(*Q, prof2, tiers2, [(0, 0), (0, 0)], G + 1))
    H2.deck(G, POL)
    for x in range(qx - 6, qx + 7):
        for z in range(qz - 6, qz + 7):
            k.put(c, x, G, z, POL if (x + z) % 2 else WOOD)
    k.fill(c, qx, tiers2[-1][1] + 1, qz, qx, tiers2[-1][1] + 1, qz, BLUE)
    for z, ks in ((qz - 5, ("carrots", "wheat")), (qz + 4, ("potatoes", "beetroots"))):
        for x in range(qx - 5, qx + 6):
            for zz in (z, z + 1):
                k.put(c, x, G + 1, zz, WHITE)
        bed(c, qx - 5, z, qx + 5, z + 1, G + 1, rng, ks)
        for x in range(qx - 5, qx + 6):
            k.put(c, x, G + 5, z + (z > qz) * 0 + (z < qz), GROW if x % 3 == qx % 3 else ALU, keep=True)
        for x in (qx - 5, qx + 5):
            k.fill(c, x, G + 3, z + (z < qz), x, G + 4, z + (z < qz), ALUFENCE)
    for x in (qx - 2, qx + 2):  # torre de folhosas no eixo
        k.put(c, x, G + 1, qz, MOSS)
        k.fill(c, x, G + 2, qz, x, G + 5, qz, AZALEA if x < qx else BLOOM)
    bench(c, qx + 5, G + 1, qz - 1, "west", ["minecraft:composter", "chest", "minecraft:crafting_table"])
    machine(c, qx, G + 1, qz, "ad_astra:oxygen_distributor", face="floor", facing="west")
    # Bancada de botânica: ilha de análise ao norte, ilha de vasos ao sul.
    y = G + 1
    k.put(c, qx - 3, y, qz - 2, S("beautify:botanist_workbench", facing="south"))
    counter(c, qx - 2, y, qz - 2, jars("south"))
    cloche(c, qx - 1, y, qz - 2, "south")
    counter(c, qx, y, qz - 2, book("south"))
    cloche(c, qx + 1, y, qz - 2, "south")
    k.put(c, qx + 2, y, qz - 2, "minecraft:smooth_quartz")
    machine(c, qx + 2, y + 1, qz - 2, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, qx - 3, y, qz + 2, S("refurbished_furniture:white_kitchen_sink", facing="north"))
    for i, pot in enumerate(("minecraft:potted_azalea_bush", "minecraft:potted_fern", None, "minecraft:potted_bamboo", "minecraft:potted_oxeye_daisy")):
        counter(c, qx - 2 + i, y, qz + 2, pot, WOOD)
    for x in (qx - 6, qx + 6):
        for z in (qz - 3, qz + 3):
            k.put(c, x, y, z, S("minecraft:barrel", facing="up", open=False))
    k.put(c, qx - 6, y + 1, qz + 3, S("supplementaries:sack", open=False, waterlogged=False))
    for x in (qx - 3, qx + 3):
        k.put(c, x, G + 7, qz, LAMP)
        k.fill(c, x, G + 7, qz - 4, x, G + 7, qz + 4, ALUFENCE, keep=True)

    # Pulmão: disco facetado baixo e largo.
    lx, lz = 46, 45
    L = Hull(c)
    for y, r in ((G, 8), (G + 1, 8), (G + 2, 8), (G + 3, 8), (G + 4, 7), (G + 5, 5)):
        L.tube("y", y, y, lx, lz, r, octagon=True)

    def lung(x, y, z):
        dx, dz = abs(x - lx), abs(z - lz)
        d = max(dx, dz, (dx + dz) / 1.38)
        if y <= G + 1:
            return BRICK
        if y == G + 3 and d > 7:
            return ALU
        return STEEL if min(dx, dz) == 0 else ALU if y == G + 4 and d > 6 else WHITE
    L.shell(lung)
    L.deck(G, POL)
    for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        for w in (-3, 3) if a * b_ == 0 else ():
            X, Z = lx + a * 9 + (0 if a else w), lz + b_ * 9 + (0 if b_ else w)
            k.fill(c, X, G, Z, X, G + 3, Z, WHITE)
            k.put(c, X - a, G + 4, Z - b_, WHITE)
            k.put(c, X, G + 4, Z, k.stair("minecraft:smooth_quartz_stairs", "west" if a > 0 else "east" if a else "north" if b_ > 0 else "south"))
    k.fill(c, lx - 1, G + 6, lz - 1, lx + 1, G + 6, lz + 1, IRON)
    k.put(c, lx, G + 7, lz, "factory_blocks:fan")
    lung_room(c, L, lx, lz)

    # Moradia de tijolo de Marte em dois níveis, com terraço e torre de escada.
    low = Vol(c, rect(6, 44, 31, 54, 2), G, [4], BRICK, WOOD, WHITE, PILLAR, None, land, STONE)
    high = Vol(c, rect(9, 46, 23, 52, 1), G + 4, [4], BRICK, WOOD, WHITE, PILLAR, None)
    for v in (low, high):
        v.windows(0, H4, 3, 5, 1, 2, 2, CLEAR, "minecraft:smooth_quartz_stairs", "minecraft:smooth_quartz_slab", jamb=PILLAR)
        v.outline(v.top, lambda s: k.stair("minecraft:smooth_quartz_stairs", OPP[s], "top"))
        v.flat(ALUFENCE if v is low else BRICK, None if v is low else "minecraft:smooth_quartz_slab", 1, POL)
    for x, z in high.cells:
        k.put(c, x, G + 5, z, k.get(c, x, G + 5, z) if (x, z) in high.edge else AIR)
    high.door(24 - 1, 49, "east", DOOR, over=CLEAR)
    k.fill(c, 25, G, 44, 29, G + 11, 48, BRICK)
    k.fill(c, 26, G + 1, 45, 28, G + 10, 47, AIR)
    k.fill(c, 26, G, 45, 28, G, 47, WOOD)
    for x in (25, 29):
        for z in (44, 48):
            k.fill(c, x, G, z, x, G + 10, z, PILLAR)
    k.fill(c, 25, G + 11, 44, 29, G + 11, 48, WHITE)
    for y in range(G + 7, G + 10):
        k.fill(c, 26, y, 44, 28, y, 44, CLEAR)
        k.fill(c, 29, y, 45, 29, y, 47, CLEAR)
    k.door(c, 27, G + 1, 48, DOOR, "south")
    k.door(c, 27, G + 5, 48, DOOR, "south")
    k.fill(c, 27, G, 49, 27, G, 49, WOOD)
    for x in (26, 27, 28):
        for z in (45, 46, 47):
            k.put(c, x, G + 4, z, WOOD)
    ladder(c, 26, G + 1, G + 4, 45, "south")
    mast(c, 27, G + 12, 46, 6)

    # Ligações: três galerias retas de tijolo e a eclusa principal para o pátio.
    def gallery(x1, z1, x2, z2, y=G):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                side = z in (z1, z2) if x2 - x1 >= 0 and (z2 - z1) == 4 and horizontal else x in (x1, x2)
                k.put(c, x, y, z, WOOD)
                for v in range(y + 1, y + 4):
                    k.put(c, x, v, z, (CLEAR if v == y + 2 and (x + z) % 3 else BRICK) if side else AIR)
                k.put(c, x, y + 4, z, WHITE if not side else BRICK)
    horizontal = True
    gallery(39, 14, 40, 18)
    gallery(32, 46, 37, 50)
    horizontal = False
    gallery(14, 39, 18, 43)
    for x, z, f in ((38, 16, "east"), (41, 16, "east"), (31, 48, "east"), (38, 48, "east"), (16, 38, "south"), (16, 44, "south")):
        k.fill(c, x, G + 1, z, x, G + 2, z, AIR)
        k.door(c, x, G + 1, z, DOOR, f)
        k.put(c, x, G + 3, z, CLEAR)
        dx, dz = VEC[f]
        k.put(c, x, G, z, POL)
        for s in (-1, 1):
            for v in (G + 1, G + 2):
                k.put(c, x + s * dx, v, z + s * dz, AIR)
    quarters_a(c, low, high, rng)
    airlock(c, 38, G + 1, 29, "east", 4, 2, 3, WHITE, POL)
    k.fill(c, 36, G + 1, 29, 37, G + 2, 29, AIR)

    # Bancada de propagação da floresta com a segunda arca, à vista da entrada.
    for x in range(33, 38):
        for z in range(30, 34):
            k.put(c, x, G, z, WOOD)
            k.fill(c, x, G + 1, z, x, G + 4, z, AIR)
    bench(c, 34, G + 1, 32, "north", ["minecraft:composter", "chest", "minecraft:crafting_table"])
    k.put(c, 34, G, 27, POL)
    machine(c, 34, G + 1, 27, "ad_astra:oxygen_distributor", face="floor", facing="south")
    for x, z in ((33, 31), (37, 27)):
        k.fill(c, x, G + 1, z, x, G + 2, z, BWALL)
        k.put(c, x, G + 3, z, LAMP)
    for x, z in ((36, 27), (36, 28), (35, 27)):  # carga pronta que não embarcou
        k.put(c, x, G + 1, z, S("refurbished_furniture:birch_crate", open=False))
    k.put(c, 36, G + 2, 27, S("supplementaries:sack", open=False, waterlogged=False))

    # Pátio: calçada, caminho para leste, luzes, rover e pedras.
    for x in range(42, 59):
        for z in range(26, 34):
            if (x, z) in land.h and k.is_air(c, x, G + 1, z) and (abs(z - 29) < 2 or x < 51 and noise(12, x, z, 4) > .22):
                k.put(c, x, land.h[x, z], z, POL if (x + z) % 4 else BRICK)
    for x, z in ((44, 26), (51, 27), (51, 32), (44, 33)):
        if k.is_air(c, x, G + 1, z):
            k.fill(c, x, G + 1, z, x, G + 2, z, BWALL)
            k.put(c, x, G + 3, z, LAMP)
    rover(c, 47, G + 1, 32, "east", WHITE)
    for x, z, r in ((56, 34, 1), (4, 42, 1), (36, 41, 1), (35, 55, 1), (40, 6, 2), (56, 6, 1)):
        if (x, z) in land.h:
            boulder(c, x, ground_y(c, x, z) + 1, z, r, [STONE, COB, STONE], rng)
    return finish_ground(c)


def engine_hill(c, level, rng):
    """Casa de máquinas sob o morro: água, bombas e ar. Entra-se por um portal no arrimo sul."""
    N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    T = {(x, z) for x in range(8, 30) for z in range(9, 30) if all(level(x + a, z + b) >= 8 for a, b in N8)}
    cx, cz = 18, 19
    for x, z in {(x + a, z + b) for x, z in T for a, b in N8}:
        k.put(c, x, G, z, POL)
        for y in range(G + 1, G + 5):
            k.put(c, x, y, z, (AIR if y < G + 4 else WHITE) if (x, z) in T else WHITE if y == G + 3 else BRICK)

    def edge(side, u):
        dx, dz = VEC[side]
        row = [p for p in T if (p[0] if dz else p[1]) == u]
        return max(row, key=lambda p: p[0] * dx + p[1] * dz)
    # Cisterna de vidro no centro: coluna de água parada, presa entre montantes.
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            k.put(c, cx + a, G, cz + b, STEEL)
            for y in range(G + 1, G + 4):
                k.put(c, cx + a, y, cz + b, STEEL if a and b else WATER if not a and not b else CLEAR)
    for side, items in dict(
            north=[(15, "mekanism:electrolytic_separator"), (17, "mekanism:basic_chemical_tank"), (18, "mekanism:basic_chemical_tank"), (19, "ad_astra:oxygen_loader"),
                   (21, "ad_astra:oxygen_distributor")],
            west=[(16, "mekanism:electric_pump"), (18, "mekanism:basic_fluid_tank"), (19, "mekanism:basic_fluid_tank"), (20, "mekanism:basic_fluid_tank"), (22, "ad_astra:water_pump")],
            east=[(16, "ad_astra:energizer"), (22, "mekanism:basic_energy_cube")]).items():
        for u, block in items:
            x, z = edge(side, u)
            known = states()[block]
            machine(c, x, G + 1, z, block, **(dict(face="floor") if "face" in known else {}), **(dict(facing=OPP[side]) if "facing" in known else {}))
            if "distributor" not in block:
                k.fill(c, x, G + 2 if "cube" not in block else G + 3, z, x, G + 3, z, S("tfmg:industrial_pipe", axis="y") if "axis" in states()["tfmg:industrial_pipe"] else "tfmg:industrial_pipe", keep=True)
    ex, _ = edge("east", 18)
    for z in (18, 19, 20):  # mesa de controle a leste
        k.put(c, ex, G + 1, z, k.stair("minecraft:polished_andesite_stairs", "east", "top"))
        machine(c, ex, G + 2, z, "computercraft:computer_normal" if z == 19 else "computercraft:monitor_normal", facing="west")
    k.put(c, ex - 1, G + 1, 19, S("create:light_blue_seat", waterlogged=False))
    x, z = edge("south", 20)
    k.put(c, x, G + 1, z, "minecraft:crafting_table")
    k.put(c, x + 1, G + 1, z, S("minecraft:barrel", facing="up", open=False), keep=True)
    # Portal e túnel.
    tx = 15
    z0 = max(z for x, z in T if x == tx)
    z1 = max(z for z in range(z0, 34) if level(tx, z) >= 5)
    for z in range(z0 + 1, z1 + 1):
        for a in (-1, 0, 1):
            k.put(c, tx + a, G, z, WOOD)
            for y in (G + 1, G + 2):
                k.put(c, tx + a, y, z, BRICK if a else AIR)
            if level(tx + a, z) > 5 or z == z1:
                k.put(c, tx + a, G + 3, z, WHITE)
    for a in (-1, 1):
        k.fill(c, tx + a, G + 1, z1, tx + a, G + 2, z1, WHITE)
    k.door(c, tx, G + 1, z1, DOOR, "south")
    k.put(c, tx, G + 3, z0 + 1, LAMP)
    for z in range(z1 + 1, 34):
        k.put(c, tx, G, z, POL)
        k.fill(c, tx, G + 1, z, tx, G + 3, z, AIR)
    for x, z in T:
        if (x - cx) % 4 == 2 and (z - cz) % 4 == 2 and k.is_air(c, x, G + 3, z):
            k.put(c, x, G + 3, z, CEIL)


def canopy_walk(c, px, pz, level, rng):
    """Passarela em anel no dossel, ligada ao topo da escadaria, e ninho de observação no degrau de cima."""
    y = 15
    for a in range(-7, 8):
        for b in range(-7, 8):
            d = max(abs(a), abs(b))
            if d < 5:
                continue
            x, z = px + a, pz + b
            k.put(c, x, y, z, WOOD if d == 6 else k.slab("minecraft:birch_slab", "top"))
            k.fill(c, x, y + 1, z, x, y + 3 if d == 6 else y + 1, z, AIR if d == 6 else ALUFENCE)
            if d == 7:  # jardineira contra o vidro no lugar do guarda-corpo de fora
                k.put(c, x, y, z, MOSS)
                for v in range(1, rng.randint(3, 5)):
                    if (x, y + v, z) in c.inside:
                        k.put(c, x, y + v, z, rng.choice((JUNGLE, JUNGLE, AZALEA, BLOOM)))
            if d == 6:
                k.protect(c, (x, y + 1, z), (x, y + 2, z))
    for a, b in ((-7, -7), (7, -7), (7, 7), (-6, 7)):  # montantes até o solo; o do sudoeste livra o caminho do portal
        for v in range(y - 1, level(px + a, pz + b), -1):
            k.put(c, px + a, v, pz + b, S("minecraft:stripped_birch_log", axis="y"))
    for x, z in ((15, 15), (29, 15), (15, 29), (29, 29)):
        k.put(c, x, y + 2, z, LAMP)
    # Subida desde o patamar da nascente.
    k.fill(c, 17, 12, 22, 17, 14, 22, AIR)
    k.fill(c, 17, y + 1, 17, 17, y + 3, 22, AIR)
    k.fill(c, 17, y, 19, 17, y, 22, AIR)
    flight(c, 17, 12, 21, "north", 4, "minecraft:birch_stairs", 1, None, WOOD)
    k.put(c, 17, 11, 22, WOOD)
    # Ponte até o tronco central e escada de mão para o ninho.
    for z in range(pz + 1, pz + 6):
        k.put(c, px, y, z, WOOD)
        k.fill(c, px, y + 1, z, px, y + 3, z, AIR)
        for s in (-1, 1):
            k.put(c, px + s, y, z, k.slab("minecraft:birch_slab", "top"))
            k.put(c, px + s, y + 1, z, ALUFENCE)
    n = 21
    for a in range(-3, 4):
        for b in range(-3, 4):
            x, z, d = px + a, pz + b, max(abs(a), abs(b))
            if d == 0:
                continue
            k.put(c, x, n, z, WOOD if d < 3 else MOSS)
            k.fill(c, x, n + 1, z, x, n + 3, z, AIR)
            if d == 3:  # sebe no lugar do guarda-corpo: o verde continua na fachada
                k.put(c, x, n + 1, z, JUNGLE)
                if rng.random() < .6:
                    k.put(c, x, n + 2, z, rng.choice((JUNGLE, AZALEA, BLOOM)))
    ladder(c, px, y + 1, n, pz + 1, "south")
    machine(c, px - 2, n + 1, pz - 2, "ad_astra:oxygen_sensor", facing="south")
    k.put(c, px, n + 1, pz - 2, WOOD)
    machine(c, px, n + 2, pz - 2, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, px - 1, n + 1, pz - 2, WOOD)
    k.put(c, px - 1, n + 2, pz - 2, book("south"))
    k.put(c, px - 1, n + 1, pz - 1, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    k.put(c, px + 2, n + 1, pz - 2, S("minecraft:barrel", facing="up", open=False))
    k.put(c, px + 2, n + 2, pz - 2, k.lantern(False))


def lung_room(c, L, lx, lz):
    """Câmara de expansão: membrana de borracha com disco de lastro, presa por correntes, e ventiladores na volta."""
    y = G + 1
    dist = lambda x, z: max(abs(x - lx), abs(z - lz), (abs(x - lx) + abs(z - lz)) / 1.38)  # noqa: E731
    for x in range(lx - 7, lx + 8):
        for z in range(lz - 7, lz + 8):
            d = dist(x, z)
            if (x, y, z) not in L.void:
                continue
            k.put(c, x, G, z, POL if d > 5.2 else STEEL)
            if d <= 4.4:
                k.put(c, x, y, z, "minecraft:black_wool")
            if d <= 3.4:
                k.put(c, x, y + 1, z, "minecraft:gray_wool" if d > 2.4 else "minecraft:black_wool")
            if d <= 1.6:
                k.put(c, x, y + 2, z, ALU if d else STEEL)
    for a in (-1, 1):
        for b in (-1, 1):
            k.fill(c, lx + a, y + 3, lz + b, lx + a, y + 3, lz + b, S("minecraft:chain", axis="y", waterlogged=False))
            k.fill(c, lx + 3 * a, y + 2, lz + 3 * b, lx + 3 * a, y + 3, lz + 3 * b, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
    for d in ("north", "south", "east"):
        dx, dz = VEC[d]
        for w in (-1, 1):
            x, z = lx + 7 * dx + (0 if dx else w), lz + 7 * dz + (0 if dz else w)
            machine(c, x, y, z, "create:encased_fan", facing=OPP[d])
            k.put(c, x, y + 1, z, "factory_blocks:vent")
            k.put(c, x, y + 2, z, ALU)
        x, z = lx + 7 * dx, lz + 7 * dz
        k.put(c, x, y, z, "factory_blocks:metalbox")
    machine(c, lx - 7, y, lz - 1, "ad_astra:oxygen_sensor", facing="east")
    k.put(c, lx - 7, y, lz, k.stair("minecraft:polished_andesite_stairs", "west", "top"))
    machine(c, lx - 7, y + 1, lz, "computercraft:monitor_normal", facing="east")
    for a, b in ((5, 4), (-5, 4), (5, -4), (-5, -4)):
        for v in range(y + 1, y + 5):
            if (lx + a, v + 1, lz + b) not in L.void and (lx + a, v, lz + b) in L.void:
                k.put(c, lx + a, v, lz + b, CEIL)


def quarters_a(c, low, high, rng):
    """Moradia: enfermaria, vestíbulo, banho, copa e sala de trajes embaixo; escritório e alojamento em cima."""
    y, door = G + 1, "minecraft:birch_door"
    divide(c, 7, 48, 24, 48, y, y + 2, WHITE, [(10, 48), (21, 48)], door, "north")
    for z in (45, 46, 47):
        for x in (14, 18):
            k.fill(c, x, y, z, x, y + 2, z, WHITE)
    k.fill(c, 15, y, 48, 17, y + 2, 48, AIR)
    divide(c, 18, 50, 30, 50, y, y + 2, WHITE, [(24, 50)], door, "south")
    k.fill(c, 18, y, 51, 18, y + 2, 53, WHITE)
    for x in range(7, 31):
        k.put(c, x, G, 49, POL)
    room(c, "clinic", 7, 45, 13, 47, y, 3, [(10, 48)], rng, "white")
    for x in (9, 11):  # dois leitos feitos, com biombo baixo entre eles
        k.put(c, x, y, 45, S("minecraft:white_bed", facing="north", part="head", occupied=False))
        k.put(c, x, y, 46, S("minecraft:white_bed", facing="north", part="foot", occupied=False))
    k.put(c, 10, y, 45, S("handcrafted:birch_nightstand", facing="south", color="none", waterlogged=False))
    k.put(c, 10, y + 1, 45, jars("south"))
    k.put(c, 12, y, 45, S("refurbished_furniture:birch_storage_cabinet", facing="south", hinge="left", open=False))
    room(c, "bathroom", 19, 45, 24, 47, y, 3, [(21, 48)], rng, "light_blue")
    # Copa aberta para o corredor: linha de cozinha na parede sul, mesa corrida posta e nunca usada.
    for x, st_ in ((8, k_fridge()), (9, [S("refurbished_furniture:white_kitchen_drawer", facing="north", open=False)]), (10, [S("refurbished_furniture:white_kitchen_sink", facing="north")]),
                   (11, [S("refurbished_furniture:white_kitchen_drawer", facing="north", open=False), cups()]), (12, [S("refurbished_furniture:light_stove", facing="north", open=False)]),
                   (13, [S("refurbished_furniture:white_kitchen_cabinetry", facing="north", shape="default"), S("refurbished_furniture:light_microwave", facing="north", open=False)]),
                   (15, [S("minecraft:barrel", facing="up", open=False)]), (16, [S("minecraft:barrel", facing="up", open=False), S("supplementaries:sack", open=False, waterlogged=False)])):
        for i, b_ in enumerate(st_):
            k.put(c, x, y + i, 53, b_)
    for x in range(9, 16):
        k.put(c, x, y, 51, S("refurbished_furniture:birch_table", north=False, south=False, east=x < 15, west=x > 9))
        if x % 2:
            k.put(c, x, y, 50, S("refurbished_furniture:birch_chair", facing="south", tucked=True))
            k.put(c, x, y + 1, 51, "refurbished_furniture:plate")
    # Trajes: cabides ao longo da parede, bancos e tanque de recarga; um armário ficou aberto e vazio.
    for x in range(19, 31):
        if (x, 53) in low.inner and x not in (24, 25):
            k.put(c, x, y, 53, S("another_furniture:birch_shelf", facing="north", horizontal="single"))
            k.put(c, x, y + 1, 53, S("minecraft:barrel", facing="north", open=False))
    machine(c, 24, y, 53, "ad_astra:oxygen_loader", facing="north")
    machine(c, 25, y, 53, "ad_astra:energizer", facing="north")
    for x in (20, 21, 27, 28):
        k.put(c, x, y, 51, k.stair("minecraft:birch_stairs", "north"))
    k.put(c, 15, y, 45, "minecraft:potted_fern")
    k.put(c, 17, y, 47, S("supplementaries:sack", open=False, waterlogged=False))
    # Piso de cima.
    y = G + 5
    divide(c, 17, 47, 17, 51, y, y + 2, WHITE, [(17, 49)], door, "west")
    for x in (10, 12, 14, 16):
        bunk(c, x, y, 48, "north", "light_blue")
    for x in range(10, 17):
        if x % 2 == 0:
            for v in (0, 1):
                k.put(c, x, y + v, 51, S("mcwfurnitures:birch_wardrobe", facing="north", hinge="left", connection="bottom" if v == 0 else "top"))
        else:
            k.put(c, x, y, 51, S("handcrafted:birch_nightstand", facing="north", color="none", waterlogged=False))
    for x in (18, 19, 20):  # escritório: arquivo, mapa do ciclo e duas mesas
        k.put(c, x, y, 47, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
    machine(c, 18, y + 1, 47, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, 19, y + 1, 47, book("south"))
    machine(c, 20, y + 1, 47, "ad_astra:radio", facing="south")
    for x in (18, 20):
        k.put(c, x, y, 48, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    for x in (18, 19):
        for v in (0, 1):
            k.put(c, x, y + v, 51, S("mcwfurnitures:birch_bookshelf", facing="north", connection="bottom" if v == 0 else "top"))
    k.put(c, 20, y, 51, S("cluttered:card_index", facing="north", part="1", waterlogged=False))
    k.put(c, 21, y, 51, S("supplementaries:globe", facing="north"))
    k.put(c, 22, y, 47, "minecraft:potted_bamboo")
    for x1, z1, x2, z2, v in ((15, 45, 17, 47, G + 1), (7, 49, 30, 49, G + 1), (8, 52, 16, 52, G + 1), (19, 52, 30, 52, G + 1), (10, 49, 16, 50, G + 5), (18, 49, 22, 50, G + 5), (26, 45, 28, 47, G + 1), (26, 45, 28, 47, G + 5)):
        hang(c, x1, z1, x2, z2, v)
    for z, f in ((40, None), (42, None)):
        k.put(c, 16, G + 3, z, CEIL)
    k.put(c, 34, G + 3, 48, CEIL)
    k.put(c, 36, G + 3, 48, CEIL)


def k_fridge():
    return [S("refurbished_furniture:light_fridge", facing="north", open=False), S("refurbished_furniture:light_freezer", facing="north", open=False)]


# ------------------------------------------------------------------------------ b: prisma no talude

def terrace_labs(c, CX, rng):
    """Laboratórios sob os terraços: triagem no meio, sementes a oeste, solo a leste."""
    y, x1, x2, z1, z2 = G + 1, CX - 12, CX + 12, 15, 23
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            rim = x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1)
            k.put(c, x, G, z, STEEL if rim else POL if abs(x - CX) < 5 or (x + z) % 2 else "minecraft:smooth_quartz")
            for v in range(y, y + 4):
                k.put(c, x, v, z, WHITE if rim or v == y + 3 else AIR)
    # Túnel curto a partir da rampa entre as escadarias.
    for z in range(24, 29):
        for a in (-2, -1, 0, 1, 2):
            k.put(c, CX + a, G, z, POL)
            for v in (y, y + 1):
                k.put(c, CX + a, v, z, BRICK if abs(a) == 2 else AIR)
            k.put(c, CX + a, y + 2, z, LAMP if a == 0 and z == 26 else WHITE)
    for a in (-1, 1):
        k.put(c, CX + a, y, 28, WHITE)
        k.put(c, CX + a, y + 1, 28, CLEAR)
    k.door(c, CX, y, 28, DOOR, "south")
    for z in (29, 30, 31):
        for a in (-2, 2):
            k.put(c, CX + a, G + 3, z, ALUFENCE)
    for a in (-1, 0, 1):
        k.put(c, CX + a, G + 5, 28, ALUFENCE)
    for x in (CX - 5, CX + 5):  # divisórias de vidro
        for z in range(z1, z2 + 1):
            k.put(c, x, y, z, WHITE)
            k.put(c, x, y + 1, z, CLEAR if z % 4 != 3 else WHITE)
            k.put(c, x, y + 2, z, CLEAR if z % 4 != 3 else WHITE)
        k.fill(c, x, y, 21, x, y + 1, 21, AIR)
        k.door(c, x, y, 21, DOOR, "east")
    # Triagem: balança, painel e central de ar.
    for i, (b_, face) in enumerate((("ad_astra:oxygen_loader", None), ("ad_astra:energizer", None), ("mekanism:basic_energy_cube", None), ("mekanism:electric_pump", None))):
        machine(c, CX - 3 + i * 2, y, z1, b_, facing="south")
    for x in (CX - 1, CX + 1):
        k.put(c, x, y + 1, z1, "factory_blocks:circuit")
    for x in range(CX - 2, CX + 3):
        k.put(c, x, y, 18, "minecraft:smooth_quartz")
    machine(c, CX - 2, y + 1, 18, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, CX - 1, y + 1, 18, book("south"))
    k.put(c, CX + 1, y + 1, 18, jars("south"))
    k.put(c, CX + 2, y + 1, 18, "supplementaries:jar")
    k.put(c, CX - 2, y, 19, S("create:lime_seat", waterlogged=False))
    machine(c, CX + 4, y, 23, "create:depot")
    machine(c, CX + 3, y, 23, "create:depot")
    # Sementes (oeste): geladeiras, gavetas até o teto, câmaras de germinação e mesa de seleção.
    for i, x in enumerate(range(x1, x1 + 7)):
        if i in (0, 1):
            k.put(c, x, y, z1, S("refurbished_furniture:light_fridge", facing="south", open=False))
            k.put(c, x, y + 1, z1, S("refurbished_furniture:light_freezer", facing="south", open=False))
        else:
            for v in (0, 1, 2):
                k.put(c, x, y + v, z1, S("minecraft:barrel", facing="south", open=False))
    for z in (17, 19, 23):
        cloche(c, x1, y, z, "east")
    for z in (18, 20, 22):
        counter(c, x1, y, z, "supplementaries:jar" if z != 20 else "minecraft:potted_azalea_bush", WOOD)
    k.put(c, x1, y, 21, S("beautify:botanist_workbench", facing="east"))
    for x in range(x1 + 3, x1 + 6):
        for z in (18, 19):
            k.put(c, x, y, z, WOOD)
    k.put(c, x1 + 3, y + 1, 18, "minecraft:potted_fern")
    k.put(c, x1 + 4, y + 1, 19, book("south"))
    k.put(c, x1 + 5, y + 1, 18, "supplementaries:jar")
    k.put(c, x1 + 4, y, 20, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    for x in (x1 + 3, x1 + 4, x1 + 5):
        k.put(c, x, y, 23, S("supplementaries:sack", open=False, waterlogged=False))
    # Solo (leste): testemunhos em nichos, peneira, misturador e bancada química.
    for i, soil in enumerate((SAND, STONE, "minecraft:coarse_dirt", "minecraft:rooted_dirt", PODZOL, MOSS)):
        k.put(c, x2 - i, y, z1, k.slab("minecraft:smooth_quartz_slab", "double"))
        k.put(c, x2 - i, y + 1, z1, soil)
        k.put(c, x2 - i, y + 2, z1, k.slab("minecraft:smooth_quartz_slab", "top"))
    machine(c, x2, y, 17, "mekanism:crusher", facing="west")
    machine(c, x2, y, 18, "mekanism:enrichment_chamber", facing="west")
    machine(c, x2, y, 20, "create:basin", facing="down")
    machine(c, x2, y + 2, 20, "create:mechanical_mixer")
    k.put(c, x2, y, 22, "minecraft:cauldron")
    counter(c, x2, y, 23, jars("west"))
    for x in range(x2 - 5, x2 - 2):
        for z in (18, 19):
            k.put(c, x, y, z, "minecraft:smooth_quartz")
    machine(c, x2 - 5, y + 1, 18, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, x2 - 4, y + 1, 19, "minecraft:brewing_stand")
    k.put(c, x2 - 3, y + 1, 18, jars("south"))
    k.put(c, x2 - 4, y, 20, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    k.put(c, x2 - 3, y, 23, S("refurbished_furniture:white_kitchen_sink", facing="north"))
    k.put(c, x2 - 4, y, 23, "minecraft:composter")
    for a, b in ((x1, x1 + 6), (CX - 4, CX + 4), (x2 - 6, x2)):
        hang(c, a, z1 + 1, b, z2, y)


def garden_walk(c, CX, CZ, X1, X2):
    """Passarelas de manutenção junto às jardineiras, com pontes e escada de mão desde o terraço do meio."""
    y = 16
    for x in range(X1 + 1, X2):
        bridge = abs(x - CX) <= 1 or x in (X1 + 1, X2 - 1)
        for z in range(CZ - 2, CZ + 3):
            d = abs(z - CZ)
            if d == 0 and not bridge:
                continue
            k.put(c, x, y, z, GRATE)
            for v in (1, 2):
                k.put(c, x, y + v, z, AIR)
            if d == 1 and not bridge:
                k.put(c, x, y + 1, z, GUARD)
            if d == 1 and not bridge and x % 6 == 3:
                for v in range(y + 2, y + 9):
                    if (x, v, z) in c.inside:
                        k.put(c, x, v, z, S("minecraft:chain", axis="y", waterlogged=False))
            if d == 2 and x % 6 == 0 and (x, y - 1, z) in c.inside:
                k.put(c, x, y - 1, z, CEIL, keep=True)
    k.fill(c, CX, 7, CZ, CX, y - 1, CZ, AIR)
    k.fill(c, CX, 7, CZ - 1, CX, y - 1, CZ - 1, STEELSCAF)
    k.put(c, CX, y + 1, CZ - 1, GUARD)
    ladder(c, CX, 7, y, CZ, "south")
    for x in (CX - 1, CX + 1):
        for z in (CZ, CZ + 1):
            k.fill(c, x, 7, z, x, 9, z, AIR)
    k.fill(c, CX, 7, CZ + 1, CX, 9, CZ + 1, AIR)
    k.put(c, X1 + 2, y + 1, CZ - 1, S("minecraft:barrel", facing="up", open=False))
    k.put(c, X2 - 2, y + 1, CZ + 1, S("minecraft:barrel", facing="up", open=False))


def quarters_b(c, low, high, rng):
    """Ala menor: cozinha de processamento da colheita, chegada com banho e um sótão de quatro camas."""
    y = G + 1
    divide(c, 12, 45, 12, 53, y, y + 2, WHITE, [(12, 48)], "minecraft:birch_door", "east")
    divide(c, 7, 50, 11, 50, y, y + 2, WHITE, [(10, 50)], "minecraft:birch_door", "north")
    ladder(c, 10, y, G + 4, 45, "south")
    room(c, "bathroom", 7, 51, 11, 53, y, 3, [(10, 50)], rng, "white")
    for z in (46, 47, 49):
        for v in (0, 1):
            k.put(c, 7, y + v, z, S("mcwfurnitures:birch_wardrobe", facing="east", hinge="left", connection="bottom" if v == 0 else "top"))
    k.put(c, 11, y, 46, S("another_furniture:birch_shelf", facing="west", horizontal="single"))
    # Cozinha: moagem e mistura ao norte, cocção a leste, lavagem ao sul, mesa de escolha no meio.
    machine(c, 14, y, 45, "create:millstone")
    machine(c, 16, y, 45, "create:basin", facing="down")
    machine(c, 16, y + 2, 45, "create:mechanical_mixer")
    machine(c, 17, y, 45, "create:depot")
    k.put(c, 15, y, 45, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 13, y, 45, S("supplementaries:sack", open=False, waterlogged=False))
    machine(c, 19, y, 50, "farmersdelight:stove", facing="west")
    k.put(c, 19, y + 1, 50, S("farmersdelight:skillet", facing="west", support=False, waterlogged=False))
    machine(c, 19, y, 51, "farmersdelight:stove", facing="west")
    k.put(c, 19, y + 1, 51, S("farmersdelight:cooking_pot", facing="west", support="none", waterlogged=False))
    k.put(c, 19, y, 49, S("refurbished_furniture:birch_kitchen_drawer", facing="west", open=False))
    for x, b_ in ((13, "refurbished_furniture:light_fridge"), (14, "refurbished_furniture:birch_kitchen_drawer"), (15, "refurbished_furniture:birch_kitchen_sink"), (16, "refurbished_furniture:birch_kitchen_drawer"),
                  (17, "refurbished_furniture:light_fridge")):
        props = dict(facing="north", **({} if "sink" in b_ else dict(open=False)))
        k.put(c, x, y, 53, S(b_, **props))
        if "fridge" in b_:
            k.put(c, x, y + 1, 53, S("refurbished_furniture:light_freezer", facing="north", open=False))
    k.put(c, 16, y + 1, 53, S("farmersdelight:cutting_board", facing="north", waterlogged=False) if "waterlogged" in states()["farmersdelight:cutting_board"] else S("farmersdelight:cutting_board", facing="north"))
    for x in (14, 15, 16, 17):
        k.put(c, x, y, 50, WOOD)
    k.put(c, 14, y + 1, 50, S("minecraft:barrel", facing="up", open=False))
    k.put(c, 15, y + 1, 50, cups())
    k.put(c, 17, y + 1, 50, "supplementaries:jar")
    for x in (14, 16):
        k.put(c, x, y, 51, S("refurbished_furniture:birch_stool" if "refurbished_furniture:birch_stool" in states() else "minecraft:birch_slab"))
    # Sótão: dois beliches, mesa de rádio e baú de roupa; a porta dá no terraço.
    y = G + 5
    bunk(c, 13, y, 45, "east", "lime")
    bunk(c, 13, y, 50, "east", "lime")
    k.put(c, 11, y, 45, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
    machine(c, 11, y + 1, 45, "ad_astra:radio", facing="south")
    k.put(c, 11, y, 46, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    k.put(c, 9, y, 48, S("handcrafted:birch_nightstand", facing="east", color="none", waterlogged=False))
    k.put(c, 9, y + 1, 48, "minecraft:potted_oxeye_daisy")
    for z in (49, 50):
        for v in (0, 1):
            k.put(c, 9 if z == 49 else 10, y + v, z, S("mcwfurnitures:birch_wardrobe", facing="east" if z == 49 else "north", hinge="left", connection="bottom" if v == 0 else "top"))
    for x1, z1, x2, z2, v in ((8, 46, 11, 49, G + 1), (13, 46, 19, 52, G + 1), (10, 46, 13, 49, G + 5)):
        hang(c, x1, z1, x2, z2, v)
    k.put(c, 21, G + 3, 47, CEIL)


def tower_stairs(c, TX, TZ):
    """Escada em caracol de dois lances: bombas embaixo, condensado no meio, captação em cima."""
    def step(x, y, z, facing):
        for v in range(1, 4):
            k.put(c, x, y + v, z, AIR)
        k.put(c, x, y, z, k.stair("minecraft:polished_andesite_stairs", facing))
    run1 = [(TX - 1 + i, 11 + i, TZ - 2, "east") for i in range(4)] + [(TX + 2, 15, TZ - 1, "south"), (TX + 2, 16, TZ, "south")]
    run2 = [(TX + 1 - i, 17 + i, TZ + 2, "west") for i in range(4)] + [(TX - 2, 21, TZ + 1, "north"), (TX - 2, 22, TZ, "north")]
    for y in (16, 22):
        for a in range(-2, 3):
            for b in range(-2, 3):
                k.put(c, TX + a, y, TZ + b, GRATE)
    for p in run1 + run2:
        step(*p)
    for x, y, z, _ in run1[:3] + run2[:3]:  # escoras sob os degraus
        for v in range(y - 1, y - 2, -1):
            k.put(c, x, v, z, STEELSCAF, keep=True)
    # Coluna central: tanques de condensado de baixo até a captação.
    for y in range(11, 14):
        machine(c, TX, y, TZ, "mekanism:basic_fluid_tank")
    for y in (14, 15, 17, 18, 19, 20, 21):
        k.put(c, TX, y, TZ, S("tfmg:industrial_pipe", axis="y") if "axis" in states()["tfmg:industrial_pipe"] else "tfmg:industrial_pipe")
    machine(c, TX + 1, 11, TZ, "mekanism:electric_pump", facing="east")
    machine(c, TX - 1, 11, TZ + 2, "ad_astra:water_pump", facing="north")
    k.put(c, TX, 11, TZ + 2, S("minecraft:barrel", facing="up", open=False))
    k.put(c, TX + 1, 11, TZ + 2, "factory_blocks:metalbox")
    machine(c, TX - 1, 17, TZ, "computercraft:monitor_normal", facing="west")
    k.put(c, TX - 1, 17, TZ - 1, "factory_blocks:metalbox")
    # Captação: serpentina branca no eixo e ventiladores que puxam o ar das velas.
    for y in (23, 24, 25):
        k.put(c, TX, y, TZ, ALU if y == 24 else PANEL)
        for d in H4:
            dx, dz = VEC[d]
            if y == 24:
                machine(c, TX + dx, y, TZ + dz, "create:encased_fan", facing=d)
    machine(c, TX + 2, 23, TZ - 2, "ad_astra:oxygen_sensor", facing="west")
    k.put(c, TX + 2, 23, TZ + 2, "minecraft:cauldron")
    for a, b, v in ((-2, 2, 14), (0, 1, 15), (-2, -2, 20), (2, 1, 21), (-1, 2, 26), (1, -2, 26)):
        x, z = TX + a, TZ + b
        if k.is_air(c, x, v, z) and not k.is_air(c, x, v + 1, z):
            k.put(c, x, v, z, CEIL)
    for x, z in ((TX - 1, TZ - 1), (TX + 1, TZ + 1)):
        k.fill(c, x, 26, z, x, 26, z, CEIL)


@template("mars_biosphere_f19b", floors=[("Térreo e laboratórios", 2, 5, 5), ("Alojamento e terraços baixos", 6, 9, 8), ("Terraços altos e bombas da torre", 10, 15, 12), ("Jardineiras suspensas", 16, 21, 18), ("Captação de umidade", 22, 27, 25)])
def biosphere_b():
    rng = random.Random(1962)
    c = canvas(59, 30, 59)
    CX, CZ, X1, X2 = 27, 27, 10, 44
    half = lambda y: 14 if y < 5 else 14 - (y - 4) * 2 // 3  # noqa: E731
    port_ = {2: 5, 3: 5, 4: 5, 5: 5, 6: 4, 7: 3, 8: 3, 9: 2, 10: 1, 11: 1, 12: 0}

    def hill(x, z):
        base = 13 * max(0, min(1, (38 - z) / 20)) + (noise(41, x, z, 7) - .5) * 4 * smooth((38 - z) / 10)
        return max(0, base + (2.5 if z < 13 and noise(44, x, z, 8) > .5 else 0))
    land = Land(c, G, 623, [(1, 1, 57, 34, 8), (3, 26, 50, 50, 8), (4, 36, 36, 57, 6), (17, 40, 37, 64, 6)], hill=hill,
                pads=[(5, 43, 52, 57, G, 2)], surf=lambda x, z, y: COB if noise(27, x, z, 5) > .76 else SAND, sub=STONE, rock=STONE, steep=STONE,
                amp=5, ease=8)
    strata(c, land, 37)

    # Casca única: prisma ao longo de X e frontão transversal de entrada.
    H = Hull(c)
    for y in range(G, 26):
        H.box(X1, y, CZ - half(y), X2, y, CZ + half(y))
    for y, r in port_.items():
        H.box(CX - r, y, CZ + 6, CX + r, y, 51)
    soil = {p for p, b_ in c.blocks.items() if b_[0] not in ("minecraft:air",) and p not in H.cells}

    c.inside = H.void

    def skin(x, y, z):
        if y == G:
            return POL
        buried = any((x + a, y, z + b_) in soil for a, b_ in ((1, 0), (-1, 0), (0, -1), (0, 1)))
        if y == G + 1 or buried:
            return BRICK if (x + y) % 6 else CHIS
        if z > CZ + half(y):  # frontão
            return WHITE if abs(x - CX) == port_.get(y, 0) and z in (51, 46) or y == 12 else LIME if y in (6, 9) and z < 51 else CLEAR
        if x in (X1, X2):
            return WHITE if abs(z - CZ) == half(y) or y == 14 or (z - CZ) % 5 == 0 else CLEAR
        if y == 25 or y == 14 and abs(z - CZ) == half(y):
            return WHITE
        if (x - X1 + 1) % 6 == 0:
            return WHITE
        return LIME if y in (8, 20, 23) else CLEAR
    H.shell(skin)
    for x in list(range(9, 46, 6)) + [8, 46]:  # pórticos em A, cruzados na cumeeira
        last = None
        for y in range(G + 1, 29 if x in (8, 9, 45, 46) else 27):
            r = half(y) + 1 if y < 26 else y - 26
            for q in {r, last if last is not None and y < 26 else r}:
                for s in (-1, 1):
                    z = CZ + s * q
                    if (x, y, z) in H.cells or port_.get(y, -1) >= abs(x - CX) and z > CZ and z <= 51:
                        continue
                    k.put(c, x, y, z, WHITE, keep=y < 20)
            last = r
    for x in range(8, 47):
        k.put(c, x, 26, CZ, ALU if x % 2 else WHITE)
    for z in (46, 51):  # pórticos do frontão
        for y, r in port_.items():
            for s in (-1, 1):
                if y > G:
                    k.put(c, CX + s * (r + 1), y, z, WHITE)
                    k.put(c, CX + s * (r + 1), y - 1, z, WHITE)
        k.put(c, CX, 13, z, WHITE)
        for s in (-1, 1):
            k.put(c, CX + s, 14, z, WHITE)

    # Anfiteatro facetado: quatro terraços em torno do espelho-d'água.
    val = lambda x, z: 33 - z + max(0, abs(x - CX) - 9) * .7  # noqa: E731
    tier = lambda x, z: max(0, min(4, math.ceil(val(x, z) / 4)))  # noqa: E731
    lvl = lambda x, z: G + 2 * tier(x, z)  # noqa: E731
    inside = [(x, z) for x in range(X1 + 1, X2) for z in range(CZ - 13, CZ + 14)]
    crops_ = ("wheat", "carrots", "beetroots", "potatoes")
    trees = []
    for x, z in inside:
        t, y = tier(x, z), lvl(x, z)
        if (x, y + 1, z) not in H.void:
            for v in range(G, y + 1):
                if (x, v, z) in H.void:
                    k.put(c, x, v, z, STONE)
            continue
        q = min(3, math.ceil(val(x, z)) - 4 * (t - 1) - 1) if t else -1
        front = t and q == 0
        aisle, mid = abs(x - CX) in (2, 3), abs(x - CX) <= 1
        if mid and t == 1:  # rampa seca entre as duas escadarias: desce ao portal dos laboratórios
            k.put(c, x, G, z, POL)
            continue
        for v in range(G, y):
            k.put(c, x, v, z, BRICK if front and v > y - 2 or aisle else "minecraft:dirt" if v == y - 1 else STONE)
        if t == 0:
            wet = CZ + 9 <= z <= CZ + 12 and abs(x - CX) > 2
            k.put(c, x, y, z, WATER if wet else MOSS if z == CZ + 13 and abs(x - CX) > 4 else WOOD)
            if wet:
                k.put(c, x, y - 1, z, "minecraft:cyan_terracotta")
        elif front or aisle or mid and t == 2:
            k.put(c, x, y, z, WHITE if front and not aisle and x % 6 == 3 else POL if front else WOOD)
        elif q in (1, 2) and abs(x - CX) > 3:
            if q == 2 and x % 5 == 2:
                k.put(c, x, y, z, WATER)
                k.put(c, x, y - 1, z, STONE)
                k.put(c, x, y + 1, z, S("minecraft:birch_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
            else:
                kind = crops_[(x // 6 + t) % 4]
                top = 3 if kind == "beetroots" else 7
                k.put(c, x, y, z, FARM)
                k.put(c, x, y + 1, z, S("minecraft:" + kind, age=rng.randint(top - 2, top)))
        else:
            k.put(c, x, y, z, MOSS)
            if abs(x - CX) > 3 or mid:
                trees.append((x, y + 1, z, t))
    for t in range(1, 5):  # duas escadarias paralelas
        z = 33 - 4 * (t - 1)
        for w in (-3, -2, 2, 3):
            for i in (0, 1):
                zz, y = z + 1 - i, G + 2 * t - 1 + i
                k.put(c, CX + w, y, zz, k.stair("minecraft:birch_stairs", "north"))
                for v in range(G, y):
                    k.put(c, CX + w, v, zz, BRICK)
                for v in range(1, 4):
                    k.put(c, CX + w, y + v, zz, AIR)

    # Pomar nos fundos de cada terraço, sebes nas empenas e jardineiras suspensas.
    green = [OAK, OAK, AZALEA, BLOOM, JUNGLE]
    for x, y, z, t in trees:
        if x % 6 == 0 and t < 4 and 13 < x < 42:
            h = {1: 7, 2: 8, 3: 6}[t]
            giant(c, x, y, z, h, 2.7, green if t != 2 else [JUNGLE, JUNGLE, AZALEA], rng, "minecraft:oak_log" if t != 2 else "minecraft:jungle_log", False)
    for x, y, z, t in trees:
        if k.is_air(c, x, y, z) and rng.random() < .75:
            k.put(c, x, y, z, rng.choice(green))
            if rng.random() < .5 or x in (X1 + 1, X2 - 1):
                k.put(c, x, y + 1, z, rng.choice(green), keep=True)
    for z in (CZ - 4, CZ + 4):
        for x in range(X1 + 1, X2):
            k.put(c, x, 17, z, WHITE if x % 6 == 3 else MOSS)
            for s in (-1, 1):
                k.put(c, x, 17, z + s, k.trapdoor("minecraft:birch_trapdoor", "south" if s > 0 else "north", "bottom", True))
            if x % 6 == 3:
                k.fill(c, x, 18, z, x, 21, z, S("minecraft:chain", axis="y", waterlogged=False), keep=True)
            else:
                k.put(c, x, 18, z, rng.choice(green), keep=True)
                if rng.random() < .45:
                    k.put(c, x, 19, z, rng.choice(green), keep=True)
                for v in range(rng.randint(0, 3)):
                    k.put(c, x, 16 - v, z, JUNGLE, keep=True)
    for x in range(X1 + 1, X2):  # papiro na margem do lago
        if k.get(c, x, G, CZ + 13) == MOSS and k.is_air(c, x, G + 1, CZ + 13):
            k.put(c, x, G + 1, CZ + 13, S("minecraft:sugar_cane", age=0) if x % 3 and k.get(c, x, G, CZ + 12) == "minecraft:water" else AZALEA)
            if x % 3 == 1 and k.get(c, x, G + 1, CZ + 13).endswith("cane"):
                k.put(c, x, G + 2, CZ + 13, S("minecraft:sugar_cane", age=0), keep=True)
        for z in range(CZ + 9, CZ + 13):
            if k.get(c, x, G, z) == "minecraft:water" and rng.random() < .1:
                lily(c, x, z)
    for t in (1, 2, 3, 4):  # barras de luz de cultivo sobre os canteiros
        y, z = G + 2 * t + 4, 33 - 4 * (t - 1) - 2
        for x in range(CX - 11, CX + 12):
            if abs(x - CX) > 3:
                k.put(c, x, y, z, GROW if x % 4 == 1 else ALU, keep=True)
                if abs(x - CX) in (4, 11):
                    k.fill(c, x, G + 2 * t + 1, z, x, y - 1, z, ALUFENCE)

    # Bancadas de propagação no passeio do lago, com máquina de ar entre elas.
    for x0, tops in ((CX - 9, ["minecraft:composter", "chest", "minecraft:crafting_table"]), (CX + 9, ["minecraft:crafting_table", "chest", "minecraft:composter"])):
        for i in range(3):
            k.fill(c, x0 - 1 + i, G + 1, 34, x0 - 1 + i, G + 4, 35, AIR)
        bench(c, x0 - 1, G + 1, 34, "south", ["minecraft:composter", None, "minecraft:crafting_table"])
    chest(c, CX - 9, G + 1, 34, LOOT, "south")
    chest(c, CX + 9, G + 1, 34, LOOT, "south")
    for x in (CX - 5, CX + 5):
        machine(c, x, G + 1, 34, "ad_astra:oxygen_distributor", face="floor", facing="south")
    terrace_labs(c, CX, rng)
    garden_walk(c, CX, CZ, X1, X2)

    # Entrada: piso e eclusa sul.
    for x in range(CX - 4, CX + 5):
        for z in range(CZ + 14, 51):
            k.put(c, x, G, z, WOOD if abs(x - CX) < 2 else POL)
    airlock(c, CX, G + 1, 51, "south", 4, 2, 3, WHITE, POL)
    for x in range(CX - 1, CX + 2):
        for z in range(56, 59):
            k.fill(c, x, 0, z, x, G - 1, z, STONE)
            k.put(c, x, G, z, POL)

    # Ala de moradia e triagem em tijolo de Marte, em dois degraus.
    low = Vol(c, rect(6, 44, 20, 54, 2), G, [4], BRICK, WOOD, WHITE, PILLAR, None, land, STONE)
    high = Vol(c, rect(8, 44, 15, 51, 1), G + 4, [4], BRICK, WOOD, WHITE, PILLAR, None)
    for v in (low, high):
        v.windows(0, ("south", "west", "east"), 3, 5, 1, 2, 2, CLEAR, "minecraft:smooth_quartz_stairs", "minecraft:smooth_quartz_slab", jamb=PILLAR)
        v.outline(v.top, lambda s: k.stair("minecraft:smooth_quartz_stairs", OPP[s], "top"))
        v.flat(ALUFENCE if v is low else BRICK, None if v is low else "minecraft:smooth_quartz_slab", 1, POL)
    high.door(15, 48, "east", DOOR, over=CLEAR)
    k.fill(c, 21, G, 46, 21, G, 48, WOOD)
    k.fill(c, 21, G + 1, 46, 21, G + 3, 48, BRICK)
    k.fill(c, 21, G + 4, 46, 21, G + 4, 48, WHITE)
    for x in (20, 21, 22):
        k.fill(c, x, G + 1, 47, x, G + 2, 47, AIR)
    k.door(c, 20, G + 1, 47, DOOR, "west")
    k.door(c, 22, G + 1, 47, DOOR, "west")
    quarters_b(c, low, high, rng)

    # Torre de ventilação e captação de umidade na ponta leste.
    TX, TZ = 51, 22
    for y in range(G, 28):
        r = 4 if y < 9 else 3
        for a in range(-r, r + 1):
            for b_ in range(-r, r + 1):
                rim = max(abs(a), abs(b_)) == r
                corner = abs(a) == abs(b_) == r
                if not rim:
                    s = STONE if y < 10 else POL if y == 10 else GRATE if y in (16, 22) else AIR
                elif y < 15:
                    s = PILLAR if corner else BRICK
                elif corner or y in (15, 21, 27):
                    s = WHITE
                else:
                    s = S("minecraft:iron_bars", waterlogged=False) if y in (17, 19, 24) else WHITE if min(abs(a), abs(b_)) == 0 else ALU
                k.put(c, TX + a, y, TZ + b_, s)
    k.fill(c, TX - 3, 27, TZ - 3, TX + 3, 27, TZ + 3, WHITE)
    k.fill(c, TX - 2, 28, TZ - 2, TX + 2, 28, TZ + 2, ALU)
    k.fill(c, TX - 1, 28, TZ - 1, TX + 1, 28, TZ + 1, "factory_blocks:fan")
    k.put(c, TX, 29, TZ, BLUE)
    NET = S("minecraft:light_blue_stained_glass_pane", waterlogged=False)
    for d in ("south", "north", "east"):  # velas de captação: molduras brancas com malha
        dx, dz = VEC[d]
        n = 3 if dx else 5
        for i in range(1, n + 1):
            for y in range(14, 27):
                frame = i == n or y in (14, 20, 26)
                X, Z = TX + dx * (3 + i), TZ + dz * (3 + i)
                k.put(c, X, y, Z, WHITE if frame else NET)
        for y in range(9, 14):
            k.put(c, TX + dx * 4, y, TZ + dz * 4, WHITE)
        k.put(c, TX + dx * 5, 13, TZ + dz * 5, WHITE)
    tower_stairs(c, TX, TZ)
    k.fill(c, 45, 10, TZ - 2, 47, 10, TZ + 2, POL)
    for x in range(45, 48):
        for z in range(TZ - 2, TZ + 3):
            for y in range(11, 14):
                k.put(c, x, y, z, BRICK if abs(z - TZ) == 2 else AIR)
            k.put(c, x, 14, z, WHITE)
    for x in (44, 48):
        k.fill(c, x, 11, TZ, x, 12, TZ, AIR)
        k.door(c, x, 11, TZ, DOOR, "east")
    k.fill(c, 42, 11, TZ, 43, 12, TZ, AIR)

    k.put(c, 46, 13, TZ, CEIL)
    for z in (42, 44):
        for x in (CX - 2, CX + 2):  # colheita embalada que ficou no saguão
            k.put(c, x + (2 if x > CX else -2), G + 1, z, S("refurbished_furniture:birch_crate", open=False), keep=True)
    k.put(c, CX, 11, 48, LAMP)
    k.put(c, CX, 11, 44, LAMP)

    # Pátio frontal: rover e pedras.
    for x in range(30, 42):
        for z in range(44, 52):
            if (x, z) in land.h and k.is_air(c, x, land.h[x, z] + 1, z) and noise(12, x, z, 4) > .3 and x + z < 88:
                k.put(c, x, land.h[x, z], z, POL if (x + z) % 4 else BRICK)
    if (36, 47) in land.h:
        rover(c, 36, G + 1, 47, "east", WHITE)
    for x, z in ((24, 57), (30, 57), (33, 44), (40, 45)):
        if (x, z) in land.h and k.is_air(c, x, G + 1, z):
            k.fill(c, x, G + 1, z, x, G + 2, z, BWALL)
            k.put(c, x, G + 3, z, LAMP)
    for x, z, r in ((44, 46, 1), (52, 34, 2), (4, 38, 2), (16, 6, 2), (38, 7, 1), (50, 9, 1)):
        if (x, z) in land.h:
            boulder(c, x, ground_y(c, x, z) + 1, z, r, [STONE, COB, STONE], rng)
    return finish_ground(c)
