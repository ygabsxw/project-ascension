"""Auxiliares da frente espaço: cascos de seção redonda, conector único, painéis e terreno de vácuo."""
import math
import re

from structures_p19.base import *
from structures_p12.interiors import Room, furnish

N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
WHITE = "minecraft:white_concrete"
QUARTZ = "minecraft:smooth_quartz"
IRON = "immersiveengineering:sheetmetal_iron"
ALU = "immersiveengineering:sheetmetal_aluminum"
STEEL = "immersiveengineering:sheetmetal_steel"
PLATE = "ad_astra:iron_plating"
DARK = "ad_astra:steel_plating"
PANEL = "ad_astra:iron_panel"
FOIL = "createdeco:brass_sheet_metal"
GLASS = "minecraft:light_blue_stained_glass"
GLASS2 = "minecraft:tinted_glass"
CELL = "immersiveengineering:slab_sheetmetal_colored_blue"
RIM = "immersiveengineering:slab_sheetmetal_iron"
ALUSCAF = S("immersiveengineering:alu_scaffolding_standard", waterlogged=False)
STEELSCAF = S("immersiveengineering:steel_scaffolding_standard", waterlogged=False)
GRATE = S("immersiveengineering:steel_scaffolding_grate_top", waterlogged=False)
DOOR = "mcwdoors:metal_windowed_door"
LAMP = S("minecraft:sea_lantern")
BLUE = "simplylight:illuminant_light_blue_block_on"
GUARD = S("immersiveengineering:steel_fence", waterlogged=False)
ALUFENCE = S("immersiveengineering:alu_fence", waterlogged=False)

SOIL = re.compile(r"^adastraplanets:|^rocketnautics:lunar_|^ad_astra:(moon|mars|conglomerate|venus)|^minecraft:.*(ice|snow|terracotta|basalt|blackstone|tuff|magma)")


def at(axis, a, p, q):
    """Converte posição no eixo e seção em XYZ. x: (y, z); z: (x, y); y: (x, z)."""
    return (a, p, q) if axis == "x" else (p, a, q) if axis == "y" else (p, q, a)


class Hull:
    """União de volumes. shell() troca a pele por parede e esvazia o miolo, sem frestas."""

    def __init__(self, c):
        self.c, self.cells, self.skin, self.void = c, set(), set(), set()

    def tube(self, axis, a1, a2, p, q, r, r2=None, curve=None, squash=1.0, octagon=False, flat=None):
        """Tubo ou cone. curve(t) multiplica o raio; squash achata em q; flat corta q abaixo de um valor."""
        lo, hi = min(a1, a2), max(a1, a2)
        for a in range(lo, hi + 1):
            t = 0 if a1 == a2 else (a - a1) / (a2 - a1)
            rr = r if r2 is None else r + (r2 - r) * t
            if curve:
                rr *= curve(t)
            if rr < .3:
                rr = .3
            n = math.ceil(rr) + 1
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    u, v = p + i, q + j
                    du, dv = math.floor(u) - p, math.floor(v) - q
                    if axis == "x":
                        du, dv = du / squash, dv
                    elif axis == "z":
                        du, dv = du, dv / squash
                    if octagon:
                        ok = max(abs(du), abs(dv), (abs(du) + abs(dv)) / 1.38) <= rr + .1
                    else:
                        ok = math.hypot(du, dv) <= rr + .35
                    x, y, z = at(axis, a, math.floor(u), math.floor(v))
                    if ok and (flat is None or y >= flat) and k.inb(self.c, x, y, z):
                        self.cells.add((x, y, z))
        return self

    def box(self, x1, y1, z1, x2, y2, z2):
        self.cells |= {(x, y, z) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1) for z in range(z1, z2 + 1)
                       if k.inb(self.c, x, y, z)}
        return self

    def ball(self, cx, cy, cz, rx, ry=None, rz=None, ymin=None):
        ry, rz = ry or rx, rz or rx
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
                for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                    if ((x - cx) / (rx + .35)) ** 2 + ((y - cy) / (ry + .35)) ** 2 + ((z - cz) / (rz + .35)) ** 2 <= 1:
                        if (ymin is None or y >= ymin) and k.inb(self.c, x, y, z):
                            self.cells.add((x, y, z))
        return self

    def shell(self, wall, inside=AIR):
        c = self.c
        for x, y, z in self.cells:
            if all((x + a, y + b, z + d) in self.cells for a, b, d in N6):
                self.void.add((x, y, z))
                if inside is not None:
                    k.put(c, x, y, z, inside)
            else:
                self.skin.add((x, y, z))
                k.put(c, x, y, z, wall(x, y, z) if callable(wall) else wall)
        return self

    def deck(self, y, state, below=None, where=None):
        """Piso no nível y; below preenche o porão raso sob o piso."""
        for x, v, z in self.void:
            if where and not where(x, z):
                continue
            if v == y:
                k.put(self.c, x, y, z, state)
            elif below and v < y:
                k.put(self.c, x, v, z, below)
        return self

    def bulkhead(self, axis, a, state, door=None, y=None, facing=None, block=DOOR):
        """Antepara transversal com porta de folha comum em door=(x, z), pés em y."""
        i = "xyz".index(axis)
        for p in self.void:
            if p[i] == a and k.get(self.c, *p) in (AIR, "minecraft:air"):
                k.put(self.c, *p, state)
        if door:
            k.door(self.c, door[0], y, door[1], block, facing)
        return self

    def glaze(self, test, state=GLASS):
        for p in self.skin:
            if test(*p):
                k.put(self.c, *p, state)
        return self


