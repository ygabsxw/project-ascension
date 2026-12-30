"""Auxiliares da frente cidade: terreno com relevo, volumes de planta livre, telhados e móveis de sala."""
import math
import random

from structures_p19.base import *
from structures_p19.espaco_kit import strut
from structures_p12.interiors import Room, furnish, place_room_loot

STEEL = "immersiveengineering:sheetmetal_steel"
IRON = "immersiveengineering:sheetmetal_iron"
STEELSCAF = S("immersiveengineering:steel_scaffolding_standard", waterlogged=False)
GRATE = S("immersiveengineering:steel_scaffolding_grate_top", waterlogged=False)
GUARD = S("immersiveengineering:steel_fence", waterlogged=False)
CONC = "immersiveengineering:concrete"
LAMP = S("minecraft:lantern", hanging=True, waterlogged=False)
BARREL = S("minecraft:barrel", facing="up", open=False)
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


# ------------------------------------------------------------------------------ plantas

def rect(x1, z1, x2, z2, cut=0):
    """Retângulo de células; cut chanfra os quatro cantos."""
    out = set()
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if min(x - x1, x2 - x) + min(z - z1, z2 - z) >= cut:
                out.add((x, z))
    return out


def round_(cx, cz, r):
    n = math.ceil(r)
    return {(cx + a, cz + b) for a in range(-n, n + 1) for b in range(-n, n + 1) if math.hypot(a, b) <= r + .35}


def grow(cells, n=1):
    for _ in range(n):
        cells = cells | {(x + a, z + b) for x, z in cells for a, b in N8}
    return cells


# ------------------------------------------------------------------------------ terreno

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Land:
    """Terreno de contorno livre. shapes: caixas (x1, z1, x2, z2, raio) somadas; hill(x, z) dá a altura
    acima de g; pads: (x1, z1, x2, z2, y, transição) aplaina plataformas. Fora do contorno nada é escrito."""

    def __init__(self, c, g, seed, shapes, hill=None, pads=(), surf="minecraft:grass_block", sub="minecraft:dirt",
                 rock="minecraft:stone", amp=6, ease=7, steep=None, clear=6):
        self.c, self.g, self.h, self.depth = c, g, {}, {}
        for x in range(c.sx):
            for z in range(c.sz):
                sd = min(self._box(x, z, *s) for s in shapes) + (noise(seed, x, z, 7) - .5) * amp + (noise(seed + 3, x, z, 3) - .5) * 1.6
                if sd > 0:
                    continue
                d = -sd
                y = g + (hill(x, z) if hill else 0) * smooth(d / ease)
                for x1, z1, x2, z2, py, soft in pads:
                    q = math.hypot(max(x1 - x, 0, x - x2), max(z1 - z, 0, z - z2))
                    y = py + (y - py) * smooth(q / max(soft, .01)) if q < soft else py if q == 0 else y
                self.h[x, z], self.depth[x, z] = max(1, round(y)), d
        for (x, z), y in self.h.items():
            d = self.depth[x, z]
            slope = max(abs(y - self.h.get((x + a, z + b), y)) for a, b in N4)
            top = steep if steep and slope >= 2 else surf(x, z, y) if callable(surf) else surf
            for v in range(max(0, min(g - 1 - int(d), y - 1)), y):
                k.put(c, x, v, z, steep if steep and slope >= 2 and v > y - 1 - slope else sub if v >= y - 2 else rock)
            k.put(c, x, y, z, top)
            for v in range(y + 1, c.sy if d >= 4 else min(c.sy, max(y, g) + clear + int(d))):
                k.put(c, x, v, z, AIR)

    @staticmethod
    def _box(x, z, x1, z1, x2, z2, r):
        qx = max(x1 + r - x, x - (x2 - r))
        qz = max(z1 + r - z, z - (z2 - r))
        return math.hypot(max(qx, 0), max(qz, 0)) + min(max(qx, qz), 0) - r

    def top(self, x, z):
        return self.h.get((x, z), self.g)

    def paint(self, cells, state, keep=()):
        """Troca o piso das colunas; state pode ser função (x, z)."""
        for x, z in cells:
            if (x, z) in self.h and k.is_air(self.c, x, self.h[x, z] + 1, z):
                k.put(self.c, x, self.h[x, z], z, state(x, z) if callable(state) else state)

    def path(self, pts, state, w=1):
        """Caminho em linha quebrada com largura 2w+1, acompanhando o relevo."""
        cells = set()
        for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
            n = max(abs(x2 - x1), abs(z2 - z1)) or 1
            for i in range(n * 2 + 1):
                x, z = x1 + (x2 - x1) * i / (2 * n), z1 + (z2 - z1) * i / (2 * n)
                cells |= {(round(x) + a, round(z) + b) for a in range(-w, w + 1) for b in range(-w, w + 1) if abs(a) + abs(b) < 2 * w + (w < 2)}
        self.paint(cells, state)
        return cells

    def plants(self, rng, density=.2, flora=None, trees=(), skip=()):
        """Flores e capim no solo livre; trees = [(x, z, tipo, altura)]."""
        for x, z, kind, h in trees:
            if (x, z) in self.h:
                k.tree(self.c, x, self.h[x, z] + 1, z, kind, rng, h)
        flora = flora or k.FLOWERS_TEMPERATE
        for (x, z), y in self.h.items():
            if (x, z) not in skip and rng.random() < density:
                k.plant(self.c, x, y + 1, z, rng.choice(flora))


