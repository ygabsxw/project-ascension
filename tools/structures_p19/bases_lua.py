"""Colônia e mina lunar da Atlas Aerospace: habitat em tubos sob talude de regolito, cava com guincho parado
no meio da subida e uma máquina de lavra que domina o horizonte (escavadeira, catapulta ou pórtico)."""
import random

from structures_p19.espaco_kit import *
from structures_p19.cidade_kit import Land, N4, smooth, heap
from structures_p19.bases import template
from structures_p12.interiors import wardrobe, bookshelf_tall, fridge, desk_with_pc, server_rack, drawer, counter

LOOT = "p12_lunar_colony"
SAND, STONE, COB = "ad_astra:moon_sand", "ad_astra:moon_stone", "ad_astra:moon_cobblestone"
LOOSE, FRAG, SHAT = "rocketnautics:lunar_loose_regolith", "rocketnautics:lunar_fragmented_rock", "rocketnautics:lunar_shattered_regolith"
REG, ROCK, BASALT = "rocketnautics:lunar_regolith", "rocketnautics:lunar_rock", "rocketnautics:lunar_aged_basalt"
MOONB, POLI, RBRICK = "ad_astra:moon_stone_bricks", "ad_astra:polished_moon_stone", "rocketnautics:lunar_regolith_brick"
YEL = "minecraft:yellow_concrete"
YELB = "chipped:bolted_yellow_concrete"
HAZ = "minecraft:black_concrete"
IND = "create:industrial_iron_block"
LEAD = "immersiveengineering:concrete_leaded"
COIL = "minecraft:waxed_cut_copper"
STEPS = "immersiveengineering:stairs_steel_scaffolding_standard"
BELT = "minecraft:deepslate_tile_stairs"
WGLASS = "minecraft:light_blue_stained_glass"
BLUE = S("simplylight:illuminant_light_blue_block_on", on=True)
WHITE_SLAB = "minecraft:smooth_quartz_slab"
CAP = "ad_astra:moon_stone_brick_slab"
G = 2


# ------------------------------------------------------------------------------ terreno

def moonland(c, seed, hill, pads=(), amp=4.5, ease=5):
    """Regolito escuro da planície; o que sobe acima dela mostra as camadas do corte."""
    def surf(x, z, y):
        n = noise(seed + 40, x, z, 6)
        if y >= G + 2:
            return LOOSE if n > .42 else SAND
        return COB if n > .8 else LOOSE if n < .16 else SAND
    L = Land(c, G, seed, [(0, 0, c.sx - 1, c.sz - 1, 9)], hill=hill, pads=pads, surf=surf, sub=SAND, rock=STONE, amp=amp, ease=ease)
    for (x, z), y in L.h.items():
        low = min(L.h.get((x + a, z + b), y) for a, b in N4)
        if y - low >= 2:
            for v in range(low + 1, y + (y - low > 3)):
                k.put(c, x, v, z, strata(v, x, z))
    return L


def strata(y, x=0, z=0):
    y += noise(77, x, z, 9) > .62
    return STONE if y <= 4 else FRAG if y <= 6 else ROCK if y == 7 else SHAT


def close(c):
    """Fecha o modelo: a areia nunca fica como bloco mais baixo da coluna nem sobre vão."""
    trim(c)
    low = {}
    for x, y, z in c.blocks:
        low[x, z] = min(y, low.get((x, z), 99))
    for (x, y, z), b in list(c.blocks.items()):
        if b[0] == SAND and (y == low[x, z] or k.is_air(c, x, y - 1, z)):
            k.put(c, x, y, z, STONE)
    return c


def waves(seed, amp=1.6):
    return lambda x, z: max(0, (noise(seed, x, z, 9) - .45) * 2 * amp)