def ogive(t):
    return math.sqrt(max(0, 1 - t * t))


def bands(axis, base, rules):
    """Pintura por faixas: rules = [(teste(a), estado)] no eixo do casco."""
    i = "xyz".index(axis)

    def wall(*p):
        for test, state in rules:
            if test(p[i]):
                return state
        return base
    return wall


def port(c, side, x, y, z, mark="light_blue", door=True, deep=2, frame=WHITE, back=PANEL):
    """Conector padrão da fase 19. Vão 3x3 com centro em (x, y, z) na face externa, colar 5x5,
    piso em y-2, antessala de deep blocos e porta comum na antepara. Dois módulos encostados
    somam duas portas: a eclusa fica entre elas."""
    dx, dz = VEC[side]
    px, pz = (1, 0) if side in ("north", "south") else (0, 1)
    for d in range(deep + 1):
        for a in range(-2, 3):
            for b_ in range(-2, 3):
                X, Y, Z = x - dx * d + px * a, y + b_, z - dz * d + pz * a
                if max(abs(a), abs(b_)) == 2:
                    corner = abs(a) == 2 and abs(b_) == 2
                    if corner and d == 0:
                        s = f"minecraft:{mark}_concrete"
                    elif b_ == -2:
                        s = PLATE
                    else:
                        s = frame
                    k.put(c, X, Y, Z, s)
                elif d < deep:
                    k.put(c, X, Y, Z, AIR)
                else:
                    k.put(c, X, Y, Z, back)
    X, Z = x - dx * deep, z - dz * deep
    if door:
        k.door(c, X, y - 1, Z, DOOR, side)
        k.put(c, X, y + 1, Z, GLASS)
        for d in (deep + 1, deep + 2):
            for h in (-1, 0):
                k.put(c, x - dx * d, y + h, z - dz * d, AIR)
                k.protect(c, (x - dx * d, y + h, z - dz * d))
        k.put(c, x - dx * (deep + 1), y - 2, z - dz * (deep + 1), PLATE)
    else:
        k.fill(c, X - px, y - 1, Z - pz, X + px, y + 1, Z + pz, AIR)
    k.put(c, x - dx, y + 2, z - dz, BLUE)