def mix(rng_seed, *pairs):
    """Superfície por ruído: mix(seed, (estado, limiar), ..., estado_final)."""
    def f(x, z, y=0):
        for i, p in enumerate(pairs[:-1]):
            if noise(rng_seed + i * 7, x, z, 4 + i) > p[1]:
                return p[0]
        return pairs[-1]
    return f


# ------------------------------------------------------------------------------ volumes

class Vol:
    """Corpo de edifício com planta livre (conjunto de células). y é a laje do térreo; heights, a altura
    de cada andar de laje a laje. A parede ocupa a borda da planta e nunca deixa fresta em canto."""

    def __init__(self, c, cells, y, heights, wall, floor, ceil=None, corner=None, band=None, land=None, base=None):
        self.c, self.cells, self.y = c, set(cells), y
        self.levels = [y]
        for h in heights:
            self.levels.append(self.levels[-1] + h)
        self.top = self.levels[-1]
        self.edge = {p for p in self.cells if any((p[0] + a, p[1] + b) not in self.cells for a, b in N8)}
        self.inner = self.cells - self.edge
        self.wall, self.floor = wall, floor
        w = wall if callable(wall) else (lambda x, v, z: wall)
        fl = floor if isinstance(floor, list) else [floor] * len(heights)
        for x, z in self.cells:
            rim = (x, z) in self.edge
            for i, v in enumerate(self.levels[:-1]):
                k.put(c, x, v, z, (band or w(x, v, z)) if rim else fl[i])
                for q in range(v + 1, self.levels[i + 1]):
                    k.put(c, x, q, z, w(x, q, z) if rim else AIR)
            k.put(c, x, self.top, z, (band or w(x, self.top, z)) if rim else ceil or fl[-1])
        if corner:
            for x, z in self.corners():
                k.fill(c, x, y, z, x, self.top, z, corner)
        if land is not None:
            for x, z in self.cells:
                for v in range(y - 1, -1, -1):
                    if (x, z) in land.h and v <= land.h[x, z] or (x, z) not in land.h and v < y - 4:
                        break
                    k.put(c, x, v, z, base or w(x, v, z))

    def corners(self):
        """Cantos externos convexos."""
        return [(x, z) for x, z in self.edge if ((x + 1, z) in self.cells) != ((x - 1, z) in self.cells)
                and ((x, z + 1) in self.cells) != ((x, z - 1) in self.cells)]

    def runs(self, side):
        """Trechos retos de parede voltados para side, sem os cantos."""
        dx, dz = VEC[side]
        cells = sorted((p for p in self.cells if (p[0] + dx, p[1] + dz) not in self.cells),
                       key=lambda p: (p[1], p[0]) if dx == 0 else p)
        out, cur = [], []
        for p in cells:
            if cur and (p[0] - cur[-1][0], p[1] - cur[-1][1]) != ((1, 0) if dx == 0 else (0, 1)):
                out.append(cur)
                cur = []
            cur.append(p)
        return out + [cur] if cur else out

    def windows(self, i=0, sides=H4, w=2, step=5, sill=1, h=2, m=2, glass="minecraft:glass_pane", cill=None, lintel=None,
                shutter=None, skip=None, jamb=None, arch=None):
        """Janelas ritmadas por trecho. cill/arch: escada; lintel: laje; shutter: alçapão; jamb: ombreira saliente."""
        c, y = self.c, self.levels[i] + 1 + sill
        for side in sides:
            dx, dz = VEC[side]
            for run in self.runs(side):
                n = len(run) - 2 * m
                count = (n - w) // step + 1 if n >= w else 0
                if count < 1:
                    continue
                off = m + (n - ((count - 1) * step + w)) // 2
                for j in range(count):
                    group = run[off + j * step: off + j * step + w]
                    if skip and any(skip(*p) for p in group) or any(not k.is_air(c, p[0] + dx, v, p[1] + dz) for p in group for v in (y, y + h - 1)):
                        continue
                    if any((p[0], v, p[1]) in k.protected(c) for p in group for v in (y, y + h - 1)):
                        continue
                    for x, z in group:
                        k.fill(c, x, y, z, x, y + h - 1, z, glass)
                        if cill:
                            k.put(c, x + dx, y - 1, z + dz, k.stair(cill, OPP[side], "top"), keep=True)
                        if arch:
                            k.put(c, x + dx, y + h, z + dz, k.stair(arch, OPP[side], "top"), keep=True)
                        if lintel:
                            k.put(c, x + dx, y + h, z + dz, k.slab(lintel, "bottom"), keep=True)
                    ax, az = (1, 0) if dx == 0 else (0, 1)
                    for q, (x, z) in ((-1, group[0]), (1, group[-1])):
                        X, Z = x + ax * q + dx, z + az * q + dz
                        for v in range(y, y + h):
                            if shutter:
                                k.put(c, X, v, Z, k.trapdoor(shutter, side, "bottom", True), keep=True)
                            elif jamb:
                                k.put(c, X, v, Z, jamb, keep=True)
        return self

    def outline(self, y, state, sides=H4, corners=True, keep=True):
        """Anel do lado de fora na altura y: cornija, rodapé, friso. state pode ser função(side)."""
        for side in sides:
            dx, dz = VEC[side]
            for run in self.runs(side):
                for x, z in run:
                    k.put(self.c, x + dx, y, z + dz, state(side) if callable(state) else state, keep=keep)
        if corners:
            for x, z in self.corners():
                a = -1 if (x + 1, z) in self.cells else 1
                b = -1 if (x, z + 1) in self.cells else 1
                k.put(self.c, x + a, y, z + b, state("south" if b > 0 else "north") if callable(state) else state, keep=keep)
        return self

    def pilasters(self, state, step=5, sides=H4, y1=None, y2=None, m=0):
        for side in sides:
            dx, dz = VEC[side]
            for run in self.runs(side):
                n = len(run) - 1 - 2 * m
                q = max(1, round(n / step))
                for j in range(q + 1):
                    x, z = run[m + round(n * j / q)]
                    k.fill(self.c, x + dx, self.y if y1 is None else y1, z + dz, x + dx, self.top if y2 is None else y2, z + dz, state)
        return self

    def door(self, x, z, side, block, i=0, double=None, canopy=None, light=None, over=None):
        """Porta voltada para side. double = (dx, dz) da segunda folha."""
        c, y = self.c, self.levels[i] + 1
        dx, dz = VEC[side]
        for n, (a, b) in enumerate([(x, z)] + ([(x + double[0], z + double[1])] if double else [])):
            k.fill(c, a, y, b, a, y + 1, b, AIR)
            k.door(c, a, y, b, block, OPP[side], "left" if n == 0 else "right")
            if over:
                k.put(c, a, y + 2, b, over)
            for q in (-2, -1, 1):
                for v in (y, y + 1):
                    k.put(c, a + dx * q, v, b + dz * q, AIR)
                    k.protect(c, (a + dx * q, v, b + dz * q))
            if canopy:
                k.put(c, a + dx, y + 2, b + dz, k.slab(canopy, "top"))
        if light:
            k.put(c, x + dx + (0 if dx else -1), y + 1, z + dz + (0 if dz else -1), light)
        return self

    def hip(self, stair, cap, over=1, y=None, limit=None, fill=None):
        """Telhado de águas para qualquer planta: cada anel sobe um bloco. limit corta em terraço (mansarda)."""
        roof_hip(self.c, grow(self.cells, over), self.top if y is None else y, stair, cap, limit, fill)
        return self

    def flat(self, parapet, cap=None, h=1, deck=None):
        """Laje com platibanda."""
        for x, z in self.inner:
            if deck:
                k.put(self.c, x, self.top, z, deck)
        for x, z in self.edge:
            k.fill(self.c, x, self.top + 1, z, x, self.top + h, z, parapet)
            if cap:
                k.put(self.c, x, self.top + h + 1, z, k.slab(cap))
        return self


