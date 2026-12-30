"""Base e Observatório Solar de Mercúrio (Helios Energy).

a: telescópio solar inclinado. O refletor parabólico fica no alto da torre, no mesmo eixo do fuste de 45 graus,
   e o conjunto é o gnômon de um relógio de sol desenhado no terreno, com heliostatos em arcos.
b: coronógrafo. Um disco ocultador anda num trilho curvo e faz sombra no refletor, que fica na fenda de um
   observatório em meia-lua. O pátio repete o eclipse no piso.
"""
from structures_p19.cidade_kit import Land, N4, N8, mix, smooth
from structures_p19.espaco_kit import *
from structures_p19.espaco_kit import boulder
from structures_p19.bases import template

LOOT = "p12_mercury_obs"
G = 2
MS, MB, MC, MP = "ad_astra:mercury_stone", "ad_astra:mercury_stone_bricks", "ad_astra:mercury_cobblestone", "ad_astra:polished_mercury_stone"
BASALT = "minecraft:smooth_basalt"
LEAD, LEADSLAB = "immersiveengineering:sheetmetal_lead", "immersiveengineering:slab_sheetmetal_lead"
LCONC = "minecraft:polished_deepslate"   # chumbo fosco: soco, costas do espelho e tampas
MIRROR = "minecraft:iron_block"
MSLAB = "immersiveengineering:slab_sheetmetal_aluminum"
BLACK = "minecraft:black_concrete"
HOT, COLD = "minecraft:orange_concrete", "minecraft:cyan_concrete"
QSTAIR, QSLAB = "minecraft:smooth_quartz_stairs", "minecraft:smooth_quartz_slab"
FLOOR = "minecraft:polished_diorite"
N18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 0 < abs(a) + abs(b) + abs(d) < 3]


# ----------------------------------------------------------------------------- peças comuns

def casca(c, cells, wall, floor=None):
    """Pele de um conjunto de células, sem fresta nem na diagonal, e miolo vazio. Devolve (pele, vazio)."""
    skin, void = set(), set()
    for x, y, z in cells:
        (void if all((x + a, y + b, z + d) in cells for a, b, d in N18) else skin).add((x, y, z))
    for p in void:
        k.put(c, *p, AIR)
    for p in skin:
        k.put(c, *p, wall(*p))
    if floor:
        low = {}
        for x, y, z in skin:
            low[x, z] = min(y, low.get((x, z), 99))
        for x, y, z in void:
            if low.get((x, z)) == G and y == G + 1:
                k.put(c, x, G, z, floor)
    return skin, void


def refletor(c, C, n, R, depth, hub=1.4):
    """Refletor parabólico: espelho claro, costas e moldura de chumbo escuro. n é o eixo, apontado para o céu."""
    m = math.sqrt(sum(v * v for v in n))
    n = [v / m for v in n]
    q = math.ceil(R + depth) + 1
    for i in range(-q, q + 1):
        for j in range(-q, q + 1):
            for h in range(-q, q + 1):
                x, y, z = round(C[0]) + i, round(C[1]) + j, round(C[2]) + h
                p = (x - C[0], y - C[1], z - C[2])
                w = sum(a * b for a, b in zip(p, n))
                r = math.sqrt(max(0, sum(a * a for a in p) - w * w))
                t = w - depth * (r / R) ** 2
                if r > R + .45 or not k.inb(c, x, y, z):
                    continue
                if r > R - .55:
                    if -1.2 <= t < .6:
                        k.put(c, x, y, z, BLACK)
                elif -.55 <= t < .55:
                    k.put(c, x, y, z, LEAD if r < hub else MIRROR if int(r) % 3 else "minecraft:smooth_quartz")
                elif -1.5 <= t < -.55:
                    k.put(c, x, y, z, LCONC)
    return n


def espelhos(c, land, cx, cz, r1, r2, floor, gap, first=62):
    """Arco de heliostatos: placas claras inclinadas para (cx, cz), com costas de chumbo e um vão a cada gap graus."""
    for (x, z) in list(land.h):
        r, a = math.hypot(x - cx, z - cz), abs(math.degrees(math.atan2(z - cz, x - cx)))
        if not r1 <= r <= r2 or a < first:
            continue
        t = round(a / gap) * gap
        if r * abs(math.sin(math.radians(a - t))) < 1.05:
            continue
        h = int((r - r1) * 1.45)  # em meios blocos
        y = floor + 2 + h // 2
        k.put(c, x, y, z, k.slab(MSLAB, "top" if h % 2 else "bottom"))
        if r > r2 - 1:
            k.fill(c, x, floor + 1, z, x, y - 1, z, LEAD)