def airlock(c, x, y, z, side, depth=4, half=2, h=3, wall=WHITE, floor=PLATE, roof=None, stripe=BLUE):
    """Corpo de eclusa para fora da parede em (x, z): duas portas comuns e câmara no meio."""
    dx, dz = VEC[side]
    px, pz = (1, 0) if side in ("north", "south") else (0, 1)
    for d in range(depth + 1):
        for a in range(-half, half + 1):
            X, Z = x + dx * d + px * a, z + dz * d + pz * a
            k.put(c, X, y - 1, Z, floor)
            k.put(c, X, y + h, Z, k.slab(RIM, "bottom") if d and (abs(a) == half or d == depth) else roof or wall)
            for v in range(h):
                solid = abs(a) == half or d in (0, depth)
                k.put(c, X, y + v, Z, STEEL if d == depth and abs(a) == half else wall if solid else AIR)
    for d in (0, depth):
        X, Z = x + dx * d, z + dz * d
        k.door(c, X, y, Z, DOOR, side)
        k.put(c, X, y + 2, Z, GLASS)
    m = depth // 2
    k.put(c, x + dx * m, y + h, z + dz * m, stripe)
    k.put(c, x + dx * (depth + 1), y + h, z + dz * (depth + 1), k.slab("minecraft:smooth_quartz_slab", "top"))
    return x + dx * depth, z + dz * depth


def strut(c, a, b, state, keep=False):
    """Escora contínua: cada passo encosta face com face no anterior."""
    n = max(abs(q - p) for p, q in zip(a, b)) or 1
    prev = list(a)
    k.put(c, *prev, state, keep=keep)
    for i in range(1, n + 1):
        for ax in (1, 0, 2):
            v = round(a[ax] + (b[ax] - a[ax]) * i / n)
            if v != prev[ax]:
                prev[ax] = v
                k.put(c, *prev, state, keep=keep)


def trim(c, least=90):
    """Apaga ilhas de terreno que o recorte da borda deixou soltas."""
    left = {p for p, b in c.blocks.items() if b[0] not in ("minecraft:air", "minecraft:jigsaw")}
    while left:
        part, todo = set(), [left.pop()]
        while todo:
            p = todo.pop()
            part.add(p)
            for d in N6:
                q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if q in left:
                    left.remove(q)
                    todo.append(q)
        names = {c.blocks[p][0] for p in part}
        if len(part) < least and all(SOIL.search(n) for n in names):
            for p in part:
                del c.blocks[p]
    return c


def solar(c, x1, y, z1, x2, z2, spar="x", cell=CELL, rim=RIM, every=4):
    """Asa solar horizontal de meia espessura com quadro claro e longarina central."""
    x1, x2, z1, z2 = min(x1, x2), max(x1, x2), min(z1, z2), max(z1, z2)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            i, j = (x - x1, z - z1) if spar == "x" else (z - z1, x - x1)
            n = (x2 - x1) if spar == "x" else (z2 - z1)
            m = (z2 - z1) if spar == "x" else (x2 - x1)
            edge = i % every == 0 or i == n
            k.put(c, x, y, z, k.slab(rim if edge else cell, "bottom"))
            if j == m // 2:
                k.put(c, x, y, z, S("immersiveengineering:alu_scaffolding_standard", waterlogged=False))


def solar_wall(c, a1, a2, y1, y2, fixed, axis="x", cell="immersiveengineering:sheetmetal_colored_blue", rim=IRON, every=4, mid=None):
    """Asa solar vertical ao longo de axis, no plano fixed."""
    a1, a2 = min(a1, a2), max(a1, a2)
    mid = (y1 + y2) // 2 if mid is None else mid
    for a in range(a1, a2 + 1):
        for y in range(y1, y2 + 1):
            s = ALUSCAF if y == mid else rim if (a - a1) % every == 0 or a == a2 else cell
            k.put(c, *((a, y, fixed) if axis == "x" else (fixed, y, a)), s)


def box_truss(c, axis, a1, a2, p, q, w=2, chord=ALUSCAF, web=ALUFENCE, every=4, core=None):
    """Treliça de seção quadrada: quatro banzos, montantes a cada passo e diagonais alternadas."""
    for a in range(min(a1, a2), max(a1, a2) + 1):
        i = a - min(a1, a2)
        frame = i % every == 0 or a == max(a1, a2)
        for u in range(w + 1):
            for v in range(w + 1):
                edge = (u in (0, w)) + (v in (0, w))
                if edge == 2 or frame and edge == 1:
                    k.put(c, *at(axis, a, p + u, q + v), chord)
                elif core and edge == 0:
                    k.put(c, *at(axis, a, p + u, q + v), core)
                elif not frame and edge == 1 and w <= 2 and i % every == every // 2:
                    k.put(c, *at(axis, a, p + u, q + v), web, keep=True)