def stair_shape(block, up, up2=None, inner=False, half="bottom"):
    if not up2:
        return k.stair(block, up, half)
    return k.stair(block, up, half, ("inner_" if inner else "outer_") + ("left" if up2 == CCW[up] else "right"))


def roof_hip(c, cells, y, stair, cap, limit=None, fill=None):
    dist, ring, left = {}, 1, set(cells)
    while left:
        rim = {p for p in left if any((p[0] + a, p[1] + b) not in left for a, b in N8)}
        for p in rim:
            dist[p] = ring
        left -= rim
        ring += 1
    for (x, z), d in dist.items():
        lv = min(d, limit) if limit else d
        v = y + lv - 1
        if limit and d >= limit:
            k.put(c, x, v, z, cap if isinstance(cap, tuple) else k.slab(cap))
            continue
        low = [s for s in H4 if dist.get((x + VEC[s][0], z + VEC[s][1]), 0) < d]
        diag = [(s, t) for s in ("north", "south") for t in ("east", "west")
                if dist.get((x + VEC[t][0], z + VEC[s][1]), 0) < d]
        if len(low) == 1:
            st_ = k.stair(stair, OPP[low[0]])
        elif len(low) == 2 and low[0] != OPP[low[1]]:
            st_ = stair_shape(stair, OPP[low[0]], OPP[low[1]])
        elif not low and len(diag) == 1:
            st_ = stair_shape(stair, OPP[diag[0][0]], OPP[diag[0][1]], True)
        else:
            st_ = cap if isinstance(cap, tuple) else k.slab(cap)
        k.put(c, x, v, z, st_)
        if fill:
            for q in range(y, v):
                k.put(c, x, q, z, fill, keep=True)


