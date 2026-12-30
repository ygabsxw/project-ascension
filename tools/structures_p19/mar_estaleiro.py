"""Estaleiro costeiro parado: carreira em rampa, navio com cavernas à mostra, pórtico, galpão de chapas e sala de risco."""
from structures_p19.mar_comum import *

SLUG = "p19_sea_shipyard"
G = 7                    # nível da água
Y = G + 3                # camada do piso do pátio
CX = 37                  # eixo da carreira
CORR = "jurassicreborn:corrugated_steel"
CONC = "immersiveengineering:concrete"
SCAF = "immersiveengineering:steel_scaffolding_standard"
POSTE = S("immersiveengineering:steel_post")
BRICK = "minecraft:bricks"
WOOD = "minecraft:spruce_planks"
PRIMER = "minecraft:red_terracotta"
GRAY = "minecraft:light_gray_concrete"
LOGZ = S("minecraft:stripped_spruce_log", axis="z")
LOGX = S("minecraft:stripped_spruce_log", axis="x")
LOGY = S("minecraft:stripped_spruce_log", axis="y")
LOOT = {
    SLUG: table((3, [("iron_ingot", 4), ("copper_ingot", 3), ("coal", 3), ("create:andesite_alloy", 3), ("spruce_planks", 2)]),
                (1, [("create:brass_ingot", 2), ("create:cogwheel", 2), ("redstone", 3), ("iron_pickaxe", 1)])),
    SLUG + "_office": table((2, [("paper", 4), ("map", 2), ("bread", 3), ("ink_sac", 2)]),
                            (1, [("compass", 2), ("spyglass", 1), ("create:precision_mechanism", 1), ("name_tag", 1)]))}
L, U0 = 44, 14           # comprimento do casco e z da popa no modelo final
H = Hull(L, 17, 10, rake=6, bow=18, stern=9, counter=4, bilge=.32, fine=.66, square=.72, sheer=3)


def ramp(z):
    """Topo da laje da carreira: sobe um bloco a cada 15 na terra e mergulha depois do cais."""
    return max(1, G - round((U0 - z) / 4)) if z < U0 else min(Y, G + round((z - U0) / 15))


@natural(SLUG, title="Estaleiro da carreira única", category="indústria naval", function="construção de cascos de aço em carreira", era=4,
         biomes=["minecraft:stony_shore", "minecraft:beach", "biomesoplenty:gravel_beach", "regions_unexplored:gravel_beach", "minecraft:snowy_beach"],
         manual=["O casco está pronto da popa à meia-nau. Na proa só há quilha e cavernas: entre por ali, pela prancha do lado oeste.",
                 "A torre de andaime a oeste leva ao convés. Dentro do casco há uma escada do fundo ao convés.",
                 "O bloco de proa está pendurado no pórtico. A cabine do operador fica no alto da perna oeste, com escada de marinheiro.",
                 "O galpão a leste corta e curva chapas. A sala de risco fica no andar de cima do prédio de tijolos."],
         recovery="Leve laminadora, serras, prensa, furadeiras, motores, tanques e guinchos com a chave do Create. O casco é chapa e concreto comuns: sai com picareta.",
         floors=[("Pátio, galpão e fundo do casco", 10, 17, 14), ("Sala de risco", 15, 19, 18), ("Convés", 20, 26, 22), ("Cabine do pórtico", 35, 40, 38)],
         placement=place("coast", G, 64, 3, 50), loot=LOOT, validation="visual")
def shipyard():
    """Pátio de concreto cortado por uma carreira que desce para o mar, com o pórtico por cima de tudo."""
    rng = random.Random(1907)
    c = canvas(82, 50, 78)
    land = bank(c, G, lambda x, z: 9 if z < 18 else .34 + .62 * max((abs(x - 40.5) - 35) / 6, (z - 66) / 12, 0), 71, grass=.4, rise=3)
    yard(c, land, rng)
    slip(c)
    s = ship(rng)
    shear(s, c, dx=CX - 12, dy=G + 2, dz=U0 - 2, pitch=1 / 15, skip=())
    shores(c)
    staging(c)
    gantry(c)
    shed(c, 58, 24, 78, 55, rng)
    loft(c, 2, 28, 14, 51, rng)
    stock(c, rng)
    ragged(c, Y, 78, "sew", 5)
    for (x, y, z) in list(c.blocks):  # miolo do aterro que ninguém vê
        if y < G - 3 and 24 < z < 66 and 5 < x < 76:
            del c.blocks[(x, y, z)]
    for (x, z), h in land.items():
        if k.get(c, x, h, z) == "minecraft:grass_block" and k.is_air(c, x, h + 1, z) and rng.random() < .4:
            k.put(c, x, h + 1, z, rng.choice(["minecraft:short_grass", "minecraft:short_grass", "minecraft:fern", "minecraft:dead_bush"]) if (x + z) % 7 else "minecraft:short_grass")
    k.weather(c, rng, .3, box=(0, G + 1, 0, 81, 49, 77), vegetation=False, roof_holes=False, glass_loss=.05, debris=False, lights_off=1)
    rehang(c)
    k.finish(c)
    soak(c, G)
    c.finished = True
    return c


