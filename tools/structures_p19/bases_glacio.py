"""Estação criogênica de Glacio: medicina e biologia do frio sobre pernas, com a neve passando por baixo.

a: comboio de módulos facetados em curva, sobre pernas hidráulicas com esquis, e a bateria de dewars na ponta.
b: estrela de três braços sobre pernas em V, casca polida como um cristal deitado, e trincheira de câmaras de gelo.
As duas têm campo de gelo, camas criogênicas, enfermaria com arca e uma cúpula pequena no alto do módulo principal.
"""
import math
import random

from structures_p19.espaco_kit import *
from structures_p19.bases import template
from structures_p19.cidade_kit import Land

LOOT = "p12_glacio_cryo"
G = 2
SNOW, PACK, ICE = "minecraft:snow_block", "minecraft:packed_ice", "minecraft:blue_ice"
ROUGH, FROST, STONE = "ad_astra:permafrost", "ad_astra:permafrost_bricks", "ad_astra:glacio_stone"
NAVY, NAVY2 = "minecraft:blue_concrete", "immersiveengineering:sheetmetal_colored_blue"
RED, CARMINE = "minecraft:red_concrete", "ad_astra:calorite_plating"
CHROME = "minecraft:iron_block"
FLOOR = "ad_astra:iron_plating"
RUBBER, RUBBER2 = "minecraft:black_concrete", "minecraft:gray_concrete"
STEP = "ad_astra:steel_plating_stairs"


# ------------------------------------------------------------------------------ volumes facetados

def taper(r1, y1, r2, y2):
    """Normal (raio, altura) e distância do plano que passa por dois pontos, de baixo para cima."""
    a, b = y2 - y1, r1 - r2
    n = math.hypot(a, b)
    return a / n, b / n, (a * r1 + b * y1) / n


class Solid:
    """Poliedro convexo em eixos próprios: u no comprimento, v na largura, giro em graus (0 = leste, 90 = sul)."""

    def __init__(self, cx, cz, turn=0):
        self.cx, self.cz = cx, cz
        self.ux, self.uz = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        self.f = []

    def local(self, x, z):
        a, b = x - self.cx, z - self.cz
        return a * self.ux + b * self.uz, -a * self.uz + b * self.ux

    def world(self, u, v):
        return round(self.cx + u * self.ux - v * self.uz), round(self.cz + u * self.uz + v * self.ux)

    def side(self, turn, r1, y1, r2, y2, tag):
        """Face voltada para turn (no eixo local), pelos pontos (r1, y1) e (r2, y2)."""
        nr, ny, d = taper(r1, y1, r2, y2)
        self.f.append((nr * math.cos(math.radians(turn)), ny, nr * math.sin(math.radians(turn)), d, tag))
        return self

    def face(self, p, q, r, inside, tag):
        """Face por três pontos locais (u, y, v)."""
        a, b = [q[i] - p[i] for i in range(3)], [r[i] - p[i] for i in range(3)]
        n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        m = math.sqrt(sum(i * i for i in n))
        n = [i / m for i in n]
        d = sum(n[i] * p[i] for i in range(3))
        if sum(n[i] * inside[i] for i in range(3)) > d:
            n, d = [-i for i in n], -d
        self.f.append((*n, d, tag))
        return self

    def flat(self, top=None, bottom=None):
        if top is not None:
            self.f.append((0, 1, 0, top, "top"))
        if bottom is not None:
            self.f.append((0, -1, 0, -bottom, "belly"))
        return self

    def near(self, x, y, z):
        """(distância à face mais próxima, etiqueta, aresta) ou None se estiver fora."""
        u, v = self.local(x, z)
        best = second = -99
        tag = None
        for a, b, d_, d, t in self.f:
            s = a * u + b * y + d_ * v - d
            if s > .001:
                return None
            if s > best:
                best, second, tag = s, best, t
            elif s > second:
                second = s
        return best, tag, second > best - .55 and second > -1.05


class Shell(Hull):
    """União de sólidos com a pele pintada por face. paint(tag, edge, solid, x, y, z) -> estado."""

    def add(self, *solids):
        for s in solids:
            for x in range(self.c.sx):
                for z in range(self.c.sz):
                    if math.hypot(x - s.cx, z - s.cz) > 34:
                        continue
                    for y in range(3, self.c.sy):
                        n = s.near(x, y, z)
                        if n:
                            self.cells.add((x, y, z))
                            old = self.info.get((x, y, z))
                            if old is None or n[0] < old[0][0]:
                                self.info[x, y, z] = (n, s)
        return self

    def __init__(self, c):
        super().__init__(c)
        self.info = {}

    def paint(self, fn):
        def wall(x, y, z):
            (_, tag, edge), s = self.info[x, y, z]
            return fn(tag, edge, s, x, y, z)
        return self.shell(wall)


# ------------------------------------------------------------------------------ terreno