def bell(c, axis, a, sign, p, q, r0, r1, n, state=DARK, rim=STEEL):
    """Sino de motor aberto, que alarga na direção sign."""
    for i in range(n):
        r = r0 + (r1 - r0) * (i / max(1, n - 1)) ** .7
        m = math.ceil(r) + 1
        for u in range(-m, m + 1):
            for v in range(-m, m + 1):
                d = math.hypot(u, v)
                if r - .75 < d <= r + .35:
                    k.put(c, *at(axis, a + sign * i, p + u, q + v), rim if i == n - 1 else state)


def dish(c, cx, y, cz, r, h, shell=QUARTZ, rim=IRON, feed=True, up=True):
    """Parábola voltada para cima com alimentador em tripé."""
    n = math.ceil(r)
    for u in range(-n, n + 1):
        for v in range(-n, n + 1):
            d = math.hypot(u, v)
            if d <= r + .35:
                t = round((d / r) ** 2 * h)
                lo = round((max(0, d - 1) / r) ** 2 * h)
                for w in range(lo, t + 1):
                    k.put(c, cx + u, y + w, cz + v, rim if d > r - .65 else shell)
    if feed:
        f = round(r * .8) + 1
        for a in (90, 210, 330):
            u, v = r * .75 * math.cos(math.radians(a)), r * .75 * math.sin(math.radians(a))
            line(c, (cx + u, y + round(.56 * h) + 1, cz + v), (cx, y + f, cz), ALUFENCE, keep=True)
        k.put(c, cx, y + f, cz, PANEL)
        k.put(c, cx, y + f - 1, cz, S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))


def console(c, x, y, z, facing, n=3, screens=True, block="computercraft:monitor_normal"):
    """Bancada de n células ao longo da parede: gabinete, painel e cadeira na célula central."""
    dx, dz = VEC[facing]
    px, pz = VEC[CW[facing]]
    for i in range(n):
        X, Z = x + px * i, z + pz * i
        k.put(c, X, y, Z, k.stair("minecraft:polished_andesite_stairs", OPP[facing], "top"))
        if screens and i % 2 == 0:
            eq(c, X, y + 1, Z, block, facing=facing)
        elif screens:
            eq(c, X, y + 1, Z, "computercraft:computer_normal", facing=facing)
    m = n // 2
    k.put(c, x + px * m + dx, y, z + pz * m + dz, S("create:light_blue_seat", waterlogged=False), keep=True)


def rack(c, x, y, z, facing, h=3):
    """Armário técnico de circuitos."""
    for i, b_ in enumerate(("factory_blocks:metalbox", "factory_blocks:circuit", "factory_blocks:gcircuit", "factory_blocks:vent")[:h]):
        k.put(c, x, y + i, z, b_)


def bunk(c, x, y, z, facing, color="light_blue", frame="birch"):
    """Beliche: facing vai dos pés à cabeceira. (x, z) é a célula dos pés."""
    dx, dz = VEC[facing]
    for lvl in (0, 2):
        for part, a in (("foot", 0), ("head", 1)):
            k.put(c, x + dx * a, y + lvl, z + dz * a, S(f"minecraft:{color}_bed", facing=facing, part=part, occupied=False))
    for a in (0, 1):
        k.put(c, x + dx * a, y + 1, z + dz * a, k.slab(f"minecraft:{frame}_slab", "top"))


