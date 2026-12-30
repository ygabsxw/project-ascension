"""Ruínas abissais: arcos ogivais, colunata tombada, câmara escavada seca e acampamento da Abyssal Research."""
from structures_p19.mar_comum import *

SLUG = "p19_sea_abyssal_ruins"
G, F = 14, 4  # leito e piso da câmara
TILE, POL, TUFF, PTUFF, CHIS, CAL = ("minecraft:deepslate_tiles", "minecraft:polished_deepslate", "minecraft:tuff_bricks",
                                     "minecraft:polished_tuff", "minecraft:chiseled_tuff_bricks", "minecraft:calcite")
CRK, COBD = "minecraft:cracked_deepslate_tiles", "minecraft:cobbled_deepslate"
GLOW, OXI = "minecraft:verdant_froglight", "minecraft:waxed_oxidized_copper"
WHITE, ORNG = "minecraft:white_concrete", "minecraft:orange_concrete"
RF = "refurbished_furniture:"
BARREL = S("minecraft:barrel", facing="up", open=False)
CX, CZ = 32, 14  # centro da câmara
LOOT = {
    SLUG: table((3, [("glass_bottle", 3), ("dried_kelp", 4), ("copper_ingot", 3), ("bread", 3), ("paper", 2)]),
                (1, [("spyglass", 1), ("brush", 3), ("create:brass_ingot", 2), ("prismarine_crystals", 2)])),
    SLUG + "_vault": table((2, [("amethyst_shard", 3), ("echo_shard", 1), ("gold_nugget", 4), ("nautilus_shell", 2), ("lapis_lazuli", 3)]),
                           (1, [("diamond", 1), ("brush", 3), ("heart_of_the_sea", 1), ("glow_ink_sac", 4)]))}


@natural(SLUG, title="Ruínas do leito abissal", category="Fundo do mar", function="sítio arqueológico com câmara seca e acampamento", era=6,
         organization="Abyssal Research", biomes=DEEP + TRENCH, placement=place("seabed", G, 56, 1, 40), loot=LOOT,
         manual=["Siga a avenida de lajes sob os arcos. A escada alagada desce até a eclusa de aço.",
                 "Passe uma porta de cada vez: a câmara e o corredor estão secos.",
                 "O módulo branco a oeste é o abrigo da equipe, também seco, com entrada pela porta sul.",
                 "Máquinas e luminárias de obra estão desligadas."],
         recovery="Leve computadores, compressor, pressurizador, tanques, geladeira e sonar. Não quebre portas nem vidros com o interior seco.",
         validation="visual",
         floors=[("Câmara escavada", F - 1, F + 9, F + 1), ("Leito e abrigo", G, G + 7, G + 3)])
def abyssal_ruins():
    """Avenida norte-sul sob três arcos, colunata a leste, cúpula enterrada ao norte e abrigo cilíndrico a oeste."""
    rng = random.Random(1990)
    c = canvas(62, 38, 62)
    mound(c)
    vault(c, rng)
    stairwell(c, rng)
    avenue(c, rng)
    arch(c, 33, 11, 21, 0, rng)
    arch(c, 45, 10, 18, 0, rng, lost=lambda x, v: x > CX + 2 and v > 7 and not (x > CX + 8 and v < 9))
    arch(c, 56, 9, 15, 0, rng, lost=lambda x, v: v > 5 + 2 * noise(3, x, v, 3) and x < CX or v > 9 and x < CX + 5)
    fallen_arch(c, rng)
    colonnade(c, rng)
    habitat(c, 11, 34)
    camp(c, rng)
    foot = footprint(c, G - 1, G + 3)
    apron(c, G, 1991, 7, 2, mix=("minecraft:gravel", "minecraft:sand", "minecraft:gravel"), under="minecraft:deepslate",
          foot=foot, spots=[(x, z) for x in range(CX - 4, CX + 5) for z in range(42, 62)] + [(x, z) for x in range(4, 52) for z in range(36, 50) if noise(4, x, z, 6) > .35])
    clear_paths(c)
    worn(c, rng)
    k.finish(c)
    reef(c, rng, (0, G, 0, 61, 37, 61), .16, CORALS_DEAD, kelp_p=0, pickle_p=.02, fan_p=.03, grass_p=.03, coralize_p=0, sea=99, lichen_p=.05)
    soak(c)
    seal_report(c, SLUG)
    c.finished = True
    return c


# ----------------------------------------------------------------------------- arquitetura antiga