def benches(d, width=2.0, step=3, count=3, crest=2.5, fall=1.0):
    """Altura do banco a uma distância d da borda do fundo da cava."""
    if d <= 0:
        return 0
    n = int(d // width) + 1
    if n < count:
        return n * step
    over = d - (count - 1) * width - crest
    return max(0, count * step - max(0, over) * fall)


def spoil(c, L, x, z, r, h, seed=1):
    """Cone de minério solto."""
    rng = random.Random(seed)
    for a in range(-r - 1, r + 2):
        for b in range(-r - 1, r + 2):
            t = round((1 - math.hypot(a, b) / (r + .6)) * h * 1.15 + (noise(seed, x + a, z + b, 2.5) - .5) * 1.2)
            y0 = L.top(x + a, z + b)
            for v in range(1, min(t, h) + 1):
                if not k.is_air(c, x + a, y0 + v, z + b):
                    break
                k.put(c, x + a, y0 + v, z + b, rng.choice([SHAT, LOOSE, LOOSE, FRAG]))


def litter(c, L, pts, seed):
    rng = random.Random(seed)
    for x, z, r in pts:
        boulder(c, x, L.top(x, z) + 1, z, r, [STONE, COB, FRAG], rng)


# ------------------------------------------------------------------------------ habitat semienterrado

def skin(x, y, z):
    a = (x + z) % 6
    return STEEL if a == 0 else PLATE if y <= G + 2 else BLUE if y == G + 5 and a == 3 else WHITE


def mound(c, H, L, skip, slope=1.05, thick=1, seed=6, R=9):
    """Talude de regolito sobre os tubos. Onde a máscara skip corta o talude nasce um muro de arrimo."""
    tops = {}
    for x, y, z in H.cells:
        if y > G:
            tops[x, z] = max(tops.get((x, z), 0), y)
    off = [(u, v, slope * max(0, math.hypot(u, v) - .5)) for u in range(-R, R + 1) for v in range(-R, R + 1) if math.hypot(u, v) <= R]
    high = {}
    for (x, z) in L.h:
        if skip(x, z):
            continue
        h = max((tops[x + u, z + v] + thick - q for u, v, q in off if (x + u, z + v) in tops), default=0)
        if h:
            high[x, z] = max(L.top(x, z), round(h + (noise(seed, x, z, 4) - .5) * 1.1)) if (x, z) not in tops else max(tops[x, z] + 1, round(h))
    for (x, z), h in high.items():
        wall = any(skip(x + a, z + b) for a, b in N4) and h > G + 1
        for y in range(G + 1, h + 1):
            if (x, y, z) in H.cells:
                continue
            n = noise(seed + 9, x, z, 4)
            k.put(c, x, y, z, MOONB if wall else SHAT if n > .72 else LOOSE, keep=not wall)
        if wall:
            k.put(c, x, h + 1, z, k.slab(CAP), keep=True)
    return high


def portal(c, side, x, z, r, cy, depth=3, door=True):
    """Boca do tubo: anel branco saliente, arco de luz azul e eclusa ou janela panorâmica. (x, z) fica no plano da boca."""
    dx, dz = VEC[side]
    px, pz = (0, 1) if dx else (1, 0)
    n = math.ceil(r) + 2
    for q in (-1, 0, 1):
        for a in range(-n, n + 1):
            for y in range(G + 1, cy + n + 1):
                d = math.hypot(a, y - cy)
                X, Z = x + px * a + dx * q, z + pz * a + dz * q
                if r + .35 < d <= r + 1.35:
                    k.put(c, X, y, Z, WHITE)
                elif q == 1 and r - .65 < d <= r + .35:
                    k.put(c, X, y, Z, BLUE if y > cy else IRON)
                elif q == 0 and d <= r + .35:
                    glass = not door and d < r - .4 and a % 3 and y > G + 1 or door and abs(a) == 3 and G + 2 <= y <= G + 4
                    k.put(c, X, y, Z, WGLASS if glass else WHITE)
                elif q == 1 and d <= r - .65:
                    k.put(c, X, y, Z, AIR)
    for a in (-n + 1, n - 1):
        for q in (0, 1):
            k.fill(c, x + px * a + dx * q, G + 1, z + pz * a + dz * q, x + px * a + dx * q, G + 1, z + pz * a + dz * q, STEEL)
    if door:
        ax, az = airlock(c, x, G + 1, z, side, depth, 2, 3, WHITE, PLATE, roof=YEL, stripe=BLUE)
        for d in range(1, 4):
            for a in range(-2, 3):
                X, Z = ax + dx * d + px * a, az + dz * d + pz * a
                if k.inb(c, X, G, Z) and not k.is_air(c, X, G, Z):
                    k.put(c, X, G, Z, POLI if abs(a) < 2 else HAZ if d % 2 else YEL)
                    for y in range(G + 1, G + 5):
                        if (d, y) != (1, G + 4):
                            k.put(c, X, y, Z, AIR)
        k.fill(c, x - dx, G + 1, z - dz, x - dx, G + 2, z - dz, AIR)
        return ax, az


def gate(side, x, z, half=8, out=9):
    """Máscara do pátio diante de uma boca."""
    dx, dz = VEC[side]
    def f(a, b):
        d = (a - x) * dx + (b - z) * dz
        w = abs((a - x) * dz + (b - z) * dx)
        return 0 < d <= out and w <= half
    return f


def skylight(c, H, high, x, z):
    """Claraboia: caixa branca que fura o talude, com cinta de vidro e tampa."""
    top = max(y for a, y, b in H.cells if (a, b) == (x, z))
    h = max(high.get((x + a, z + b), G) for a in (-1, 0, 1) for b in (-1, 0, 1))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for y in range(top + 1, h + 2):
                k.put(c, x + a, y, z + b, AIR if not a and not b else WGLASS if y == h + 1 and abs(a) + abs(b) == 1 else WHITE)
            k.put(c, x + a, h + 2, z + b, k.slab(RIM) if a or b else BLUE)
    k.put(c, x, top, z, WGLASS)


def vents(c, high, x, z, h=2):
    y = high.get((x, z), G)
    k.fill(c, x, y + 1, z, x, y + h, z, STEEL)
    k.put(c, x, y + h + 1, z, "factory_blocks:vent")


def panels(c, L, x1, z1, x2, z2):
    """Mesa solar baixa sobre pés."""
    y = max(L.top(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)) + 3
    for x in (x1 + 1, x2 - 1):
        k.fill(c, x, L.top(x, (z1 + z2) // 2) + 1, (z1 + z2) // 2, x, y - 1, (z1 + z2) // 2, STEELSCAF)
    solar(c, x1, y, z1, x2, z2, "x")


# ------------------------------------------------------------------------------ interiores

class E:
    """Máquina de catálogo dentro de uma lista de mobília: vira eq(), vazia e desligada."""

    def __init__(self, block, **props):
        self.block, self.props = block, props

    def put(self, c, x, y, z, f):
        props = dict(self.props)
        if "facing" in states()[self.block] and "facing" not in props:
            props["facing"] = f if f in states()[self.block]["facing"] else "south_west"
        if self.block == "create:item_vault":
            props.pop("facing", None)
        eq(c, x, y, z, self.block, **props)


BOX = "factory_blocks:metalbox"
BANCADA = "minecraft:smooth_quartz"
CADEIRA = lambda d: S("refurbished_furniture:birch_chair", facing=d, tucked=False)  # noqa: E731
MESA = S("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False)
BARRIL = S("minecraft:barrel", facing="up", open=False)
SHELF = lambda f: S("another_furniture:birch_shelf", facing=f, horizontal="single")  # noqa: E731
SOFA = lambda t: (lambda f: S("another_furniture:blue_sofa", facing=f, type=t))  # noqa: E731
PC = lambda f: [k.stair("minecraft:polished_andesite_stairs", OPP[f], "top"), E("computercraft:computer_normal")]  # noqa: E731
TELA = lambda f: [k.stair("minecraft:polished_andesite_stairs", OPP[f], "top"), E("computercraft:monitor_normal")]  # noqa: E731
CAMA, BELICHE = "cama", "beliche"


def amostra(rock):
    """Amostra catalogada sob redoma quadrada."""
    return lambda f: [BANCADA, rock, k.slab("minecraft:smooth_quartz_slab")]


def pilha(*states_):
    return lambda f: list(states_)


def pia(f):
    return S("refurbished_furniture:white_kitchen_sink", facing=f)


def gaveta(f):
    return S("refurbished_furniture:white_kitchen_drawer", facing=f, open=False)


def fogao(f):
    return S("refurbished_furniture:light_stove", facing=f, open=False)


def micro(f):
    return [S("refurbished_furniture:white_kitchen_cabinetry", facing=f, shape="default"), S("refurbished_furniture:light_microwave", facing=f, open=False)]


def traje(f):
    """Nicho de traje: suporte, visor e tampa."""
    return [IRON, WGLASS, k.slab(RIM)]


def livre(c, x, y, z):
    return k.inb(c, x, y, z) and k.is_air(c, x, y, z) and (x, y, z) not in k.protected(c)


def mobilia(c, cells, itens, y=G + 1):
    """Encosta os itens na parede, na ordem das células (x, z, face para a sala). None deixa vão."""
    itens = list(itens)
    for x, z, f in cells:
        if not itens:
            break
        dx, dz = VEC[f]
        px, pz = VEC[CW[f]]
        if not livre(c, x, y, z) or not livre(c, x, y + 1, z):
            continue
        it = itens[0]
        if it == CAMA:
            if not livre(c, x + dx, y, z + dz):
                continue
            k.put(c, x, y, z, S("minecraft:light_blue_bed", facing=OPP[f], part="head", occupied=False))
            k.put(c, x + dx, y, z + dz, S("minecraft:light_blue_bed", facing=OPP[f], part="foot", occupied=False))
        elif it == BELICHE:
            if not all(livre(c, x + px * a, y + v, z + pz * a) and not k.is_air(c, x + px * a, y - 1, z + pz * a) for a in (0, 1) for v in range(3)):
                continue
            bunk(c, x, y, z, CW[f], "light_blue", "birch")
        elif it is not None:
            st_ = it(f) if callable(it) else it
            for i, b in enumerate(st_ if isinstance(st_, list) else [st_]):
                if isinstance(b, E):
                    b.put(c, x, y + i, z, f)
                elif b is not None and livre(c, x, y + i, z):
                    k.put(c, x, y + i, z, b)
        itens.pop(0)
    if itens:
        print(f"      sobraram {len(itens)} itens na sala em {cells[:1]}")


def beira(H, test, face=None, y=G + 1, key=None):
    """Células de piso encostadas na casca de um tubo, com a face voltada para dentro."""
    chao = {(x, z) for x, v, z in H.void if v == y}
    out = []
    for x, z in chao:
        if not test(x, z):
            continue
        for f in H4:
            dx, dz = VEC[f]
            if (x - dx, z - dz) not in chao and (x + dx, z + dz) in chao and (face is None or f == face):
                out.append((x, z, f))
                break
    return sorted(out, key=key or (lambda q: (q[0] + q[1], q[0])))


def divisoria(c, H, axis, a, face, test=lambda x, z: True, y=G + 1):
    """Antepara no plano do eixo, com porta no meio do vão, bandeira de vidro e luz azul em cima."""
    i = 0 if axis == "x" else 2
    cells = [q for q in H.void if q[i] == a and q[1] >= y and test(q[0], q[2])]
    for q in cells:
        if k.is_air(c, *q):
            k.put(c, *q, STEEL if q[1] == y else "minecraft:light_gray_concrete")
    base_ = sorted(q[2 - i] for q in cells if q[1] == y)
    m = base_[len(base_) // 2]
    x, z = (a, m) if axis == "x" else (m, a)
    k.fill(c, x, y, z, x, y + 1, z, AIR)
    k.door(c, x, y, z, DOOR, face)
    k.put(c, x, y + 2, z, WGLASS)
    dx, dz = VEC[face]
    for q in (-1, 1):
        for v in (y, y + 1):
            k.protect(c, (x + dx * q, v, z + dz * q))
    return x, z


def tapete(c, H, test, cor="light_blue", y=G + 1):
    """Passadeira no miolo da sala, longe das paredes e dos móveis."""
    chao = {(x, z) for x, v, z in H.void if v == y}
    for x, z in chao:
        if test(x, z) and all((x + a, z + b) in chao for a in (-2, 0, 2) for b in (-2, 0, 2) if not (a and b)) and livre(c, x, y, z):
            k.put(c, x, y, z, f"minecraft:{cor}_carpet")


def luzes(c, pts, y=G + 1):
    """Luminária sob o teto real de cada ponto."""
    for x, z in pts:
        v = y + 1
        while v < c.sy - 1 and k.is_air(c, x, v + 1, z):
            v += 1
        assert v < c.sy - 1, (x, z)
        k.put(c, x, v, z, CEIL)


def mesas(c, pts, y=G + 1, eixo="x"):
    """Mesa de dois lugares com cadeiras nas pontas do eixo."""
    a, b = ("east", "west") if eixo == "x" else ("south", "north")
    for x, z in pts:
        dx, dz = VEC[a]
        k.put(c, x, y, z, MESA)
        k.put(c, x - dx, y, z - dz, CADEIRA(a))
        k.put(c, x + dx, y, z + dz, CADEIRA(b))
        k.put(c, x, y + 1, z, "refurbished_furniture:plate" if (x + z) % 2 else S("handcrafted:white_cup", facing="north", pieces="2", waterlogged=False))


# ------------------------------------------------------------------------------ guincho e carros

def skipway(c, L, x, z, side, n, stop, y0=G + 1, mast=5, drum=None, lado=1):
    """Guincho inclinado: via 1:1 que sai do fundo da cava, caçamba parada em stop, cabo contínuo até a polia e o tambor."""
    dx, dz = VEC[side]
    px, pz = VEC[CW[side]]
    P = lambda i, w: (x + dx * i + px * w, z + dz * i + pz * w)  # noqa: E731
    for i in range(-1, n + 1):
        y = y0 + i
        for w in (-1, 0, 1):
            X, Z = P(i, w)
            for v in range(y + 1, y + 6):
                k.put(c, X, v, Z, AIR)
            if w:
                k.put(c, X, y, Z, IRON)
                k.put(c, X, y - 1, Z, STEEL)
            else:
                k.put(c, X, y, Z, k.stair(STEPS, side))
                k.put(c, X, y - 1, Z, STEELSCAF)
            if w and i > 2 and i % 4 == 0:
                for v in range(y - 2, G, -1):
                    if not k.is_air(c, X, v, Z):
                        break
                    k.put(c, X, v, Z, STEELSCAF)
    # Cavalete com plataforma, polia e tambor.
    top = y0 + n + mast
    for i in (n + 1, n + 4):
        for w in (-2, 2):
            X, Z = P(i, w)
            for v in range(L.top(X, Z) + 1, top + 1):
                k.put(c, X, v, Z, YEL)
        for w in (-1, 0, 1):
            X, Z = P(i, w)
            k.put(c, X, top, Z, YEL)
            k.put(c, X, y0 + n - 4, Z, YEL)
    for w in (-2, 2):
        a, b = P(n + 1, w), P(n + 4, w)
        for v in (top, y0 + n - 4):
            strut(c, (a[0], v, a[1]), (b[0], v, b[1]), YEL)
        strut(c, (a[0], y0 + n - 4, a[1]), (b[0], L.top(*b) + 1, b[1]), GUARD, keep=True)
    for i in range(n + 1, n + 5):
        for w in (-1, 0, 1):
            k.put(c, *_xyz(P(i, w), y0 + n), GRATE)
        for w in (-2, 2):
            k.put(c, *_xyz(P(i, w), y0 + n), STEEL, keep=True)
            k.put(c, *_xyz(P(i, w), y0 + n + 1), GUARD, keep=True)
    X, Z = P(n + 2, 3 * lado)  # escada de mão até a plataforma do cavalete
    bx, bz = P(n + 2, 2 * lado)
    f = CW[side] if lado > 0 else CCW[side]
    for v in range(L.top(bx, bz) + 1, y0 + n):
        k.put(c, bx, v, bz, STEELSCAF)
    k.fill(c, bx, y0 + n + 1, bz, bx, y0 + n + 2, bz, AIR)
    for v in range(L.top(X, Z) + 1, y0 + n + 1):
        k.put(c, X, v, Z, S("minecraft:ladder", facing=f, waterlogged=False))
    sy, si = top + 1, n + 2
    for a in range(-2, 3):
        for b in range(-2, 3):
            if 1.2 < math.hypot(a, b) <= 2.4:
                k.put(c, *_xyz(P(si + a, 0), sy + b), STEEL)
    k.put(c, *_xyz(P(si, 0), sy), IND)
    # Caçamba no meio da via, com carga.
    s = y0 + stop
    for i in range(stop - 1, stop + 2):
        for w in (-1, 0, 1):
            X, Z = P(i, w)
            for v in range(s + 2, s + 5):
                edge = abs(w) == 1 or abs(i - stop) == 1 or v == s + 2
                k.put(c, X, v, Z, (YEL if v != s + 3 else HAZ if (i + w) % 2 else YEL) if edge and v < s + 5 else SHAT)
            for v in range(y0 + i + 1, s + 2):
                k.put(c, X, v, Z, STEEL)
    k.put(c, *_xyz(P(stop, 0), s + 5), SHAT)
    # Cabo: gancho na caçamba, polia, tambor na casa de guincho.
    a, b = _xyz(P(stop + 2, 0), s + 4), _xyz(P(si - 2, 0), sy)
    strut(c, a, b, GUARD, keep=True)
    e = P(n + 7, 0)
    y = L.top(*e) if drum is None else drum
    strut(c, _xyz(P(si + 2, 0), sy - 1), (e[0], y + 4, e[1]), GUARD, keep=True)
    for w in (-2, -1, 0, 1, 2):
        X, Z = P(n + 7, w)
        k.put(c, X, y + 1, Z, STEEL)
        k.put(c, X, y + 2, Z, IND if abs(w) == 2 else COIL)
        k.put(c, X, y + 3, Z, YEL if abs(w) == 2 else COIL)
        for i in (n + 6, n + 8):
            q = P(i, w)
            k.put(c, *_xyz(q, y + 1), STEEL if abs(w) == 2 else k.slab(RIM))
            if abs(w) == 2:
                k.put(c, *_xyz(q, y + 2), k.stair("tfmg:yellow_concrete_stairs", side if i == n + 6 else OPP[side]))
    return P


def _xyz(p, y):
    return p[0], y, p[1]


def hauler(c, x, y, z, side, load=SHAT):
    """Caminhão fora de estrada: seis rodas, báscula amarela e cabine branca."""
    dx, dz = VEC[side]
    px, pz = VEC[CW[side]]
    P = lambda a, w: (x + dx * a + px * w, z + dz * a + pz * w)  # noqa: E731
    for a in range(-3, 4):
        for w in (-2, 2):
            if a in (-3, -2, 0, 1, 3):
                k.put(c, *_xyz(P(a, w), y), HAZ)
        for w in (-1, 0, 1):
            k.put(c, *_xyz(P(a, w), y), k.slab("immersiveengineering:slab_sheetmetal_steel", "top"))
            k.put(c, *_xyz(P(a, w), y + 1), STEEL if a > 1 else YEL)
            if a <= 1:
                k.put(c, *_xyz(P(a, w), y + 2), load if w == 0 and a > -3 else YEL)
    for w in (-1, 0, 1):
        k.put(c, *_xyz(P(3, w), y + 1), YEL)
        k.put(c, *_xyz(P(3, w), y + 2), WGLASS)
        k.put(c, *_xyz(P(2, w), y + 2), WHITE)
        k.put(c, *_xyz(P(2, w), y + 3), k.slab(WHITE_SLAB))
        k.put(c, *_xyz(P(3, w), y + 3), k.slab(WHITE_SLAB))
        k.put(c, *_xyz(P(1, w), y + 3), k.slab("tfmg:yellow_concrete_slab"))


def beam(c, a, b, chord=YEL, web=GUARD, h=2, every=3):
    """Viga treliçada no plano vertical entre dois pontos do banzo inferior."""
    strut(c, a, b, chord)
    strut(c, (a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), chord)
    n = max(abs(b[0] - a[0]), abs(b[2] - a[2])) or 1
    for i in range(n + 1):
        x, y, z = (round(p + (q - p) * i / n) for p, q in zip(a, b))
        for v in range(1, h):
            k.put(c, x, y + v, z, chord if i % every == 0 else web, keep=True)


# ------------------------------------------------------------------------------ a: escavadeira de roda de caçambas

@template("lunar_mining_colony_f19a", floors=[("Tubos do habitat", 2, 7, 5), ("Escavadeira", 8, 14, 11), ("Topo do silo", 14, 19, 17)])
def escavadeira():
    c = canvas(59, 30, 59)
    z0 = 17
    wave = waves(31)

    def hill(x, z):
        d = math.hypot(max(21 - x, 0), z - z0) + (noise(12, x, z, 6) - .5) * 1.6
        h = benches(d - 8.2)
        if z > z0:
            h *= (1 - smooth((x - 20) / 10)) * (1 - .3 * smooth((z - 20) / 6))
            if x > 14 and 28 < z < 34:
                h = min(h, max(0, 26 - x))
        else:
            h *= 1 - .75 * smooth((x - 40) / 14)
        return max(h, wave(x, z) if d > 12 else 0)
    L = moonland(c, 301, hill, pads=[(15, 37, 23, 44, G, 4), (24, 34, 44, 46, G, 4), (28, 25, 58, 33, G, 3)], amp=3.8)

    # Habitat: dois tubos paralelos e uma travessa que sai para o sul.
    H = Hull(c).tube("x", 24, 43, 4, 40, 4).tube("x", 10, 48, 4, 50, 4).tube("z", 40, 50, 34, 4, 3)
    H.shell(skin)
    H.deck(G, PLATE, below=LEAD)
    bocas = [gate("west", 24, 40, 6, 9), gate("east", 43, 40, 5, 8), gate("east", 48, 50, 6, 9), gate("west", 10, 50, 6, 9)]
    high = mound(c, H, L, lambda x, z: z < 34 or any(b(x, z) for b in bocas))
    portal(c, "west", 24, 40, 4, 4)
    portal(c, "east", 43, 40, 4, 4, door=False)
    portal(c, "east", 48, 50, 4, 4)
    portal(c, "west", 10, 50, 4, 4)
    for x, z in ((40, 40), (17, 50), (28, 50), (42, 50)):
        skylight(c, H, high, x, z)
    for x, z in ((29, 40), (22, 50), (36, 50)):
        vents(c, high, x, z)
    chest(c, 28, G + 1, 41, LOOT, "north")
    k.put(c, 28, G + 1, 42, BOX)
    colonia_a(c, H)

    # Guincho da cava: sobe o talude sul e para na metade.
    skipway(c, L, 27, 31, "west", 8, 4, mast=3)

    excavator(c, 13, z0)
    silo(c, 50, 29)
    # Correia inclinada da tremonha ao silo, com passarela de serviço.
    for i in range(12):
        x, y = 34 + i, 4 + i
        for z in range(27, 32):
            for v in range(y + 1, min(30, y + 5)):
                k.put(c, x, v, z, AIR)
        for z in (27, 31):
            k.put(c, x, y, z, YEL)
            k.put(c, x, y - 1, z, YEL)
            k.put(c, x, y + 1, z, GUARD)
        for z in (28, 29):
            k.put(c, x, y, z, k.stair(BELT, "east"))
            k.put(c, x, y - 1, z, STEEL)
            if i % 4 != 1 and 1 < i < 9:
                k.put(c, x, y + 1, z, k.slab("rocketnautics:lunar_shattered_regolith_slab"))
        k.put(c, x, y, 30, k.stair(STEPS, "east"))
        k.put(c, x, y - 1, 30, STEELSCAF)
        if i in (4, 9):
            for z in (27, 31):
                k.fill(c, x, G + 1, z, x, y - 2, z, STEELSCAF)
            k.fill(c, x, (y + G) // 2, 28, x, (y + G) // 2, 30, STEELSCAF)
    k.fill(c, 33, G + 1, 30, 33, G + 1, 30, k.stair(STEPS, "east"))
    # Tremonha sob a lança de descarga.
    for v, r in ((3, 1), (4, 1), (5, 2), (6, 3), (7, 3)):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                edge = max(abs(a), abs(b)) == r
                if 29 <= 31 + a <= 34 and k.inb(c, 31 + a, v, 28 + b) and not (v < 7 and 31 + a > 33):
                    if 31 + a > 32 and b == 3:
                        continue
                    k.put(c, 31 + a, v, 27 + b, YEL if edge and v == 7 else IND if edge else SHAT if v < 7 else AIR)
    hauler(c, 41, G + 1, 25, "west")
    panels(c, L, 4, 40, 10, 44)
    litter(c, L, ((55, 42, 2), (54, 5, 2), (49, 42, 1), (56, 38, 1), (45, 3, 1), (3, 47, 1)), 5)
    return close(c)


def colonia_a(c, H):
    """Dois tubos: módulo de apoio e mirante no curto; suporte de vida, alojamento e refeitório no comprido."""
    t1, t2 = (lambda x, z: z < 44), (lambda x, z: z > 46)
    divisoria(c, H, "x", 31, "west", t1)
    divisoria(c, H, "x", 37, "east", t1)
    for x, f in ((20, "west"), (31, "west"), (37, "east")):
        divisoria(c, H, "x", x, f, t2)
    sala = lambda x1, x2, t, f: beira(H, lambda x, z: x1 <= x <= x2 and t(x, z), f)  # noqa: E731
    # Módulo de apoio: oficina de amostras da cava.
    mobilia(c, sala(26, 30, t1, "south"), [amostra(STONE), amostra("ad_astra:moon_desh_ore"), amostra("ad_astra:moon_ice_shard_ore"), amostra(BASALT), amostra(FRAG)])
    mobilia(c, sala(26, 27, t1, "north"), [PC, S("minecraft:stonecutter", facing="north")])
    mobilia(c, sala(29, 30, t1, "north"), [pilha(E("mekanism:crusher")), pilha(E("mekanism:enrichment_chamber"))])
    # Mirante de descanso na ponta leste.
    mobilia(c, sala(38, 42, t1, "south"), [bookshelf_tall("birch"), SOFA("left"), SOFA("middle"), SOFA("right"), "minecraft:potted_bamboo"])
    mobilia(c, sala(38, 42, t1, "north"), [bookshelf_tall("birch"), None, drawer("birch"), None, "minecraft:potted_fern"])
    k.put(c, 40, G + 2, 43, S("refurbished_furniture:television", facing="north", powered=False), keep=True)
    # Travessa: nichos de traje.
    mobilia(c, beira(H, lambda x, z: 44 <= z <= 46, "east"), [traje, traje, traje])
    mobilia(c, beira(H, lambda x, z: 44 <= z <= 46, "west"), [pilha(E("ad_astra:oxygen_loader")), wardrobe("birch"), pilha(E("ad_astra:energizer"))])
    # Suporte de vida, junto da porta oeste.
    mobilia(c, sala(12, 19, t2, "south"), [pilha(E("mekanism:basic_fluid_tank"), E("mekanism:basic_fluid_tank")), pilha(E("mekanism:electric_pump")),
                                           pilha(E("mekanism:electrolytic_separator")), pilha(E("mekanism:basic_chemical_tank")), pilha(E("mekanism:basic_chemical_tank")), None, BARRIL])
    mobilia(c, sala(12, 19, t2, "north"), [pilha(E("ad_astra:oxygen_loader")), pilha(E("ad_astra:oxygen_distributor")), pilha(E("ad_astra:energizer")), None,
                                           pilha(E("mekanism:basic_energy_cube")), PC, None])
    # Alojamento: beliches ao norte, armários e mesa ao sul.
    mobilia(c, sala(21, 30, t2, "south"), [BELICHE, drawer("birch"), BELICHE, drawer("birch"), BELICHE])
    mobilia(c, sala(21, 30, t2, "north"), [wardrobe("birch"), wardrobe("birch"), wardrobe("birch"), None, desk_with_pc("birch", False), None, bookshelf_tall("birch"), wardrobe("birch"), wardrobe("birch")])
    # Refeitório, junto da porta leste.
    mobilia(c, sala(38, 46, t2, "south"), [fridge(), gaveta, pia, gaveta, fogao, micro, gaveta])
    mesas(c, [(40, 52), (44, 52)])
    k.put(c, 42, G + 1, 53, "minecraft:potted_azalea_bush")
    tapete(c, H, lambda x, z: 22 <= x <= 29 and z > 46)
    tapete(c, H, lambda x, z: 38 <= x <= 41 and z < 44, "blue")
    for x, z, f in ((20, 48, "east"), (37, 48, "east")):
        k.put(c, x + VEC[f][0], G + 3, z, S("supplementaries:clock_block", facing=f, two_faced=False), keep=True)
    luzes(c, [(28, 40), (34, 40), (38, 40), (42, 40), (34, 45), (13, 50), (19, 50), (23, 50), (26, 50), (30, 50), (34, 50), (39, 50), (45, 50)])


def excavator(c, wx, z0):
    """Escavadeira de roda de caçambas com a roda no talude oeste e o contrapeso a leste."""
    wy, R = 13, 7
    # Talho da roda no banco.
    for x in range(wx - 12, wx + 12):
        for y in range(G + 1, 26):
            for z in range(z0 - 3, z0 + 4):
                if math.hypot(x - wx, y - wy) <= R + 4.2 - .5 * (abs(z - z0) > 2) or wx - 11 < x < wx and y > G + max(0, wx - 3 - x):
                    k.put(c, x, y, z, AIR)
    # Esteiras: duas de cada lado, com sapatas e roletes.
    for s in (-1, 1):
        for x1 in (26, 35):
            for x in range(x1, x1 + 8):
                for w in (4, 5, 6):
                    z = z0 + s * w
                    for y in range(3, 6):
                        end = x in (x1, x1 + 7)
                        if end and y != 4:
                            k.put(c, x, y, z, k.stair("ad_astra:steel_plating_stairs", "east" if x == x1 else "west", "top" if y == 3 else "bottom"))
                        else:
                            k.put(c, x, y, z, HAZ if y != 4 or end else IND if (x - x1) % 2 else STEEL)
        k.fill(c, 28, 6, z0 + s * 5, 40, 6, z0 + s * 5, YEL)
    k.fill(c, 31, 5, z0 - 4, 32, 6, z0 + 4, YEL)
    k.fill(c, 37, 5, z0 - 4, 38, 6, z0 + 4, YEL)
    disc(c, 34, 6, z0, 4, STEEL)
    disc(c, 34, 7, z0, 4, IND)
    disc(c, 34, 7, z0, 4, BLUE, 3.6)
    # Convés giratório.
    for x in range(26, 48):
        for w in range(-5, 6):
            edge = abs(w) == 5 or x in (26, 47)
            k.put(c, x, 8, z0 + w, YEL if edge else GRATE if x < 36 else PLATE)
            if edge and x < 36:
                k.put(c, x, 9, z0 + w, GUARD)
    for x in range(34, 48, 4):
        for w in (-5, 5):
            k.put(c, x, 7, z0 + w, k.stair("tfmg:yellow_concrete_stairs", "north" if w > 0 else "south", "top"))
    # Casa de máquinas: amarela, faixa branca Atlas, janelas em fita e lanternim.
    for x in range(36, 47):
        for w in range(-4, 5):
            for y in range(9, 15):
                wall = x in (36, 46) or abs(w) == 4
                corner = x in (36, 46) and abs(w) == 4
                s = STEEL if corner else WHITE if y == 13 else WGLASS if y == 11 and (abs(w) == 4 and x % 4 != 0 or abs(w) in (2, 3)) else YEL
                k.put(c, x, y, z0 + w, YEL if y == 14 else s if wall else AIR)
            if abs(w) <= 2 and 37 <= x <= 45:
                k.put(c, x, 15, z0 + w, WHITE if abs(w) == 2 or x in (37, 45) else IRON)
                if abs(w) < 2 and x % 3 == 0:
                    k.put(c, x, 16, z0 + w, "factory_blocks:vent")
    k.door(c, 36, 9, z0, DOOR, "west")
    k.door(c, 46, 9, z0, DOOR, "east")
    # Cabine do operador, em balanço ao lado da lança.
    for x in range(23, 30):
        for w in range(5, 10):
            for y in range(8, 14):
                wall = x in (23, 29) or w in (5, 9)
                corner = x in (23, 29) and w in (5, 9)
                if y in (8, 13):
                    s = YEL if y == 8 and wall else PLATE if y == 8 else WHITE
                else:
                    s = (WHITE if corner else YEL if y == 9 else BLUE if y == 12 and w == 9 else WGLASS if y in (10, 11) or x == 23 else WHITE) if wall else AIR
                k.put(c, x, y, z0 + w, s)
        k.put(c, x, 14, z0 + 7, k.slab(RIM))
    k.fill(c, 24, 8, z0 + 6, 24, 8, z0 + 8, WGLASS)
    k.fill(c, 26, 6, z0 + 4, 29, 6, z0 + 6, YEL)  # para-lama da esteira
    k.door(c, 27, 9, z0 + 5, DOOR, "north")
    k.put(c, 27, 9, z0 + 4, AIR)
    for w in (6, 8):
        strut(c, (28, 7, z0 + w), (30, 5, z0 + w), YEL, keep=True)
    chest(c, 28, 9, z0 + 8, LOOT, "west")
    # Casa de máquinas: dois grupos motrizes ao norte, quadro elétrico e bancada ao sul, corredor no meio.
    N = [(x, z0 - 3, "south") for x in range(37, 46)]
    U = [(x, z0 + 3, "north") for x in range(37, 46)]
    mot = E("tfmg:electric_motor")
    mobilia(c, N, [pilha(IND, mot), pilha(IND, "factory_blocks:gears"), pilha(IND, E("tfmg:generator")), None,
                   pilha(IND, mot), pilha(IND, "factory_blocks:gears"), pilha(IND, E("tfmg:generator")), None, pilha(E("mekanism:basic_fluid_tank"))], 9)
    for x in (38, 42):
        k.put(c, x, 9, z0 - 2, S("factory_blocks:large_pipes"))
    mobilia(c, U, [pilha(E("immersiveengineering:capacitor_mv"), E("immersiveengineering:capacitor_mv")),
                   pilha(E("immersiveengineering:capacitor_mv"), E("immersiveengineering:capacitor_mv")), server_rack(), PC, TELA, None,
                   pilha("minecraft:smithing_table"), BARRIL, pilha(E("create:rotation_speed_controller", axis="x"))], 9)
    k.put(c, 40, 9, z0 + 2, S("create:yellow_seat", waterlogged=False))
    luzes(c, [(39, z0), (43, z0)], 9)
    # Cabine: painel sob o para-brisa, telas na lateral, assento do operador.
    for w, b in ((6, E("computercraft:computer_advanced")), (7, None), (8, E("computercraft:monitor_advanced"))):
        k.put(c, 24, 9, z0 + w, k.stair("minecraft:polished_andesite_stairs", "west", "top"))
        if b:
            b.put(c, 24, 10, z0 + w, "east")
    k.put(c, 24, 10, z0 + 7, S("minecraft:lever", face="floor", facing="west", powered=False))
    k.put(c, 25, 9, z0 + 7, S("create:yellow_seat", waterlogged=False))
    mobilia(c, [(26, z0 + 8, "north")], [TELA], 9)
    E("ad_astra:oxygen_distributor", face="wall").put(c, 28, 11, z0 + 6, "west")
    luzes(c, [(26, z0 + 7)], 9)
    # Lança: duas treliças que abraçam a roda, correia no meio.
    for s in (-2, 2):
        elbow = wx + R + 4
        if s < 0:  # como nas de verdade, a lança segura a roda por um lado só
            strut(c, (wx, wy, z0 + s), (elbow, wy + 1, z0 + s), STEEL)
            strut(c, (wx + 1, wy + 1, z0 + s), (elbow, wy + 2, z0 + s), STEEL)
        strut(c, (elbow, wy, z0 + s), (34, 14, z0 + s), YEL)
        strut(c, (elbow, wy + 2, z0 + s), (elbow + 2, wy + 5, z0 + s), YEL)
        strut(c, (elbow + 2, wy + 5, z0 + s), (34, 18, z0 + s), YEL)
        for x in range(elbow, 34):
            t = (x - wx) / (34 - wx)
            lo = round(wy + t)
            for y in range(lo + 1, 18):
                if k.get(c, x, y, z0 + s) == YEL:
                    break
                p = (x - wx) % 4
                k.put(c, x, y, z0 + s, YEL if p == 0 else GUARD if (y - lo) % 4 in (p, 4 - p) else AIR, keep=True)
    for x in range(24, 36):
        y = round(wy + (x - wx) / (34 - wx) * 1.4)
        for w in (-1, 0, 1):
            k.put(c, x, y, z0 + w, HAZ if x % 3 else SHAT)
            if x % 4 == 2:
                k.put(c, x, y + 3 + (x > 26), z0 + w, YEL, keep=True) if x > 26 else None
    # Roda: aro fino, oito raios retos, cubo e oito caçambas iguais com a boca no sentido do giro.
    for u in range(-R - 4, R + 5):
        for v in range(-R - 4, R + 5):
            d = math.hypot(u, v)
            t45 = (math.degrees(math.atan2(v, u)) - 22.5 + 360) % 45
            t = math.radians(t45 if t45 < 22.5 else t45 - 45) * d
            for w in (-1, 0, 1):
                s = None
                if d <= 1.5:
                    s = IND
                elif R - .72 < d <= R + .5:
                    s = IRON
                elif d < R and w == 1 and (not u or not v or abs(u) == abs(v)):
                    s = YEL
                elif d < R and w == 0 and d <= 2.3:
                    s = STEEL
                elif R + .5 < d <= R + 1.5 and abs(t) <= .75 and w == 0:
                    s = STEEL
                elif R + 1.5 < d <= R + 3.6 and abs(t) <= 1.25:
                    s = HAZ if w == 0 and t > .3 else YEL
                if s:
                    k.put(c, wx + u, wy + v, z0 + w, s)
    k.put(c, wx, wy, z0 + 2, YEL)
    # Mastro em A, estais e contrapeso.
    for s in (-1, 1):
        for x in (29, 38):
            strut(c, (x, 9 if x == 29 else 15, z0 + 3 * s), (33, 27, z0 + s), YEL)
        k.fill(c, 29, 9, z0 + 3 * s, 30, 9, z0 + 3 * s, YEL)
        strut(c, (33, 27, z0 + s), (25, 18, z0 + 2 * s), GUARD, keep=True)
        strut(c, (33, 27, z0 + s), (51, 17, z0 + 2 * s), GUARD, keep=True)
        beam(c, (46, 14, z0 + 2 * s), (54, 14, z0 + 2 * s), YEL, GUARD, 2)
    for z in (z0 - 2, z0 + 2):
        k.fill(c, 31, 20, z, 35, 20, z, YEL, keep=True)
    # Escada de mão ao teto e passadiço de inspeção sobre a lança.
    ladder(c, 47, 9, 14, z0 - 3, "east")
    k.fill(c, 35, 14, z0 - 1, 35, 14, z0 + 1, GRATE)
    k.fill(c, 32, 27, z0 - 1, 34, 27, z0 + 1, YEL)
    k.put(c, 33, 28, z0, "minecraft:red_stained_glass")
    for x in range(49, 56):
        for w in range(-3, 4):
            for y in range(9, 14):
                if y == 9 and (abs(w) == 3 or x in (49, 55)):
                    continue
                k.put(c, x, y, z0 + w, (YEL if (x + w + y) % 4 < 2 else HAZ) if y == 13 else LEAD if (x - 49) % 3 else STEEL)
    k.fill(c, 46, 14, z0 - 1, 54, 14, z0 + 1, GRATE, keep=True)
    # Lança de descarga até a tremonha.
    for z in range(z0 + 5, 28):
        for x in (30, 34):
            k.put(c, x, 10, z, YEL)
            k.put(c, x, 11, z, GUARD)
        for x in (31, 32, 33):
            k.put(c, x, 10, z, HAZ if z % 3 else SHAT)
        k.put(c, 32, 9, z, STEEL)
    k.fill(c, 31, 8, 27, 33, 9, 27, STEEL)
    k.fill(c, 30, 9, z0 + 5, 34, 9, z0 + 5, YEL)
    # Escada de acesso pela traseira.
    flight(c, 53, 3, z0 - 1, "west", 6, STEPS, 2, support=STEELSCAF)
    for z in (z0 - 2, z0 - 1, z0, z0 + 1):
        k.put(c, 47, 9, z, AIR)
    for w in (-4, 4):
        k.put(c, 47, 9, z0 + w, GUARD)


def silo(c, cx, cz):
    """Silo de regolito sobre pernas, cinta branca e azul, com casa de cabeça onde a correia chega."""
    r = 4
    for a, b in ((-3, -3), (-3, 3), (3, -3), (3, 3)):
        k.fill(c, cx + a, G + 1, cz + b, cx + a, 7, cz + b, STEEL)
        k.put(c, cx + a, G, cz + b, LEAD)
    for y, q in ((4, 1), (5, 2), (6, 3)):
        disc(c, cx, y, cz, q, IND)
    for y in range(7, 14):
        disc(c, cx, y, cz, r, STEEL if y in (7, 13) else BLUE if y == 11 else WHITE, r - .65)
        disc(c, cx, y, cz, r - 1, SHAT)
    f = 14
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 3, cz + 4):
            ends = x in (cx - 4, cx + 4)
            for y in range(f, f + 6):
                wall = ends or z in (cz - 3, cz + 3)
                corner = ends and z in (cz - 3, cz + 3)
                s = PLATE if y == f else IRON if y == f + 5 else (STEEL if corner else WGLASS if y == f + 3 and (x + z) % 3 else YEL if y == f + 1 else WHITE) if wall else AIR
                k.put(c, x, y, z, s)
    for z in (cz - 1, cz):
        k.fill(c, cx - 4, f + 1, z, cx - 4, f + 3, z, AIR)
        k.put(c, cx - 4, f + 4, z, HAZ)
        k.put(c, cx - 3, f + 1, z, k.slab("minecraft:polished_blackstone_slab"))
        k.put(c, cx - 2, f, z, GRATE)
    k.door(c, cx - 4, f + 1, cz + 1, DOOR, "west")
    k.fill(c, cx - 1, f + 6, cz - 1, cx + 1, f + 6, cz + 1, k.slab(RIM))
    k.put(c, cx, f + 6, cz, BLUE)
    k.fill(c, cx - 1, f, cz - 1, cx + 1, f, cz + 1, SHAT)
    k.fill(c, cx - 1, f + 1, cz - 2, cx + 1, f + 1, cz - 2, GUARD)
    for a in (-1, 0, 1):
        k.put(c, cx + a, f, cz - 2, YEL)
    mobilia(c, [(cx + 3, z, "west") for z in (cz - 2, cz - 1, cz)], [PC, pilha(BANCADA, SHAT), pilha(E("advancedperipherals:environment_detector"))], f + 1)
    mobilia(c, [(x, cz + 2, "north") for x in (cx - 2, cx - 1, cx)], [BARRIL, pilha(E("create:millstone")), BARRIL], f + 1)
    mobilia(c, [(cx - 3, cz - 2, "south")], [pilha(IND, E("createaddition:electric_motor"))], f + 1)
    luzes(c, [(cx, cz)], f + 1)
    chest(c, cx + 2, f + 1, cz + 1, LOOT, "west")
    k.put(c, cx + 3, f + 1, cz + 1, "factory_blocks:metalbox")


# ------------------------------------------------------------------------------ b: catapulta eletromagnética

@template("lunar_mining_colony_f19b", floors=[("Tubo em C, comando e capacitores", 2, 6, 5), ("Culatra", 7, 12, 10), ("Mirante da boca", 21, 26, 24)])
def catapulta():
    c = canvas(59, 30, 59)
    cx, pz_ = 46, 28
    wave = waves(47)

    def hill(x, z):
        d = math.hypot(x - 32, z - pz_) + (noise(15, x, z, 6) - .5) * 1.6
        h = benches(d - 8.3, 1.8, 3, 3, 3, 1.2)
        if x > 32:
            h *= 1 - .8 * smooth((x - 34) / 7)
        if 35 < x < 43 and z > 20:
            h = min(h, max(0, z - 28))
        return max(h, wave(x, z) if d > 12 else 0)
    L = moonland(c, 407, hill, pads=[(34, 41, 57, 58, G, 3), (34, 6, 42, 17, G, 3)])
    # Habitat em C: o tubo curvo fica dentro do talude que contorna a cava.
    H = Hull(c)
    ax, az, R = 32, 29, 17
    for x in range(8, 34):
        for z in range(4, 55):
            q = abs(math.hypot(x - ax, z - az) - R) if x < ax else min(abs(z - az + R), abs(z - az - R))
            for y in range(0, 9):
                if math.hypot(q, y - 4) <= 4.35:
                    H.cells.add((x, y, z))
    def ring_skin(x, y, z):
        a = round(math.degrees(math.atan2(z - az, x - ax)) % 360 / 360 * R * math.tau) % 6 if x < ax else 9
        return STEEL if a == 0 else PLATE if y <= G + 2 else BLUE if y == G + 5 and a == 3 else WHITE
    H.shell(ring_skin)
    H.deck(G, PLATE, below=LEAD)
    bocas = [gate("east", 33, 12, 6, 9), gate("east", 33, 46, 6, 9), gate("west", 11, 29, 4, 12)]
    high = mound(c, H, L, lambda x, z: any(b(x, z) for b in bocas))
    portal(c, "east", 33, 12, 4, 4, door=False)
    portal(c, "east", 33, 46, 4, 4)
    portal(c, "west", 11, 29, 3, 4)
    for a in (118, 145, 215, 242, 262):
        x, z = round(ax + R * math.cos(math.radians(a))), round(az + R * math.sin(math.radians(a)))
        skylight(c, H, high, x, z)
    for a in (105, 131, 200, 229):
        vents(c, high, round(ax + R * math.cos(math.radians(a))), round(az + R * math.sin(math.radians(a))))
    chest(c, 30, G + 1, 48, LOOT, "north")
    k.put(c, 30, G + 1, 49, BOX)
    colonia_b(c, H, ax, az)

    driver(c, L, cx)
    # Guincho: da cava ao cavalete que despeja na tremonha da culatra.
    skipway(c, L, 38, 25, "south", 14, 8, mast=4, drum=9)
    k.fill(c, 36, 8, 44, 40, 9, 48, YEL, keep=True)
    for x in range(41, 46):
        for z in (41, 42):
            k.put(c, x, 16, z, HAZ if x % 3 else SHAT)
            k.put(c, x, 15, z, STEEL)
        for z in (40, 43):
            k.put(c, x, 16, z, YEL)
    hauler(c, 29, G + 1, 24, "east")
    spoil(c, L, 27, 32, 4, 4, 3)
    spoil(c, L, 34, 33, 2, 2, 4)
    # Banco de capacitores ao lado da rampa.
    for z in range(16, 37, 4):
        k.fill(c, 53, G, z - 1, 57, G, z + 1, LEAD)
        for x in (54, 56):
            k.fill(c, x, G + 1, z, x, G + 3, z, WHITE)
            k.put(c, x, G + 2, z, BLUE)
            k.put(c, x, G + 4, z, COIL)
            k.put(c, x, G + 5, z, GUARD)
        k.put(c, 55, G + 1, z, STEEL)
    k.fill(c, 55, G + 5, 16, 55, G + 5, 36, STEELSCAF)
    for z in (16, 26, 36):
        k.fill(c, 55, G + 1, z, 55, G + 5, z, STEEL)
    panels(c, L, 3, 6, 10, 10)
    litter(c, L, ((6, 48, 2), (4, 20, 1), (54, 6, 2), (22, 55, 1), (57, 44, 1)), 9)
    return close(c)


def colonia_b(c, H, ax, az):
    """Tubo em C: apoio na ponta sul, moradia na curva, vestíbulo a oeste, refeitório e laboratório na ponta norte."""
    ang = lambda q: math.atan2(q[1] - az, q[0] - ax) % math.tau  # noqa: E731
    fora = lambda q: math.hypot(q[0] - ax, q[1] - az) > 17  # noqa: E731
    sul, norte = (lambda x, z: z > az), (lambda x, z: z < az)
    divisoria(c, H, "x", 26, "east", sul)
    divisoria(c, H, "x", 26, "east", norte)
    divisoria(c, H, "z", 36, "south")
    divisoria(c, H, "z", 22, "north")
    def lados(test, y=G + 1):
        todas = beira(H, test, key=ang)
        return [q for q in todas if fora(q)], [q for q in todas if not fora(q)]
    # Módulo de apoio: triagem das amostras que sobem no guincho.
    e, i = lados(lambda x, z: 27 <= x <= 32 and z > az)
    mobilia(c, [q for q in e if q[0] < 30 and q[2] == "north"], [pilha(E("mekanism:crusher")), PC])
    mobilia(c, [q for q in i if q[2] == "south"], [amostra(FRAG), amostra("ad_astra:moon_desh_ore"), amostra(STONE), amostra("ad_astra:moon_ice_shard_ore")])
    # Moradia na curva sudoeste: camas em leque na parede de fora.
    e, i = lados(lambda x, z: x < 26 and z > 36)
    mobilia(c, e, [drawer("birch"), CAMA, None, CAMA, None, CAMA, None, CAMA])
    mobilia(c, i, [wardrobe("birch"), wardrobe("birch"), bookshelf_tall("birch"), wardrobe("birch")])
    # Vestíbulo oeste: trajes de um lado, ar e energia do outro.
    dentro = beira(H, lambda x, z: 23 <= z <= 35, "west", key=lambda q: q[1])
    mobilia(c, dentro, [pilha(E("ad_astra:oxygen_loader")), pilha(E("ad_astra:oxygen_distributor")), pilha(E("mekanism:electrolytic_separator")), pilha(E("mekanism:basic_chemical_tank")),
                        None, SOFA("left"), SOFA("right"), None, pilha(E("mekanism:basic_fluid_tank")), pilha(E("mekanism:electric_pump")), pilha(E("ad_astra:energizer"))])
    parede = beira(H, lambda x, z: 23 <= z <= 35, "east", key=lambda q: q[1])
    mobilia(c, [q for q in parede if q[1] < 27], [traje, traje])
    mobilia(c, [q for q in parede if q[1] > 31], [traje, traje])
    # Refeitório na curva noroeste.
    e, i = lados(lambda x, z: x < 26 and z < 22)
    mobilia(c, e, [fridge(), gaveta, pia, gaveta, fogao, micro, gaveta])
    mobilia(c, i, ["minecraft:potted_fern", bookshelf_tall("birch")])
    mesas(c, [(19, 19), (22, 15)], eixo="z")
    # Laboratório de pesquisa com janela para a rampa.
    mobilia(c, beira(H, lambda x, z: 27 <= x <= 32 and z < az, "south"), [pilha(E("mekanism:enrichment_chamber")), pilha(BANCADA, "minecraft:brewing_stand"), PC, pilha(BANCADA, "supplementaries:jar")])
    mobilia(c, beira(H, lambda x, z: 27 <= x <= 32 and z < az, "north"), [pia, amostra(BASALT), pilha(E("advancedperipherals:geo_scanner")), amostra(ROCK)])
    tapete(c, H, lambda x, z: x < 26 and z > 37)
    tapete(c, H, lambda x, z: 24 <= z <= 34, "light_gray")
    pts = [(ax + 17 * math.cos(math.radians(g)), az + 17 * math.sin(math.radians(g))) for g in (100, 122, 135, 150, 163, 180, 197, 210, 225, 238, 260)]
    luzes(c, [(round(x), round(z)) for x, z in pts])
    luzes(c, [(32, 46), (32, 12)])


def driver(c, L, cx):
    """Catapulta: culatra cilíndrica, rampa treliçada em curva e bobinas anelares até a boca."""
    z1, z2 = 43, 3
    yt = lambda z: round(7 + 16 * (max(0, z1 - z) / (z1 - z2)) ** 1.25)  # noqa: E731
    # Pilares em A.
    for z in (31, 19, 7):
        y = yt(z) - 4
        for s in (-1, 1):
            for q in (0, -2):
                foot = (cx + 5 * s, G + 1, z + q)
                strut(c, (cx + 2 * s, y, z + q), foot, YEL)
                k.fill(c, foot[0], G, foot[2], foot[0], G + 1, foot[2], LEAD)
            for v in range(G + 5, y, 5):
                w = round(5 - 3 * (v - G - 1) / max(1, y - G - 1))
                k.fill(c, cx + w * s, v, z - 2, cx + w * s, v, z, YEL)
        for v in range(G + 5, y, 5):
            w = round(5 - 3 * (v - G - 1) / max(1, y - G - 1))
            for q in (0, -2):
                k.fill(c, cx - w, v, z + q, cx + w, v, z + q, STEELSCAF, keep=True)
    # Longarinas e leito.
    for z in range(z1, z2 - 1, -1):
        y, up = yt(z), yt(z - 1)
        for s in (-2, 2):
            k.put(c, cx + s, y, z, IRON)
            k.put(c, cx + s, y - 1, z, YEL)
            if z < 38:
                for v in range(yt(z) - 4, max(yt(z) - 4, up - 4) + 1):
                    k.put(c, cx + s, v, z, YEL)
                for v in range(y - 3, y - 1):
                    k.put(c, cx + s, v, z, YEL if z % 4 == 0 else GUARD, keep=True)
        for s in (-1, 0, 1):
            k.put(c, cx + s, y, z, COIL if s == 0 else GRATE)
            for v in range(y + 1, y + 5):
                k.put(c, cx + s, v, z, AIR)
            if up > y and z > z2:
                k.put(c, cx + s, y + 1, z, k.stair(STEPS, "north"))
        if z % 4 == 0 and z < 38:
            k.fill(c, cx - 1, y - 4, z, cx + 1, y - 4, z, YEL)
    # Bobinas.
    for z in range(4, 42, 6):
        cy = yt(z) + 2
        for q in (-1, 0, 1):
            r = 4 if q == 0 else 3.2
            for u in range(-5, 6):
                for v in range(-5, 6):
                    d = math.hypot(u, v)
                    if 2.4 < d <= r + .35 and not (v < -1 and abs(u) < 2 and d < 2.9):
                        s = WHITE if q else BLUE if abs(abs(u) - abs(v)) < 1 and d > 3.3 else COIL
                        if k.get(c, cx + u, cy + v, z + q) not in (GRATE[0],):
                            k.put(c, cx + u, cy + v, z + q, s)
    # Culatra: cilindro branco com cintas de aço e tremonha no dorso.
    B = Hull(c).tube("z", 42, 57, cx, 7, 6, flat=G)
    B.shell(lambda x, y, z: STEEL if z in (42, 47, 52) else YEL if y == G + 3 or y == 13 else BLUE if y == 9 and abs(x - cx) > 5 else WHITE)
    B.deck(G, PLATE)
    for z in (42, 57):
        for u in range(-7, 8):
            for v in range(-5, 8):
                if 6.35 < math.hypot(u, v) <= 7.35:
                    k.put(c, cx + u, 7 + v, z, WHITE if z == 57 else STEEL)
    for u in range(-2, 3):
        for v in range(0, 5):
            if math.hypot(u, v - 2) <= 2.9:
                k.put(c, cx + u, 7 + v, 42, IRON if v == 0 else AIR)
    for u in range(-3, 4):
        for v in range(1, 5):
            if abs(u) % 3:
                k.put(c, cx + u, 7 + v, 57, WGLASS)
    k.fill(c, cx - 2, 7, 43, cx + 2, 7, 50, GRATE)
    for z in range(43, 51):
        k.put(c, cx, 7, z, COIL)
        for s in (-2, 2):
            k.put(c, cx + s, 7, z, IRON)
    for x in (cx - 2, cx + 2):
        for z in (44, 50):
            k.fill(c, x, G + 1, z, x, 6, z, STEEL)
    flight(c, cx - 1, 3, 55, "north", 5, STEPS, 3, support=STEELSCAF)
    for y, q in ((13, 1), (14, 2), (15, 3)):
        for a in range(-q, q + 1):
            for b in range(-q, q + 1):
                edge = max(abs(a), abs(b)) == q
                k.put(c, cx + a, y, 46 + b, (YEL if y == 15 else IND) if edge else SHAT if y == 14 else AIR)
    for z in (43, 44):
        k.put(c, cx - 1, 16, z, STEEL)
    # Sala de comando: corpo baixo colado à culatra.
    for x in range(36, 42):
        for z in range(44, 56):
            for y in range(G, 9):
                wall = x == 36 or z in (44, 55)
                corner = x == 36 and z in (44, 55)
                if (x, y, z) in B.cells:
                    if G < y < 7 and x > 36 and 44 < z < 55 and x < 42:
                        k.put(c, x, y, z, AIR)
                    continue
                s = PLATE if y == G else WHITE if y == 8 else (STEEL if corner else WGLASS if y in (5, 6) and (x + z) % 4 else YEL if y == 3 else WHITE) if wall else AIR
                k.put(c, x, y, z, s)
    k.fill(c, 41, G, 45, 41, G, 54, PLATE)
    k.door(c, 36, G + 1, 47, DOOR, "west")
    k.put(c, 36, G + 3, 47, BLUE)
    for x in (34, 35):
        k.fill(c, x, G, 45, x, G, 48, POLI)
    chest(c, 38, G + 1, 53, LOOT, "north")
    k.put(c, 38, G + 1, 54, BOX)
    # Comando da catapulta: consoles sob a janela oeste.
    mobilia(c, [(37, z, "east") for z in range(49, 53)], [PC, TELA, pilha(k.stair("minecraft:polished_andesite_stairs", "west", "top"), E("computercraft:monitor_advanced")), PC])
    for z in (49, 51):
        k.put(c, 38, G + 1, z, S("create:light_blue_seat", waterlogged=False))
    mobilia(c, [(39, 54, "north"), (40, 54, "north")], [server_rack(), server_rack()])
    mobilia(c, [(38, 45, "south"), (39, 45, "south")], [wardrobe("birch"), pilha(E("ad_astra:oxygen_loader"))])
    luzes(c, [(39, 48), (39, 52)])
    # Sala de capacitores sob o leito da culatra.
    for x in range(41, 52):
        for y in range(G + 1, 7):
            if k.is_air(c, x, y, 50) and (x, y, 50) in B.cells:
                k.put(c, x, y, 50, "minecraft:light_gray_concrete" if y > G + 1 else STEEL)
    for x in (43, 49):
        k.fill(c, x, G + 1, 50, x, G + 2, 50, AIR)
        k.door(c, x, G + 1, 50, DOOR, "north")
        k.put(c, x, G + 3, 50, WGLASS)
        k.protect(c, (x, G + 1, 49), (x, G + 2, 49), (x, G + 1, 51), (x, G + 2, 51))
    for z in (44, 45, 47, 48):
        for x in (45, 47):
            E("immersiveengineering:capacitor_hv").put(c, x, G + 1, z, "north")
            k.put(c, x, G + 2, z, COIL)
            k.put(c, x, G + 3, z, GUARD)
    k.fill(c, 45, 6, 44, 45, 6, 48, STEELSCAF, keep=True)
    k.fill(c, 47, 6, 44, 47, 6, 48, STEELSCAF, keep=True)
    luzes(c, [(43, 46), (49, 46), (46, 46), (43, 53), (49, 53)])
    # Culatra: cápsula na via, atuador atrás, motores nas laterais.
    for z in range(44, 49):
        for a in (-1, 0, 1):
            for y in (8, 9, 10):
                if z in (44, 48) and (a or y != 9):
                    continue
                if y == 10 and a:
                    continue
                k.put(c, cx + a, y, z, YEL if z == 44 else STEEL if z == 48 else BLUE if y == 9 and z == 46 and a else WHITE)
    k.put(c, cx, 8, 49, IND)
    k.put(c, cx + 2, 8, 45, BOX)
    k.put(c, cx, 9, 49, S("minecraft:end_rod", facing="north"))
    k.fill(c, cx, 11, 46, cx, 12, 46, IND)
    for x in (cx - 3, cx + 3):
        k.fill(c, x, 7, 43, x, 7, 49, GRATE, keep=True)
    mobilia(c, [(cx + 3, z, "west") for z in (53, 54, 55)], [pilha(IND, E("tfmg:electric_motor")), pilha(IND, E("tfmg:generator")), pilha(E("tfmg:accumulator"), E("tfmg:accumulator"))])
    mobilia(c, [(cx - 3, z, "east") for z in (54, 55)], [pilha(E("mekanism:basic_energy_cube")), BARRIL])
    luzes(c, [(cx, 52), (cx - 2, 44), (cx + 2, 48)], 9)
    # Cabine de manutenção pendurada ao lado da boca.
    f = yt(7)
    for x in range(38, 44):
        for z in range(4, 11):
            for y in range(f, f + 6):
                wall = x in (38, 43) or z in (4, 10)
                corner = x in (38, 43) and z in (4, 10)
                s = (YEL if wall else PLATE) if y == f else WHITE if y == f + 5 else (STEEL if corner else WGLASS if y in (f + 2, f + 3) and (x == 38 or 39 < x < 42) else BLUE if y == f + 4 and x == 38 else WHITE) if wall else AIR
                k.put(c, x, y, z, s)
    for z in (5, 9):
        strut(c, (39, f - 1, z), (cx - 4, f - 6, z), YEL)
        strut(c, (cx - 4, f - 6, z), (cx - 3, f - 6, 7 if z == 9 else 5), YEL)
    k.door(c, 43, f + 1, 7, DOOR, "east")
    k.put(c, 44, f, 7, GRATE)
    k.fill(c, 44, f + 1, 7, 44, f + 3, 7, AIR)
    chest(c, 40, f + 1, 8, LOOT, "east")
    k.put(c, 39, f + 1, 8, BOX)
    # Mirante: poltronas voltadas para o oeste, painel de disparo ao norte.
    mobilia(c, [(39, z, "east") for z in (6, 7)], [S("create:light_blue_seat", waterlogged=False)] * 2, f + 1)
    mobilia(c, [(41, 5, "south"), (40, 5, "south")], [PC, TELA], f + 1)
    mobilia(c, [(41, 9, "north"), (42, 9, "north")], [pilha(E("ad_astra:oxygen_distributor")), pilha("minecraft:cartography_table")], f + 1)
    luzes(c, [(41, 7)], f + 1)


# ------------------------------------------------------------------------------ c: pórtico sobre os fornos

@template("lunar_mining_colony_f19c", floors=[("Pente do habitat e fornos", 2, 7, 5), ("Comando e passarela técnica", 10, 15, 13), ("Cabine do pórtico", 17, 22, 20)])
def portico():
    c = canvas(59, 30, 59)
    wave = waves(59)

    def hill(x, z):
        d = math.hypot(x - 9, z - 13) + (noise(18, x, z, 6) - .5) * 1.4
        u = ((x - 9) - (z - 13)) / 1.414
        h = benches(d - 6.2, 1.8, 3, 3, 3, 1.1) * smooth((u - .5) / 4.5)
        return max(h, wave(x, z) if d > 11 else 0)
    L = moonland(c, 511, hill, pads=[(14, 20, 57, 47, G, 3), (30, 3, 57, 47, G, 3), (7, 25, 26, 40, G, 3)])
    # Habitat em pente: galeria norte-sul, duas alas para oeste e uma para o pátio.
    H = Hull(c).tube("z", 31, 50, 14, 4, 4).tube("x", 5, 14, 4, 36, 3.4).tube("x", 5, 14, 4, 47, 3.4).tube("x", 14, 22, 4, 41, 3.4)
    H.shell(lambda x, y, z: skin(x, y, z) if 10 <= x <= 18 else skin(x, y, 0))
    H.deck(G, PLATE, below=LEAD)
    bocas = [gate("north", 14, 31, 5, 9), gate("south", 14, 50, 5, 8), gate("west", 5, 36, 4, 6), gate("west", 5, 47, 4, 6), gate("east", 22, 41, 4, 7)]
    high = mound(c, H, L, lambda x, z: any(b(x, z) for b in bocas))
    portal(c, "north", 14, 31, 4, 4)
    portal(c, "south", 14, 50, 4, 4)
    portal(c, "west", 5, 36, 3, 4, door=False)
    portal(c, "west", 5, 47, 3, 4, door=False)
    portal(c, "east", 22, 41, 3, 4)
    for x, z in ((14, 36), (14, 46)):
        skylight(c, H, high, x, z)
    for x, z in ((14, 41), (9, 36), (9, 47)):
        vents(c, high, x, z)
    chest(c, 11, G + 1, 34, LOOT, "east")

    k.put(c, 10, G + 1, 34, BOX) if k.is_air(c, 10, G + 1, 34) else None
    colonia_c(c, H)

    # Guincho da cava ao cavalete na crista, correia lateral e tremonha sobre a linha.
    skipway(c, L, 6, 13, "east", 11, 5, lado=-1)
    for i in range(7):
        y, z = 13 - i, 16 + i
        for x in (19, 20):
            k.put(c, x, y, z, k.stair(BELT, "north"))
            k.put(c, x, y - 1, z, STEEL)
            if i % 3:
                k.put(c, x, y + 1, z, k.slab("rocketnautics:lunar_shattered_regolith_slab"))
        for x in (18, 21):
            k.put(c, x, y, z, YEL)
            k.put(c, x, y - 1, z, YEL)
    for x, z in ((17, 22), (17, 26), (22, 22), (22, 26)):
        k.fill(c, x, G + 1, z, x, 7, z, YEL)
    for y, q in ((6, 1), (7, 2), (8, 3)):
        for a in range(-q, q + 1):
            for b in range(-q, q + 1):
                edge = max(abs(a), abs(b)) == q
                k.put(c, 19 + a + (a > 0), y, 24 + b, (YEL if y == 8 else IND) if edge else SHAT)
            k.put(c, 20, y, 24 + a, SHAT if abs(a) < q else IND if y < 8 else YEL)
    track(c, L, 15, 24, 52, 24)
    for x in (36, 46):
        track(c, L, x, 7, x, 22)
    for x in (19, 28, 41):
        cart(c, x, 24, "x")
    for x in (36, 46):
        kiln(c, x, 7, 20)
    cart(c, 36, 17, "z", RBRICK)
    # Comando dos fornos: sala alta entre os dois, escada na fresta.
    f = 10
    for x in range(36, 47):
        for z in range(6, 14):
            for y in range(f, f + 6):
                wall = x in (36, 46) or z in (6, 13)
                corner = x in (36, 46) and z in (6, 13)
                s = PLATE if y == f else IRON if y == f + 5 else (STEEL if corner else BLUE if y == f + 4 and x % 3 == 0 else WGLASS if y in (f + 2, f + 3) and (x % 3 if z in (6, 13) else z % 3) else YEL if y == f + 1 else WHITE) if wall else AIR
                k.put(c, x, y, z, s)
    for x in range(35, 48):
        k.put(c, x, f + 6, 5 if x % 2 else 14, AIR)
        for z in (6, 13):
            k.put(c, x, f + 5, z, WHITE)
    k.fill(c, 38, f + 6, 8, 40, f + 7, 8, WHITE)
    k.fill(c, 42, f + 6, 8, 44, f + 7, 8, WHITE)
    flight(c, 40, 3, 21, "north", 8, STEPS, 3, support=STEELSCAF)
    k.door(c, 41, f + 1, 13, DOOR, "south")
    k.fill(c, 41, f + 3, 13, 41, f + 3, 13, WHITE)
    # Comando dos fornos: consoles de frente para o pátio, quadros ao fundo.
    mobilia(c, [(x, 12, "north") for x in (38, 39, 43, 44)], [PC, TELA, TELA, PC], f + 1)
    for x in (38, 39, 43, 44):
        k.put(c, x, f + 1, 11, S("create:light_blue_seat", waterlogged=False))
    mobilia(c, [(x, 7, "south") for x in (40, 41, 42, 43, 44, 45)], [server_rack(), server_rack(), None, pilha(E("immersiveengineering:capacitor_mv"), E("immersiveengineering:capacitor_mv")),
                                                                      pilha(E("immersiveengineering:capacitor_mv"), E("immersiveengineering:capacitor_mv")), pilha(E("ad_astra:oxygen_distributor"))], f + 1)
    mobilia(c, [(37, 9, "east"), (45, 9, "west")], [wardrobe("birch"), bookshelf_tall("birch")], f + 1)
    luzes(c, [(39, 10), (43, 10)], f + 1)
    chest(c, 38, f + 1, 7, LOOT, "south")
    # Passarela técnica sobre os fornos, com escada de mão nas duas pontas.
    for x in range(31, 52):
        for z in (14, 15):
            if x not in (40, 41, 42):
                k.put(c, x, f, z, GRATE)
                if z == 15:
                    k.put(c, x, f + 1, z, GUARD)
    for x in (39, 43):
        k.put(c, x, f + 1, 15, GUARD)
    for x, e in ((31, "west"), (51, "east")):
        dx = VEC[e][0]
        k.fill(c, x, G + 1, 14, x, f - 1, 14, STEELSCAF)
        k.put(c, x, f + 1, 15, GUARD)
        ladder(c, x + dx, G + 1, f, 14, e)
    for x in (36, 46):
        k.fill(c, x, 9, 15, x, 9, 15, STEEL)
        E("immersiveengineering:furnace_heater").put(c, x - 1, 9, 14, "down")
        E("immersiveengineering:furnace_heater").put(c, x + 1, 9, 14, "down")
        E("ad_astra:etrionic_blast_furnace").put(c, x + 5 if x > 40 else x - 5, G + 1, 17, "east" if x > 40 else "west")

    stacks(c)
    gantry(c, 29, 54, 38)
    hauler(c, 25, G + 1, 50, "east", RBRICK)
    panels(c, L, 36, 50, 44, 54)
    panels(c, L, 46, 50, 54, 54)
    litter(c, L, ((5, 22, 1), (56, 55, 1), (25, 5, 1), (3, 55, 1), (26, 56, 1)), 12)
    return close(c)


def colonia_c(c, H):
    """Pente: apoio e laboratório de blocos ao norte, vestiário no meio, refeitório ao sul e dormitório na ala."""
    eixo = lambda x, z: 11 <= x <= 17  # noqa: E731
    divisoria(c, H, "z", 38, "north", eixo)
    divisoria(c, H, "z", 44, "south", eixo)
    divisoria(c, H, "x", 10, "west", lambda x, z: z > 42)
    lado = lambda f, x1, z1, x2, z2: beira(H, lambda x, z: x1 <= x <= x2 and z1 <= z <= z2, f)  # noqa: E731
    # Módulo de apoio: amostras da cava e dos blocos na parede leste.
    mobilia(c, lado("west", 15, 33, 17, 37), [amostra(STONE), amostra(FRAG), amostra(BASALT), amostra("ad_astra:moon_desh_ore"), PC])
    # Laboratório de blocos na ala noroeste: moagem, prensa, queima e ensaio.
    mobilia(c, lado("south", 6, 33, 10, 36), [pilha(E("mekanism:crusher")), pilha(E("create:basin", facing="down"), None, E("create:mechanical_press")), pilha(E("mekanism:energized_smelter")), S("minecraft:stonecutter", facing="south")])
    mobilia(c, lado("north", 6, 36, 10, 39), [pilha(BANCADA, RBRICK), pilha(BANCADA, POLI), pilha(BANCADA, "supplementaries:jar"), TELA])
    # Vestiário de trajes no cruzamento, com ar e água na ala leste.
    mobilia(c, lado("east", 11, 39, 12, 43), [traje, traje, traje, traje])
    mobilia(c, lado("south", 18, 38, 21, 41), [pilha(E("ad_astra:oxygen_loader")), pilha(E("ad_astra:energizer")), pilha(E("mekanism:electrolytic_separator"))])
    mobilia(c, lado("north", 18, 41, 21, 44), [pilha(E("ad_astra:oxygen_distributor")), pilha(E("mekanism:basic_chemical_tank")), pilha(E("mekanism:basic_fluid_tank"))])
    # Refeitório ao sul da galeria.
    mobilia(c, lado("west", 15, 45, 17, 49), [fridge(), pia, fogao, micro, gaveta])
    mesas(c, [(14, 47)], eixo="z")
    # Dormitório na ala sudoeste.
    mobilia(c, lado("south", 6, 44, 9, 47), [BELICHE, BELICHE])
    mobilia(c, lado("north", 6, 47, 9, 50), [wardrobe("birch"), desk_with_pc("birch", False), drawer("birch")])
    tapete(c, H, lambda x, z: 6 <= x <= 9 and z > 42)
    tapete(c, H, lambda x, z: 11 <= x <= 20 and 40 <= z <= 42, "light_gray")
    luzes(c, [(14, 33), (14, 37), (8, 36), (14, 42), (19, 41), (14, 45), (14, 49), (8, 47)])


def track(c, L, x1, z1, x2, z2):
    """Via de bitola larga para vagonetes: lastro, dormentes e dois trilhos."""
    along = x1 != x2
    for a in range(min(x1, x2) if along else min(z1, z2), (max(x1, x2) if along else max(z1, z2)) + 1):
        for w in range(-2, 3):
            x, z = (a, z1 + w) if along else (x1 + w, a)
            k.put(c, x, G, z, POLI if a % 2 and abs(w) < 2 else COB)
            if abs(w) == 1:
                k.put(c, x, G + 1, z, k.slab("ad_astra:steel_plating_slab"))


def cart(c, x, z, axis, load=SHAT):
    """Vagonete basculante."""
    for a in (-1, 0, 1):
        for w in (-1, 0, 1):
            X, Z = (x + a, z + w) if axis == "x" else (x + w, z + a)
            k.put(c, X, G + 1, Z, HAZ if w and a else STEEL)
            k.put(c, X, G + 2, Z, STEEL)
            k.put(c, X, G + 3, Z, load if not a and not w else YEL)
    k.put(c, x, G + 4, z, load if load != SHAT else k.slab("rocketnautics:lunar_shattered_regolith_slab"))


def kiln(c, cx, z1, z2):
    """Forno de sinterização: túnel de tijolo de regolito com cintas, boca refratária e aletas no dorso."""
    H = Hull(c).tube("z", z1, z2, cx, 4, 4, flat=G)
    H.shell(lambda x, y, z: STEEL if (z - z1) % 4 == 1 else MOONB if y <= G + 2 else RBRICK)
    H.deck(G, "immersiveengineering:blastbrick")
    for x, y, z in H.void:
        if y > G and any((x + a, y + b, z) in H.skin for a, b in N4):
            k.put(c, x, y, z, "immersiveengineering:blastbrick")
    for w in (-1, 1):
        for z in range(z1 + 2, z2 + 1):
            k.put(c, cx + w, G + 1, z, k.slab("ad_astra:steel_plating_slab"))
    for u in range(-5, 6):
        for y in range(G + 1, 11):
            d = math.hypot(u, y - 4)
            if d <= 5.35:
                k.put(c, cx + u, y, z2 + 1, "immersiveengineering:blastbrick_reinforced" if d > 3.35 else k.get(c, cx + u, y, z2))
            if abs(u) <= 1 and G < y <= 5:
                for q in (0, 1):
                    k.put(c, cx + u, y, z2 + q, k.slab("ad_astra:steel_plating_slab") if y == G + 1 and u else AIR)
            elif d <= 3.35:
                k.put(c, cx + u, y, z2 + 1, "immersiveengineering:blastbrick")
    for u in (-2, 2):  # porta levantada na guia
        k.fill(c, cx + u, G + 1, z2 + 2, cx + u, 10, z2 + 2, STEEL)
    k.fill(c, cx - 1, 6, z2 + 2, cx + 1, 9, z2 + 2, YEL)
    k.fill(c, cx - 1, 7, z2 + 2, cx + 1, 7, z2 + 2, HAZ)
    k.fill(c, cx - 2, 10, z2 + 2, cx + 2, 10, z2 + 2, STEEL)
    luzes(c, [(cx, z1 + 3), (cx, z2 - 4)])
    for z in range(z2 - 4, z2 + 1, 2):
        k.fill(c, cx - 2, 9, z, cx + 2, 10, z, WHITE)


def stacks(c):
    """Pátio de blocos sinterizados em pilhas numeradas pela altura."""
    for i, x in enumerate((33, 38, 43, 48)):
        for j, z in enumerate((29, 33, 37, 41, 45)):
            h = 1 if (i, j) == (0, 2) else (0, 2, 3, 4, 5, 3, 2)[(i * 3 + j * 2) % 7]
            if not h or (i, j) in ((2, 1), (2, 2), (0, 1)):
                h = 1
            m = RBRICK if (i + j) % 3 else POLI
            for a in range(4):
                for b in range(3):
                    k.put(c, x + a, G, z + b, LEAD)
                    t = h - (a == 3 and (i + j) % 2)
                    for v in range(1, t + 1):
                        k.put(c, x + a, G + v, z + b, m if v % 3 else REG)


def gantry(c, x1, x2, cz):
    """Pórtico rolante de duas vigas, carrinho, carga suspensa e cabine sob a viga."""
    for x in (x1, x2):
        for z in range(4, 51):
            k.put(c, x, G, z, LEAD)
            k.put(c, x, G + 1, z, IND if z % 6 else STEEL)
        for z in (4, 50):
            k.put(c, x, G + 2, z, HAZ)
    top = 22
    for x, inw in ((x1, 1), (x2, -1)):
        for s in (-1, 1):
            z = cz + 6 * s
            for q in range(-2, 3):
                k.put(c, x, G + 2, z + q, HAZ if q % 2 == 0 else STEEL)
                k.put(c, x, G + 3, z + q, YEL)
            for e in (0, inw):
                strut(c, (x + e, G + 3, z), (x + e, top, cz + 2 * s), YEL)
        for y in (9, 15):
            w = round(6 - 4 * (y - 5) / (top - 5))
            k.fill(c, x, y, cz - w, x, y, cz + w, YEL)
        k.fill(c, x - inw, top, cz - 2, x - inw, top, cz + 2, YEL)
    for s in (-2, 2):
        beam(c, (x1 - 2, top, cz + s), (x2 + 2, top, cz + s), YEL, GUARD, 4, 4)
    for x in range(x1 - 2, x2 + 3):
        k.fill(c, x, top, cz - 1, x, top, cz + 1, YEL if x in (x1 - 2, x2 + 2) else GRATE)
    # Mastro central com escada de mão até a passarela.
    k.fill(c, x1, G + 2, cz, x1, top, cz, STEELSCAF)
    ladder(c, x1 + 1, G + 1, top, cz, "east")
    # Carrinho e casa do guincho.
    tx = 45
    for x in range(tx - 3, tx + 4):
        for z in range(cz - 2, cz + 3):
            k.put(c, x, top + 5, z, STEEL if abs(z - cz) == 2 else YEL)
            if abs(x - tx) < 3 and abs(z - cz) < 2:
                k.put(c, x, top + 6, z, WHITE if abs(x - tx) == 2 else COIL)
                k.put(c, x, top + 7, z, k.slab(RIM) if abs(x - tx) == 2 or z != cz else WHITE)
    for x in (tx - 2, tx + 2):
        for z in (cz - 1, cz + 1):
            k.fill(c, x, 14, z, x, top + 4, z, S("minecraft:chain", axis="y", waterlogged=False))
    k.fill(c, tx - 3, 13, cz - 1, tx + 3, 13, cz + 1, YEL)
    k.fill(c, tx - 3, 13, cz, tx + 3, 13, cz, HAZ)
    for y in (10, 11, 12):
        k.fill(c, tx - 2, y, cz - 1, tx + 2, y, cz + 1, RBRICK if y != 11 else REG)
    # Cabine.
    f = 17
    for x in range(33, 39):
        for z in range(cz - 2, cz + 4):
            for y in range(f, top + 1):
                wall = x in (33, 38) or z in (cz - 2, cz + 3)
                corner = x in (33, 38) and z in (cz - 2, cz + 3)
                if y == top and abs(z - cz) <= 1:
                    continue
                s = (YEL if wall else WGLASS if z == cz + 2 else PLATE) if y == f else WHITE if y == top else (WHITE if corner else WGLASS if y in (f + 2, f + 3) else YEL if y == f + 1 else BLUE if x in (35, 36) else WHITE) if wall else AIR
                if y == top and k.get(c, x, y, z) == YEL:
                    continue
                k.put(c, x, y, z, s)
    k.put(c, 33, top + 1, cz, STEELSCAF)  # encosto da escada acima da escotilha
    ladder(c, 34, f + 1, top + 1, cz, "east")
    # Comandos do pórtico: painel na janela sul, assento e rádio.
    mobilia(c, [(x, cz + 2, "north") for x in (35, 36, 37)], [PC, pilha(k.stair("minecraft:polished_andesite_stairs", "south", "top"), S("minecraft:lever", face="floor", facing="south", powered=False)), TELA], f + 1)
    k.put(c, 36, f + 1, cz + 1, S("create:yellow_seat", waterlogged=False))
    luzes(c, [(36, cz)], f + 1)
    chest(c, 37, f + 1, cz - 1, LOOT, "west")