def crops(c, x1, y, z1, x2, z2, rng, tray="minecraft:smooth_quartz", lamp_y=None, kinds=("wheat", "carrots", "potatoes")):
    """Bancada hidropônica fechada: solo úmido, água coberta e cultura."""
    along = x2 - x1 >= z2 - z1
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            i = x - x1 if along else z - z1
            if i % 5 == 2:
                k.put(c, x, y, z, S("minecraft:water", level=0))
                k.put(c, x, y + 1, z, S("minecraft:birch_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))
            else:
                k.put(c, x, y, z, S("minecraft:farmland", moisture=7))
                k.put(c, x, y + 1, z, S("minecraft:" + kinds[(i // 5) % len(kinds)], age=rng.randint(3, 7)))
            if lamp_y:
                k.put(c, x, lamp_y, z, BLUE if i % 3 == 1 else IRON)


def crater(c, cx, cz, g, r, depth, soil, under, rim_h=1.4, seed=5):
    """Cratera: escava a bacia no terreno já posto e levanta a borda irregular."""
    R = math.ceil(r + 4)
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            if not k.inb(c, x, g, z) or k.is_air(c, x, g, z):
                continue
            d = math.hypot(x - cx, z - cz)
            if d < r:
                h = -round(depth * (1 - (d / r) ** 2))
                for y in range(max(0, g + h), g + 1):
                    k.put(c, x, y, z, AIR if y > g + h else soil)
                if g + h - 1 >= 0:
                    k.put(c, x, max(0, g + h - 1), z, under)
            else:
                h = round(rim_h * math.exp(-((d - r - .6) / 1.7) ** 2) + noise(seed, x, z, 3) - .45)
                for y in range(g + 1, g + 1 + h):
                    k.put(c, x, y, z, soil)


def dunes(c, g, soil, seed=3, amp=2.4, scale=9, avoid=None, patch=None):
    """Ondulação suave fora da zona avoid(x, z). Só sobe onde há ar."""
    for x in range(c.sx):
        for z in range(c.sz):
            if k.is_air(c, x, g, z) or avoid and avoid(x, z):
                continue
            h = round((noise(seed, x, z, scale) - .5) * 2 * amp)
            for y in range(g + 1, g + 1 + h):
                if not k.is_air(c, x, y, z):
                    break
                k.put(c, x, y, z, patch[0] if patch and noise(seed + 4, x, z, 4) > patch[1] else soil)


def boulder(c, x, y, z, r, blocks, rng):
    """Pedra solta arredondada, parcialmente enterrada."""
    for u in range(-r, r + 1):
        for v in range(-r, r + 1):
            for w in range(-1, r + 1):
                if u * u + v * v + (w * 1.3) ** 2 <= r * r + rng.random() * .9:
                    k.put(c, x + u, y + w, z + v, rng.choice(blocks), keep=True)


def ground_y(c, x, z, top=None):
    """Camada sólida mais alta da coluna."""
    for y in range(top or c.sy - 1, -1, -1):
        if not k.is_air(c, x, y, z):
            return y
    return 0


def pad(c, cx, y, cz, r, g, deck="minecraft:gray_concrete", edge="minecraft:polished_andesite", mark=WHITE,
        light=BLUE, legs="minecraft:polished_andesite", stairs="north", stair_block="minecraft:polished_andesite_stairs"):
    """Plataforma de pouso octogonal elevada, com anel, mira, luzes, pés e escada."""
    n = r + 1
    for u in range(-n, n + 1):
        for v in range(-n, n + 1):
            d = max(abs(u), abs(v), (abs(u) + abs(v)) / 1.4)
            if d > r + .2:
                continue
            rim = d > r - .8
            ring_ = abs(d - r * .62) < .5
            s = edge if rim else mark if ring_ or (u == 0 or v == 0) and d < r * .3 else deck
            if rim and (abs(u) == abs(v) or min(abs(u), abs(v)) == 0) and (u or v):
                s = light
            k.put(c, cx + u, y, cz + v, s)
            if rim:
                k.put(c, cx + u, y - 1, cz + v, k.stair(stair_block, "north" if v > 0 and abs(v) >= abs(u) else "south" if v < 0 and abs(v) >= abs(u) else "west" if u > 0 else "east", "top"), keep=True)
            if abs(u) in (0, round(r * .66)) and abs(v) in (0, round(r * .66)):
                for h in range(g + 1, y):
                    k.put(c, cx + u, h, cz + v, legs)
    dx, dz = VEC[stairs]
    px, pz = VEC[CW[stairs]]
    for i in range(y - g):
        for w in (-1, 0, 1):
            X, Z = cx + dx * (r + 1 + i) + px * w, cz + dz * (r + 1 + i) + pz * w
            for h in range(y - i + 1, y - i + 4):
                k.put(c, X, h, Z, AIR)
            k.put(c, X, y - i, Z, k.stair(stair_block, OPP[stairs]))
            for h in range(g + 1, y - i):
                k.put(c, X, h, Z, legs, keep=True)


def sphere_tank(c, cx, cz, g, r, lift=3, wall=WHITE, band="minecraft:orange_concrete", leg=STEELSCAF, ladder_side="west"):
    """Esfera criogênica sobre pernas, com cinta, passarela e escada de mão."""
    R, cy = r, g + lift + round(r)
    r = round(r)
    for a in range(8):
        u, v = round(r * .86 * math.cos(a * math.pi / 4)), round(r * .86 * math.sin(a * math.pi / 4))
        for h in range(g + 1, cy):
            k.put(c, cx + u, h, cz + v, leg)
    H = Hull(c).ball(cx, cy, cz, R)
    H.shell(lambda x, y, z: band if y == cy else wall, AIR)
    disc(c, cx, cy - 1, cz, r + 1, GRATE, r + .4)
    dx, dz = VEC[ladder_side]
    X, Z = cx + dx * (r + 1), cz + dz * (r + 1)
    for h in range(g + 1, cy):
        k.put(c, X, h, Z, AIR)
    for h in range(g + 1, cy + r - 1):
        if not k.is_air(c, X - dx, h, Z - dz):
            k.put(c, X, h, Z, S("minecraft:ladder", facing=ladder_side, waterlogged=False))
        else:
            k.put(c, X - dx, h, Z - dz, STEELSCAF)
            k.put(c, X, h, Z, S("minecraft:ladder", facing=ladder_side, waterlogged=False))
    k.put(c, cx, cy + math.floor(R + .35) + 1, cz, PANEL)
    return H


def bullet(c, axis, a1, a2, p, q, r, wall=ALU, band=STEEL, g=None, saddle="minecraft:polished_andesite"):
    """Tanque horizontal de pontas arredondadas sobre selas."""
    H = Hull(c)
    lo, hi = min(a1, a2), max(a1, a2)
    n = math.ceil(r)
    H.tube(axis, lo + n - 1, hi - n + 1, p, q, r)
    H.tube(axis, lo + n - 1, lo, p, q, r, curve=ogive)
    H.tube(axis, hi - n + 1, hi, p, q, r, curve=ogive)
    H.shell(bands(axis, wall, [(lambda a: (a - lo) % 5 == n, band)]), AIR if r >= 3 else wall)
    if g is not None:
        for a in (lo + n, hi - n):
            for w in range(-math.ceil(r) + 1, math.ceil(r)):
                x, y, z = at(axis, a, p, q)
                X, Z = (x, z + w) if axis == "x" else (x + w, z)
                for h in range(g + 1, math.floor(y)):
                    k.put(c, X, h, Z, saddle, keep=True)
    return H


def mast(c, x, y, z, h, base=IRON, lamp="minecraft:red_stained_glass"):
    """Mastro de comunicação com antenas e luz de topo."""
    for i in range(h):
        k.put(c, x, y + i, z, base if i < h // 3 else ALUFENCE)
    for i, d in enumerate(H4):
        dx, dz = VEC[d]
        k.put(c, x + dx, y + h - 2 - i, z + dz, S("minecraft:lightning_rod", facing=d, powered=False, waterlogged=False))
    k.put(c, x, y + h, z, lamp)


def pipe(c, pts, state="tfmg:industrial_pipe"):
    """Tubo por trechos retos; cada trecho recebe o eixo certo quando o bloco tem axis."""
    ax = "axis" in states().get(state, {})
    for (x1, y1, z1), (x2, y2, z2) in zip(pts, pts[1:]):
        a = "x" if x1 != x2 else "y" if y1 != y2 else "z"
        k.fill(c, x1, y1, z1, x2, y2, z2, S(state, axis=a) if ax else state)
    if ax:
        for x, y, z in pts[1:-1]:
            k.put(c, x, y, z, STEEL)


CEIL = S("ad_astra:small_white_industrial_lamp", face="ceiling", facing="north")


def room(c, kind, x1, z1, x2, z2, y, h, doors, rng, color="light_blue", wood="birch", light=CEIL):
    """Mobília um cômodo com o repertório da fase 12 e prende as luzes no teto real."""
    r = Room(c, x1, z1, x2, z2, y, h, doors=list(doors), kind=kind, rng=rng, wood=wood, color=color)
    furnish(r, light, lights=False)
    if light:
        hang(c, x1, z1, x2, z2, y, light)
    return r


def hang(c, x1, z1, x2, z2, y, light=CEIL, step=4):
    """Luzes sob o primeiro teto acima de y, numa malha de passo step."""
    for x in range(x1 + (x2 - x1) % step // 2, x2 + 1, step):
        for z in range(z1 + (z2 - z1) % step // 2, z2 + 1, step):
            if not k.is_air(c, x, y + 1, z):
                continue
            v = y + 1
            while v < c.sy - 1 and k.is_air(c, x, v + 1, z):
                v += 1
            if v < c.sy - 1 and v >= y + 2:
                k.put(c, x, v, z, light)


def lattice(c, cx, cz, y1, y2, r1, r2, leg=STEELSCAF, brace=ALUFENCE, every=6, tight=False):
    """Torre treliçada de quatro pernas inclinadas, com anéis e contraventos em X."""
    H = y2 - y1
    rad = lambda y: round(r1 + (r2 - r1) * (y - y1) / H)  # noqa: E731
    for y in range(y1, y2 + 1):
        r = rad(y)
        for a in (-r, r):
            for b_ in (-r, r):
                k.put(c, cx + a, y, cz + b_, leg)
                if y > y1 and rad(y - 1) != r:
                    k.put(c, cx + (a + (a > 0) - (a < 0)), y, cz + b_, leg)
                    k.put(c, cx + a, y, cz + (b_ + (b_ > 0) - (b_ < 0)), leg)
        i = (y - y1) % every
        if i == 0 or y == y2:
            for t in range(-r + 1, r):
                for p in ((t, -r), (t, r), (-r, t), (r, t)):
                    k.put(c, cx + p[0], y, cz + p[1], leg)
        else:
            s0, s = -r + round(2 * r * (i - 1) / every), -r + round(2 * r * i / every)
            for w in range(s0 + (i > 1 and not tight), s + 1):
                if abs(w) >= r:
                    continue
                for t in (w, -w):
                    for p in ((t, -r), (t, r), (-r, t), (r, t)):
                        k.put(c, cx + p[0], y, cz + p[1], brace)


def berm(c, hull, soil, g, thick=1, skip=None, seed=6):
    """Cobre o casco com solo solto acima de g, em talude que alarga na base."""
    top = {}
    for x, y, z in hull.cells:
        if y > g:
            top[(x, z)] = max(top.get((x, z), 0), y)
    R = 7
    for x in range(c.sx):
        for z in range(c.sz):
            if skip and skip(x, z):
                continue
            h = 0
            for u in range(-R, R + 1):
                for v in range(-R, R + 1):
                    t = top.get((x + u, z + v))
                    if t:
                        h = max(h, t + thick - 1.25 * max(0, math.hypot(u, v) - .5) + noise(seed, x, z, 3) - .4)
            for y in range(g + 1, round(h) + 1):
                if (x, y, z) not in hull.cells:
                    k.put(c, x, y, z, soil, keep=True)


def rover(c, x, y, z, facing="south", body=IRON, cloth=None):
    """Jipe lunar aberto de 3x5: rodas de tela, dois bancos, antena e caixa traseira."""
    dx, dz = VEC[facing]
    px, pz = VEC[CW[facing]]
    P = lambda a, w: (x + dx * a + px * w, z + dz * a + pz * w)  # noqa: E731
    for a in (-2, 0, 2):
        for w in (-1, 1):
            X, Z = P(a, w)
            k.put(c, X, y, Z, STEEL if a else k.slab("minecraft:polished_andesite_slab", "top"))
    for a in range(-2, 3):
        X, Z = P(a, 0)
        k.put(c, X, y, Z, k.slab(RIM, "top"))
    for w in (-1, 1):
        X, Z = P(0, w)
        k.put(c, X, y + 1, Z, "create:white_seat")
    X, Z = P(-2, 0)
    k.put(c, X, y + 1, Z, "factory_blocks:metalbox")
    X, Z = P(2, 0)
    k.put(c, X, y + 1, Z, ALUFENCE)
    k.put(c, X, y + 2, Z, k.slab("minecraft:smooth_quartz_slab"))
    X, Z = P(1, 0)
    k.put(c, X, y + 1, Z, S("minecraft:lever", face="floor", facing=facing, powered=False))