def paineis(c, land, x1, z1, nx, nz, facing="south"):
    """Bateria de painéis solares de verdade sobre uma mesa clara de borda de chumbo."""
    y = land.top(x1 + nx // 2, z1 + nz // 2)
    for x in range(x1 - 1, x1 + nx + 1):
        for z in range(z1 - 1, z1 + nz + 1):
            rim = x in (x1 - 1, x1 + nx) or z in (z1 - 1, z1 + nz)
            k.fill(c, x, G - 1, z, x, y, z, MB)
            k.put(c, x, y + 1, z, k.slab(LEADSLAB if rim else QSLAB, "bottom") if rim else "minecraft:smooth_quartz")
            if not rim:
                eq(c, x, y + 2, z, "ad_astra:solar_panel", facing=facing)


def tanque(c, land, x, z, h, band=COLD, r=2):
    """Prisma de oito lados para água, com cintas ciano e tampa facetada."""
    y = land.top(x, z)
    for v in range(y - 1, y + h + 1):
        for a in range(-r - 1, r + 2):
            for b in range(-r - 1, r + 2):
                d = max(abs(a), abs(b), (abs(a) + abs(b)) / 1.5)
                rr = r + .4 if y < v < y + h else r + .4 if v <= y else r - .6
                if d <= rr:
                    i = v - y
                    k.put(c, x + a, v, z + b, LCONC if i <= 0 else LEAD if i == h else band if i % 3 == 2 else "minecraft:white_concrete")


def aletas(c, land, x, z, n, axis="x", h=4, deep=2):
    """Radiadores: lâminas de chumbo com ponta laranja."""
    for i in range(n):
        for j in range(-deep, deep + 1):
            X, Z = (x + i * 2, z + j) if axis == "x" else (x + j, z + i * 2)
            y = land.top(X, Z)
            k.fill(c, X, y, Z, X, y + h - 1, Z, LEAD)
            k.put(c, X, y + h, Z, HOT)


def arca(c, x, y, z, facing):
    """Arca um passo à frente da parede, com caixote atrás: a placa da identidade fica na parede e a tampa, livre."""
    dx, dz = VEC[facing]
    chest(c, x, y, z, LOOT, facing)
    k.put(c, x - dx, y, z - dz, "factory_blocks:metalbox")


# ----------------------------------------------------------------------------- interiores

VC, GLZ = "minecraft:white_concrete", "minecraft:light_gray_stained_glass"
QZ = "minecraft:smooth_quartz"


def parede(c, void, onde, topo, vidro=None):
    """Divisória do piso ao teto, só onde há ar: rodapé de chumbo e faixa de vidro opcional."""
    for x, y, z in void:
        if G < y <= topo and onde(x, z) and k.is_air(c, x, y, z):
            k.put(c, x, y, z, LEAD if y == G + 1 else GLZ if vidro and y in (4, 5) and vidro(x, z) else VC)


def porta(c, x, z, facing, y=3):
    """Porta comum numa divisória: verga, ombreiras cheias e dois passos livres de cada lado."""
    dx, dz = VEC[facing]
    for s in (-1, 1):
        for v in range(y, y + 3):
            if k.is_air(c, x + dz * s, v, z + dx * s) or v == y + 2:
                k.put(c, x + dz * s, v, z + dx * s, VC)
        for v in (y, y + 1):
            k.put(c, x + dx * s, v, z + dz * s, AIR)
            k.protect(c, (x + dx * s, v, z + dz * s))
    k.put(c, x, y + 2, z, VC)
    k.door(c, x, y, z, DOOR, facing)


def sala_de(c, void, onde, y=3):
    return {(x, z) for x, v, z in void if v == y and onde(x, z) and k.is_air(c, x, y, z)}


def B(*pilha):
    """Móvel de uma célula: estados empilhados; função recebe a direção que olha para a sala."""
    def por(c, x, y, z, f):
        for i, b in enumerate(pilha):
            if b is not None:
                k.put(c, x, y + i, z, b(f) if callable(b) else b)
    return por


def Q(block, sobre=None, em=None, **props):
    """Máquina real, vazia. em = suporte embaixo; sobre = o que vai em cima."""
    def por(c, x, y, z, f):
        v = y
        if em:
            k.put(c, x, y, z, em(f) if callable(em) else em)
            v += 1
        extra = dict(props)
        if "facing" in states()[block] and "facing" not in extra:
            extra["facing"] = f
        eq(c, x, v, z, block, **extra)
        if sobre:
            k.put(c, x, v + 1, z, sobre(f) if callable(sobre) else sobre)
    return por


def F(nome, **props):
    return lambda f: S(nome, facing=f, **props)


def mobilia(c, cells, y, livre, makers, inicio=(-1, 0)):
    """Encosta os móveis nas paredes, em volta da sala, sem nunca cortar a passagem até livre."""
    cx, cz = sum(p[0] for p in cells) / len(cells), sum(p[1] for p in cells) / len(cells)
    a0 = math.atan2(inicio[1], inicio[0])
    vaga = {p for p in cells if k.is_air(c, p[0], y, p[1]) and k.is_air(c, p[0], y + 1, p[1])}
    livre = set(livre)

    def ligado(resto):
        todo = [next(iter(livre & resto))]
        seen = set(todo)
        while todo:
            x, z = todo.pop()
            for a, b in N4:
                q = (x + a, z + b)
                if q in resto and q not in seen:
                    seen.add(q), todo.append(q)
        return len(seen) == len(resto)
    beira = []
    for x, z in vaga - livre:
        for f in ("north", "south", "west", "east"):
            dx, dz = VEC[f]
            if (x - dx, z - dz) not in cells and (x + dx, z + dz) in vaga:
                beira.append((((math.atan2(z - cz, x - cx) - a0) % math.tau), x, z, f))
                break
    beira.sort()
    fila = list(makers)
    for _, x, z, f in beira:
        if not fila:
            break
        if (x, z) not in vaga or not ligado(vaga - {(x, z)}):
            continue
        m = fila.pop(0)
        if m is None:
            continue
        vaga.discard((x, z))
        m(c, x, y, z, f)
        q = (x + VEC[f][0], z + VEC[f][1])
        if getattr(m, "cadeira", False) and q in vaga - livre and ligado(vaga - {q}):
            vaga.discard(q)
            k.put(c, q[0], y, q[1], S("refurbished_furniture:birch_chair", facing=OPP[f], tucked=False))
    return fila


def luzes(c, cells, y, step=3, lamp=CEIL):
    """Luminária no teto real, em malha."""
    for x, z in cells:
        if x % step == 0 and z % step == 0 and k.is_air(c, x, y, z):
            v = y
            while v < c.sy - 1 and k.is_air(c, x, v + 1, z):
                v += 1
            if v >= y + 2 and v < c.sy - 1:
                k.put(c, x, v, z, lamp)


MESA = S("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False)
RACK = B("factory_blocks:metalbox", "factory_blocks:circuit", "factory_blocks:gcircuit")
RACK2 = B("factory_blocks:megacell", "factory_blocks:circuit", F("factory_blocks:fan", on=False))
ROUPEIRO = B(F("mcwfurnitures:birch_wardrobe", hinge="left", connection="bottom"), F("mcwfurnitures:birch_wardrobe", hinge="left", connection="top"))
ESTANTE = B(F("mcwfurnitures:birch_bookshelf", connection="bottom"), F("mcwfurnitures:birch_bookshelf", connection="top"))
TAMBOR = B(S("minecraft:barrel", facing="up", open=False))
TAMBOR2 = B(S("minecraft:barrel", facing="up", open=False), S("minecraft:barrel", facing="up", open=False))
PRATELEIRA = B(F("another_furniture:birch_shelf", horizontal="single"), S("minecraft:barrel", facing="up", open=False))
CAIXA = B("factory_blocks:metalbox")
CUBA = B(QZ, F("cluttered:assorted_glass_jars", waterlogged=False))
GELADEIRA = B(F("refurbished_furniture:light_fridge", open=False), F("refurbished_furniture:light_freezer", open=False))
PIA = B(F("refurbished_furniture:white_kitchen_sink"))
GAVETA = B(F("refurbished_furniture:white_kitchen_drawer", open=False))
FOGAO = B(F("refurbished_furniture:light_stove", open=False), None, F("refurbished_furniture:light_range_hood", powered=False))
MICRO = B(F("refurbished_furniture:white_kitchen_cabinetry", shape="default"), F("refurbished_furniture:light_microwave", open=False))
CRIADO = B(F("handcrafted:birch_nightstand", color="none", waterlogged=False), S("another_furniture:white_lamp", base=True, facing="up", lit=False))
VASO = B("minecraft:potted_fern")


def posto(tela="computercraft:monitor_normal"):
    """Posto de trabalho: bancada clara com computador ou monitor, e cadeira quando ela não fecha a passagem."""
    m = Q(tela, em=QZ)
    m.cadeira = True
    return m


# ----------------------------------------------------------------------------- a: telescópio inclinado

TX, TZ = 22, 29          # eixo da torre
AX = TX + 23             # no eixo do fuste, x + y = AX


@template("mercury_solar_observatory_f19a", floors=[
    ("Observação, dados, vida e copa", 2, 7, 4), ("Torre: alojamento", 6, 10, 8), ("Torre: controle", 11, 14, 13),
    ("Torre: câmara do refletor", 15, 20, 17)])
def telescopio():
    rng = random.Random(1911)
    c = canvas(59, 30, 59)

    def polar(x, z):
        return math.hypot(x - TX, z - TZ), abs(math.degrees(math.atan2(z - TZ, x - TX)))

    def hill(x, z):
        r, a = polar(x, z)
        arc = (0 if r < 9 else 1 if r < 15.4 else 2) * smooth((a - 48) / 12)
        wild = (.5 + 5 * noise(41, x, z, 6)) * smooth((r - 25) / 5) * smooth(max((abs(z - TZ) - 14) / 4, (x - 51) / 4))
        return arc + wild

    land = Land(c, G, 411, [(-1, 6, 45, 52, 22), (24, 6, 59, 53, 17)], hill, [(35, 41, 43, 56, G, 3), (28, 9, 41, 16, G, 3), (50, 17, 55, 24, G, 3), (50, 34, 55, 41, G, 3)],
                mix(21, (BASALT, .74), (MC, .7), MS), MS, MS, amp=3.4, ease=2.5, clear=30)
    # Mostrador: horas em quartzo, arcos em chumbo e arrimo nos degraus.
    for (x, z), y in land.h.items():
        r, a = polar(x, z)
        if a < 58 or r > 21.8:
            continue
        t = math.radians(round(a / 30) * 30)
        off = r * abs(math.sin(math.radians(a) - t))
        step = any(land.h.get((x + i, z + j), y) < y for i, j in N4)
        if r > 9 and off < .55:
            k.put(c, x, y, z, "minecraft:smooth_quartz")
        elif r > 7 and step and r < 21:
            k.put(c, x, y, z, LCONC), k.put(c, x, y - 1, z, MB)
        elif r <= 9:
            k.put(c, x, y, z, MP if r < 8 else "minecraft:smooth_quartz")
    espelhos(c, land, TX, TZ, 10, 14.3, G + 1, 30)
    espelhos(c, land, TX, TZ, 16.6, 21, G + 2, 15)

    # Volumes: torre cortada a 45 graus, fuste e sala, numa casca só.
    def sob(x, y, z):  # o alto de tudo termina na curva das costas do refletor
        w = (y - 23 - (x - TX)) / math.sqrt(2)
        r2 = (x - TX) ** 2 + (y - 23) ** 2 + (z - TZ) ** 2 - w * w
        return w <= 1.9 * r2 / 6.5 ** 2 - 1.4
    torre = {(x, y, z) for x in range(TX - 3, TX + 4) for z in range(TZ - 3, TZ + 4) for y in range(G, 28) if sob(x, y, z)}
    half = (3, 3, 2)
    fuste = {(x, y, z) for x in range(TX, 52) for z in range(TZ - 2, TZ + 3) for y in range(G, 28)
             if abs(x + y - AX) <= half[abs(z - TZ)] and sob(x, y, z)}
    planta = {(x, z) for x in range(33, 49) for z in range(TZ - 12, TZ + 13)
              if 33 + max(0, abs(z - TZ) - 7) <= x <= 48 - max(0, abs(z - TZ) - 7)}
    miolo = {p for p in planta if all((p[0] + a, p[1] + b) in planta for a in range(-3, 4) for b in range(-3, 4))}
    sala = {(x, y, z) for x, z in planta for y in range(G, 9 if (x, z) in miolo else 8)}
    lig = {(x, y, z) for x in range(TX + 3, 35) for z in range(TZ - 2, TZ + 3) for y in range(G, 7)}
    borda = {p for p in planta if any((p[0] + a, p[1] + b) not in planta for a, b in N8)}

    def wall(x, y, z):
        if (x, y, z) in fuste:
            return "minecraft:smooth_quartz"
        if (x, y, z) in torre:
            return "minecraft:white_concrete"
        if y == G:
            return LCONC
        if (x, z) in planta:
            if y >= 7:
                return LEAD if (x, z) in borda else "minecraft:smooth_quartz"
            return "minecraft:white_concrete"
        return "minecraft:white_concrete" if y < 6 else LEAD
    skin, void = casca(c, torre | fuste | sala | lig, wall, FLOOR)

    # Degraus de quartzo alisam o fuste por cima e por baixo.
    allc = torre | fuste | sala | lig
    for x in range(TX + 2, 51):
        for z in range(TZ - 2, TZ + 3):
            h = half[abs(z - TZ)]
            yt, yb = AX - x + h + 1, AX - x - h - 1
            if (x, yt, z) not in allc and (x - 1, yt, z) in fuste and yt > G:
                k.put(c, x, yt, z, k.stair(QSTAIR, "west"))
            if (x, yb, z) not in allc and (x + 1, yb, z) in fuste and yb > 8:
                k.put(c, x, yb, z, k.stair(QSTAIR, "east", "top"))
    # Anéis de chumbo que abraçam o fuste; tubo de água na cumeeira e calha quente nos flancos.
    for x in range(TX + 4, 46):
        for z in range(TZ - 3, TZ + 4):
            for y in range(9, 28):
                u, d = x + y - AX, abs(z - TZ)
                if (x - TX) % 6 == 4 and abs(u) <= (4, 4, 4, 2)[d] and (x, y, z) not in allc:
                    k.put(c, x, y, z, LEAD)
                elif d == 3 and u in (0, -2) and (x, y, z) not in allc:
                    k.put(c, x, y, z, HOT if u == 0 else COLD)
    # Contrafortes triangulares, com aresta de chumbo.
    for y in range(G - 1, 17):
        e = (18 - y + 2) // 3
        for i in range(1, e + 1):
            b = "minecraft:white_concrete"
            for s in (-1, 1):
                for x in (TX - 3, TX + 3):
                    k.put(c, x, y, TZ + s * (3 + i), b)
                k.put(c, TX - 3 - i, y, TZ + s * 3, b)
    # Fendas de vidro escuro na torre e faixa contínua na sala.
    for y in range(6, 15):
        for p in ((TX, y, TZ - 3), (TX, y, TZ + 3), (TX - 3, y, TZ)):
            k.put(c, *p, "minecraft:tinted_glass")
        for p in ((TX - 1, y, TZ - 3), (TX + 1, y, TZ - 3), (TX - 1, y, TZ + 3), (TX + 1, y, TZ + 3), (TX - 3, y, TZ - 1), (TX - 3, y, TZ + 1)):
            k.put(c, *p, LEAD)
    for x, z in borda:
        if (x + 2 * z) % 6 not in (0,) and (x, 5, z) not in lig and not (abs(x - 40) < 4 and z > 39) and not (x == 48 and abs(z - TZ) < 5) and abs(z - TZ) < 12:
            for y in (4, 5):
                k.put(c, x, y, z, "minecraft:tinted_glass")
    for x, z in {(x + a, z + b) for x, z in borda for a, b in N8} - planta:  # aba de sombra
        if (x, 7, z) not in allc:
            k.put(c, x, 7, z, k.slab(QSLAB, "top"), keep=True)
        if (x, 3, z) not in allc and (x, z) in land.h:
            k.put(c, x, G, z, LCONC)
    for x in range(TX + 5, 32):  # ligação envidraçada
        for z in (TZ - 2, TZ + 2):
            k.fill(c, x, 4, z, x, 5, z, "minecraft:tinted_glass")

    # Pisos da torre, escada de mão e escadaria dentro do fuste.
    for y in (6, 11, 15):
        for x in range(TX - 2, TX + (3 if y < 15 else 6)):
            for z in range(TZ - 2, TZ + 3):
                if (x, y, z) in void:
                    k.put(c, x, y, z, FLOOR)
    for x in range(TX + 6, 41):
        y = AX - x - 2
        for z in range(TZ - 1, TZ + 2):
            k.put(c, x, y, z, k.stair("minecraft:polished_blackstone_stairs", "west"))
    ladder(c, TX, 3, 15, TZ - 2, "south")
    # Portas: praça a oeste, ligação com a torre e eclusa ao sul.
    k.door(c, TX - 3, 3, TZ, DOOR, "east")
    k.put(c, TX - 3, 5, TZ, "minecraft:tinted_glass")
    for x in (TX + 3, 34):
        for z in range(TZ - 1, TZ + 2):
            for y in (3, 4, 5):
                k.put(c, x, y, z, AIR if y < 5 and z == TZ else "minecraft:white_concrete")
        k.door(c, x, 3, TZ, DOOR, "east")
    airlock(c, 40, 3, TZ + 12, "south", 4, 2, 3, "minecraft:white_concrete", LCONC, None, BLUE)

    # Refletor no alto, coaxial com o fuste, e o secundário no foco.
    C = (TX, 23, TZ)
    refletor(c, C, (-1, 1, 0), 6.5, 1.9)
    for x, z in {(p[0], p[2]) for p in torre}:  # berço: fecha o vão entre a torre e as costas do espelho
        y = 28
        while y > 12 and c.blocks.get((x, y, z), (AIR,))[0] == AIR:
            y -= 1
        while y > 12 and c.blocks[x, y, z][0] in (MIRROR, LEAD, LCONC, BLACK, "minecraft:smooth_quartz"):
            y -= 1
        while y > 12 and c.blocks.get((x, y, z), (AIR,))[0] == AIR and (x, y, z) not in void:
            k.put(c, x, y, z, "minecraft:white_concrete")
            y -= 1
    f = (TX - 5, 28, TZ)
    for p in ((TX - 5, 19, TZ), (TX, 24, TZ - 6), (TX, 24, TZ + 6)):
        strut(c, f, p, ALUFENCE, True)
    for p in (f, (f[0] + 1, f[1] - 1, f[2]), (f[0] + 1, f[1], f[2]), (f[0], f[1] - 1, f[2])):
        k.put(c, *p, HOT if p == f else LEAD)
    for s in (-1, 1):  # munhões
        for i, (x, y) in enumerate(((TX, 20), (TX + 1, 20), (TX, 21), (TX + 1, 21), (TX + 1, 22))):
            k.put(c, x, y, TZ + s * 4, HOT if i in (2, 3) else LEAD)

    # Pé do fuste, apoio externo e caminhos.
    ladder(c, 29, 3, 7, TZ + 3, "south")   # acesso de manutenção à cobertura da ligação
    k.put(c, 29, 7, TZ + 3, AIR)
    paineis(c, land, 52, 19, 2, 4, "west"), paineis(c, land, 52, 36, 2, 4, "west")
    tanque(c, land, 32, 12, 6), tanque(c, land, 38, 12, 5)
    for x in range(4, TX - 3):
        for s in (-1, 1):
            if (x, TZ + s) in land.h:
                k.put(c, x, land.top(x, TZ + s), TZ + s, MB)
    for z in range(46, 56):
        for x in range(38, 43):
            if (x, z) in land.h:
                k.put(c, x, land.top(x, z), z, "minecraft:smooth_quartz" if x in (38, 42) else MB)
    for x, z, r in ((55, 29, 1), (47, 10, 2), (54, 46, 2), (30, 52, 1)):
        if (x, z) in land.h:
            boulder(c, x, land.top(x, z), z, r, [MS, MC, BASALT], rng)
    # Arcas: câmara do refletor e sala de dados na ala norte.
    arca(c, TX, 16, TZ + 1, "north")
    arca(c, 40, 3, TZ - 10, "south")
    interior_a(c, void, rng)
    return trim(c)


def interior_a(c, void, rng):
    """Sala de observação no pé do fuste; dados ao norte; vida, copa e trajes ao sul; alojamento e controle na torre."""
    v = {p for p in void if p[0] >= 34}
    parede(c, v, lambda x, z: z == 24, 7, lambda x, z: x in (36, 37, 38, 42, 43, 44, 45))
    parede(c, v, lambda x, z: z == 33, 7, lambda x, z: x in (43, 44, 45, 46))
    parede(c, v, lambda x, z: z == 37 or x in (39, 41) and 34 <= z <= 36, 7)
    # Pé da escadaria: cheio até o piso, com gavetões de chumbo; faixa de cobre marca o meridiano.
    for x in range(37, 40):
        k.fill(c, x, 3, TZ - 1, x, AX - x - 3, TZ + 1, LEAD if x % 2 else LCONC)
    for x in list(range(26, 34)) + [35, 36] + list(range(41, 48)):
        k.put(c, x, G, TZ, "minecraft:waxed_cut_copper")
    porta(c, 40, 24, "north"), porta(c, 40, 33, "south"), porta(c, 40, 37, "south")
    porta(c, 39, 35, "west"), porta(c, 41, 35, "east")
    # Mesa de projeção: a imagem do Sol sai elíptica, porque o feixe chega a 45 graus.
    for a in range(-2, 3):
        for b in range(-1, 2):
            e = (a / 2.4) ** 2 + (b / 1.35) ** 2
            k.put(c, 44 + a, 3, TZ + b, "minecraft:yellow_concrete" if e < .4 else HOT if e < 1 else QZ)
    k.put(c, 43, 4, TZ + 1, S("minecraft:polished_blackstone_button", face="floor", facing="north", powered=False))
    k.put(c, 45, 4, TZ, S("minecraft:polished_blackstone_button", face="floor", facing="east", powered=False))
    for x in range(42, 47):
        k.put(c, x, 3, 25, k.stair(QSTAIR, "north")), k.put(c, x, 3, 32, k.stair(QSTAIR, "south"))
    k.put(c, 47, 3, 26, S("minecraft:lectern", facing="west", has_book=False, powered=False))
    for z in (25, 32):  # lunetas nas janelas da sombra
        k.put(c, 35, 3, z, LCONC), k.put(c, 35, 4, z, S("minecraft:lightning_rod", facing="west", powered=False, waterlogged=False))
        k.put(c, 37, 3, z, QZ), k.put(c, 37, 4, z, "ad_astra:mercury_globe" if z == 25 else S("supplementaries:globe", facing="north"))
    eq(c, 47, 4, 32, "ad_astra:oxygen_sensor", facing="west", detection_type="temperature"), k.put(c, 47, 3, 32, QZ)
    hall = sala_de(c, v, lambda x, z: 25 <= z <= 32)
    luzes(c, hall, 3, 3)
    # Dados.
    dados = sala_de(c, v, lambda x, z: z <= 23)
    for x in (38, 42):
        for z in (20, 21):
            RACK2(c, x, 3, z, "south") if z == 21 else RACK(c, x, 3, z, "south")
    mobilia(c, dados, 3, [(40, 23), (40, 22), (40, 21), (40, 20), (39, 18), (41, 18), (39, 19), (41, 19)],
            [posto("computercraft:computer_normal"), posto(), posto("computercraft:computer_normal"), RACK, RACK2, RACK,
             RACK2, RACK, Q("computercraft:disk_drive", em=QZ), Q("computercraft:printer", em=QZ), posto("computercraft:computer_normal"),
             posto(), ESTANTE, B(F("cluttered:card_index", part="1", waterlogged=False))], (-1, 1))
    luzes(c, dados, 3, 3)
    # Suporte de vida.
    vida = sala_de(c, v, lambda x, z: x <= 38 and 34 <= z <= 36)
    mobilia(c, vida, 3, [(38, 35), (37, 35)],
            [Q("ad_astra:oxygen_distributor", face="floor"), Q("mekanism:electrolytic_separator"), Q("mekanism:basic_fluid_tank", COLD),
             Q("ad_astra:water_pump"), Q("ad_astra:oxygen_loader"), Q("ad_astra:energizer"), Q("powah:energy_cell_basic", LEAD), CAIXA])
    for x, z in vida:
        if z == 34 and k.is_air(c, x, 6, z):
            k.put(c, x, 6, z, COLD)
    luzes(c, vida, 3, 1 if len(vida) < 9 else 2)
    # Copa.
    copa = sala_de(c, v, lambda x, z: x >= 42 and 34 <= z <= 36)
    k.put(c, 44, 3, 35, MESA), k.put(c, 44, 4, 35, "refurbished_furniture:plate")
    k.put(c, 45, 3, 35, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    mobilia(c, copa, 3, [(42, 35), (43, 35), (43, 34)], [GELADEIRA, PIA, FOGAO, MICRO, GAVETA, VASO], (0, 1))
    luzes(c, copa, 3, 2)
    # Trajes e eclusa.
    trajes = sala_de(c, v, lambda x, z: 38 <= z <= 40)
    mobilia(c, trajes, 3, [(40, 38), (40, 39), (40, 40)], [ROUPEIRO, ROUPEIRO, CAIXA, ROUPEIRO, ROUPEIRO, B(k.stair(QSTAIR, "north")), TAMBOR], (-1, 0))
    luzes(c, trajes, 3, 2)
    # Torre: depósito, alojamento, controle dos heliostatos e câmara do refletor.
    piso = {(x, z) for x in range(TX - 2, TX + 3) for z in range(TZ - 2, TZ + 3)} - {(TX, TZ - 2)}
    passa = [(x, TZ) for x in range(TX - 2, TX + 3)] + [(TX, TZ - 1)]
    mobilia(c, piso, 3, passa, [TAMBOR2, PRATELEIRA, TAMBOR, PRATELEIRA, TAMBOR2, CAIXA, PRATELEIRA, TAMBOR, CAIXA], (0, 1))
    k.put(c, TX - 2, 5, TZ - 2, CEIL), k.put(c, TX + 2, 5, TZ, CEIL)
    bunk(c, TX - 1, 7, TZ + 2, "west", "orange"), bunk(c, TX + 1, 7, TZ + 2, "east", "orange"), bunk(c, TX + 2, 7, TZ - 1, "north", "cyan")
    for z in (TZ - 2, TZ - 1):
        ROUPEIRO(c, TX - 2, 7, z, "east")
    CRIADO(c, TX - 2, 7, TZ + 1, "east")
    k.put(c, TX, 10, TZ, CEIL), k.put(c, TX, 7, TZ + 1, "minecraft:cyan_carpet"), k.put(c, TX, 7, TZ, "minecraft:cyan_carpet")
    console(c, TX - 2, 12, TZ + 2, "north", 5)
    for z in (TZ - 2, TZ + 1):
        RACK(c, TX - 2, 12, z, "east")
    k.put(c, TX + 2, 12, TZ - 2, QZ), k.put(c, TX + 2, 13, TZ - 2, S("supplementaries:globe", facing="south"))
    RACK2(c, TX + 2, 12, TZ + 1, "west")
    k.put(c, TX, 14, TZ, CEIL)
    k.put(c, TX + 2, 16, TZ - 2, LCONC), k.put(c, TX + 2, 17, TZ - 2, "minecraft:tinted_glass")
    k.put(c, TX - 2, 16, TZ + 2, S("minecraft:barrel", facing="up", open=False))
    # Luz no fuste: lanternas embutidas dos dois lados, a cada três degraus, e na câmara.
    for x in range(TX + 6, 40, 3):
        for z in (TZ - 2, TZ + 2):
            if AX - x > 7:
                k.put(c, x, AX - x, z, "minecraft:sea_lantern")
    for z in (TZ - 3, TZ + 3):
        k.put(c, TX + 2, 18, z, "minecraft:sea_lantern")
    k.put(c, 28, 5, TZ, CEIL), k.put(c, 31, 5, TZ, CEIL)
    # Escotilha: escada de mão da câmara até a face do espelho.
    x, z = TX - 2, TZ - 2
    t = max(y for y in range(16, 28) if c.blocks.get((x, y, z), (AIR,))[0] in (MIRROR, QZ, LEAD, BLACK))
    for y in range(16, t):
        if not k.full_block(c.blocks.get((x - 1, y, z), (AIR,))[0]):
            k.put(c, x - 1, y, z, LEAD)
    ladder(c, x, 16, t - 1, z, "east")
    k.put(c, x, t, z, S("ad_astra:steel_trapdoor", facing="east", half="top", open=False, powered=False, waterlogged=False))


# ----------------------------------------------------------------------------- b: coronógrafo

OX, OZ = 35, 29          # centro do arco externo da meia-lua
IX, IR, OR = 27, 12.5, 16
DX, DY, DR = 12, 17, 9  # disco ocultador
RX, RR = 43, 29          # trilho: centro no refletor


@template("mercury_solar_observatory_f19b", floors=[("Meia-lua", 2, 5, 4), ("Fenda e galeria do instrumento", 6, 11, 8)])
def coronografo():
    rng = random.Random(1912)
    c = canvas(59, 30, 59)
    Z = OZ

    def din(x, z):
        return math.hypot(x - IX, z - Z) - IR

    def hill(x, z):
        r = math.hypot(x - OX, z - Z)
        back = 6 * smooth((r - 15) / 3) * smooth((x - 42) / 8) * (.6 + .6 * noise(44, x, z, 6))
        side = max(0, 6 * noise(45, x, z, 8) - 2) * smooth((abs(z - Z) - 19) / 3) * smooth(abs(x - 35) / 5 - .8)
        west = 2.6 * noise(46, x, z, 5) * smooth((math.hypot(x - RX, z - Z) - 33) / 3)
        return back + side + west

    land = Land(c, G, 421, [(1, 9, 32, 49, 16), (12, 3, 58, 55, 22)], hill, [(30, 44, 40, 58, G, 3), (20, 5, 46, 11, G, 3)],
                mix(23, (BASALT, .74), (MC, .7), MS), MS, MS, amp=3.6, ease=3, clear=30)
    # O eclipse no piso: umbra escura, coroa clara e raios.
    for (x, z), y in land.h.items():
        r, a = math.hypot(x - IX, z - Z), math.degrees(math.atan2(z - Z, x - IX)) % 360
        if y > G or r > IR + .5:
            continue
        ray = min(a % 15, 15 - a % 15) * math.pi / 180 * r < .5
        s = "minecraft:polished_blackstone" if r < 8.6 else "minecraft:smooth_quartz" if r < 9.7 else HOT if ray and r < 11.5 else MP
        k.put(c, x, y, z, s)

    # Meia-lua: telhado em lâmina, mais alto no meio e na beira côncava, com chifres maciços.
    def topo(x, z):
        d = abs(z - Z)
        t = 6.5 + 4.5 * (1 - d / 15) * (1 - max(0, din(x, z)) / 14)
        if d <= 7 and x >= 38:
            t = max(t, 13 - abs(x - 46) * (.62 if x < 46 else 1))
        if x < 32:
            t = 2.5 + (t - 2.5) * max(0, (x - 22) / 10)
        return t
    planta = {(x, z) for x in range(24, 53) for z in range(10, 49) if math.hypot(x - OX, z - Z) <= OR + .3 and din(x, z) > 0}
    corpo = {(x, z) for x, z in planta if x >= 31}
    borda = {p for p in planta if any((p[0] + a, p[1] + b) not in planta for a, b in N8)}
    poco = {(x, z) for x, z in planta if x < 47 and abs(z - Z) <= 6}   # fenda aberta para o céu
    cells = {(x, y, z) for x, z in corpo for y in range(G, int(topo(x, z)) + 1) if (x, z) not in poco or y <= 6}
    outer = {p for p in borda if din(*p) > 1.2}

    def wall(x, y, z):
        if y == G:
            return LCONC
        if (x, z) in poco:
            return FLOOR if y == 6 else "minecraft:white_concrete"
        if y == int(topo(x, z)):
            return LEAD if (x, z) in borda else "minecraft:smooth_quartz"
        return "minecraft:white_concrete"
    skin, void = casca(c, cells, wall, FLOOR)
    for x, z in planta - corpo:
        t = topo(x, z)
        k.fill(c, x, G - 1, z, x, int(t), z, "minecraft:white_concrete")
        k.put(c, x, int(t), z, LEAD if (x, z) in borda else "minecraft:smooth_quartz")
    for x, z in planta - poco:  # meia altura para o telhado não serrilhar
        t = topo(x, z)
        if t - int(t) >= .5:
            k.put(c, x, int(t) + 1, z, k.slab(LEADSLAB if (x, z) in borda else QSLAB), keep=True)
    # Venezianas da fenda: duas lâminas brancas que passam do telhado.
    for x in range(37, 52):
        for z in (Z - 7, Z + 7):
            if (x, z) in planta:
                t = round(topo(x, z)) + 1
                k.fill(c, x, 6, z, x, t, z, "minecraft:white_concrete")
                k.put(c, x, t, z, LEAD)
    # Fachada côncava de vidro escuro entre montantes; fenda aberta no eixo.
    for x, z in borda & corpo:
        a = math.degrees(math.atan2(z - Z, x - IX))
        if din(x, z) <= 1.2 and abs(z - Z) > 7:
            if abs(a % 9 - 4.5) < 3.2:
                for y in range(4, int(topo(x, z)) - 1):
                    k.put(c, x, y, z, "minecraft:tinted_glass")
        elif (x, z) in outer and land.top(x, z) <= G + 1 and abs(x - OX) > 3 and abs(a % 14 - 7) < 3:
            for y in (4, 5):
                k.put(c, x, y, z, "minecraft:tinted_glass")
        if din(x, z) <= 1.2 and abs(z - Z) <= 6 and (z - Z) % 3:
            for y in (4, 5):
                k.put(c, x, y, z, "minecraft:tinted_glass")

    # Refletor primário na fenda, voltado para o disco e para o céu.
    C = (43, 12, Z)
    n = refletor(c, C, (-.82, .57, 0), 5.5, 1.6)
    for s in (-1, 1):
        for x in range(43, 46):
            k.fill(c, x, 7, Z + s * 5, x, 5 + (x - 41) * 2, Z + s * 5, LEAD, keep=True)
        k.fill(c, 44, 11, Z + s * 6, 45, 12, Z + s * 6, HOT)
    f = tuple(round(a + b * 6.5) for a, b in zip(C, n))
    for p in ((41, 7, Z), (41, 13, Z - 5), (41, 13, Z + 5)):
        strut(c, f, p, ALUFENCE, True)
    k.put(c, *f, HOT), k.put(c, f[0], f[1] - 1, f[2], LEAD), k.put(c, f[0] + 1, f[1], f[2], LEAD)

    # Trilho curvo: lastro claro, dois boletos de aço e marcas de hora.
    for (x, z), y in land.h.items():
        r, a = math.hypot(x - RX, z - Z), math.degrees(math.atan2(z - Z, RX - x))
        if abs(a) > 47 or abs(r - RR) > 3.4:
            continue
        for v in range(max(0, y - 1), G + 1):
            k.put(c, x, v, z, MB)
        for v in range(G + 1, y + 1):
            k.put(c, x, v, z, AIR)
        d = abs(r - RR)
        mark = min(a % 7.5, 7.5 - a % 7.5) * math.pi / 180 * r < .5
        k.put(c, x, G + 1, z, HOT if mark and d > 2.4 else "minecraft:smooth_quartz" if d > 2.4 else LCONC if mark else MB)
        if 1 <= d < 2 or abs(a) > 45.6:
            k.put(c, x, G + 2, z, MIRROR if abs(a) <= 45.6 else HOT)
    # Carro com cabine baixa.
    for x in range(9, 20):
        for z in range(Z - 5, Z + 6):
            e = max(abs(x - 14) - 3, 0) + max(abs(z - Z) - 3, 0)
            if e <= 2:
                k.put(c, x, 5, z, LEAD if abs(x - 14) == 5 or abs(z - Z) == 5 or e == 2 else LCONC)
    for x in (12, 16):
        for z in (Z - 4, Z, Z + 4):
            k.put(c, x, 4, z, "create:industrial_iron_block")
    # Braço em arco: foice que sai do carro, abraça o disco pelo sul e o segura no topo.
    for a in range(-13, 14):
        for b in range(-13, 13):
            r = math.hypot(a, b)
            t = math.degrees(math.atan2(a, -b))       # 0 embaixo, 90 ao sul, 180 no topo, negativo ao norte
            if not (-58 <= t <= 180) or DY + b < 5:
                continue
            f = max(0, t) / 180
            out, wide = 12.6 - .5 * f, 2 if f < .3 else 1
            lo = 10.1 + .4 * f
            if lo <= r <= out:
                for w in range(-wide, wide + 1):
                    k.put(c, DX + w, DY + b, Z + a, HOT if t < -42 else "minecraft:smooth_quartz")
    for w in (-1, 0, 1):  # contrapeso ao norte e mancais do disco
        for a in range(-12, -8):
            for b in range(-7, -3):
                if math.hypot(a, b) > 10.2:
                    k.put(c, DX + w, DY + b, Z + a, LCONC if b in (-7, -4) else HOT)
    for q in (9, 10, 11):
        k.fill(c, DX, DY + q, Z - 1, DX, DY + q, Z + 1, LEAD), k.fill(c, DX, DY - q, Z - 1, DX, DY - q, Z + 1, LEAD)
        k.fill(c, DX, DY - 1, Z + q, DX, DY + 1, Z + q, LEAD)
    # Disco ocultador: face quente com raios de chumbo, face de sombra lisa.
    for a in range(-DR, DR + 1):
        for b in range(-DR, DR + 1):
            r, t = math.hypot(a, b), math.degrees(math.atan2(b, a))
            if r > DR + .4:
                continue
            ray = min(t % 45, 45 - t % 45) * math.pi / 180 * r < .5
            hot = LEAD if r > DR - .6 else HOT if abs(r - 5) < .5 else LEAD if ray or r < 2.4 else BLACK
            k.put(c, DX - 1, DY + b, Z + a, hot)
            k.put(c, DX, DY + b, Z + a, LEAD if r > DR - .6 else BLACK)

    # Mezanino atrás do refletor, escada, eclusa e porta para a fenda.
    for x in range(47, 51):
        for z in range(Z - 6, Z + 7):
            if (x, 6, z) in void:
                k.put(c, x, 6, z, FLOOR)
    for z in range(Z - 6, Z + 7):
        for y in range(7, 12):
            if y <= topo(47, z):
                k.put(c, 47, y, z, "minecraft:white_concrete")
    k.door(c, 47, 7, Z, DOOR, "west")
    k.fill(c, 47, 3, Z + 2, 47, 5, Z + 2, LCONC)
    ladder(c, 48, 3, 6, Z + 2, "east")
    airlock(c, OX, 3, Z + 16, "south", 4, 2, 3, "minecraft:white_concrete", LCONC, None, BLUE)
    k.fill(c, OX - 1, 3, Z + 15, OX + 1, 4, Z + 15, AIR)
    for z in range(Z + 21, 58):
        for x in range(OX - 2, OX + 3):
            if (x, z) in land.h:
                k.put(c, x, land.top(x, z), z, "minecraft:smooth_quartz" if abs(x - OX) == 2 else MB)

    paineis(c, land, 30, 7, 6, 2, "south")
    tanque(c, land, 45, 50, 6), tanque(c, land, 26, 49, 5)
    aletas(c, land, 40, 8, 3, "x", 3, 1)
    for x, z, r in ((8, 13, 2), (54, 12, 2), (50, 47, 1), (10, 46, 2)):
        if (x, z) in land.h:
            boulder(c, x, land.top(x, z), z, r, [MS, MC, BASALT], rng)
    arca(c, 46, 7, Z + 5, "north")
    arca(c, 35, 3, 15, "south")
    interior_b(c, void, rng)
    return trim(c)


def interior_b(c, void, rng):
    """Corredor curvo junto ao vidro do pátio; salas em leque atrás dele e duas pontas de planta inteira."""
    v = {p for p in void if p[1] <= 5}
    Z = OZ

    def raio(x, z):
        return math.hypot(x - IX, z - Z)
    norte, sul = Z - 10, Z + 10
    parede(c, v, lambda x, z: 16 <= raio(x, z) < 17.1 and norte < z < sul, 5)
    parede(c, v, lambda x, z: z in (norte, sul) and raio(x, z) < 17.1, 5)
    parede(c, v, lambda x, z: x == 40 and (z <= norte or z >= sul), 5)
    parede(c, v, lambda x, z: z in (Z - 7, Z - 3, Z + 3, Z + 7) and raio(x, z) >= 17, 5, lambda x, z: abs(z - Z) == 3 and 46 <= x <= 48)
    fora_ = lambda x, z: raio(x, z) >= 17  # noqa: E731
    aro = {z: max(x for x in range(40, 47) if 16 <= raio(x, z) < 17.1) for z in range(norte + 1, sul)}
    for z in (Z - 9, Z - 5, Z, Z + 5, Z + 9):
        porta(c, aro[z], z, "east")
    porta(c, 38, norte, "north"), porta(c, 38, sul, "south")
    corredor = sala_de(c, v, lambda x, z: norte < z < sul and raio(x, z) < 16)
    for x, z in corredor:
        if 14.4 <= raio(x, z) < 15.3:
            k.put(c, x, G, z, "minecraft:cyan_terracotta")
    luzes(c, corredor, 3, 2)
    # Ponta sul: trajes e oficina do carro do disco.
    of = sala_de(c, v, lambda x, z: z > sul and x < 40)
    mobilia(c, of, 3, [(38, 40), (38, 41), (35, 44), (35, 43), (36, 43), (37, 42)],
            [ROUPEIRO, ROUPEIRO, ROUPEIRO, B(F("refurbished_furniture:workbench", powered=False)), B(lambda f: S("minecraft:anvil", facing=CW[f])),
             B("create:industrial_iron_block", MIRROR), PRATELEIRA, B(F("minecraft:grindstone", face="floor")), B("create:industrial_iron_block"),
             TAMBOR2, B(HOT, "minecraft:orange_carpet"), CAIXA, PRATELEIRA], (0, 1))
    luzes(c, of, 3, 2)
    # Suporte de vida, a leste da oficina.
    vida = sala_de(c, v, lambda x, z: z > Z + 7 and fora_(x, z) and x > 40)
    d = (aro[Z + 9] + 1, Z + 9)
    mobilia(c, vida, 3, [d, (d[0] + 1, d[1])],
            [Q("ad_astra:oxygen_distributor", face="floor"), Q("mekanism:rotary_condensentrator"), Q("mekanism:basic_chemical_tank", COLD),
             Q("mekanism:electrolytic_separator"), Q("mekanism:basic_fluid_tank", COLD), Q("ad_astra:water_pump"), Q("ad_astra:oxygen_loader"),
             Q("powah:energy_cell_basic", LEAD), CAIXA], (1, 0))
    luzes(c, vida, 3, 2)
    # Copa.
    copa = sala_de(c, v, lambda x, z: Z + 3 < z < Z + 7 and fora_(x, z))
    k.put(c, 46, 3, Z + 5, MESA), k.put(c, 46, 4, Z + 5, S("handcrafted:white_cup", facing="north", pieces="2", waterlogged=False))
    k.put(c, 47, 3, Z + 5, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    d = (aro[Z + 5] + 1, Z + 5)
    mobilia(c, copa, 3, [d, (d[0] + 1, d[1])], [GELADEIRA, GAVETA, PIA, FOGAO, MICRO, GAVETA, None, VASO, B(k.stair(QSTAIR, "south"))], (1, 0))
    luzes(c, copa, 3, 2)
    # Espectrografia: a luz do refletor desce por um tubo e abre em cores na bancada.
    k.fill(c, 45, 6, Z - 1, 45, 9, Z - 1, LEAD), k.put(c, 45, 5, Z - 1, "minecraft:tinted_glass")
    for i, cor in enumerate(("red", "orange", "yellow", "lime", "light_blue")):
        k.put(c, 45 + i, 3, Z - 1, QZ)
        k.put(c, 45 + i, 4, Z - 1, f"minecraft:{cor}_carpet") if i else k.put(c, 45, 4, Z - 1, "minecraft:glass")
    esp = sala_de(c, v, lambda x, z: abs(z - Z) < 3 and fora_(x, z))
    d = aro[Z] + 1
    mobilia(c, esp, 3, [(x, Z) for x in range(d, 50)] + [(48, Z + 1), (49, Z + 1), (49, Z + 2)],
            [posto("computercraft:computer_normal"), CUBA, posto(), ESTANTE, CUBA, RACK], (1, 0))
    luzes(c, esp, 3, 2)
    # Alojamento.
    dor = sala_de(c, v, lambda x, z: Z - 7 < z < Z - 3 and fora_(x, z))
    fundo = max(x for x, z in dor if z == Z - 5)
    d = (aro[Z - 5] + 1, Z - 5)
    for z, x in ((Z - 6, d[0] + 1), (Z - 6, d[0] + 3), (Z - 4, d[0] + 2)):
        if {(x, z), (x + 1, z)} <= dor and all(k.is_air(c, x + i, 3 + j, z) for i in (0, 1) for j in range(3)):
            bunk(c, x, 3, z, "east", "light_gray")
    mobilia(c, dor, 3, [(x, Z - 5) for x in range(d[0], fundo)], [ROUPEIRO, CRIADO, ROUPEIRO, VASO], (1, 0))
    luzes(c, dor, 3, 2)
    # Controle do disco e do trilho.
    ctl = sala_de(c, v, lambda x, z: z < Z - 7 and fora_(x, z) and x > 40)
    d = (aro[Z - 9] + 1, Z - 9)
    mobilia(c, ctl, 3, [d, (d[0] + 1, d[1])], [posto(), posto("computercraft:computer_normal"), posto(), posto("computercraft:computer_normal"), RACK, RACK2,
                                               B(QZ, F("supplementaries:globe")), ESTANTE], (1, -1))
    luzes(c, ctl, 3, 2)
    # Ponta norte: dados.
    dad = sala_de(c, v, lambda x, z: z < norte and x < 40)
    mobilia(c, dad, 3, [(38, 18), (38, 17), (37, 17), (35, 16), (35, 17), (36, 16), (36, 17), (34, 14), (36, 14)],
            [RACK, RACK2, RACK, RACK2, posto("computercraft:computer_normal"), Q("computercraft:disk_drive", em=QZ), posto(),
             Q("computercraft:printer", em=QZ), RACK, B(F("cluttered:card_index", part="1", waterlogged=False)), RACK2], (-1, 0))
    for x in (33, 34):
        k.put(c, x, 3, 16, QZ)
    k.put(c, 33, 4, 16, "supplementaries:book_pile"), k.put(c, 34, 4, 16, S("cluttered:book_open", facing="north", waterlogged=False))
    luzes(c, dad, 3, 2)
    # Galeria do instrumento: janelas para as costas do refletor, bancada longa e ferramentas de alinhamento.
    for z in (Z - 5, Z - 4, Z - 2, Z + 2, Z + 4, Z + 5):
        for y in (8, 9):
            k.put(c, 47, y, z, "minecraft:tinted_glass")
    gal = {(x, z) for x, y, z in void if y == 7 and x >= 48 and k.is_air(c, x, 7, z)} - {(48, Z + 2)}
    mobilia(c, gal, 7, [(48, Z + i) for i in range(-5, 6) if i != 2] + [(49, Z + 2), (49, Z + 1), (49, Z + 3)],
            [B(QZ, F("cluttered:assorted_glass_jars", waterlogged=False)), posto(), B(QZ), posto("computercraft:computer_normal"), CAIXA, posto(), RACK, CAIXA], (0, 1))
    luzes(c, gal, 7, 2)