def plates(seed, scale, w, d):
    """Placas de gelo: um centro por célula da malha, sorteado."""
    rng, out = random.Random(seed), []
    for i in range(-1, w // scale + 2):
        for j in range(-1, d // scale + 2):
            out.append((i * scale + rng.uniform(0, scale), j * scale + rng.uniform(0, scale), rng.random()))
    return out


def icefield(c, land, seed, where, scale=11, crack=.8):
    """Campo de gelo: placas empurradas umas contra as outras, com fendas azuis rebaixadas entre elas."""
    pts = plates(seed, scale, c.sx, c.sz)
    for (x, z), y in list(land.h.items()):
        if not where(x, z) or not k.is_air(c, x, y + 1, z):
            continue
        near = sorted((math.hypot(x - a, z - b), t) for a, b, t in pts)[:2]
        gap = near[1][0] - near[0][0]
        if gap < crack:
            k.put(c, x, y, z, AIR)
            k.put(c, x, y - 1, z, ICE)
            continue
        kind = near[0][1]
        lift = 1 if kind > .62 else 0
        for h in range(1, lift + 1):
            k.put(c, x, y + h, z, PACK)
        rim = gap < crack + 1.5
        k.put(c, x, y + lift, z, PACK if rim or kind > .88 or kind < .1 else SNOW)
        land.h[x, z] = y + lift


def serac(c, land, x, z, h, lean, r=1.6):
    """Bloco de gelo baixo e inclinado, partido do campo."""
    y0 = land.top(x, z)
    for i in range(h + 1):
        for a in range(-3, 4):
            for b in range(-3, 4):
                if max(abs(a), abs(b), (abs(a) + abs(b)) / 1.35) <= r * (1 - .55 * i / max(1, h)) + .1:
                    X, Z = round(x + a + lean[0] * i), round(z + b + lean[1] * i)
                    k.put(c, X, y0 + i, Z, SNOW if i == h else ICE if (a + b + i) % 3 == 0 else PACK, keep=i > 0)


def drift(c, solids, soil=SNOW):
    """Cauda de neve: elipses (cx, cz, rx, rz, h) somadas ao terreno, sempre apoiadas."""
    for cx, cz, rx, rz, h in solids:
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                q = math.hypot((x - cx) / rx, (z - cz) / rz)
                if q >= 1 or not k.inb(c, x, 0, z) or k.is_air(c, x, 1, z):
                    continue
                n = h * (1 - q * q) * (.7 + .5 * noise(7, x, z, 4))
                for y in range(G, G + 1 + round(n)):
                    k.put(c, x, y, z, soil, keep=True)


FIRM = {SNOW, PACK, ICE, CHROME, STEEL, IRON, RED, NAVY, RUBBER, RUBBER2, ALU}


def dust(c, seed, chance=.45, low=6):
    """Neve fina no topo do que está ao ar livre acima de low, só sobre bloco cheio e opaco."""
    prot = k.protected(c)
    for x in range(c.sx):
        for z in range(c.sz):
            y = ground_y(c, x, z)
            if low < y < c.sy - 1 and k.get(c, x, y, z) in FIRM and (x, y + 1, z) not in prot and noise(seed, x, z, 3.5) < chance:
                k.put(c, x, y + 1, z, S("minecraft:snow", layers=1 + int(noise(seed + 2, x, z, 3) * 3)))


# ------------------------------------------------------------------------------ peças comuns

def bellows(c, p, q, y=10, r=2.3):
    """Fole sanfonado entre dois módulos, com passagem de 3 de largura e piso em y - 2."""
    n = math.hypot(q[0] - p[0], q[1] - p[1])
    ux, uz = (q[0] - p[0]) / n, (q[1] - p[1]) / n
    lane = []
    for x in range(math.floor(min(p[0], q[0]) - 5), math.ceil(max(p[0], q[0]) + 6)):
        for z in range(math.floor(min(p[1], q[1]) - 5), math.ceil(max(p[1], q[1]) + 6)):
            u, v = (x - p[0]) * ux + (z - p[1]) * uz, -(x - p[0]) * uz + (z - p[1]) * ux
            if -1.5 <= u <= n + 1.5 and abs(v) <= 1.45:
                lane.append((x, z))
            if not -.4 <= u <= n + .4:
                continue
            big = int(u + .5) % 2 == 0
            for h in range(-3, 4):
                m = max(abs(v), abs(h) - .3, (abs(v) + abs(h)) / 1.45)
                if m <= r + (.8 if big else 0):
                    k.put(c, x, y + h, z, RUBBER if big else RUBBER2, keep=True)
    for x, z in lane:
        k.put(c, x, y - 2, z, FLOOR)
        for h in (-1, 0, 1):
            k.put(c, x, y + h, z, AIR)
            k.protect(c, (x, y + h, z))


def hydraulic(c, s, u, v, top, ski=2):
    """Perna hidráulica com camisa de aço, haste polida e esqui de ponta erguida."""
    x, z = s.world(u, v)
    ground = G
    for y in range(ground + 1, top + 1):
        k.put(c, x, y, z, STEEL if y > ground + 4 else CHROME if y > ground + 1 else STEEL)
    k.put(c, x, ground + 5, z, RED)
    xi, zi = s.world(u, v - (2 if v > 0 else -2))
    strut(c, (x, top - 2, z), (xi, top - 2, zi), STEEL, keep=True)
    for w in (0, 1 if v > 0 else -1):
        a, b = s.world(u - ski, v + w), s.world(u + ski, v + w)
        strut(c, (a[0], ground + 1, a[1]), (b[0], ground + 1, b[1]), IRON)
        for e in (-ski - 1, ski + 1):
            X, Z = s.world(u + e, v + w)
            dx, dz = X - x, Z - z
            f = ("east" if dx > 0 else "west") if abs(dx) >= abs(dz) else ("south" if dz > 0 else "north")
            k.put(c, X, ground + 1, Z, k.stair("minecraft:smooth_quartz_stairs", f), keep=True)


def stairs_out(c, x, y, z, side, half=1):
    """Patamar gradeado em (x, y - 1, z) e lance reto até o chão, na direção side. y é o nível dos pés."""
    dx, dz = VEC[side]
    px, pz = (1, 0) if side in ("north", "south") else (0, 1)
    for d in range(2):
        for a in range(-half - 1, half + 2):
            X, Z = x + dx * d + px * a, z + dz * d + pz * a
            k.put(c, X, y - 1, Z, GRATE)
            if abs(a) == half + 1:
                k.put(c, X, y, Z, ALUFENCE)
    n = y - 1 - G
    for i in range(n):
        for a in range(-half - 1, half + 2):
            X, Z = x + dx * (2 + i) + px * a, z + dz * (2 + i) + pz * a
            v = y - 1 - i
            for h in range(1, 4):
                k.put(c, X, v + h, Z, AIR)
            if abs(a) <= half:
                k.put(c, X, v, Z, k.stair("ad_astra:iron_plating_stairs", OPP[side]))
                k.protect(c, (X, v + 1, Z), (X, v + 2, Z))
            else:
                k.put(c, X, v, Z, k.stair("minecraft:smooth_quartz_stairs", OPP[side]))
                k.put(c, X, v + 1, Z, ALUFENCE)
    for a in (-half - 1, half + 1):
        for h in range(G + 1, y - 1):
            k.put(c, x + dx + px * a, h, z + dz + pz * a, STEELSCAF, keep=True)


def cupola(c, x, y, z, r=3, h=4, rib=STEEL, glass=GLASS):
    """Cúpula de observação pequena: anel, prisma e topo facetados em vidro com nervuras."""
    k.protect(c, *[(x + a, v, z + b) for a in range(-r - 1, r + 2) for b in range(-r - 1, r + 2) for v in range(y, y + h + 1)])
    for i in range(h):
        q = r + .2 - (0 if i < 2 else (i - 1) * 1.05)
        for a in range(-r - 1, r + 2):
            for b in range(-r - 1, r + 2):
                d = max(abs(a), abs(b), (abs(a) + abs(b)) / 1.42)
                if d > q:
                    continue
                wall = d > q - 1 or i == h - 1
                beam = i == 0 or abs(a) == abs(b) or i == h - 1 and a == b == 0
                k.put(c, x + a, y + i, z + b, (rib if beam else glass) if wall else AIR)


def antenna(c, x, y, z, h):
    k.fill(c, x, y, z, x, y + h - 1, z, ALUFENCE)
    k.put(c, x, y, z, IRON)
    k.put(c, x, y + h, z, "minecraft:red_stained_glass")
    k.put(c, x + 1, y + h - 2, z, S("minecraft:lightning_rod", facing="east", powered=False, waterlogged=False))
    k.put(c, x - 1, y + h - 3, z, S("minecraft:lightning_rod", facing="west", powered=False, waterlogged=False))


def snowcat(c, x, y, z, face="east", body=RED):
    """Trator de neve: esteiras largas, cabine envidraçada e caçamba baixa, 7 por 5."""
    dx, dz = VEC[face]
    px, pz = VEC[CW[face]]
    at_ = lambda a, w: (x + dx * a + px * w, z + dz * a + pz * w)  # noqa: E731
    for w in (-2, 2):
        for a in range(-3, 4):
            X, Z = at_(a, w)
            k.put(c, X, y, Z, RUBBER if abs(a) < 3 else k.stair("minecraft:polished_blackstone_stairs", face if a < 0 else OPP[face]))
            if abs(a) < 3:
                k.put(c, X, y + 1, Z, k.slab("ad_astra:steel_plating_slab"))
    for a in range(-3, 4):
        for w in (-1, 0, 1):
            X, Z = at_(a, w)
            k.put(c, X, y, Z, STEEL)
            k.put(c, X, y + 1, Z, body if a > -3 else CARMINE)
            if a in (0, 1, 2):
                k.put(c, X, y + 2, Z, (GLASS if a == 2 or w else body) if a > 0 or w else body)
                k.put(c, X, y + 3, Z, body if a < 2 else k.slab("immersiveengineering:slab_sheetmetal_steel"))
            elif a < 0 and w:
                k.put(c, X, y + 2, Z, GUARD)
    for w in (-2, -1, 0, 1, 2):
        X, Z = at_(4, w)
        k.put(c, X, y, Z, IRON)


def sledge(c, x, y, z, axis, load):
    """Trenó de carga com dois esquis e carga baixa."""
    for a in range(-2, 3):
        for w in (-1, 0, 1):
            X, Z = (x + a, z + w) if axis == "x" else (x + w, z + a)
            k.put(c, X, y, Z, STEEL if w and abs(a) < 2 else k.slab("ad_astra:steel_plating_slab", "top"))
            if abs(a) < 2:
                k.put(c, X, y + 1, Z, load(a, w))


# ------------------------------------------------------------------------------ mobília

class E:
    """Máquina de verdade: vai por eq(), vazia e desligada. face=False para bloco sem frente."""

    def __init__(self, block, face=True, **props):
        self.block, self.face, self.props = block, face, props


def T(block, **props):
    """Móvel com frente: recebe o lado para onde olha."""
    return lambda f: st(block, facing=f, **props)


class Fit:
    """Coloca móveis num piso só, sem invadir passagem, porta ou outro móvel. Recusas ficam em c.refused."""

    def __init__(self, c, y):
        self.c, self.y = c, y
        if not hasattr(c, "refused"):
            c.refused = []

    def free(self, x, z, h=1):
        return all(k.is_air(self.c, x, self.y + i, z) and (x, self.y + i, z) not in k.protected(self.c) for i in range(h)) \
            and not k.is_air(self.c, x, self.y - 1, z)

    def put(self, x, z, f, *stack):
        if not self.free(x, z):
            self.c.refused.append((x, self.y, z, getattr(stack[0], "block", None) or str(stack[0])[:50]))
            return False
        for i, s in enumerate(stack):
            if s is None or not k.is_air(self.c, x, self.y + i, z):
                continue
            if isinstance(s, E):
                eq(self.c, x, self.y + i, z, s.block, **({"facing": f} if s.face else {}), **s.props)
            else:
                k.put(self.c, x, self.y + i, z, s(f) if callable(s) else s)
        return True

    def line(self, x, z, along, f, *stacks):
        """Fila de móveis a partir de (x, z) na direção along, todos olhando para f. None pula a célula."""
        dx, dz = VEC[along]
        for i, s in enumerate(stacks):
            if s:
                self.put(x + dx * i, z + dz * i, f, *(s if isinstance(s, list) else [s]))

    def bed(self, x, z, head, color="white", lid=False):
        """Cama com o pé em (x, z). lid=True vira cama de gelo: berço de gelo azul e tampa de vidro."""
        dx, dz = VEC[head]
        X, Z = x + dx, z + dz
        if not (self.free(x, z, 2) and self.free(X, Z, 2)):
            self.c.refused.append((x, self.y, z, "cama"))
            return
        for a, b, part in ((x, z, "foot"), (X, Z, "head")):
            k.put(self.c, a, self.y, b, S(f"minecraft:{color}_bed", facing=head, part=part, occupied=False))
            k.protect(self.c, (a, self.y, b), (a, self.y + 1, b))
            if lid is not False:
                k.put(self.c, a, self.y - 1, b, ICE)
            if lid:
                k.put(self.c, a, self.y + 1, b, GLASS)

    def lights(self, cells, state=CEIL):
        """Lâmpada sob o teto real de cada coluna."""
        for x, z in cells:
            y = self.y + 1
            while y < self.c.sy - 1 and k.is_air(self.c, x, y + 1, z):
                y += 1
            if y > self.y + 1 and k.is_air(self.c, x, y, z):
                k.put(self.c, x, y, z, state)

    def wall(self, x, side):
        """Última célula livre da coluna x antes da parede do lado norte ou sul."""
        step = -1 if side == "north" else 1
        zs = [z for z in range(self.c.sz) if self.free(x, z, 2)]
        return (min(zs) if step < 0 else max(zs)) if zs else None


CAB, DRAW = "refurbished_furniture:white_kitchen_cabinetry", "refurbished_furniture:white_kitchen_drawer"
SINK, BASIN = T("refurbished_furniture:white_kitchen_sink"), T("refurbished_furniture:white_basin")
FRIDGE = [T("refurbished_furniture:light_fridge", open=False), T("refurbished_furniture:light_freezer", open=False)]
STORE = T("refurbished_furniture:birch_storage_cabinet", hinge="left", open=False)
JARS, PC = T("cluttered:assorted_glass_jars", waterlogged=False), T("refurbished_furniture:computer", powered=False)
WARDROBE = [T("mcwfurnitures:birch_wardrobe", hinge="left", connection="bottom"), T("mcwfurnitures:birch_wardrobe", hinge="left", connection="top")]
SHELF = [T("mcwfurnitures:birch_bookshelf", connection="bottom"), T("mcwfurnitures:birch_bookshelf", connection="top")]
BENCH = "minecraft:smooth_quartz"
STAND = T("handcrafted:birch_nightstand", color="none", waterlogged=False)
CHAIR = T("refurbished_furniture:birch_chair", tucked=False)
SCREEN = "minecraft:light_blue_stained_glass_pane"
CORE = "rechiseled:blue_ice_pillar"
MONITOR, COMPUTER = E("computercraft:monitor_normal"), E("computercraft:computer_normal")
FREEZER = E("ad_astra:cryo_freezer")
DESK = lambda f: k.stair("minecraft:polished_andesite_stairs", OPP[f], "top")  # noqa: E731


def table(c, x1, z1, x2, z2, y, top=()):
    """Mesa comprida de bétula, com as pontas ligadas."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            k.put(c, x, y, z, st("refurbished_furniture:birch_table", north=z > z1, south=z < z2, west=x > x1, east=x < x2))
    for x, z, s in top:
        k.put(c, x, y + 1, z, s)


def repave(c, y, state, where):
    """Troca o piso metálico de uma sala, para cada função ter o seu chão."""
    for (x, v, z), b in list(c.blocks.items()):
        if v == y and b[0] == FLOOR and where(x, z):
            k.put(c, x, y, z, state)


def bulkhead(c, cells, y, door, f, h=3, state=STEEL):
    """Antepara de fole: fecha a passagem e deixa uma porta comum com visor em cima."""
    for x, z in cells:
        for i in range(h):
            if (x, z) != door:
                k.put(c, x, y + i, z, state)
    x, z = door
    k.door(c, x, y, z, DOOR, f)
    k.put(c, x, y + 2, z, GLASS)


# ------------------------------------------------------------------------------ modelo a: comboio

FLOOR_Y = 8  # laje: os pés ficam em 9 e o ventre do casco em 7


def car(cx, cz, turn, half=5.2):
    """Módulo do comboio: seção hexagonal alta, pontas chanfradas em planta e em corte."""
    s = Solid(cx, cz, turn).flat(14.4, 6.6)
    for t, tag in ((90, "wall"), (-90, "wall")):
        s.side(t, 5.2, 9, 5.2, 11.4, tag).side(t, 5.2, 11.4, 2.2, 14.5, "roof").side(t, 3.2, 6.6, 5.3, 9.2, "keel")
    for t in (0, 180):
        s.side(t, half, 8, half, 11.4, "end").side(t, half + .1, 11.4, half - 2.6, 14.5, "roof").side(t, half - 1.4, 6.6, half + .1, 8.6, "keel")
        for w in (-1, 1):
            s.side(t + w * 45, (half + 5.2) * .707 - 1.1, 7, (half + 5.2) * .707 - 1.1, 12, "corner")
    return s


def dewar(c, x, z, h, seed, band=RED):
    """Dewar vertical alto: corpo branco, quatro aletas, cintas e geada que desce do topo e sobe da saia."""
    y0, y1 = G + 1, G + h
    for a, b in ((-2, -1), (2, -1), (-2, 1), (2, 1), (-1, -2), (1, -2), (-1, 2), (1, 2)):
        k.fill(c, x + a, y0, z + b, x + a, y0 + 1, z + b, STEEL)
    for y in range(y0 + 2, y1 + 1):
        t = (y - y0) / (y1 - y0)
        r = 1.5 if y in (y0 + 2, y1) else 2
        for a in range(-2, 3):
            for b in range(-2, 3):
                if math.hypot(a, b) > r + .35:
                    continue
                rime = noise(seed, x + a * 2 + y * .6, z + b * 2 - y * .5, 3)
                s = PACK if rime > .7 + abs(t - .3) * .5 else SNOW if rime > .46 + abs(t - .3) * .4 else CHROME
                if y in (y0 + 5, y1 - 3):
                    s = band
                elif y == y1 - 2:
                    s = STEEL
                k.put(c, x + a, y, z + b, s)
        if y0 + 3 < y < y1 - 1:  # aletas radiais
            for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                k.put(c, x + a, y, z + b, PACK if noise(seed + 3, x + a, y + z + b, 2.5) > .62 else ALU)
    k.put(c, x, y1 + 1, z, STEEL)
    k.put(c, x, y1 + 2, z, S("immersiveengineering:steel_fence", waterlogged=False))
    k.put(c, x, y1 + 3, z, "createdeco:industrial_iron_hull")
    k.fill(c, x, y0, z, x, y0 + 1, z, STEEL)


def vaporizer(c, x, z, h):
    """Torre de vaporização: feixe de aletas finas em cruz, coberta de geada."""
    for y in range(G + 1, G + 1 + h):
        for a in range(-1, 2):
            for b in range(-1, 2):
                if a or b:
                    k.put(c, x + a, y, z + b, S("minecraft:iron_bars", waterlogged=False) if y in (G + 1, G + h) or a and b else PACK if noise(5, x + a * 3, y + b * 2, 2) > .55 else ALU)
        k.put(c, x, y, z, S("ad_astra:iron_pillar", axis="y"))


def rooms_a(c, hx, hz):
    """Interiores do comboio: enfermaria e comando no módulo central; refeitório, alojamento, laboratório e
    câmara criogênica, um por módulo, com antepara nas duas pontas de cada fole."""
    lane = (hz - 1, hz, hz + 1)
    for x in (hx + 7, 33, 43, 46):
        bulkhead(c, [(x, z) for z in lane], 9, (x, hz), "east")
    bulkhead(c, [(x, 20) for x in range(15, 20)], 9, (17, 20), "south")
    bulkhead(c, [(x, 22) for x in range(13, 18)], 9, (15, 22), "south")
    bulkhead(c, [(x, 29) for x in range(7, 10)], 9, (8, 29), "south")
    bulkhead(c, [(x, 34) for x in range(7, 10)], 9, (8, 34), "south")
    for x, z in ((8, 31), (8, 33), (31, hz), (44, hz)):  # luz de passagem no teto dos foles
        k.put(c, x, 12, z, S(BLUE, on=True))
    a = Fit(c, 9)
    repave(c, 8, "minecraft:light_gray_concrete", lambda x, z: math.hypot(x - hx, z - hz) < 8.2 and x < hx + 7 and z < 20)
    repave(c, 8, "minecraft:polished_andesite", lambda x, z: 33 < x < 43)
    repave(c, 8, "minecraft:birch_planks", lambda x, z: x > 46 and z < 19)
    repave(c, 8, "minecraft:polished_diorite", lambda x, z: x < 19 and 22 < z < 29)
    repave(c, 8, "ad_astra:permafrost_tiles", lambda x, z: x < 13 and z > 34)
    # enfermaria: leitos a oeste e a nordeste, triagem e farmácia a sudeste, com a arca
    for z in (12, 16):
        a.bed(18, z, "west")
    a.line(17, 13, "south", "east", [STAND, E("computercraft:monitor_normal")], SCREEN, [STAND, JARS])
    a.put(18, 14, "east", SCREEN)
    a.bed(28, 11, "east")
    a.line(26, 9, "east", "south", [STORE, STORE], [BASIN])
    a.put(25, 8, "south", E("ad_astra:oxygen_loader"))
    a.line(29, 16, "south", "west", [DESK, MONITOR], [DESK, COMPUTER])
    a.put(28, 16, "east", CHAIR)
    chest(c, hx + 4, 9, hz + 5, LOOT, "north")
    a.put(hx + 5, hz + 4, "west", STORE, JARS)
    a.line(20, 17, "south", "east", [BENCH, "minecraft:brewing_stand"], [BENCH, JARS])
    table(c, 23, 12, 24, 12, 9, [(23, 12, S("supplementaries:book_pile"))])
    a.put(22, 12, "east", CHAIR)
    a.lights([(20, 14), (23, 17), (26, 14), (23, 11), (27, 10)])
    # comando: três bancadas sob os janelões, mapa no centro e armários de circuito
    b = Fit(c, 15)
    b.line(20, 18, "east", "north", *[[DESK, m] for m in (MONITOR, COMPUTER, MONITOR, MONITOR, COMPUTER, MONITOR)])
    b.line(28, 12, "south", "west", *[[DESK, m] for m in (MONITOR, COMPUTER, MONITOR, E("ad_astra:oxygen_sensor"))])
    b.line(18, 12, "south", "east", *[[DESK, m] for m in (MONITOR, COMPUTER, MONITOR)], [DESK, T("ad_astra:radio")])
    for x, z, f in ((21, 17, "south"), (24, 17, "south"), (27, 13, "east"), (19, 13, "west")):
        b.put(x, z, f, S("create:red_seat", waterlogged=False))
    table(c, 22, 14, 24, 15, 15, [(23, 14, S("ad_astra:glacio_globe", powered=False, waterlogged=False)), (22, 15, "minecraft:white_carpet"), (24, 14, "supplementaries:book_pile")])
    for z in (9, 10):
        b.put(27, z, "west", "factory_blocks:metalbox", "factory_blocks:circuit", "factory_blocks:gcircuit")
    b.put(26, 8, "south", E("mekanism:basic_energy_cube"))
    b.lights([(20, 15), (26, 15), (23, 17), (26, 11), (20, 12)])
    k.put(c, hx + 2, 21, hz, S("create:red_seat", waterlogged=False))
    k.put(c, hx - 2, 21, hz, STAND("east"))
    k.put(c, hx, 24, hz, S("minecraft:sea_lantern"))
    # refeitório: cozinha na parede norte, mesa comprida ao sul
    hood = T("refurbished_furniture:light_range_hood", powered=False)
    a.line(35, 10, "east", "south", FRIDGE, T(DRAW, open=False), SINK, [T("refurbished_furniture:light_stove", open=False), None, hood], T(DRAW, open=False),
           [T(CAB, shape="default"), T("refurbished_furniture:light_microwave", open=False)], [T(CAB, shape="default"), T("refurbished_furniture:light_toaster", powered=False)])
    table(c, 36, 17, 40, 17, 9, [(37, 17, "refurbished_furniture:plate"), (39, 17, S("handcrafted:white_cup", facing="north", pieces="3", waterlogged=False))])
    for x in (36, 38, 40):
        a.put(x, 16, "south", CHAIR)
        a.put(x, 18, "north", CHAIR)
    a.put(34, 17, "east", E("ad_astra:water_pump"))
    a.put(34, 16, "east", E("mekanism:basic_fluid_tank", face=False))
    a.put(42, 17, "west", STORE, STORE)
    a.put(42, 11, "west", E("mekanism:resistive_heater"))
    a.lights([(36, 14), (40, 14), (38, 11), (38, 17)])
    # alojamento: quatro beliches, armários entre eles e a sala da proa diante da janela
    for x in (48, 50, 52, 54):
        bunk(c, x, 9, 11, "north", "blue")
    for x in (49, 51, 53):
        a.put(x, 10, "south", *WARDROBE)
    a.line(47, 17, "north", "east", [STAND, JARS], SHELF)
    a.line(48, 18, "east", "north", WARDROBE, [STAND, PC])
    a.line(55, 13, "south", "west", *[T("another_furniture:blue_sofa", type=v, waterlogged=False) for v in ("right", "middle", "left")])
    a.put(53, 14, "west", st("refurbished_furniture:birch_table", north=False, south=False, east=False, west=False), S("handcrafted:white_cup", facing="west", pieces="2", waterlogged=False))
    a.line(53, 18, "east", "north", SHELF, E("mekanism:resistive_heater"))
    a.lights([(49, 14), (53, 14), (51, 17)])
    # laboratório de testemunhos e biologia: bancada nas duas paredes inclinadas e ilha de gelo no meio
    core = [S(CORE, axis="x"), S(CORE, axis="z"), S(CORE, axis="x")]
    for (x, z), f, s in zip(((7, 25), (8, 24), (9, 23), (10, 22), (11, 21), (12, 20)), ("east", "east", "east", "south", "south", "south"),
                            (core, core, [BENCH, JARS], [E("mekanism:isotopic_centrifuge")], [SINK], [BENCH, COMPUTER])):
        a.put(x, z, f, *s)
    for (x, z), f, s in zip(((17, 25), (16, 26), (15, 27), (14, 28), (13, 29), (12, 30)), ("west", "west", "west", "north", "north", "north"),
                            ([E("mekanism:chemical_crystallizer")], [BENCH, "minecraft:brewing_stand"], [BENCH, MONITOR], [E("mekanism:chemical_infuser")], [FREEZER], core)):
        a.put(x, z, f, *s)
    for x, s in ((11, S(CORE, axis="x")), (12, S(CORE, axis="x")), (13, JARS)):
        a.put(x, 25, "south", BENCH, s)
    a.put(12, 26, "north", S("create:white_seat", waterlogged=False))
    a.lights([(12, 23), (10, 26), (14, 25), (12, 28)])
    # câmara criogênica: seis camas de gelo, congeladores entre elas e o coletor dos dewars no teto
    for z, lid in ((36, True), (38, True), (40, None), (42, True)):
        a.bed(5, z, "west", "light_blue", lid)
    for z, lid in ((36, True), (42, None)):
        a.bed(11, z, "east", "light_blue", lid)
    a.bed(8, 39, "north", "light_blue", True)  # berço central, com a coluna de serviço na cabeceira
    a.put(8, 37, "south", STEEL, S(BLUE, on=True), CHROME)
    a.line(4, 37, "south", "east", [FREEZER, MONITOR], None, [E("mekanism:basic_fluid_tank", face=False), STEEL], None, [FREEZER, MONITOR])
    a.put(12, 37, "west", FREEZER, MONITOR)
    a.put(12, 41, "west", E("mekanism:electric_pump"), STEEL)
    chest(c, 8, 9, 43, LOOT, "north")
    a.put(5, 43, "north", E("mekanism:basic_fluid_tank", face=False), CHROME, CHROME)
    a.put(11, 43, "north", E("mekanism:basic_fluid_tank", face=False), CHROME, CHROME)
    for z in range(36, 44):
        if k.is_air(c, 8, 13, z):
            k.put(c, 8, 13, z, S(BLUE, on=True) if z % 3 == 0 else CHROME)
    a.lights([(6, 39), (10, 39)])


@template("glacio_cryo_outpost_f19a", floors=[("Módulos", 8, 14, 11), ("Comando", 14, 20, 17), ("Cúpula", 20, 25, 22)])
def comboio():
    rng = random.Random(1905)
    c = canvas(59, 30, 59)
    hx, hz = 23, 14
    west = car(12, 25, 135)                       # módulo diagonal
    tail = car(8, 39, 90)                         # módulo criogênico, junto dos dewars
    mid, nose = car(38, hz, 0), car(51, hz, 0)    # refeitório e alojamento
    hub = Solid(hx, hz).flat(20.6, 6.6)
    for a in range(0, 360, 45):
        hub.side(a, 7.5, 9, 7.5, 15, "wall").side(a, 7.5, 15, 4.6, 20.8, "roof").side(a, 5.4, 6.6, 7.6, 9.2, "keel")
    cars = (west, tail, mid, nose)

    def raise_(x, z):  # dorso de neve atrás do comboio e cristas do campo, com o pátio limpo na curva
        back = 2.4 * math.exp(-((x - 44) / 9) ** 2 - ((z - 45) / 7) ** 2)
        return back + 1.6 * math.exp(-((x - 27) / 6) ** 2 - ((z - 52) / 5) ** 2) + .5 * noise(4, x, z, 9)

    land = Land(c, G, 61, [(0, 3, 58, 30, 11), (1, 6, 28, 57, 10), (16, 18, 52, 54, 17)], raise_,
                pads=[(1, 5, 58, 24, G, 5), (1, 16, 18, 57, G, 5), (16, 22, 32, 32, G, 6)], surf=SNOW, sub=PACK, rock=ROUGH, amp=5)
    icefield(c, land, 23, lambda x, z: z > 27 and x > 19 and not (x < 31 and z < 38) or z < 6 or x + z < 22 or x > 46 and z > 22)
    for x, z, h, lean in ((40, 44, 4, (.5, .3)), (44, 47, 5, (-.4, .4)), (47, 42, 3, (.4, -.5)), (29, 50, 4, (.5, -.2)), (25, 53, 3, (-.5, 0)),
                          (51, 33, 3, (.3, .5)), (35, 54, 2, (.4, .4)), (55, 28, 2, (0, .5)), (6, 11, 3, (.4, .4)), (11, 7, 4, (-.4, .3))):
        serac(c, land, x, z, h, lean, 1.7 + h * .12)
    for x, z in ((37, 49), (22, 46), (53, 24)):
        boulder(c, x, land.top(x, z), z, 2, [ROUGH, STONE, FROST], rng)
    drift(c, [(30, 15, 9, 1.6, 1.4), (45, 12, 7, 1.7, 1.6), (14, 20, 2.4, 6, 1.4), (8, 33, 1.6, 6, 1.2)])

    blue, red = Shell(c).add(*cars), Shell(c).add(hub)

    def coat(tag, edge, s, x, y, z):
        u, v = s.local(x, z)
        if tag == "wall" and y in (10, 11) and round(abs(u)) in (0, 1, 3):
            return GLASS
        if tag == "wall" and y in (9, 12) and round(abs(u)) < 4 or tag == "wall" and y in (10, 11):
            return IRON
        if s is nose and u > 4 and y in (10, 11) and abs(v) < 3.4:
            return GLASS
        if edge and tag == "top" or tag == "roof" and y == 14:
            return STEEL
        return {"keel": STEEL, "belly": DARK, "top": NAVY, "end": NAVY, "corner": NAVY}.get(tag, NAVY)

    def crimson(tag, edge, s, x, y, z):
        a, b = x - hx, z - hz
        t = min(abs(a), abs(b))
        if tag == "wall" and y in (10, 11, 12) and t <= 1 and max(abs(a), abs(b)) >= 7 or tag == "wall" and y in (10, 11, 12) and abs(abs(a) - abs(b)) <= 1:
            return GLASS
        if tag == "roof" and 16 <= y <= 18 and not edge:
            return GLASS if t < 3 and t != 2 or abs(abs(a) - abs(b)) <= 2 else IRON
        if y == 14 and tag in ("wall", "roof"):
            return CHROME
        return {"belly": DARK, "keel": STEEL, "top": CHROME}.get(tag, RED)

    blue.paint(coat)
    red.paint(crimson)
    blue.deck(FLOOR_Y, FLOOR)
    red.deck(FLOOR_Y, FLOOR)
    red.deck(14, "minecraft:polished_andesite")
    # foles: na diagonal o eixo dobra, e a sanfona acompanha
    r = .7071
    bellows(c, (hx - 7.5 * r - .4, hz + 7.5 * r + .4), (west.cx + 5.2 * r, west.cz - 5.2 * r))
    bellows(c, (west.cx - 5.2 * r, west.cz + 5.2 * r), (tail.cx, tail.cz - 5))
    bellows(c, (hx + 7.6, hz), (mid.cx - 5.2, hz))
    bellows(c, (mid.cx + 5.2, hz), (nose.cx - 5.2, hz))
    # pernas
    for s in cars:
        for u in (-3.4, 3.4):
            for v in (-6, 6):
                hydraulic(c, s, u, v, 10, 1 if s in (west,) else 2)
    for a in range(4):
        s = Solid(hx, hz, a * 90)
        for v in (-4, 4):
            if a % 2:
                hydraulic(c, s, 7, v, 8, 1)
    k.fill(c, hx - 1, G + 1, hz - 1, hx + 1, 6, hz + 1, STEEL)  # prumada de serviço
    # escada interna ao piso de observação
    flight(c, hx - 4, 9, hz - 6, "east", 6, STEP, 2)
    k.fill(c, hx - 4, 14, hz - 6, hx + 1, 14, hz - 5, AIR)
    k.fill(c, hx + 1, 14, hz - 6, hx + 1, 14, hz - 5, k.stair(STEP, "east"))
    k.fill(c, hx - 5, 15, hz - 4, hx + 1, 15, hz - 4, GUARD)
    k.fill(c, hx - 2, 9, hz - 6, hx + 1, 9, hz - 5, "ad_astra:steel_plating", keep=True)
    # entradas: eclusa do módulo central e saídas nas pontas
    X, Z = airlock(c, hx, 9, hz + 7, "south", depth=3, wall=RED, floor=FLOOR, roof=CARMINE)
    stairs_out(c, X, 9, Z + 1, "south")
    k.fill(c, 50, 8, hz + 5, 52, 8, hz + 5, FLOOR)
    k.door(c, 51, 9, hz + 5, DOOR, "south")
    k.put(c, 51, 11, hz + 5, GLASS)
    stairs_out(c, 51, 9, hz + 6, "south", 0)
    k.fill(c, 13, 8, 38, 13, 8, 40, FLOOR)
    k.door(c, 13, 9, 39, DOOR, "east")
    k.put(c, 13, 11, 39, GLASS)
    stairs_out(c, 14, 9, 39, "east", 0)
    # cúpula de observação, antenas e coberturas
    k.fill(c, hx - 2, 20, hz - 2, hx + 2, 20, hz + 2, FLOOR)
    cupola(c, hx, 21, hz, 3, 4, rib=CHROME)
    k.fill(c, hx, 15, hz - 3, hx, 20, hz - 3, STEEL)
    ladder(c, hx, 15, 20, hz - 2, "south")
    antenna(c, hx + 5, 19, hz + 1, 8)
    antenna(c, 40, 15, hz, 6)
    for x, z in ((35, hz - 1), (49, hz + 1), (53, hz - 1), (8, 36), (8, 42), (12, 25)):
        k.put(c, x, 15, z, "createdeco:industrial_iron_hull")
        k.put(c, x, 16, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))
    # bateria de dewars na ponta
    for x, z, h, sd in ((4, 49, 19, 1), (11, 49, 16, 2), (4, 56, 15, 3), (11, 56, 21, 4)):
        dewar(c, x, z, h, sd, RED if sd % 2 else NAVY)
    vaporizer(c, 16, 52, 11)
    vaporizer(c, 16, 47, 8)
    for x in (4, 11):  # coletor criogênico até o módulo da ponta
        pipe(c, [(x, 7, 47), (x, 7, 45), (8, 7, 45)], "minecraft:iron_block")
        k.fill(c, x, 7, 52, x, 7, 53, CHROME)
    pipe(c, [(8, 7, 45), (8, 7, 43)], "minecraft:iron_block")
    k.fill(c, 8, 8, 45, 8, 10, 45, CHROME)
    k.fill(c, 8, 10, 44, 8, 10, 45, CHROME)
    pipe(c, [(13, 5, 52), (15, 5, 52)], "minecraft:iron_block")
    pipe(c, [(16, 5, 50), (16, 5, 49)], "minecraft:iron_block")
    # pátio
    snowcat(c, 36, G + 1, 28, "east")
    sledge(c, 29, G + 1, 33, "x", lambda a, w: "createdeco:zinc_hull" if a else CARMINE)
    for i, (x, z) in enumerate(((31, 24), (36, 23), (42, 23), (19, 33), (19, 39), (18, 44))):
        y = land.top(x, z)
        k.fill(c, x, y + 1, z, x, y + 3, z, ALUFENCE)
        k.put(c, x, y + 4, z, "minecraft:red_wool")
    rooms_a(c, hx, hz)
    dust(c, 31, .2)
    return trim(c)


# ------------------------------------------------------------------------------ modelo b: cristal

def limb(cx, cz, turn, L, w0=6.8, w1=4.6, ridge=17.6, lean=1.6):
    """Braço da estrela: prisma de aresta deslocada que afina até uma proa facetada. Laje em 10."""
    s = Solid(cx, cz, turn).flat(None, 8.6)
    core = (4, 12, 0)
    s.face((0, 12, w0), (L, 12, w1), (0, ridge + 1.5, lean), core, "bright")
    s.face((0, 12, -w0), (L, 12, -w1), (0, ridge + 1.5, lean), core, "plain")
    s.face((0, 12.2, w0), (L, 12.2, w1), (0, 8.6, w0 - 3), core, "keel")
    s.face((0, 12.2, -w0), (L, 12.2, -w1), (0, 8.6, 3 - w0), core, "keel")
    for v, tag in ((w1 + 2, "prow"), (-w1 - 2, "prow2")):
        s.face((L + 2, 12, 0), (L - 4, 12, v), (L - 3, 18, 0), core, tag)
        s.face((L + 2, 12.2, 0), (L - 4, 12.2, v), (L - 1, 8.6, 0), core, "keel")
    s.f.append((-1, 0, 0, 1, "root"))
    return s


def spar(cx, cz, back=20, front=10):
    """Cristal principal deitado de norte a sul: cresce até o corte do janelão, que se inclina para fora."""
    s = Solid(cx, cz, 90).flat(None, 8.6)
    core = (0, 12, 0)
    for v in (-1, 1):
        s.face((front, 12.5, 9.4 * v), (-back, 12.5, 4.6 * v), (front, 18.5, 8.2 * v), core, "wall" if v > 0 else "wall2")
        s.face((front, 18.5, 8.4 * v), (-back, 14.5, 4.6 * v), (front, 25.5, (1.6 if v > 0 else 3.4) * v), core, "plain" if v > 0 else "bright")
        s.face((front, 12.6, 9.4 * v), (-back, 12.6, 4.6 * v), (front, 8.6, 5.6 * v), core, "keel")
        s.face((-back - 3, 12, 0), (-back + 3, 12, 6 * v), (-back + 3, 18, 0), core, "prow" if v > 0 else "prow2")
        s.face((-back - 3, 12.2, 0), (-back + 3, 12.2, 6 * v), (-back, 8.6, 0), core, "keel")
    s.face((front, 24.6, -3), (front, 24.6, 3), (-back, 15.6, 0), core, "crown")
    s.face((front - .4, 9, -3), (front - .4, 9, 3), (front + 3.4, 24, 0), core, "window")
    return s


def vee(c, s, u, spread=6, foot=0, top=9, span=1):
    """Pernas em V: do nó no ventre saem duas hastes para sapatas largas; span afasta os nós."""
    for v in (-1, 1):
        a, b = s.world(u, v * span), s.world(u + foot, v * spread)
        strut(c, (a[0], top, a[1]), (b[0], G + 2, b[1]), CHROME)
        e = s.world(u + (1 if foot >= 0 else -1), v * span)
        strut(c, (e[0], top, e[1]), (b[0], G + 2, b[1]), CHROME, keep=True)
        k.put(c, a[0], top - 1, a[1], RED)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if abs(i) + abs(j) < 2:
                    k.put(c, b[0] + i, G + 1, b[1] + j, STEEL if i or j else IRON)


def tube(c, x, y, z, h):
    """Coluna criogênica 3x3: miolo de gelo azul atrás de vidro, entre dois anéis polidos."""
    for i in range(h):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                end = i in (0, h - 1)
                s = CHROME if end else ICE if not (a or b) else STEEL if a and b else CHROME if i == h // 2 else GLASS
                k.put(c, x + a, y + i, z + b, s)
    k.put(c, x, y + 1, z, LAMP)
    k.put(c, x, y + h - 2, z, LAMP)
    v = y + h
    while v < c.sy and k.is_air(c, x, v, z):  # respiro até o teto
        k.put(c, x, v, z, CHROME)
        v += 1


def rooms_b(c, body, cx, cz):
    """Interiores do cristal: salão das colunas criogênicas com mezanino de controle e ponte até a cúpula;
    enfermaria a leste, laboratório a oeste, copa e beliches na proa norte; câmaras de gelo na trincheira."""
    a = Fit(c, 11)
    repave(c, 10, "minecraft:light_gray_concrete", lambda x, z: x > cx + 11)
    repave(c, 10, "minecraft:polished_diorite", lambda x, z: x < cx - 11)
    repave(c, 10, "minecraft:birch_planks", lambda x, z: z < cz - 5)
    repave(c, 10, "ad_astra:permafrost_tiles", lambda x, z: z < 34)
    for x, f in ((cx + 11, "east"), (cx - 11, "west")):
        body.bulkhead("x", x, IRON, (x, cz + 5), 11, f)
        k.put(c, x, 13, cz + 5, GLASS)
        for z in (cz + 3, cz + 7):
            k.fill(c, x, 12, z, x, 13, z, GLASS)
    for x, y, z in body.void:  # antepara baixa sob o mezanino
        if z == cz - 5 and 11 <= y <= 15 and k.is_air(c, x, y, z):
            k.put(c, x, y, z, IRON)
    k.door(c, cx, 11, cz - 5, DOOR, "north")
    k.put(c, cx, 13, cz - 5, GLASS)
    # ponte do mezanino e escada de mão da cúpula
    k.fill(c, cx - 1, 16, cz - 3, cx + 1, 16, cz + 3, GRATE)
    k.fill(c, cx - 1, 17, cz - 4, cx + 1, 17, cz - 4, AIR)
    for z in range(cz - 3, cz + 4):
        k.put(c, cx - 2, 16, z, STEEL)
        k.put(c, cx + 2, 16, z, STEEL)
        k.put(c, cx - 2, 17, z, GUARD)
        k.put(c, cx + 2, 17, z, GUARD)
    k.fill(c, cx - 1, 16, cz + 4, cx + 1, 16, cz + 4, STEEL)
    k.fill(c, cx - 1, 17, cz + 4, cx + 1, 17, cz + 4, GUARD)
    k.fill(c, cx, 17, cz + 3, cx, 22, cz + 3, STEEL)
    ladder(c, cx, 17, 22, cz + 2, "north")
    # passarelas de limpeza do janelão: os dois ressaltos do caixilho ganham escada de mão
    ladder(c, cx - 7, 11, 14, cz + 9, "north")
    ladder(c, cx - 3, 15, 18, cz + 10, "north")
    # salão: três colunas de pé-direito inteiro e camas de gelo nas duas alas
    for x, z in ((cx - 4, cz + 6), (cx + 4, cz + 6), (cx + 5, cz)):
        tube(c, x, 11, z, 8)
    a.put(cx - 2, cz + 6, "east", DESK, MONITOR)
    a.put(cx + 2, cz + 6, "west", DESK, MONITOR)
    a.put(cx + 3, cz, "west", DESK, COMPUTER)
    for sx in (-1, 1):
        for i, d in enumerate((7, 9)):
            x = cx + sx * d
            z = a.wall(x, "north")
            a.bed(x, z + 1, "north", "light_blue", None if i and sx > 0 else True)
            z = a.wall(x, "south")
            a.bed(x, z - 1, "south", "light_blue", True)
        x = cx + sx * 8
        a.put(x, a.wall(x, "north"), "south", FREEZER, MONITOR)
        a.put(x, a.wall(x, "south"), "north", FREEZER, MONITOR)
    a.put(cx + 3, cz - 4, "south", E("mekanism:electric_pump"))
    a.put(cx + 4, cz - 4, "south", E("mekanism:basic_fluid_tank", face=False), CHROME, CHROME)
    a.put(cx - 2, cz - 4, "south", E("ad_astra:oxygen_loader"))
    a.lights([(cx, cz + 8), (cx - 4, cz + 2), (cx + 3, cz + 3), (cx - 9, cz + 5), (cx + 9, cz + 5), (cx - 3, cz + 9), (cx + 3, cz + 9)])
    for z in (cz - 3, cz + 1):
        k.put(c, cx, 15, z, CEIL)
    # enfermaria: leitos na parede norte com biombos, triagem e farmácia ao sul, arca no fundo
    for x in (42, 45, 48):
        z = a.wall(x, "north")
        a.bed(x, z + 1, "north", "white")
        if x < 48:
            z = a.wall(x + 1, "north")
            a.put(x + 1, z, "south", STAND, MONITOR if x == 42 else JARS)
            z = a.wall(x + 2, "north")
            a.put(x + 2, z, "south", SCREEN, SCREEN)
            a.put(x + 2, z + 1, "south", SCREEN, SCREEN)
    for x, s in ((41, [STORE, STORE]), (42, [SINK]), (43, [DESK, COMPUTER]), (44, [DESK, MONITOR]), (46, [E("ad_astra:oxygen_loader")]), (47, [BENCH, "minecraft:brewing_stand"]),
                 (48, [BENCH, JARS]), (49, [STORE, JARS])):
        a.put(x, a.wall(x, "south"), "north", *s)
    a.put(43, a.wall(43, "south"), "south", CHAIR)
    a.put(50, a.wall(50, "north"), "south", STORE, STORE)
    z = a.wall(51, "south")
    chest(c, 51, 11, z, LOOT, "north")
    table(c, 45, 32, 46, 32, 11, [(45, 32, "minecraft:white_carpet")])
    a.lights([(42, 29), (45, 31), (48, 32), (51, 33)])
    # laboratório: estante de testemunhos ao norte, análise ao sul, ilha de preparo
    core = [S(CORE, axis="z"), S(CORE, axis="z"), S(CORE, axis="z")]
    for x, s in ((17, [E("mekanism:isotopic_centrifuge")]), (16, [E("mekanism:chemical_crystallizer")]), (15, [BENCH, JARS]), (14, [SINK]), (13, [BENCH, "minecraft:brewing_stand"]), (12, core), (11, core), (10, core), (9, core)):
        a.put(x, a.wall(x, "north"), "south", *s)
    for x, s in ((17, SHELF), (16, [DESK, COMPUTER]), (15, [DESK, MONITOR]), (14, [E("mekanism:chemical_infuser")]), (12, [E("pneumaticcraft:thermopneumatic_processing_plant")]), (11, [FREEZER]), (10, [FREEZER])):
        a.put(x, a.wall(x, "south"), "north", *s)
    for x, s in ((12, S(CORE, axis="x")), (13, S(CORE, axis="x")), (14, JARS)):
        a.put(x, 31, "south", BENCH, s)
    a.put(13, 32, "north", S("create:white_seat", waterlogged=False))
    a.lights([(16, 29), (13, 30), (10, 32), (7, 33)])
    # proa norte: copa junto à antepara, beliches adiante, leitura no bico envidraçado
    a.line(26, 18, "north", "east", FRIDGE, SINK, T("refurbished_furniture:light_stove", open=False), [T(CAB, shape="default"), T("refurbished_furniture:light_microwave", open=False)])
    table(c, 31, 16, 31, 17, 11, [(31, 16, "refurbished_furniture:plate")])
    for x, z, f in ((31, 18, "north"), (31, 15, "south"), (32, 16, "west"), (32, 17, "west")):
        a.put(x, z, f, CHAIR)
    for z in (13, 11):
        for x, f in ((27, "west"), (31, "east")):
            dx = VEC[f][0]
            if all(a.free(x + dx * i, z, 3) for i in (0, 1)):
                bunk(c, x, 11, z, f, "blue")
            else:
                a.bed(x, z, f, "blue")
        a.put(26, z - 1, "east", *WARDROBE)
        a.put(32, z - 1, "west", *WARDROBE)
    a.line(28, 5, "east", "south", *[T("another_furniture:blue_sofa", type=v, waterlogged=False) for v in ("left", "middle", "right")])
    a.put(27, 8, "east", E("mekanism:resistive_heater"))
    a.put(31, 8, "west", *SHELF)
    a.lights([(29, 17), (29, 14), (29, 11), (29, 8)])
    # mezanino: controle da estação de costas para a proa, com vista para o salão
    b = Fit(c, 17)
    b.line(30, 19, "east", "north", [DESK, MONITOR], [DESK, COMPUTER], [DESK, MONITOR])
    b.put(31, 18, "south", S("create:red_seat", waterlogged=False))
    b.line(26, 15, "east", "south", ["factory_blocks:metalbox", "factory_blocks:circuit"], [E("mekanism:basic_energy_cube")], None, None, [STAND, T("ad_astra:radio")], ["factory_blocks:metalbox", "factory_blocks:gcircuit"])
    b.lights([(28, 17), (31, 17)])
    k.put(c, cx + 2, 23, cz + 2, S("create:red_seat", waterlogged=False))
    k.put(c, cx - 2, 23, cz + 2, STAND("east"))
    k.put(c, cx, 26, cz + 2, S("minecraft:sea_lantern"))
    # câmaras de gelo: camas, banco biológico, testemunhos e estoque com a arca
    g = Fit(c, G + 1)
    for z in (43, 45):
        g.bed(37, z, "east", "light_blue", True)
    g.bed(37, 46, "east", "light_blue", None)
    g.put(38, 44, "west", FREEZER, MONITOR)
    g.line(20, 43, "south", "east", [FREEZER, JARS], [BENCH, JARS], [BENCH, JARS], [FREEZER, JARS])
    g.line(21, 46, "east", "north", STORE, [STORE, JARS])
    g.line(21, 43, "east", "south", [E("mekanism:basic_fluid_tank", face=False), CHROME], [BENCH, PC])
    for z in range(50, 54):
        g.put(20, z, "east", *[S(CORE, axis="x")] * 3)
    g.line(21, 53, "east", "north", *[[S(CORE, axis="z")] * 2] * 2)
    g.put(22, 50, "south", BENCH, S(CORE, axis="x"))
    chest(c, 38, G + 1, 51, LOOT, "west")
    for x, z, h in ((38, 53, 2), (37, 53, 2), (36, 53, 1), (38, 50, 1)):
        g.put(x, z, "west", *["create:cardboard_block" if (x + i) % 2 else "createdeco:zinc_hull" for i in range(h)])
    for x in (22, 36):
        for z in (44, 45, 51, 52):
            if z % 7 == 2:
                k.put(c, x, 6, z, S(BLUE, on=True))
    for x in (22, 36):
        k.put(c, x, 6, 45, S(BLUE, on=True))


@template("glacio_cryo_outpost_f19b", floors=[("Trincheira", 2, 7, 4), ("Salão e braços", 10, 16, 13), ("Mezanino", 16, 22, 19), ("Cúpula", 22, 27, 24)])
def cristal():
    rng = random.Random(1906)
    c = canvas(59, 30, 59)
    cx, cz, deck, feet = 29, 24, 10, 11
    axis = math.degrees(math.atan2(1, 2))
    east, west_, main = limb(cx, cz, axis, 25), limb(cx, cz, 180 - axis, 25, lean=-1.6), spar(cx, cz)

    def bank(x, z):  # dois taludes de crista irregular: a trincheira corre entre eles, do salão até a borda
        d = abs(x - cx)
        along = max(0, min(1, (z - 38) / 5)) * max(0, min(1, (59 - z) / 6))
        crest = 6.2 + 3.4 * (noise(9, x, z, 6) - .5) + 1.8 * (noise(19, x, z, 2.6) - .5)
        side = 1 if d <= 10.5 else math.exp(-((d - 10.5) / 4.6) ** 2)
        return crest * side * along + .5 * noise(4, x, z, 9)

    land = Land(c, G, 77, [(2, 14, 57, 44, 13), (15, 1, 44, 34, 11), (9, 32, 49, 58, 10)], bank,
                pads=[(8, 8, 50, 36, G, 5)], surf=SNOW, sub=SNOW, rock=PACK, amp=5, ease=3)
    for (x, z), y in land.h.items():
        for v in (0, 1):
            if not k.is_air(c, x, v, z):
                k.put(c, x, v, z, ROUGH if v == 0 and noise(12, x, z, 6) > .5 else PACK)
    icefield(c, land, 31, lambda x, z: x < 13 or x > 45 or z < 15 and abs(x - cx) > 8 or z < 5 or z > 40 and abs(x - cx) > 19, 10)
    for x, z, h, lean in ((8, 17, 4, (.5, .3)), (12, 13, 3, (-.4, .5)), (50, 15, 5, (-.4, .3)), (46, 11, 3, (.5, -.3)), (18, 8, 3, (.4, .5)),
                          (53, 40, 3, (.3, -.5)), (6, 42, 3, (.5, .2)), (41, 5, 2, (.4, .4))):
        serac(c, land, x, z, h, lean, 1.7 + h * .12)
    for x, z in ((15, 11), (49, 20), (9, 46)):
        boulder(c, x, land.top(x, z), z, 2, [ROUGH, STONE, FROST], rng)

    body = Shell(c).add(east, west_, main)

    def coat(tag, edge, s, x, y, z):
        u, v = s.local(x, z)
        if tag == "window" and y >= feet:
            return RED if edge else STEEL if y in (15, 20) or abs(x - cx) in (3, 7) else GLASS
        if tag in ("prow", "prow2"):
            return STEEL if edge else GLASS if y >= 12 else RED
        if tag in ("bright", "plain") and s is not main and y in (13, 14) and 11 < u < 21 and round(u) % 5 in (0, 1, 2):
            return GLASS
        if tag in ("wall", "wall2") and y in (13, 14, 15) and u < -9 and round(u) % 4 in (0, 1):
            return GLASS
        if y == 12 and tag not in ("belly", "root", "window"):
            return RED
        if edge and tag == "crown":
            return STEEL
        return {"keel": STEEL, "belly": DARK, "bright": CHROME, "plain": IRON, "root": IRON, "wall": CHROME, "wall2": IRON,
                "crown": CHROME, "window": STEEL}[tag]

    body.paint(coat)
    body.deck(deck, FLOOR)
    # galeria ao fundo do salão, com o vazio central de pé-direito inteiro diante do janelão
    body.deck(16, "minecraft:polished_andesite", where=lambda x, z: 13 < z < cz - 3)
    k.fill(c, cx - 8, 17, cz - 4, cx + 8, 17, cz - 4, GUARD, keep=True)
    flight(c, cx - 5, feet, cz + 1, "north", 6, STEP, 2)
    k.fill(c, cx - 5, 17, cz - 5, cx - 4, 18, cz - 4, AIR)
    # pernas em V
    for s in (east, west_):
        vee(c, s, 14, 6)
        vee(c, s, 21, 5)
    for u, w in ((-17, 5), (-8, 6), (7, 8)):
        vee(c, main, u, w, 0, span=1 if w < 8 else 3)
    # cúpula pequena sobre a aresta, no ponto alto do salão
    top = 22
    disc(c, cx, top, cz + 2, 3, STEEL)
    k.fill(c, cx - 1, top, cz + 1, cx + 1, top, cz + 3, FLOOR)
    cupola(c, cx, top + 1, cz + 2, 3, 4, rib=STEEL)
    # eclusa sob o janelão e escada para a trincheira
    X, Z = airlock(c, cx, feet, cz + 10, "south", depth=3, wall=CHROME, floor=FLOOR, roof=RED)
    stairs_out(c, X, feet, Z + 1, "south")
    # trincheira: piso de permafrost, paredes de gelo serrado e câmaras dos dois lados
    prot = k.protected(c)
    for z in range(37, 59):
        for x in range(cx - 4, cx + 5):
            if (x, z) not in land.h:
                continue
            d, h = abs(x - cx), land.h[x, z]
            if d <= 3:
                for y in range(G + 1, 14):
                    if (x, y, z) not in prot and k.get(c, x, y, z) in (SNOW, PACK, ROUGH):
                        k.put(c, x, y, z, AIR)
                k.put(c, x, G, z, FROST if d < 3 else PACK)
            else:
                for y in range(G + 1, h + 1):
                    k.put(c, x, y, z, ICE if z % 6 == 1 or y == h else "chipped:polished_packed_ice" if y % 2 else PACK)
    for sx in (-1, 1):
        for z0 in (43, 50):
            x1, x2 = sorted((cx + sx * 5, cx + sx * 9))
            for x in range(x1 - 1, x2 + 2):
                for z in range(z0 - 1, z0 + 5):
                    for y in range(G, 7):
                        inner = x1 <= x <= x2 and z0 <= z <= z0 + 3 and G < y < 6
                        k.put(c, x, y, z, AIR if inner else ICE if y == G or (x + z) % 3 == 0 else PACK)
            dx = cx + sx * 4
            k.fill(c, dx, G + 1, z0 - 1, dx, G + 5, z0 + 4, STEEL)
            k.fill(c, dx, G + 1, z0, dx, G + 4, z0 + 3, RED)
            k.fill(c, dx, G + 2, z0 + 3, dx, G + 3, z0 + 3, GLASS)
            k.door(c, dx, G + 1, z0 + 1, "mcwdoors:metal_reinforced_door", "west" if sx > 0 else "east")
            k.put(c, dx, G + 3, z0 + 1, S(BLUE, on=True))
        for y, z in ((9, 0),):  # linha de nitrogênio sobre a borda do talude, até o ventre do salão
            X = cx + sx * 4
            for zz in range(40, 56):
                k.put(c, X, 9, zz, CHROME if zz % 5 else STEEL)
                if zz % 5 == 0:
                    k.fill(c, X, land.top(X, zz) + 1, zz, X, 8, zz, STEEL, keep=True)
            k.fill(c, X, 9, 33, X, 9, 40, CHROME, keep=True)
    snowcat(c, 18, G + 1, 17, "west")
    for x, z in ((14, 21), (20, 12), (40, 13), (44, 19), (12, 38), (46, 38)):
        y = land.top(x, z)
        k.fill(c, x, y + 1, z, x, y + 3, z, ALUFENCE)
        k.put(c, x, y + 4, z, "minecraft:red_wool")
    rooms_b(c, body, cx, cz)
    dust(c, 47, .16)
    return trim(c)