def gable(c, x1, z1, x2, z2, y, axis, stair, cap, wall=None, over=1, end=1, hatch=None, ridge=None):
    """Duas águas com cumeeira em axis. over: beiral; end: balanço na empena; wall fecha a empena."""
    if axis == "z":
        a1, a2, b1, b2 = z1, z2, x1, x2
        pt, up = (lambda a, b: (b, a)), ("east", "west")
    else:
        a1, a2, b1, b2 = x1, x2, z1, z2
        pt, up = (lambda a, b: (a, b)), ("south", "north")
    lo, hi = b1 - over, b2 + over
    for b in range(lo, hi + 1):
        d = min(b - lo, hi - b)
        mid = b - lo == hi - b
        for a in range(a1 - end, a2 + end + 1):
            x, z = pt(a, b)
            k.put(c, x, y + d, z, ridge or k.slab(cap) if mid else k.stair(stair, up[0] if b - lo < hi - b else up[1]))
            if wall and a in (a1, a2) and b1 <= b <= b2:
                for v in range(y, y + d):
                    k.put(c, x, v, z, wall)
    return y + (hi - lo) // 2


def low_roof(c, x1, z1, x2, z2, y, up, slab, wall=None, over=1, both=False, block=None):
    """Água de meia inclinação em lajes. up: direção que sobe; both faz duas águas simétricas."""
    dx, dz = VEC[up]
    n = (abs(x2 - x1) if dx else abs(z2 - z1)) + 2 * over
    for x in range(x1 - over, x2 + over + 1):
        for z in range(z1 - over, z2 + over + 1):
            t = (x - (x1 - over) if dx > 0 else x2 + over - x) if dx else (z - (z1 - over) if dz > 0 else z2 + over - z)
            if both:
                t = min(t, n - t)
            v = y + t // 2
            k.put(c, x, v, z, k.slab(slab, "top" if t % 2 else "bottom"))
            if wall and x1 <= x <= x2 and z1 <= z <= z2 and (x in (x1, x2) or z in (z1, z2)):
                for q in range(y, v):
                    k.put(c, x, q, z, wall)
    return y + (n // 2 if both else n) // 2


def steps(c, x, y, z, facing, n, block, w=1, under=None, rail=None):
    """Lance que abre o próprio vão: primeiro pé em y, último degrau na laje y+n-1."""
    flight(c, x, y, z, facing, n, block, w, rail, under)


def room(c, x1, z1, x2, z2, y, h, kind, doors=(), wood="oak", color="light_gray", seed=1, light=None, loot=None, barrel=False):
    """Mobilia um cômodo já fechado e guarda o baú de loot fora da rota da porta."""
    r = Room(c, min(x1, x2), min(z1, z2), max(x1, x2), max(z1, z2), y, h, doors=list(doors), kind=kind, rng=random.Random(seed), wood=wood, color=color)
    furnish(r, light)
    if loot:
        place_room_loot(r, loot, barrel)
    return r


def wall(c, x1, z1, x2, z2, y1, y2, state, doors=(), block=None, facing=None):
    """Divisória reta com portas em doors=[(x, z)]."""
    prot = k.protected(c)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for y in range(y1, y2 + 1):
                if (x, y, z) not in prot:
                    k.put(c, x, y, z, state)
    for p in doors:
        x, z = p[:2]
        f = p[2] if len(p) > 2 else facing or ("north" if z1 == z2 else "east")
        k.fill(c, x, y1, z, x, y1 + 1, z, AIR)
        k.door(c, x, y1, z, block, f)
        dx, dz = VEC[f]
        k.protect(c, *[(x + dx * q, v, z + dz * q) for q in (-1, 1) for v in (y1, y1 + 1)])


# ------------------------------------------------------------------------------ cena

def heap(c, x, z, rx, rz, h, y, blocks, rng, jag=.7):
    """Pilha solta elíptica apoiada no chão."""
    for a in range(-rx, rx + 1):
        for b in range(-rz, rz + 1):
            d = math.hypot(a / (rx + .4), b / (rz + .4))
            n = round((1 - d) * h * 1.25 + rng.random() * jag)
            for v in range(min(n, h)):
                if not k.is_air(c, x + a, y + v, z + b) or v == 0 and k.is_air(c, x + a, y - 1, z + b):
                    break
                k.put(c, x + a, y + v, z + b, rng.choice(blocks))


def stack(c, cx, cz, y1, y2, r1, r2, wall_, band=None, every=6, inside=AIR, bottom=None):
    """Chaminé ou torre cônica de casca simples."""
    H = max(1, y2 - y1)
    for y in range(y1, y2 + 1):
        r = r1 + (r2 - r1) * (y - y1) / H
        disc(c, cx, y, cz, r, inside)
        rn = r1 + (r2 - r1) * min(1, (y + 1 - y1) / H)
        disc(c, cx, y, cz, r, band if band and (y - y1) % every == every - 1 else wall_, min(r - .8, rn - .8))
    if bottom:
        disc(c, cx, y1, cz, r1, bottom)


def frame_tower(c, x1, z1, x2, z2, y1, y2, every, leg=STEELSCAF, deck=GRATE, rail=GUARD, hole=None, stair_at=None):
    """Torre de aço com plataformas; hole(x, z) preserva o miolo; stair_at=(x, z, facing) põe escada de mão."""
    for x in (x1, x2):
        for z in (z1, z2):
            k.fill(c, x, y1, z, x, y2, z, leg)
    for y in range(y1 + every, y2 + 1, every):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if hole and hole(x, z):
                    continue
                k.put(c, x, y, z, deck, keep=True)
                if x in (x1, x2) or z in (z1, z2):
                    k.put(c, x, y + 1, z, rail, keep=True)
    if stair_at:
        x, z, f = stair_at
        dx, dz = VEC[f]
        for y in range(y1, y2 + 1):
            k.put(c, x - dx, y, z - dz, leg)
        ladder(c, x, y1, y1 + (y2 - y1) // every * every, z, f)
        for y in range(y1 + every, y2 + 1, every):
            k.put(c, x, y + 1, z, AIR)


def rail_track(c, x1, z1, x2, z2, y, bed="minecraft:gravel", tie="minecraft:spruce_slab", powered=0):
    """Via reta com lastro contínuo em y e trilho em y+1."""
    ax = "east_west" if z1 == z2 else "north_south"
    for i, (x, z) in enumerate((x, z) for x in range(min(x1, x2), max(x1, x2) + 1) for z in range(min(z1, z2), max(z1, z2) + 1)):
        k.put(c, x, y, z, bed)
        k.put(c, x, y + 1, z, S("minecraft:rail", shape=ax, waterlogged=False))


def lamp_post(c, x, y, z, h=4, post="minecraft:polished_blackstone_wall", arm=None):
    k.fill(c, x, y, z, x, y + h - 1, z, post)
    if arm:
        dx, dz = VEC[arm]
        k.put(c, x, y + h, z, STEELSCAF)
        k.put(c, x + dx, y + h, z + dz, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"))
        k.put(c, x + dx, y + h - 1, z + dz, LAMP)
    else:
        k.put(c, x, y + h, z, k.lantern(False))


def lights(c, x1, z1, x2, z2, y, step=5, state=LAMP):
    """Luminárias em malha sob o forro."""
    for x in range(x1, x2 + 1, step):
        for z in range(z1, z2 + 1, step):
            if k.is_air(c, x, y, z) and not k.is_air(c, x, y + 1, z):
                k.put(c, x, y, z, state)


def shelf_row(c, x1, z1, x2, z2, y, rng, facing, h=3, wood="spruce"):
    """Estante de depósito com caixas, contínua."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for v in range(h):
                k.put(c, x, y + v, z, S(f"another_furniture:{wood}_shelf", facing=facing, horizontal="single") if v % 2 == 0 else
                      rng.choice([BARREL, S("cluttered:cardboard_box_open", facing=facing, open_state="closed", waterlogged=False), AIR]))