def yard(c, land, rng):
    """Piso de concreto gasto, muro de cais com defensas, trilhos do pórtico e cabeços."""
    for (x, z), h in land.items():
        if h < Y or not (3 <= x <= 78 and 18 <= z <= 68):
            continue
        n = noise(12, x, z, 4)
        k.put(c, x, Y, z, CONC if n < .42 else "minecraft:light_gray_concrete_powder" if n > .86 else "minecraft:gravel" if n > .72 else "minecraft:smooth_stone" if (x // 5 + z // 5) % 2 else "minecraft:andesite")
    for x in range(1, 81):
        for z in (18, 19, 20):
            if (x, z) not in land:
                continue
            k.fill(c, x, 1, z, x, Y - 1, z, STEEL if z == 18 and x % 3 else CONC)
            k.put(c, x, Y, z, YELLOW if z == 18 and x % 4 < 2 else CONC)
            if z == 18 and x % 9 == 4:
                k.fill(c, x, G - 1, 17, x, Y - 1, 17, "minecraft:black_concrete")
                k.put(c, x, Y + 1, 19, S("minecraft:polished_blackstone_wall"))
    for x in (CX - 18, CX + 18):
        for z in range(21, 67):
            k.put(c, x, Y, z, "minecraft:polished_deepslate")
            k.put(c, x, Y + 1, z, S("minecraft:rail", shape="north_south", waterlogged=False))
            k.protect(c, (x, Y + 1, z), (x, Y + 2, z))
    for x, z in ((18, 24), (56, 62), (17, 64)):  # torres de luz
        k.fill(c, x, Y + 1, z, x, Y + 9, z, POSTE)
        for a in (-1, 0, 1):
            k.put(c, x + a, Y + 10, z, YELLOW)
            k.put(c, x + a, Y + 9, z + 1, lamp("south", "yellow")) if a else None


def slip(c):
    """Vala da carreira: laje inclinada, muros de arrimo, duas vigas de lançamento e blocos de quilha."""
    for z in range(0, 62):
        r = ramp(z)
        for x in range(CX - 10, CX + 11):
            wall = abs(x - CX) == 10
            if z < 18:
                if wall and z > 8:
                    k.fill(c, x, 0, z, x, G if z < 14 else G + 1, z, CONC)
                    continue
                k.fill(c, x, max(0, r - 2), z, x, r, z, CONC)
                if z >= U0:
                    k.fill(c, x, r + 1, z, x, c.sy - 1, z, AIR)
                continue
            k.fill(c, x, 1, z, x, r, z, CONC)
            if not wall:
                k.fill(c, x, r + 1, z, x, c.sy - 1, z, AIR)
                k.put(c, x, r, z, CONC if noise(3, x, z, 3) < .7 else "minecraft:gravel")
            else:
                k.put(c, x, Y, z, YELLOW if z % 4 < 2 and r < Y else "minecraft:smooth_stone")
        if r < Y and z > 20:
            for x in (CX - 10, CX + 10):
                k.put(c, x, Y + 1, z, RAIL)
        for x in (CX - 5, CX + 5):  # vigas ensebadas
            k.put(c, x, r, z, LOGZ)
    for z in range(22, 25):  # abertura para a escada da vala
        k.put(c, CX - 10, Y + 1, z, AIR)
    flight(c, CX - 7, ramp(24) + 1, 23, "west", 3, "minecraft:stone_brick_stairs", 2, support=CONC)


def ship(rng):
    """Casco em eixo próprio, popa em z=2: chapeado até a meia-nau, cavernas e longarinas dali à proa."""
    s = canvas(25, 26, L + 4)
    cx = 12
    f = H.pred(cx, 0, 0)
    pred = lambda x, y, z: f(x, y, L + 1 - z)

    def plate(x, y, z):
        u = L + 1 - z
        limit = -1 if u < 16 else (u - 16) * 1.1 + 2.5 * noise(4, z, y, 2)
        if y == H.top(u) and pred(x, y - 1, z) and abs(x - cx) < H.half(u, y) - .9:
            if u > 21 or u > 18 and x > cx:
                return "minecraft:brown_terracotta" if noise(9, x, z, 5) > .55 else PRIMER
            return "create:industrial_iron_block" if u % 3 == 0 and u > 9 else None
        if y > limit:
            if y == 0 or abs(x - cx) < 1 and u < 10 and y < 9:
                return "minecraft:polished_deepslate"
            if u % 3 == 0:
                return "create:industrial_iron_block"
            return SCAF if y in (3, 7) and u > 5 else None
        if y in (0, 1):
            return PRIMER
        if u % 7 == 0 and y > 2:
            return "minecraft:gray_concrete"
        q = noise(31, u // 7 * 9, y // 3 * 7 + (x > cx) * 50, 1)
        return PRIMER if y < 5 or q > .72 else "immersiveengineering:sheetmetal_iron" if q > .5 else GRAY
    core = skin(s, (0, 0, 0, 24, 14, L + 3), pred, plate, AIR)
    for x, y, z in core:
        u = L + 1 - z
        if y == 3 and u > 9:
            k.put(s, x, 3, z, GRATE if abs(x - cx) < 2 else "minecraft:smooth_stone" if u > 15 else WOOD)
        elif y < 3 and u % 3 == 0:
            k.put(s, x, y, z, "create:industrial_iron_block")
        elif y > 3 and (u in (24, 34)):
            k.put(s, x, y, z, GRAY if y != 6 else PRIMER)
        elif y > 3 and u % 3 == 0 and u > 15 and ((x - 1, y, z) not in core or (x + 1, y, z) not in core):
            k.put(s, x, y, z, SCAF)
    for u in (24, 34):
        z = L + 1 - u
        k.fill(s, cx - 1, 4, z, cx + 1, 6, z, AIR)
        for x in (cx - 2, cx + 2):
            k.fill(s, x, 4, z, x, 7, z, YELLOW)
        k.fill(s, cx - 1, 7, z, cx + 1, 7, z, YELLOW)
    # Escotilha de carga e escada do fundo ao convés
    for u in range(25, 33):
        for x in range(cx - 3, cx + 4):
            z = L + 1 - u
            rim = u in (25, 32) or abs(x - cx) == 3
            k.put(s, x, 10, z, GRAY if rim else AIR)
            if rim and not (u == 32 and x > cx):
                k.put(s, x, 11, z, STEEL)
    flight(s, cx + 1, 4, L + 1 - 26, "north", 7, "minecraft:stone_stairs", 2, support=SCAF)
    k.fill(s, cx + 1, 11, L + 1 - 33, cx + 2, 13, L + 1 - 32, AIR)
    # Praça de máquinas: bases, motores, eixo, geradores e tubulação
    ze = L + 1 - 37
    for x in (cx - 2, cx + 2):
        k.fill(s, x, 4, ze - 1, x, 4, ze + 1, "minecraft:polished_deepslate")
        for z in range(ze - 1, ze + 2):
            eq(s, x, 5, z, "createdieselgenerators:large_diesel_engine", facing="south", pipe=(z == ze))
    k.fill(s, cx, 4, 4, cx, 4, ze + 1, st("create:shaft", axis="z"))
    eqf(s, cx - 5, 4, ze + 1, "immersiveengineering:capacitor_mv")
    eqf(s, cx + 5, 4, ze + 1, "createaddition:alternator", "north")
    k.fill(s, cx - 5, 8, ze - 1, cx + 5, 8, ze - 1, "factory_blocks:large_pipes")
    # Porão: material de montagem
    for x, z, h, b_ in ((cx - 5, 17, 2, "minecraft:spruce_planks"), (cx - 5, 18, 1, STEEL), (cx - 4, 18, 1, STEEL), (cx + 5, 14, 2, BRICK), (cx - 6, 24, 2, STEEL), (cx - 5, 24, 1, "minecraft:copper_block")):
        k.fill(s, x, 4, z, x, 3 + h, z, b_)
    eqf(s, cx + 5, 4, 24, "create:item_vault")
    chest(s, cx - 5, 4, 15, SLUG, "east", barrel=True)
    # Superestrutura: primeiro andar chapeado, segundo só em esqueleto
    a, b_ = L + 1 - 41, L + 1 - 34
    for x in range(cx - 5, cx + 6):
        for z in range(a, b_ + 1):
            edge = x in (cx - 5, cx + 5) or z in (a, b_)
            corner = x in (cx - 5, cx + 5) and z == b_
            for y in range(11, 15):
                if edge and not corner:
                    glass = y == 12 and (x + z) % 3 and x not in (cx - 5, cx + 5)
                    k.put(s, x, y, z, AIR if glass or y == 12 and z in (a + 2, a + 4) else GRAY if y < 14 else PRIMER)
                elif not corner:
                    k.put(s, x, y, z, AIR)
            if not corner:
                k.put(s, x, 15, z, STEEL if noise(5, x, z, 3) < .75 else GRATE)
            if edge and (x in (cx - 5, cx, cx + 5) and z in (a, b_) or x in (cx - 5, cx + 5) and z == a + 3) and not corner:
                k.fill(s, x, 16, z, x, 19, z, "create:industrial_iron_block")
            if edge and not corner:
                k.put(s, x, 19, z, "create:industrial_iron_block")
    k.fill(s, cx - 1, 11, b_, cx + 1, 13, b_, AIR)
    k.fill(s, cx - 5, 16, a, cx - 1, 17, a, GRAY)
    k.fill(s, cx + 5, 16, a, cx + 5, 18, a + 2, PRIMER)
    ladder(s, cx + 4, 11, 15, a + 1, "south")
    k.put(s, cx + 4, 11, a, GRAY)
    k.put(s, cx - 3, 11, a + 1, S("minecraft:crafting_table"))
    k.put(s, cx - 4, 11, a + 1, "factory_blocks:metalbox")
    # Leme, tubo telescópico e hélice de quatro pás
    k.fill(s, cx, 0, 0, cx, 6, 1, PRIMER)
    k.fill(s, cx, 7, 1, cx, 8, 1, STEEL)
    k.put(s, cx, 3, 1, AIR)
    k.fill(s, cx, 3, 2, cx, 3, 4, STEEL)
    for d in (1, 2):
        for x, y in ((cx + d, 3), (cx - d, 3), (cx, 3 + d), (cx, 3 - d)):
            k.put(s, x, y, 3, "minecraft:waxed_cut_copper")
    # Borda-falsa provisória
    for z in range(3, L - 20):
        u = L + 1 - z
        w = H.half(u, 10)
        for x in range(25):
            if abs(x - cx) <= w < abs(x - cx) + 1 and k.is_air(s, x, 11, z):
                k.put(s, x, 11, z, S("minecraft:spruce_fence") if z % 4 else GRAY)
    prune(s, 8)
    return s


def shores(c):
    """Blocos de quilha sob o eixo e escoras de madeira até o bojo."""
    for z in range(U0 + 1, U0 + L - 4, 3):
        r = ramp(z)
        for x in range(CX - 1, CX + 2):
            k.put(c, x, r + 1, z, LOGX, keep=True)
        for sx in (-1, 1):
            for x, tall in ((CX + sx * 4, 5), (CX + sx * 7, 8)):
                top = next((y for y in range(r + 1, r + 2 + tall) if not k.is_air(c, x, y, z)), None)
                if top and top > r + 1:
                    k.fill(c, x, r + 1, z, x, top - 1, z, LOGY)
    for z, sx in ((21, -1), (21, 1), (33, 1), (45, 1)):  # escoras inclinadas contra o costado
        line(c, (CX + sx * 9, ramp(z) + 1, z), (CX + sx * 9, Y + 4, z), LOGY, keep=True)


def staging(c):
    """Torre de andaime com dois lances até o convés, prancha de entrada na proa e plataformas de pintura."""
    a = CX - 15
    for x, z in ((a, 28), (a, 37), (a + 5, 28), (a + 5, 37), (a, 33), (a + 5, 33)):
        k.fill(c, x, Y + 1, z, x, Y + 14, z, POSTE)
    flight(c, a + 1, Y + 1, 30, "south", 5, "minecraft:spruce_stairs", 1, support=None)
    flight(c, a + 2, Y + 1, 30, "south", 5, "minecraft:spruce_stairs", 1, support=None)
    walkway(c, a + 1, Y + 5, 35, a + 4, 36, WOOD)
    flight(c, a + 3, Y + 6, 34, "north", 5, "minecraft:spruce_stairs", 2)
    k.fill(c, a + 1, Y + 10, 28, a + 4, Y + 10, 29, WOOD)
    walkway(c, a + 5, Y + 10, 28, CX - 7, 29, WOOD, S("minecraft:spruce_fence"))
    for x in range(CX - 9, CX - 5):  # chegada: remove borda-falsa e guarda-corpo no vão
        for z in (28, 29):
            for y in range(Y + 11, Y + 14):
                k.put(c, x, y, z, AIR)
    for x in range(a + 1, a + 5):
        k.put(c, x, Y + 11, 27, S("minecraft:spruce_fence"), keep=True)
    for z in range(29, 38):
        for y in (Y + 6, Y + 11):
            if z % 2 == 0 and z > 31 and k.is_air(c, a, y, z):
                k.put(c, a, y, z, S("minecraft:spruce_fence"))
    for x in range(a, a + 6):
        k.put(c, x, Y + 14, 28, YELLOW)
        k.put(c, x, Y + 14, 37, YELLOW)
    for sx in (-1, 1):  # plataformas penduradas do costado
        for z in range(20, 45):
            if sx < 0 and 27 < z < 37:
                continue
            x = CX + sx * 9
            if z in (20, 26, 38, 44, 32):
                k.fill(c, x, ramp(z) + 1, z, x, Y + 8, z, POSTE)
            else:
                k.put(c, x, Y + 4, z, k.slab("minecraft:spruce_slab", "top"), keep=True)
                k.put(c, x, Y + 8, z, k.slab("minecraft:spruce_slab", "top"), keep=True) if z % 5 else None
    # Prancha da proa: do pátio ao fundo do casco por entre as cavernas
    z = U0 + L - 2 - 11
    top = next(y for y in range(Y + 8, Y, -1) if not k.is_air(c, CX, y, z) and k.is_air(c, CX, y + 1, z))
    n = max(1, top - Y)
    for w in (z, z + 1):
        for i in range(n):
            x = CX - 11 + i
            k.put(c, x, Y + 1 + i, w, k.stair("minecraft:spruce_stairs", "east"))
            for v in range(1, 4):
                k.put(c, x, Y + 1 + i + v, w, AIR)
        for x in range(CX - 11 + n, CX - 1):
            if k.get(c, x, top, w) != WOOD:
                k.put(c, x, top, w, WOOD)
            for v in range(1, 4):
                k.put(c, x, top + v, w, AIR)


def gantry(c):
    """Pórtico de duas vigas treliçadas sobre rodas, com cabine e o bloco de proa suspenso."""
    zc, top = 48, 40
    for sx in (-1, 1):
        x = CX + sx * 18
        k.fill(c, x, Y + 3, zc - 8, x, Y + 4, zc + 8, YELLOW)
        for z in (zc - 8, zc - 5, zc + 5, zc + 8):
            k.put(c, x, Y + 2, z, "minecraft:black_concrete")
            k.put(c, x + sx, Y + 2, z, st("create:cogwheel", axis="x"))
        for e in (-1, 1):
            line(c, (x, Y + 5, zc + e * 7), (x, top - 1, zc + e * 4), YELLOW)
            line(c, (x - sx, Y + 14, zc + e * 6), (x - sx, top - 1, zc + e * 4), SCAF)
        for y in (Y + 12, Y + 21):
            k.fill(c, x, y, zc - 5, x, y, zc + 5, YELLOW)
        line(c, (x, Y + 13, zc - 5), (x, Y + 20, zc + 5), SCAF, keep=True)
        eqf(c, x - sx, Y + 3, zc + 2, "create:rope_pulley")
        k.put(c, x - sx, Y + 3, zc + 1, "factory_blocks:metalbox")
        k.put(c, x - sx, Y + 4, zc + 1, "factory_blocks:circuit")
    for e in (-4, 4):
        truss(c, CX - 26, top, zc + e, CX + 25, zc + e, 4, YELLOW, SCAF)
        for x in range(CX - 26, CX + 26, 13):
            k.fill(c, x, top, zc + e, x, top + 4, zc + e, YELLOW)
    for x in range(CX - 26, CX + 27, 13):
        k.fill(c, x, top + 4, zc - 3, x, top + 4, zc + 3, YELLOW)
    walkway(c, CX - 25, top, zc + 5, CX + 24, zc + 5, GRATE)
    # Letreiro em blocos na viga norte
    for x in range(CX - 12, CX + 13):
        k.fill(c, x, top + 1, zc - 5, x, top + 3, zc - 5, "minecraft:white_concrete" if (x - CX) % 6 else PRIMER)
    # Carro do guincho
    tx = CX
    k.fill(c, tx - 2, top + 5, zc - 4, tx + 2, top + 5, zc + 4, STEEL)
    k.fill(c, tx - 1, top + 6, zc - 2, tx + 1, top + 7, zc + 2, "minecraft:orange_concrete")
    eq(c, tx - 2, top + 6, zc, "simulated:rope_winch", facing="east", axis_along_first=False)
    # Bloco de proa: a própria parte alta que falta no casco
    base = G + 2 + 3
    lift = 9
    f = H.pred(CX, 0, 0)
    pred = lambda x, y, z: 6 <= y - base - lift and 1 <= L + 1 - (z - U0 + 2) <= 13 and f(x, y - base - lift, L + 1 - (z - U0 + 2))

    def look(x, y, z):
        u, v = L + 1 - (z - U0 + 2), y - base - lift
        if v == 6 or u == 13:
            return "create:industrial_iron_block" if (x + z + v) % 3 == 0 or v == 6 and u % 3 == 0 else None
        if v >= H.top(u):
            return PRIMER
        return "minecraft:gray_concrete" if u % 6 == 0 else GRAY if v > 7 else PRIMER
    cells = [(x, y, z) for x in range(CX - 9, CX + 10) for y in range(base + lift + 6, base + lift + 14) for z in range(U0 + L - 16, U0 + L) if pred(x, y, z)]
    skin(c, (CX - 9, base + lift + 6, U0 + L - 16, CX + 9, base + lift + 13, U0 + L), pred, look, None)
    roof = max(y for _, y, _ in cells)
    for x, z in ((CX - 2, zc - 1), (CX + 2, zc - 1), (CX, zc + 4)):
        for y in range(top + 4, roof - 6, -1):
            if not k.is_air(c, x, y, z):
                break
            k.put(c, x, y, z, S("minecraft:chain", axis="y", waterlogged=False))
    # Cabine do operador junto à perna oeste, com escada contínua
    x0 = CX - 18
    k.fill(c, x0 + 1, top - 5, zc - 2, x0 + 4, top - 1, zc + 2, "minecraft:light_blue_stained_glass")
    for x in (x0 + 1, x0 + 4):
        for z in (zc - 2, zc + 2):
            k.fill(c, x, top - 5, z, x, top - 1, z, YELLOW)
    k.fill(c, x0 + 1, top - 5, zc - 2, x0 + 4, top - 5, zc + 2, YELLOW)
    k.fill(c, x0 + 1, top - 1, zc - 2, x0 + 4, top - 1, zc + 2, YELLOW)
    k.fill(c, x0 + 2, top - 4, zc - 1, x0 + 3, top - 2, zc + 1, AIR)
    k.put(c, x0 + 3, top - 4, zc, S("refurbished_furniture:spruce_chair", facing="east", tucked=False))
    k.put(c, x0 + 3, top - 4, zc - 1, "factory_blocks:pgcircuit")
    eq(c, x0 + 3, top - 3, zc - 1, "computercraft:computer_normal", facing="south")
    k.fill(c, x0 + 1, top - 4, zc, x0 + 1, top - 3, zc, AIR)
    k.fill(c, x0, Y + 5, zc, x0, top - 1, zc, YELLOW)
    ladder(c, x0 - 1, Y + 1, top, zc, "west")
    k.fill(c, x0, top - 4, zc, x0, top - 3, zc, AIR)
    k.put(c, x0 - 1, Y + 1, zc, S("minecraft:ladder", facing="west", waterlogged=False))
    k.fill(c, x0, Y + 1, zc, x0, Y + 2, zc, YELLOW)


def shed(c, x1, z1, x2, z2, rng):
    """Galpão de chapas: colunas de aço, telhado em dentes de serra voltados ao norte e ponte rolante."""
    y, h = Y + 1, 9
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            k.fill(c, x, G - 3, z, x, Y - 1, z, CONC, keep=True)
            k.put(c, x, Y, z, "minecraft:smooth_stone" if noise(8, x, z, 4) < .7 else CONC)
            k.fill(c, x, y, z, x, y + h + 5, z, AIR)
            edge = x in (x1, x2) or z in (z1, z2)
            col = (z - z1) % 8 == 0 or z == z2 if x in (x1, x2) else (x - x1) % 5 == 0
            if edge:
                for v in range(h):
                    m = STEEL if col else CONC if v < 2 else "minecraft:light_blue_stained_glass_pane" if v in (5, 6) else CORR
                    k.put(c, x, y + v, z, m)
                k.put(c, x, y + h, z, PRIMER)
            # dentes de serra: sobem para o norte e caem em vidro vertical
            i = (z - z1) % 8
            t = 0 if z == z2 and i == 7 else i
            ry = y + h + 1 + (7 - t) // 2
            k.put(c, x, ry, z, k.slab("minecraft:deepslate_tile_slab", "top" if t % 2 == 0 else "bottom"))
            if x in (x1, x2):
                k.fill(c, x, y + h + 1, z, x, ry - 1, z, CORR)
            elif t == 0:
                k.fill(c, x, y + h + 1, z, x, ry - 1, z, STEEL if (x - x1) % 5 == 0 else "minecraft:light_blue_stained_glass_pane")
        for z in range(z1, z2 + 1, 8):
            k.put(c, x, y + h, z, "create:industrial_iron_block")
    for z in range(z1 + 8, z2, 8):  # pilastras por fora e pórticos internos
        for x, o in ((x1 - 1, 0), (x2 + 1, 0)):
            if k.inb(c, x, y, z):
                k.fill(c, x, Y - 1, z, x, y + h - 1, z, STEEL)
    for z in range(37, 44):  # portão grande para a carreira
        for v in range(7):
            k.put(c, x1, y + v, z, AIR)
        k.put(c, x1, y + 7, z, YELLOW if z % 2 else "minecraft:black_concrete")
    for z in (35, 36, 44, 45):  # folhas corridas abertas
        k.fill(c, x1 - 1, y, z, x1 - 1, y + 6, z, "minecraft:cyan_terracotta")
    k.fill(c, x1 - 1, y + 7, 34, x1 - 1, y + 7, 46, "create:industrial_iron_block")
    k.door(c, 66, y, z2, "mcwdoors:metal_door", "south")
    k.put(c, 66, y + 2, z2, STEEL)
    for x in range(CX + 11, x1 + 12):  # trilho de transferência até o casco
        k.put(c, x, Y, 40, "minecraft:polished_deepslate")
        if x != CX + 18:
            k.put(c, x, y, 40, S("minecraft:rail", shape="east_west", waterlogged=False))
    k.put(c, x1 + 3, y, 40, AIR)
    # Ponte rolante
    for x in (x1 + 1, x2 - 1):
        k.fill(c, x, y + 7, z1 + 1, x, y + 7, z2 - 1, "create:industrial_iron_block")
    for z in (31, 33):
        k.fill(c, x1 + 1, y + 8, z, x2 - 1, y + 8, z, YELLOW)
    k.fill(c, 67, y + 8, 31, 69, y + 8, 33, "minecraft:orange_concrete")
    k.fill(c, 68, y + 5, 32, 68, y + 7, 32, S("minecraft:chain", axis="y", waterlogged=False))
    k.fill(c, 66, y + 4, 31, 70, y + 4, 33, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"))
    # Linha de chapas: pilhas, serra, laminadora, prensa e bancada de traçado
    for i, (x, z, w, d, n) in enumerate(((61, 26, 4, 3, 3), (61, 30, 4, 3, 2), (72, 26, 5, 3, 4))):
        for v in range(n):
            for a in range(w):
                for e in range(d):
                    k.put(c, x + a, y + v // 2, z + e, k.slab("immersiveengineering:slab_sheetmetal_" + ("steel" if i != 1 else "iron"), "double" if n - v > 1 else "bottom")) if v % 2 == 0 else None
    for x in range(70, 77):
        k.put(c, x, y, 38, GRATE)
        k.put(c, x, y, 39, GRATE)
    for x in (71, 73, 75):
        eq(c, x, y, 40, "create:mechanical_saw", facing="up", axis_along_first=False, flipped=False)
    for z in (43, 45, 47):
        eqf(c, 74, y, z, "createaddition:rolling_mill", "east")
        k.put(c, 75, y, z, st("create:gearbox", axis="y"))
        k.put(c, 73, y, z, "factory_blocks:metalbox")
        k.put(c, 74, y, z + 1, "minecraft:smooth_stone_slab")
    for x in (68, 70):
        eq(c, x, y, 50, "create:depot")
        eqf(c, x, y + 2, 50, "create:mechanical_press", "north")
        k.fill(c, x, y, 51, x, y + 3, 51, SCAF)
        k.put(c, x, y + 3, 50, YELLOW)
    k.put(c, 69, y + 3, 51, YELLOW)
    eqf(c, 65, y, 51, "createaddition:electric_motor", "up")
    for z in range(46, 51):
        k.put(c, 62, y, z, LOGZ)
        k.put(c, 63, y, z, LOGZ)
        k.put(c, 62, y + 1, z, "minecraft:white_carpet") if z % 2 else None
    # Gabarito de cavernas: três arcos soldados sobre cavaletes, chapas em pé e bancadas da parede norte
    for z in (44, 46, 48):
        for x, v in ((64, 0), (64, 1), (64, 2), (65, 3), (66, 3), (67, 3), (68, 2), (68, 1), (68, 0)):
            k.put(c, x, y + v, z, "create:industrial_iron_block")
        k.put(c, 66, y, z, S("minecraft:spruce_fence"))
        k.put(c, 66, y + 1, z, SCAF)
    for x in (66, 67, 68, 69):
        for v in range(3):
            k.put(c, x, y + v, 25, "minecraft:iron_block" if x == 68 and v == 1 else STEEL if x % 2 else "minecraft:light_gray_concrete")
    for z in range(39, 42):  # carrinho com chapa no trilho
        for x in (64, 65, 66):
            k.put(c, x, y, z, "minecraft:black_concrete" if z != 40 and x != 65 else STEEL)
            k.put(c, x, y + 1, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))
    for z in range(46, 54):
        if z not in (49,):
            k.put(c, 59, y, z, WOOD if z % 3 else "minecraft:crafting_table")
            k.put(c, 59, y + 1, z, "supplementaries:jar" if z == 47 else S("minecraft:lantern", hanging=False, waterlogged=False) if z == 51 else S("refurbished_furniture:computer", facing="east", powered=False) if z == 53 else AIR)
    k.put(c, 59, y, 49, S("minecraft:stonecutter", facing="east"))
    # Ferramentaria no canto sudoeste e solda
    for x in range(59, 64):
        k.put(c, x, y, 54, "minecraft:barrel" if x % 2 else "factory_blocks:metalbox")
        k.put(c, x, y + 1, 54, S("minecraft:barrel", facing="north") if x == 61 else S("supplementaries:sack", open=False) if x % 2 else "minecraft:brewing_stand")
    chest(c, 64, y, 54, SLUG, "north")
    for z in (27, 28):
        eq(c, 77, y, z + 6, "mekanism:basic_fluid_tank")
    k.put(c, 77, y, 36, "minecraft:cauldron")
    k.put(c, 60, y, 35, S("minecraft:anvil", facing="north"))
    k.put(c, 62, y, 35, "minecraft:smithing_table")
    k.put(c, 63, y, 35, S("minecraft:grindstone", face="floor", facing="north"))
    for x in (63, 73):
        for z in (28, 36, 44, 52):
            hang(c, x, y + 6, z, lamp("down", "yellow"))


def loft(c, x1, z1, x2, z2, rng):
    """Prédio de tijolos: vestiário e refeitório embaixo, sala de risco com maquete e escritório em cima."""
    y, u = Y + 1, Y + 6
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            k.fill(c, x, G - 3, z, x, Y, z, "minecraft:stone_bricks")
            k.put(c, x, Y, z, WOOD if not edge else "minecraft:stone_bricks")
            for v in range(10):
                if not edge:
                    k.put(c, x, y + v, z, WOOD if v == 4 else AIR)
                    continue
                i = z - z1 if x in (x1, x2) else x - x1
                m = i % 4
                b_ = BRICK
                if v == 0:
                    b_ = "minecraft:stone_bricks"
                elif v in (4, 9):
                    b_ = "minecraft:polished_andesite"
                elif m == 0:
                    b_ = "minecraft:stone_bricks" if v in (1, 5) else BRICK
                elif v in (1, 2, 6, 7) and m in (1, 2, 3) and i < (z2 - z1 if x in (x1, x2) else x2 - x1):
                    b_ = "minecraft:glass_pane"
                k.put(c, x, y + v, z, b_)
    for z in range(z1, z2 + 1, 4):  # pilastras
        for x in (x1 - 1, x2 + 1):
            k.fill(c, x, Y, z, x, y + 8, z, BRICK)
            k.put(c, x, y + 9, z, "minecraft:polished_andesite")
    roofs(c, [(x1, z1, x2, z2, "z")], y + 9, "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", gable=BRICK, over=1, inside=AIR)
    k.fill(c, 4, y + 12, 46, 5, y + 18, 47, BRICK)
    k.fill(c, 4, y + 19, 46, 5, y + 19, 47, S("minecraft:campfire", lit=False, facing="north", signal_fire=False, waterlogged=False))
    # Entrada para o pátio, escada externa de incêndio e porta de cima
    k.door(c, x2, y, 38, "mcwdoors:metal_windowed_door", "east")
    k.put(c, x2, y + 2, 38, "minecraft:polished_andesite")
    k.fill(c, x2, y, 37, x2, y + 2, 37, BRICK)
    k.fill(c, x2, y, 39, x2, y + 2, 39, BRICK)
    for z in (37, 38, 39):
        k.put(c, x2 + 1, y + 3, z, k.slab("minecraft:deepslate_tile_slab", "top"))
    # Térreo: refeitório ao norte, hall com escada, vestiário ao sul
    for zz, d in ((35, 8), (42, 8)):
        k.fill(c, x1 + 1, y, zz, x2 - 1, y + 3, zz, BRICK)
        k.door(c, d, y, zz, "minecraft:spruce_door", "north" if zz == 35 else "south")
    flight(c, 10, y, 40, "west", 5, "minecraft:spruce_stairs", 1, support=WOOD)
    for x in range(5, 11):
        k.put(c, x, y + 4, 40, AIR) if x > 6 else None
    furnish(Room(c, x1 + 1, z1 + 1, x2 - 1, 34, y, 4, [(8, 35)], "cafe", rng, "spruce", "light_gray"), None)
    furnish(Room(c, x1 + 1, 43, x2 - 1, z2 - 1, y, 4, [(8, 42)], "locker", rng, "spruce", "light_gray"), None)
    k.put(c, x1 + 1, y, 36, "minecraft:potted_fern")
    for x in (10, 11, 12):  # quadro de ponto e capacetes
        k.put(c, x, y, 36, "minecraft:barrel" if x == 10 else "minecraft:chiseled_bookshelf" if x == 11 else "minecraft:bookshelf")
    k.put(c, 11, y + 1, 36, "minecraft:potted_dead_bush")
    k.put(c, 12, y, 41, S("mcwfurnitures:spruce_counter", facing="north"))
    k.put(c, 11, y, 41, S("mcwfurnitures:spruce_counter", facing="north"))
    k.put(c, 11, y + 1, 41, S("refurbished_furniture:computer", facing="north", powered=False))
    k.put(c, x1 + 1, y, 38, S("another_furniture:spruce_bench", facing="east") if "facing" in (states().get("another_furniture:spruce_bench") or {}) else "minecraft:spruce_slab")
    # Andar de cima: sala de risco corrida com pranchetas, gabaritos no chão e meia maquete do casco
    k.fill(c, x1 + 1, u, 45, x2 - 1, u + 3, 45, BRICK)
    k.door(c, 8, u, 45, "minecraft:spruce_door", "south")
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, 45):
            if k.get(c, x, u - 1, z) == WOOD:
                k.put(c, x, u - 1, z, "minecraft:birch_planks")
    for z in range(30, 38):  # linhas do casco riscadas no piso
        w = round(4 * math.sqrt(max(0, 1 - ((z - 30) / 8) ** 2)))
        for x in (8 - w, 8 + w):
            k.put(c, x, u - 1, z, "minecraft:black_terracotta")
        k.put(c, 8, u - 1, z, "minecraft:red_terracotta")
    for x in range(4, 13):
        k.put(c, x, u - 1, 30, "minecraft:black_terracotta") if x % 2 else None
    for i, z in enumerate(range(30, 44, 2)):
        if z in (40,):
            continue
        k.put(c, x1 + 1, u, z, S("mcwfurnitures:spruce_modern_desk", facing="east"))
        k.put(c, x1 + 1, u + 1, z, "minecraft:white_carpet" if i % 2 else S("minecraft:candle", candles="2", lit=False, waterlogged=False))
        k.put(c, x1 + 2, u, z, S("refurbished_furniture:spruce_chair", facing="west", tucked=False), keep=True)
    for z in range(31, 42):  # maquete de um metro e pouco sobre cavaletes
        q = 41 - z
        k.put(c, x2 - 2, u, z, S("minecraft:spruce_fence") if z in (32, 36, 40) else AIR)
        k.put(c, x2 - 2, u + 1, z, PRIMER if q > 1 else k.stair("minecraft:red_nether_brick_stairs", "north"))
        if q in (8, 9):
            k.put(c, x2 - 2, u + 2, z, "minecraft:white_concrete")
    furnish(Room(c, x1 + 1, 46, x2 - 1, z2 - 1, u, 4, [(8, 45)], "office", rng, "spruce", "light_gray"), None)
    chest(c, x2 - 1, u, 44, SLUG + "_office", "west")
    for x, z in ((8, 32), (8, 37), (8, 43)):
        hang(c, x, u + 3, z, lamp("down", "yellow"))
    for z in (31, 38, 47):
        hang(c, 8, y + 3, z, lamp("down", "yellow"), chain=False)


def stock(c, rng):
    """Pátio: anéis de casco prontos, âncora, hélice sobressalente, tubos, toras e carretas."""
    y = Y + 1
    # Bloco pré-fabricado do duplo-fundo com cavernas
    for i, (x0, z0) in enumerate(((60, 60), (24, 63))):
        for x in range(x0, x0 + 9):
            for z in range(z0, z0 + 4):
                k.put(c, x, y, z, LOGX if z in (z0, z0 + 3) else AIR, keep=True)
                k.put(c, x, y + 1, z, PRIMER)
                if (x - x0) % 4 == 0 or z in (z0, z0 + 3) and x % 2:
                    k.put(c, x, y + 2, z, "create:industrial_iron_block")
                if (x - x0) % 4 == 0 and i == 0:
                    k.put(c, x, y + 3, z, "create:industrial_iron_block") if z in (z0, z0 + 3) else None
                elif i:
                    k.put(c, x, y + 3, z, GRAY if x < x0 + 6 else AIR)
    # Hélice sobressalente deitada em berço e âncora com amarra
    for x, z in ((42, 66), (40, 66), (41, 65), (41, 67), (43, 66), (39, 66), (41, 64), (41, 68)):
        k.put(c, x, y + 1, z, "minecraft:waxed_cut_copper_slab")
    k.put(c, 41, y + 1, 66, "minecraft:waxed_copper_block")
    k.put(c, 41, y, 66, LOGY)
    k.fill(c, 50, y, 63, 50, y, 66, "minecraft:polished_deepslate")
    for d in (-2, -1, 1, 2):
        k.put(c, 50 + d, y, 66 - (abs(d) > 1), "minecraft:polished_deepslate")
    k.fill(c, 49, y, 63, 51, y, 63, "minecraft:polished_deepslate")
    for z in range(58, 63):
        k.put(c, 50, y, z, S("minecraft:chain", axis="z", waterlogged=False))
    # Tubos, toras e chapas junto aos trilhos
    for x in range(4, 13):
        for z, v in ((22, 0), (23, 0), (24, 0), (22, 1), (23, 1), (23, 2)):
            k.put(c, x, y + v, z, S("minecraft:stripped_spruce_log", axis="x") if v or z != 24 else "minecraft:stripped_spruce_wood")
    for x in range(60, 68):
        for z, v in ((21, 0), (22, 0), (21, 1)):
            k.put(c, x, y + v, z, S("create:industrial_iron_block") if x in (60, 67) else "factory_blocks:large_pipes")
    for x in range(70, 75):
        k.put(c, x, y, 21, k.slab("immersiveengineering:slab_sheetmetal_steel", "double"))
        k.put(c, x, y, 22, k.slab("immersiveengineering:slab_sheetmetal_steel", "double" if x < 73 else "bottom"))
    # Carreta de transferência no trilho e caçamba de sucata
    for x in range(51, 54):
        for z in (39, 40, 41):
            k.put(c, x, y, z, "minecraft:black_concrete" if z != 40 and x != 52 else STEEL)
            k.put(c, x, y + 1, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))
    k.fill(c, 6, y, 56, 11, y + 1, 59, "minecraft:cyan_terracotta")
    k.fill(c, 7, y + 1, 57, 10, y + 1, 58, "factory_blocks:rust_plates")
    k.put(c, 8, y + 2, 57, "minecraft:iron_bars")
    k.put(c, 9, y + 2, 58, "factory_blocks:srust")
    # Guincho de lançamento na cabeceira da carreira
    k.fill(c, CX - 3, Y, 62, CX + 1, Y, 64, CONC)
    eq(c, CX - 1, y, 63, "simulated:rope_winch", facing="north", axis_along_first=False)
    for x in (CX - 3, CX + 1):
        k.fill(c, x, y, 62, x, y + 1, 64, "create:industrial_iron_block")
    k.fill(c, CX - 1, y, 60, CX - 1, y, 62, S("minecraft:chain", axis="z", waterlogged=False))
    for x, z in ((20, 60), (21, 60), (20, 61), (53, 58), (54, 23)):
        k.put(c, x, y, z, "minecraft:barrel" if x % 2 else S("supplementaries:sack", open=False))
    chest(c, 54, y, 58, SLUG, "south", barrel=True)