def mound(c):
    """Cúpula enterrada: três anéis em degrau com contrafortes radiais e lanternim cego no topo."""
    for i, (r, h) in enumerate(((13, 1), (11.4, 2), (9.6, 4), (7, 5), (4, 6))):
        for v in range(G if i == 0 else G + (1, 1, 2, 4, 5)[i], G + h + 1):
            disc(c, CX, v, CZ, r, PTUFF if v == G + h else TUFF, -1)
    for a in range(12):
        t = math.tau * a / 12 + .26
        for d in range(8, 14):
            x, z = CX + round(d * math.cos(t)), CZ + round(d * math.sin(t))
            k.fill(c, x, G, z, x, G + 5 - (d - 8) // 2, z, POL)
        k.put(c, CX + round(9 * math.cos(t)), G + 6, CZ + round(9 * math.sin(t)), CAL)
    disc(c, CX, G + 7, CZ, 2, POL)
    disc(c, CX, G + 8, CZ, 1, OXI)


def vault(c, rng):
    """Câmara de 17 de vão: tambor com oito nichos, nervuras, abóbada em balanço e grande anel de cobre no centro."""
    for v in range(F - 2, G + 1):
        disc(c, CX, v, CZ, 10, TILE)
    rad = [8, 8, 8, 8, 8, 7.4, 6.4, 5, 3]
    for i, r in enumerate(rad):
        disc(c, CX, F + i, CZ, r, AIR)
        if i > 4:
            disc(c, CX, F + i, CZ, r + 1.4, CAL if i % 2 else TUFF, r)
    for x in range(CX - 10, CX + 11):  # piso radial
        for z in range(CZ - 10, CZ + 11):
            d = math.hypot(x - CX, z - CZ)
            if d > 8.4:
                continue
            a = math.degrees(math.atan2(z - CZ, x - CX)) % 45
            k.put(c, x, F - 1, z, CHIS if d < 1 else CAL if 5.4 < d < 6.4 or 2.6 < d < 3.5 else POL if min(a, 45 - a) * d < 32 else PTUFF if (x + z) % 3 else TUFF)
    for i in range(8):
        t = math.radians(45 * i + 22.5)
        x, z = CX + round(7.6 * math.cos(t)), CZ + round(7.6 * math.sin(t))
        k.fill(c, x, F, z, x, F + 5, z, POL)
        k.put(c, x, F + 3, z, CHIS)
        t = math.radians(45 * i)
        x, z = CX + round(8.6 * math.cos(t)), CZ + round(8.6 * math.sin(t))
        if i == 2:
            continue
        nx, nz = round(-math.sin(t)), round(math.cos(t))
        for w in (-1, 0, 1):  # nicho com estela
            for v in range(F, F + 4 - (w != 0)):
                k.put(c, x + nx * w, v, z + nz * w, AIR if i % 2 == 0 else TUFF)
        if i % 2 == 0:
            bx, bz = x + round(math.cos(t)), z + round(math.sin(t))
            for w in (-1, 0, 1):
                k.fill(c, bx + nx * w, F, bz + nz * w, bx + nx * w, F + 3, bz + nz * w, CAL if w == 0 else POL)
            k.put(c, bx, F + 1, bz, CHIS)
            k.put(c, bx, F + 2, bz, GLOW)
            k.put(c, x, F, z, k.slab("minecraft:polished_tuff_slab"))
    # Anel de cobre em pé sobre plinto, com três corpos menores na trilha
    disc(c, CX, F, CZ, 2, k.slab("minecraft:polished_deepslate_slab"))
    k.fill(c, CX - 1, F, CZ, CX + 1, F, CZ, POL)
    for x in range(-3, 4):
        for v in range(-3, 4):
            if 2.3 < math.hypot(x, v) <= 3.35:
                k.put(c, CX + x, F + 4 + v, CZ, OXI if abs(x) != abs(v) else "minecraft:waxed_oxidized_chiseled_copper")
    k.put(c, CX, F + 4, CZ, GLOW)
    for v in (F + 2, F + 3, F + 5, F + 6):
        k.put(c, CX, v, CZ, S("minecraft:chain", axis="y", waterlogged=False))


def stairwell(c, rng):
    """Poço alagado com escadaria larga, paredes em balanço e eclusa de aço da expedição no corredor antigo."""
    for z in range(CZ + 8, CZ + 16):  # corredor seco: z 22..29
        for x in range(CX - 3, CX + 4):
            for v in range(F - 2, F + 6):
                inner = abs(x - CX) <= 1 and F <= v <= F + 2 or x == CX and v == F + 3
                k.put(c, x, v, z, AIR if inner and z < CZ + 16 else POL if z % 3 == 0 else TUFF)
            if abs(x - CX) < 2:
                k.put(c, x, F - 1, z, CAL if x == CX else TILE)
    for z in range(CZ + 16, CZ + 31):  # escadaria: z 30..44, 11 degraus
        s = max(0, min(11, z - (CZ + 18)))
        fl = F - 1 + s
        for x in range(CX - 4, CX + 5):
            wall = abs(x - CX) == 4
            if z > CZ + 29:
                continue
            for v in range(max(0, fl - 1), G + 1):
                k.put(c, x, v, z, (POL if z % 4 == 0 else TILE if v % 3 else TUFF) if wall or v < fl else TILE if v == fl else WATER)
            if not wall and 0 < s:
                k.put(c, x, fl, z, S("minecraft:deepslate_tile_stairs", facing="south", half="bottom", shape="straight", waterlogged=False))
            if wall:
                k.put(c, x, G + 1, z, k.slab("minecraft:deepslate_tile_slab") if z % 4 else POL)
                if z % 4 == 0:
                    k.put(c, x, G + 2, z, CHIS)
    for x in range(CX - 4, CX + 5):  # parede do fundo do poço
        for v in range(F - 2, G + 1):
            if not (abs(x - CX) <= 1 and F <= v <= F + 2):
                k.put(c, x, v, CZ + 16, TUFF if v % 4 else CAL)
    for z in (CZ + 16, CZ + 12):  # eclusa: porta molhada e porta seca
        bulkhead(c, CX, F, z, "z", STEEL, facing="north")
        k.fill(c, CX - 2, F + 3, z, CX + 2, F + 3, z, YELLOW)
    k.put(c, CX - 1, F + 2, CZ + 14, LANT)
    k.put(c, CX, F + 3, CZ + 14, STEEL)
    eq(c, CX + 1, F, CZ + 14, "mekanism:electric_pump", facing="west")
    for z in range(CZ + 9, CZ + 12):
        k.put(c, CX, F + 3, z, LANT if z == CZ + 10 else AIR)
    # Equipamento de campo dentro da câmara
    for x in (CX - 6, CX - 5):
        k.put(c, x, F, CZ + 3, S("minecraft:smooth_quartz_slab", type="top", waterlogged=False))
    eq(c, CX - 6, F + 1, CZ + 3, RF + "computer", facing="north")
    k.put(c, CX - 5, F + 1, CZ + 3, "supplementaries:jar")
    k.put(c, CX - 5, F, CZ + 2, S(RF + "spruce_chair", facing="south", tucked=False))
    eq(c, CX + 6, F, CZ + 3, RF + "light_fridge", facing="west")
    eq(c, CX + 5, F, CZ + 4, "minecraft:cartography_table")
    chest(c, CX + 6, F, CZ - 3, SLUG + "_vault", "west")
    for sx in (-1, 1):  # tripés de luz
        k.fill(c, CX + sx * 4, F, CZ - 4, CX + sx * 4, F + 1, CZ - 4, S("minecraft:iron_bars"))
        k.put(c, CX + sx * 4, F + 2, CZ - 4, LANT)
    for x, z in ((CX - 6, CZ - 2), (CX - 6, CZ - 1)):  # andaime diante de um nicho
        k.fill(c, x, F, z, x, F + 1, z, S("minecraft:scaffolding", bottom=False, distance=0, waterlogged=False))


def arch_cells(W, H, thick):
    """Fatia de arco ogival: entre duas curvas |x| = W(1-(v/H)^1.7)^0.75."""
    def half(w, h, v):
        return w * (1 - (v / h) ** 1.7) ** .75 if v < h else -1
    out = []
    for v in range(0, H + 1):
        for x in range(-W, W + 1):
            if abs(x) <= half(W + .4, H + .4, v) and not abs(x) <= half(W - thick + .3, H - thick - .6, v):
                out.append((x, v))
    return out


def arch(c, z, W, H, off, rng, lost=None):
    """Arco ogival de três fiadas: corpo de tufo, dorso de ardósia, intradorso de calcita, plinto e aletas."""
    cells = arch_cells(W, H, 3)
    top, band = {}, set(cells)
    for x, v in cells:
        top[x] = max(v, top.get(x, 0))
    for x, v in cells:
        X, Y = CX + off + x, G + 1 + v
        if lost and lost(X, v):
            continue
        rim = v == top[x] or abs(x) == max(abs(a) for a, b_ in cells if b_ == v)
        for dz in (-1, 0, 1):
            k.put(c, X, Y, z + dz, POL if rim else TILE if v < 3 else CAL if (x - (x > 0) + (x < 0), v) not in band else CHIS if v % 6 == 5 and dz else TUFF)
        if rim and v % 5 == 0 and v > 3:  # aletas
            k.put(c, X + (1 if x > 0 else -1 if x < 0 else 0), Y + (x == 0), z, POL)
    for s in (-1, 1):  # plintos
        for x in range(W - 4, W + 2):
            for dz in range(-2, 3):
                k.put(c, CX + off + s * x, G, z + dz, POL)
                if x in (W - 4, W + 1) or abs(dz) == 2:
                    k.put(c, CX + off + s * x, G + 1, z + dz, TILE if (x + dz) % 2 else CRK)
    if not lost:
        k.fill(c, CX + off, G + H + 2, z, CX + off, G + H + 4, z, POL)
        k.put(c, CX + off, G + H + 3, z, GLOW)


def fallen_arch(c, rng):
    """Trechos do segundo e do terceiro arco caídos para leste, meio enterrados."""
    for i in range(12):
        x, y = CX + 6 + i, G + round(2.2 * math.sin(i / 11 * math.pi))
        for dz in range(3):
            for v in range(-1, 2):
                if rng.random() < .93:
                    k.put(c, x, y + v, 48 + dz + i // 4, TILE if dz != 1 else CAL if i % 4 == 0 else TUFF)
    for x, z, r in ((25, 50, 2), (23, 57, 2), (38, 55, 1), (27, 47, 1)):
        for a in range(-r, r + 1):
            for b_ in range(-r, r + 1):
                for v in range(r + 1):
                    if abs(a) + abs(b_) + v <= r + (noise(8, x + a, z + b_, 2) > .5):
                        k.put(c, x + a, G + v, z + b_, rng.choice((TILE, CRK, TUFF, COBD)))


def column(c, x, z, h, broken=False):
    """Coluna em cruz de cinco blocos com base, anel de calcita e capitel que abre em pétalas."""
    disc(c, x, G, z, 2, POL)
    disc(c, x, G + 1, z, 2, TILE)
    for v in range(G + 2, G + 2 + h):
        for a, e in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if broken and v > G - 1 + h + (a - e):
                continue
            k.put(c, x + a, v, z + e, CAL if (v - G) % 6 == 5 else TUFF if a or e else POL)
    if not broken:
        disc(c, x, G + 2 + h, z, 2, TILE)
        for a, e in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
            k.put(c, x + a, G + 3 + h, z + e, POL)
        disc(c, x, G + 3 + h, z, 1, CHIS)


def colonnade(c, rng):
    """Oito colunas a leste: três de pé com arquitrave, duas quebradas e três caídas no mesmo rumo."""
    zs = [6, 12, 18, 24, 30, 36, 42, 48]
    for i, z in enumerate(zs):
        x = 50 + round(3 * math.sin(i / 7 * math.pi))
        if i in (1, 2, 3):
            column(c, x, z, 11)
        elif i in (0, 5):
            column(c, x, z, (5, 7)[i == 5], True)
        else:  # caída para leste-nordeste: tambores com folgas
            column(c, x, z, 1, True)
            for d in range(2, 14):
                if d in (6, 11):
                    continue
                X, Z = x - 3 - d + (4 if i == 7 else 0), z + d // 5
                y = G + 1 + (d < 5)
                for a, e in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    k.put(c, X, y + a, Z + e, CAL if d % 6 == 5 else TUFF if a or e else POL)
    for z in range(10, 27):  # arquitrave sobre as três de pé, com beiral
        i = (z - 6) / 6
        x = 50 + round(3 * math.sin(i / 7 * math.pi))
        for a in (-1, 0, 1):
            k.put(c, x + a, G + 15, z, CAL if a else PTUFF)
            k.put(c, x + a, G + 16, z, POL if a == 0 or z % 3 else CHIS)
        if z % 6 == 0:
            k.fill(c, x, G + 17, z, x, G + 18, z, POL)


def avenue(c, rng):
    """Lajes gastas entre meios-fios, com veio central de calcita."""
    for z in range(CZ + 30, 62):
        for x in range(CX - 5, CX + 6):
            e = abs(x - CX)
            if rng.random() < (.12 if e < 5 else .3) + max(0, z - 52) * .05:
                continue
            k.put(c, x, G, z, CAL if e == 0 and z % 3 else POL if e == 5 else rng.choice((TILE, TILE, CRK, PTUFF, TUFF)))
            if e == 5 and z % 5 == 0:
                k.put(c, x, G + 1, z, CHIS)


def clear_paths(c):
    """Sedimento fora da escadaria e das portas."""
    for x in range(CX - 3, CX + 4):
        for z in range(CZ + 17, 62):
            for v in range(G + 1, G + 4):
                q = k.get(c, x, v, z)
                if q in ("minecraft:gravel", "minecraft:sand", "minecraft:clay"):
                    c.blocks[(x, v, z)] = (WATER, (), None)


def worn(c, rng):
    """Musgo de rachadura: troca parte da pedra por versão trincada. Só fora da câmara."""
    for p, v in list(c.blocks.items()):
        if p[1] > G and v[0] in (TILE, TUFF) and noise(12, p[0] + p[1], p[2], 3) > .66 and rng.random() < .35:
            c.blocks[p] = (CRK if v[0] == TILE else "minecraft:tuff", (), None)


# ----------------------------------------------------------------------------- expedição

def habitat(c, m, z1):
    """Abrigo cilíndrico de 17 por 9 em patins, com vigias, eclusa ao sul, beliches, bancada e suporte de vida."""
    z2, cy, y = z1 + 16, G + 5, G + 3
    pred = lambda x, v, z: (x - m) ** 2 + (v - cy) ** 2 <= (4.4 if z1 < z < z2 else 3.5) ** 2 and z1 <= z <= z2

    def plate(x, v, z):
        i = z - z1
        if i % 5 == 0:
            return ORNG
        return "minecraft:light_blue_stained_glass" if abs(x - m) == 4 and v in (cy, cy + 1) and i % 5 in (2, 3) and z < z2 - 4 else STEEL if v < cy - 2 else WHITE
    core = skin(c, (m - 5, G, z1, m + 5, G + 10, z2), pred, plate)
    below(c, core, y - 1, STEEL)
    level(c, core, y - 1, "minecraft:light_gray_concrete")
    for z in (z1 + 3, z1 + 13):
        for s in (-1, 1):
            k.fill(c, m + s * 3, G, z, m + s * 3, G + 2, z, STEEL)
    for s in (-1, 1):
        k.fill(c, m + s * 3, G, z1 + 1, m + s * 3, G, z2 - 1, "minecraft:gray_concrete")
    for z in (z2 - 4, z2):  # duas portas
        for x in range(m - 4, m + 5):
            for v in range(y - 1, cy + 5):
                if pred(x, v, z):
                    k.put(c, x, v, z, STEEL if z != z2 else ORNG)
        k.door(c, m, y, z, "mcwdoors:metal_reinforced_door", "north")
    for i in range(2):  # degraus externos
        k.fill(c, m - 1, G + 1, z2 + 1 + i, m + 1, G + 2 - i, z2 + 1 + i, STEEL)
    k.fill(c, m - 1, G, z2 + 1, m + 1, G, z2 + 5, GRATE)
    # Interior: bancada norte, beliches a oeste, suporte de vida a leste
    for x in (m - 1, m, m + 1):
        k.put(c, x, y, z1 + 1, "minecraft:smooth_quartz")
    eq(c, m, y + 1, z1 + 1, RF + "computer", facing="south")
    eq(c, m - 1, y + 1, z1 + 1, "create_submarine:sonar", face="floor", facing="south")
    k.put(c, m + 1, y + 1, z1 + 1, "supplementaries:jar")
    k.put(c, m, y, z1 + 2, S(RF + "spruce_chair", facing="north", tucked=False))
    for z in (z1 + 4, z1 + 8):
        for part, e in (("foot", 0), ("head", 1)):
            k.put(c, m - 3, y, z + e, S("minecraft:light_blue_bed", facing="south", part=part, occupied=False))
        k.put(c, m - 3, y, z + 2, BARREL)
    eq(c, m + 3, y, z1 + 4, "pneumaticcraft:air_compressor", facing="west")
    eq(c, m + 3, y, z1 + 5, "create_submarine:iron_pressurizer")
    eq(c, m + 3, y, z1 + 6, "mekanism:basic_fluid_tank")
    eq(c, m + 3, y, z1 + 8, RF + "light_stove", facing="west")
    eq(c, m + 3, y, z1 + 9, RF + "light_freezer", facing="west")
    chest(c, m + 3, y, z1 + 11, SLUG, "west")
    for z in range(z1 + 4, z1 + 12):
        k.put(c, m, y, z, "minecraft:cyan_carpet" if z % 3 else "minecraft:white_carpet")
    for z in (z1 + 3, z1 + 8, z2 - 2):
        k.put(c, m, cy + 3, z, LANT)
    k.put(c, m + 2, y, z2 - 2, BARREL)
    k.fill(c, m, cy + 5, z1 + 8, m, cy + 8, z1 + 8, S("immersiveengineering:steel_post"))
    k.put(c, m, cy + 9, z1 + 8, LANT)


def camp(c, rng):
    """Mastros de luz, malha de levantamento, tripé içando um tambor, paletes e cabo até a escadaria."""
    for x, z in ((20, 40), (43, 36), (20, 54), (44, 22)):
        k.put(c, x, G, z, "minecraft:gray_concrete")
        k.fill(c, x, G + 1, z, x, G + 5, z, S("immersiveengineering:steel_post"))
        k.put(c, x, G + 6, z, YELLOW)
        for e in (-1, 1):
            k.put(c, x, G + 6, z + e, LANT)
    for x in range(12, 22, 3):  # malha de estacas ao norte do abrigo
        for z in range(16, 29, 3):
            k.put(c, x, G, z, "minecraft:clay")
            k.put(c, x, G + 1, z, S("minecraft:iron_bars"))
    for x in range(13, 21):
        for z in range(17, 28):
            if x % 3 and z % 3 != 1:
                k.put(c, x, G, z, rng.choice(("minecraft:suspicious_gravel", "minecraft:gravel", "minecraft:clay", TUFF, CRK)) if (x, z) != (16, 21) else "minecraft:gravel")
    # Tripé
    tx, tz = 16, 21
    for a, e in ((-3, -3), (4, 0), (-3, 3)):
        line(c, (tx + a, G + 1, tz + e), (tx, G + 8, tz), YELLOW)
    eq(c, tx, G + 9, tz, "create:rope_pulley", axis="x")
    k.fill(c, tx, G + 4, tz, tx, G + 7, tz, S("minecraft:chain", axis="y", waterlogged=True))
    for a, e in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        k.put(c, tx + a, G + 3, tz + e, TUFF if a or e else CAL)
    # Paletes e tanques
    k.fill(c, 19, G + 1, 44, 21, G + 1, 47, k.slab("minecraft:spruce_slab"))
    for x, z, h in ((19, 44, 2), (20, 44, 1), (19, 45, 1), (21, 46, 2), (21, 47, 1)):
        for v in range(h):
            k.put(c, x, G + 2 + v, z, "hybrid_aquatic:oak_crate" if (x + v) % 2 else BARREL)
    eq(c, 20, G + 2, 46, "mekanism:basic_fluid_tank")
    for x in range(16, 28):  # cabo
        k.put(c, x, G + 1, 42, "factory_blocks:small_pipes", keep=True)


# ----------------------------------------------------------------------------- ferry encalhado

FER = "p19_sea_passenger_ferry"
GF, M, Z0, LEN = 7, 16, 10, 58  # nível do mar, eixo, proa no modelo e comprimento
CAR, PAX, CAB, BRG = 5, 10, 14, 18  # chapas dos conveses, contadas da quilha
BLUE, NAVY, SMOOTH, YELC = "minecraft:cyan_concrete", "minecraft:blue_concrete", "minecraft:smooth_stone", "minecraft:yellow_concrete"
FLOOT = {FER: table((3, [("bread", 3), ("glass_bottle", 3), ("paper", 3), ("cooked_cod", 2), ("light_blue_wool", 2)]), (1, [("compass", 2), ("map", 3), ("spyglass", 1), ("clock", 1)])),
         FER + "_crew": table((3, [("iron_ingot", 3), ("copper_ingot", 3), ("coal", 4), ("create:andesite_alloy", 3)]), (1, [("bucket", 3), ("create:wrench", 1), ("lead", 2), ("create:brass_ingot", 1)]))}


@natural(FER, title="Ferry encalhado", category="Costa", function="ferry de passageiros e carros adernado na praia", era=4,
         organization="Ascension Industries", biomes=["minecraft:beach", "minecraft:stony_shore", "biomesoplenty:dune_beach", "biomesoplenty:gravel_beach", "regions_unexplored:gravel_beach", "minecraft:snowy_beach"],
         placement=place("coast", GF, 64, 1, 40), loot=FLOOT, validation="visual",
         manual=["Suba pela rampa da proa até o convés de carros.", "A escada do bloco central leva ao salão. Cabines e ponte ficam nos dois andares de cima.",
                 "A casa de máquinas está alagada. Desça pela escada de mão atrás do bloco central.", "Os veículos são cenário feito de blocos."],
         recovery="Leve computadores, fogão, geladeira, tanques e bomba. Os motores são cenário.",
         floors=[("Casa de máquinas", GF - 3, GF, GF - 1), ("Convés de carros", GF + 1, GF + 5, GF + 3), ("Salão", GF + 6, GF + 9, GF + 8),
                 ("Cabines", GF + 10, GF + 13, GF + 12), ("Ponte", GF + 14, GF + 19, GF + 16)])
def passenger_ferry():
    """Casco com proa lançada e visor erguido, três conveses brancos em degraus, adernado para boreste sobre a areia."""
    rng = random.Random(2077)
    s = canvas(33, 34, 72)
    ferry_hull(s)
    car_deck(s, rng)
    engine_room(s)
    saloon(s, rng)
    cabin_deck(s, rng)
    bridge_deck(s)
    c = canvas(33, 40, 72)
    bank(c, GF, lambda x, z: z / 27 + max(0, abs(x - 15) - 11) / 30, 2078, grass=.12, grass_top="minecraft:sand")
    shear(s, c, dy=GF - 4, roll=.25, cx=M, skip=())
    ramp(c)
    for p, v in list(c.blocks.items()):  # mar dentro do casco furado
        if v[0] == AIR and p[1] <= GF and p[2] >= Z0 + 4:
            c.blocks[p] = (WATER, (), None)
    scars(c, rng)
    rehang(c)
    k.finish(c)
    soak(c, GF)
    c.finished = True
    return c


def ferry_hull(s):
    """Casca do casco, chapas dos conveses de carros e passageiros e visor de proa levantado."""
    h = Hull(LEN, 15, PAX, rake=5, bow=17, stern=7, counter=3, bilge=.4, fine=.62, square=.8)
    pred = h.pred(M, 0, Z0)
    core = skin(s, (0, 0, 0, 32, PAX, 71), pred, lambda x, y, z: "minecraft:red_terracotta" if y < 4 else NAVY if y < 7 else YELC if y == 7 else WHITE)
    s.core = core
    level(s, core, 1, "minecraft:gray_concrete")
    level(s, core, CAR, lambda x, z: YELC if abs(x - M) in (2, 6) and z % 4 else "minecraft:white_concrete" if (z - Z0) % 12 == 0 and abs(x - M) > 2 else "minecraft:gray_concrete")
    for x in range(M - 8, M + 9):
        for z in range(Z0, Z0 + LEN):
            if pred(x, PAX, z):
                rim = not all(pred(x + a, PAX, z + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                k.put(s, x, PAX, z, "minecraft:green_terracotta" if not rim else WHITE)
                if rim and z > Z0 + 6:
                    k.put(s, x, PAX + 1, z, RAIL)
    # Boca da proa e visor: a ponta do casco sobe inteira, presa por dois braços
    lift = [(x, y, z) for (x, y, z) in s.blocks if y > CAR and z < Z0 + 7 and (x, y, z) not in core and y <= PAX]
    for x, y, z in lift:
        name = s.blocks[(x, y, z)][0]
        k.put(s, x, y + 6, z + 2, name if "terracotta" not in name else WHITE)
    for x in range(M - 3, M + 4):
        for z in range(Z0, Z0 + 9):
            for y in range(CAR + 1, PAX):
                if (x, y, z) in s.blocks and abs(x - M) <= 3:
                    k.put(s, x, y, z, AIR)
    for sx in (-1, 1):
        line(s, (M + sx * 3, PAX + 1, Z0 + 10), (M + sx * 2, PAX + 4, Z0 + 7), YELLOW)


def car(s, x, z, color, flip=1, van=False):
    """Carro de três por seis com pneus, vidros e faróis; o furgão tem baú alto."""
    y = CAR + 1
    for i in range(6 + van):
        for a in (-1, 0, 1):
            tyre = a and i in (1, 4 + van)
            k.put(s, x + a, y, z + i * flip, "minecraft:black_concrete" if tyre else color)
            if van and i > 1:
                k.fill(s, x + a, y + 1, z + i * flip, x + a, y + 2, z + i * flip, WHITE)
            elif i in ((1,) if van else (2, 3)):
                k.put(s, x + a, y + 1, z + i * flip, color if i == 3 and not a else "minecraft:light_blue_stained_glass")
            elif not van and i in (1, 4):
                k.put(s, x + a, y + 1, z + i * flip, k.slab("minecraft:smooth_stone_slab"))
    for a in (-1, 1):
        k.put(s, x + a, y, z, "minecraft:pearlescent_froglight" if a > 0 else "minecraft:white_stained_glass")


def car_deck(s, rng):
    """Duas faixas de veículos e bloco central com escada, casa do contramestre e acesso às máquinas."""
    y, z1 = CAR + 1, Z0 + 28
    for z in range(z1, z1 + 14):
        for x in range(M - 2, M + 3):
            rim = abs(x - M) == 2 or z in (z1, z1 + 13)
            k.fill(s, x, y, z, x, PAX - 1, z, (WHITE if z % 3 else YELLOW) if rim else AIR)
    k.door(s, M, y, z1, "mcwdoors:metal_reinforced_door", "south")
    k.door(s, M, y, z1 + 13, "mcwdoors:metal_reinforced_door", "north")
    flight(s, M - 1, y, z1 + 2, "south", 5, "minecraft:deepslate_tile_stairs", support=STEEL)
    for z in range(z1 + 3, z1 + 8):
        k.put(s, M - 1, PAX, z, AIR)
    k.fill(s, M - 1, PAX + 1, z1 + 1, M - 1, PAX + 3, z1 + 7, AIR)
    k.fill(s, M + 1, 1, z1 + 11, M + 1, CAR, z1 + 11, STEEL)  # escotilha das máquinas
    ladder(s, M + 1, 2, CAR + 1, z1 + 10, "north")
    chest(s, M + 1, y, z1 + 3, FER + "_crew", "west")
    eq(s, M + 1, y, z1 + 5, "minecraft:smithing_table")
    k.put(s, M + 1, y, z1 + 7, BARREL)
    for z in (z1 + 4, z1 + 9):
        k.put(s, M, PAX - 1, z, k.lantern(True))
    car(s, M - 4, Z0 + 18, "minecraft:red_concrete")
    car(s, M + 4, Z0 + 22, "minecraft:light_blue_concrete")
    car(s, M + 4, Z0 + 33, ORNG, van=True)
    for x, z in ((M - 5, Z0 + 36), (M - 4, Z0 + 36), (M - 5, Z0 + 38), (M - 5, Z0 + 46)):
        k.put(s, x, y, z, "hybrid_aquatic:oak_crate" if x % 2 else BARREL)
    for z in range(Z0 + 14, Z0 + 54, 8):
        for sx in (-4, 4):
            k.put(s, M + sx, PAX - 1, z, lamp("down"))


def engine_room(s):
    """Dois motores compridos com volantes, tubulação, bomba e quadro. Tudo alagado depois do adernamento."""
    for sx in (-1, 1):
        x = M + sx * 3
        k.fill(s, x - 1, 2, Z0 + 26, x + 1, 2, Z0 + 36, STEEL)
        k.fill(s, x, 3, Z0 + 27, x, 3, Z0 + 35, ORNG)
        for z in range(Z0 + 27, Z0 + 36, 2):
            k.put(s, x, 4, z, "factory_blocks:exhaust")
        k.fill(s, x, 2, Z0 + 37, x, 2, Z0 + 50, S("minecraft:polished_basalt", axis="z"))
    eq(s, M, 2, Z0 + 28, "mekanism:electric_pump", facing="north")
    eq(s, M, 2, Z0 + 44, "mekanism:basic_fluid_tank")
    eq(s, M, 3, Z0 + 44, "mekanism:basic_fluid_tank")
    for z in range(Z0 + 26, Z0 + 38):
        k.put(s, M, 4, z, "factory_blocks:small_pipes")
    for z in (Z0 + 24, Z0 + 46):
        k.put(s, M, 4, z, LANT)


def house_deck(s, z1, z2, half, plate, h, cut, band, step=4):
    y = plate + 1
    pred = house(s, M - half, z1, M + half, z2, y, h, WHITE, band=band, glass="minecraft:light_blue_stained_glass", cut=cut, cut_back=1, deck=WHITE, step=step, win=(1,) if h == 3 else (1, 2))
    return pred, y


def saloon(s, rng):
    """Salão: poltronas em fileiras voltadas para a proa, lanchonete, banheiros e varanda de popa."""
    z1, z2 = Z0 + 13, Z0 + 47
    pred, y = house_deck(s, z1, z2, 6, PAX, 3, 4, BLUE)
    for x in range(M - 6, M + 7):
        for z in range(z1, z2 + 1):
            if pred(x, y, z) and s.blocks.get((x, PAX, z), ("",))[0] not in (AIR, ""):
                k.put(s, x, PAX, z, "minecraft:light_gray_concrete" if abs(x - M) == 1 or x == M else "minecraft:cyan_terracotta")
    for z in range(z1 + 5, z1 + 14, 3):
        for sx in (-1, 1):
            for i in (2, 3, 4, 5):
                k.put(s, M + sx * i, y, z, S("another_furniture:cyan_sofa", facing="south", type="single"))
    for sx in (-1, 1):  # portas laterais e de popa
        k.door(s, M + sx * 6, y, z1 + 20, "mcwdoors:metal_windowed_door", "west" if sx > 0 else "east")
    k.door(s, M, y, z2, "mcwdoors:metal_windowed_door", "north")
    for z in range(Z0 + 29, Z0 + 38):  # guarda-corpo do vão da escada
        if z > Z0 + 30:
            k.put(s, M, y, z, RAIL) if z < Z0 + 35 else None
            k.put(s, M - 2, y, z, RAIL)
    # Lanchonete a boreste e mesas a bombordo
    for z in range(Z0 + 35, Z0 + 42):
        k.put(s, M + 3, y, z, "minecraft:smooth_quartz" if z % 3 else BLUE)
    for z, b_ in ((Z0 + 36, RF + "light_fridge"), (Z0 + 38, RF + "light_stove"), (Z0 + 39, RF + "light_freezer")):
        eq(s, M + 5, y, z, b_, facing="west")
    k.put(s, M + 3, y + 1, Z0 + 37, "supplementaries:jar")
    k.put(s, M + 3, y + 1, Z0 + 40, "minecraft:cake")
    for z in (Z0 + 37, Z0 + 41):
        k.put(s, M - 4, y, z, S(RF + "oak_table", north=False, south=False, east=False, west=False))
        for e, f in ((-1, "south"), (1, "north")):
            k.put(s, M - 4, y, z + e, S(RF + "oak_chair", facing=f, tucked=False))
    chest(s, M - 5, y, z2 - 1, FER, "east")
    for z in range(z1 + 4, z2 - 1, 6):
        for sx in (-3, 3):
            k.put(s, M + sx, y + 2, z, lamp("down"))
    # Escada para as cabines, na meia-nau
    flight(s, M + 1, y, Z0 + 33, "north", 4, "minecraft:smooth_quartz_stairs", support=WHITE)
    for z in range(Z0 + 31, Z0 + 34):
        k.put(s, M + 1, CAB, z, AIR)
    for sx in (-4, 0, 4):  # bancos da varanda
        for z in (z2 + 3,):
            k.put(s, M + sx, y, z, S("another_furniture:oak_bench", facing="south", back=True, horizontal_1="single", horizontal_2="single", waterlogged=False))


def cabin_deck(s, rng):
    """Corredor central com seis cabines, refeitório da tripulação à frente e botes laranja nos bordos."""
    z1, z2 = Z0 + 16, Z0 + 43
    pred, y = house_deck(s, z1, z2, 5, CAB, 3, 3, NAVY)
    hole = {(M + 1, z) for z in range(Z0 + 30, Z0 + 34)}
    for x in range(M - 7, M + 8):  # passadiço externo e piso
        for z in range(z1 - 1, z2 + 6):
            if (x, z) not in hole:
                k.put(s, x, CAB, z, "minecraft:birch_planks" if pred(x, y, z) else WHITE if abs(x - M) == 7 or z == z2 + 5 else "minecraft:green_terracotta", keep=abs(x - M) > 6)
            if abs(x - M) == 7 or z == z2 + 5:
                k.put(s, x, y, z, RAIL)
    for z in range(z1 - 1, z2 + 6, 7):
        for sx in (-7, 7):
            k.fill(s, M + sx, PAX + 1, z, M + sx, CAB - 1, z, S("immersiveengineering:steel_post"))
    walls = (Z0 + 26, Z0 + 32, Z0 + 37)
    for sx in (-1, 1):
        for z in walls:
            for i in range(2, 5):
                k.fill(s, M + sx * i, y, z, M + sx * i, y + 2, z, WHITE)
        k.fill(s, M + sx * 2, y, walls[0], M + sx * 2, y + 2, z2 - 1, WHITE)
        for n, z in enumerate((Z0 + 28, Z0 + 34, Z0 + 39)):
            k.door(s, M + sx * 2, y, z, "mcwdoors:oak_modern_door" if "mcwdoors:oak_modern_door" in states() else "minecraft:oak_door", "west" if sx > 0 else "east")
            a = z + (1 if n else 0)
            for part, e in (("foot", 0), ("head", 1)):
                k.put(s, M + sx * 4, y, a + e, S("minecraft:light_blue_bed" if n % 2 else "minecraft:white_bed", facing="south", part=part, occupied=False))
            k.put(s, M + sx * 4, y, a - 1, S(RF + "oak_drawer", facing="west" if sx > 0 else "east", open=False))
            k.put(s, M + sx * 3, y + 2, z, k.lantern(True))
    # Refeitório à frente, com escada para a ponte
    for sx in (-3, 3):
        k.put(s, M + sx, y, z1 + 5, S(RF + "oak_table", north=False, south=False, east=False, west=False))
        for e, f in ((-1, "south"), (1, "north")):
            k.put(s, M + sx, y, z1 + 5 + e, S(RF + "oak_chair", facing=f, tucked=False))
    k.put(s, M - 4, y, z1 + 8, "minecraft:bookshelf")
    k.put(s, M + 4, y, z1 + 8, BARREL)
    flight(s, M, y, z1 + 8, "north", 4, "minecraft:smooth_quartz_stairs", support=WHITE)
    k.door(s, M, y, z2, "mcwdoors:metal_windowed_door", "north")
    for sx in (-1, 1):  # botes em turcos
        x = M + sx * 7
        for z in range(Z0 + 27, Z0 + 35):
            tip = z in (Z0 + 27, Z0 + 34)
            for a in (0, 1):
                if not (tip and a):
                    k.put(s, x + sx * a, y + 1, z, ORNG)
                    k.put(s, x + sx * a, y + 2, z, WHITE if not tip else ORNG)
        for z in (Z0 + 28, Z0 + 33):
            k.fill(s, x - sx, y, z, x - sx, y + 3, z, S("immersiveengineering:steel_post"))
            k.fill(s, x, y + 3, z, x, y + 3, z, YELLOW)


def bridge_deck(s):
    """Ponte com asas, consoles, mesa de cartas, mastro de radar e chaminé inclinada."""
    z1, z2 = Z0 + 17, Z0 + 28
    pred, y = house_deck(s, z1, z2, 5, BRG, 4, 3, NAVY, step=3)
    for x in range(M - 5, M + 6):
        for z in range(z1, z2 + 1):
            if pred(x, y, z):
                k.put(s, x, BRG, z, SMOOTH)
    for z in range(z1 + 5, z1 + 8):  # vão da escada
        k.put(s, M, BRG, z, AIR)
    for x in range(M - 7, M + 8):  # asas do passadiço
        for z in range(z1 + 3, z1 + 6):
            if abs(x - M) > 5:
                k.put(s, x, BRG, z, WHITE)
                if abs(x - M) == 7 or z != z1 + 4:
                    k.put(s, x, y, z, RAIL)
    for sx in (-1, 1):
        k.door(s, M + sx * 5, y, z1 + 4, "mcwdoors:metal_windowed_door", "west" if sx > 0 else "east")
    for i, x in enumerate(range(M - 2, M + 3)):
        k.put(s, x, y, z1 + 1, "factory_blocks:metalbox" if i % 2 else "factory_blocks:pgcircuit")
    eq(s, M - 1, y + 1, z1 + 1, RF + "computer", facing="south")
    eq(s, M + 1, y + 1, z1 + 1, "create_submarine:sonar", face="floor", facing="south")
    eq(s, M + 3, y, z1 + 8, "minecraft:cartography_table")
    eq(s, M - 3, y, z1 + 8, "minecraft:lectern", facing="north", has_book=False)
    k.put(s, M + 3, y, z1 + 9, "minecraft:bookshelf")
    for z in range(z1 + 4, z1 + 8):
        for sx in (-1, 1):
            k.put(s, M + sx, y, z, RAIL)
    k.put(s, M, BRG, z1 + 4, k.stair("minecraft:smooth_quartz_stairs", "north"))
    k.door(s, M, y, z2, "mcwdoors:metal_windowed_door", "north")
    k.put(s, M - 2, y + 3, z1 + 6, k.lantern(True))
    k.put(s, M + 2, y + 3, z1 + 6, k.lantern(True))
    radar(s, M, y + 5, z1 + 7, 5)
    for v in range(BRG, BRG + 9):  # chaminé
        for x in range(M - 3, M + 4):
            for z in range(Z0 + 33, Z0 + 44):
                q = math.hypot((x - M) / 2.6, (z - (Z0 + 37 + (v - BRG) / 4)) / 3.6)
                if q <= 1.05:
                    k.put(s, x, v, z, "minecraft:black_concrete" if v > BRG + 6 else YELC if v in (BRG + 3, BRG + 4) else BLUE)


def ramp(c):
    """Rampa de proa abaixada até a areia, com vigas laterais, e trilha de pneus na praia."""
    y = GF - 4 + CAR
    for z in range(0, Z0 + 6):
        for x in range(M - 2, M + 3):
            v = y if z >= Z0 - 4 else y - 1
            if z >= Z0 - 7:
                k.put(c, x, v, z, YELLOW if abs(x - M) == 2 else GRATE if z % 2 else STEEL)
                k.fill(c, x, GF - 3, z, x, v - 1, z, "minecraft:sandstone")
                k.fill(c, x, v + 1, z, x, v + 4, z, AIR)
            elif abs(x - M) == 1 and k.get(c, x, GF + 1, z) != AIR:
                k.put(c, x, GF + 1, z, "minecraft:coarse_dirt")
    k.fill(c, M - 2, y, Z0 - 5, M + 2, y, Z0 - 5, k.slab("minecraft:smooth_stone_slab"))
    k.fill(c, M - 2, y - 1, Z0 - 5, M + 2, y - 1, Z0 - 5, STEEL)


def scars(c, rng):
    """Ferrugem em escorridos, rombo na alheta e areia acumulada no costado de bombordo."""
    rust = {WHITE: "minecraft:white_terracotta", NAVY: "minecraft:brown_terracotta", BLUE: "minecraft:cyan_terracotta", "minecraft:red_terracotta": "minecraft:orange_terracotta"}
    for p, v in list(c.blocks.items()):
        if v[0] in rust and noise(21, p[0] * 2 + p[2], p[1] / 3, 2.4) > (.7 if p[1] > GF + 7 else .58):
            c.blocks[p] = (rust[v[0]], (), None)
    for z in range(Z0 + 44, Z0 + 49):
        for x in range(M, M + 9):
            for y in range(GF - 1, GF + 1):
                if c.blocks.get((x, y, z), ("",))[0] in rust.values() or c.blocks.get((x, y, z), ("",))[0] in rust:
                    if noise(5, y * 3, z, 2) > .35 and x > M + 3:
                        c.blocks[(x, y, z)] = (WATER, (), None)
