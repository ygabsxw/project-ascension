"""Auxiliares da frente MAR E GENESIS: casca estanque, leito, casco de navio, soquetes e cenário."""
from __future__ import annotations

import math
import random

from structures_p19.base import *
from structures_p19 import base as b
from structures_p12.interiors import Room, furnish, bed, run as wall_items, ceiling_lights
from structures_p12.ocean import kelp, reef, jelly, CORALS_DEAD, CORALS_WARM

WATER = "minecraft:water"
LANT = S("minecraft:sea_lantern")
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
YELLOW = "immersiveengineering:sheetmetal_colored_yellow"
STEEL = "immersiveengineering:sheetmetal_steel"
IRON = "immersiveengineering:sheetmetal_iron"
RAIL = S("createdeco:industrial_iron_catwalk_railing")
GRATE = "factory_blocks:grate"
HOLLOW = (AIR, WATER, "minecraft:cave_air")
DEEP = ["minecraft:deep_ocean", "minecraft:deep_cold_ocean", "minecraft:deep_lukewarm_ocean"]
TRENCH = ["hybrid_aquatic:trench", "hybrid_aquatic:cold_trench", "hybrid_aquatic:lukewarm_trench"]


# ----------------------------------------------------------------------------- casca

def skin(c, box, pred, state, inside=AIR):
    """Volume definido por pred(x, y, z). A casca é toda célula com vizinho externo nos 6 lados,
    portanto fecha sem fresta. state pode ser função. Devolve o miolo."""
    x1, y1, z1, x2, y2, z2 = box
    core = set()
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                if not pred(x, y, z):
                    continue
                if all(pred(x + a, y + d, z + e) for a, d, e in N6):
                    core.add((x, y, z))
                    if inside is not None:
                        k.put(c, x, y, z, inside)
                else:
                    st_ = state(x, y, z) if callable(state) else state
                    if st_ is not None:
                        k.put(c, x, y, z, st_)
    return core


def drum(cx, cz, r):
    """pred de cilindro vertical."""
    return lambda x, y, z: (x - cx) ** 2 + (z - cz) ** 2 <= (r + .35) ** 2


def level(c, core, y, state, void=()):
    """Piso em todo o miolo na camada y, menos as colunas de void."""
    for x, v, z in core:
        if v == y and (x, z) not in void:
            k.put(c, x, y, z, state(x, z) if callable(state) else state)


def below(c, core, y, state):
    """Enche o porão do miolo abaixo do piso y."""
    for x, v, z in core:
        if v < y:
            k.put(c, x, v, z, state)


def hatch_ring(c, cx, y, cz, axis, block=YELLOW, r=2):
    """Moldura de escotilha 5x5 em volta de um vão 3x3. y é o nível dos pés."""
    for a in range(-r, r + 1):
        for v in range(-1, 2 * r):
            if abs(a) == r or v in (-1, 2 * r - 1):
                k.put(c, *((cx + a, y + v, cz) if axis == "z" else (cx, y + v, cz + a)), block)


def bulkhead(c, cx, y, cz, axis, wall=STEEL, door_block="mcwdoors:metal_reinforced_door", facing=None):
    """Antepara 5x5 com porta estanque central de duas alturas."""
    for a in range(-2, 3):
        for v in range(-1, 4):
            k.put(c, *((cx + a, y + v, cz) if axis == "z" else (cx, y + v, cz + a)), wall)
    k.door(c, cx, y, cz, door_block, facing or ("north" if axis == "z" else "west"))


def neck(c, side, at, y, length, wall="minecraft:dark_prismarine", glass="minecraft:cyan_stained_glass"):
    """Tubo de acoplamento 5x5 (vão 3x3) da borda do modelo para dentro. Devolve o centro do vão na borda."""
    dx, dz = VEC[OPP[side]]
    x, z = {"north": (at, 0), "south": (at, c.sz - 1), "west": (0, at), "east": (c.sx - 1, at)}[side]
    px, pz = abs(dz), abs(dx)
    for i in range(length):
        for a in range(-2, 3):
            for v in range(-1, 4):
                p = (x + dx * i + px * a, y + v, z + dz * i + pz * a)
                edge = abs(a) == 2 or v in (-1, 3)
                if not edge:
                    k.put(c, *p, AIR)
                    k.protect(c, p)
                elif i in (0, length - 1) or v == -1:
                    k.put(c, *p, STEEL if i else "minecraft:polished_deepslate")
                else:
                    k.put(c, *p, glass if abs(a) == 2 and v == 1 else wall)
    return x, y, z


def socket(c, side, at, y, name, target, pool, length=5):
    """Pescoço com jigsaw na borda. pool vazio = lado que recebe."""
    x, y, z = neck(c, side, at, y, length)
    place_jigsaw(c, x, y, z, f"{side}_up", "ascension:" + name, "ascension:" + target if ":" not in target else target,
                 pool if ":" in pool else "ascension:" + pool)


def leaks(c, sea=None, ports=()):
    """Vazamentos: ar explícito com água, vazio ou bloco alagado ao lado ou acima."""
    out = []
    for (x, y, z), v in c.blocks.items():
        if v[0] != AIR or (sea is not None and y > sea):
            continue
        for a, d, e in N6:
            p = (x + a, y + d, z + e)
            if not k.inb(c, *p):
                if p not in ports and not any(q[0] == "minecraft:jigsaw" for q in [c.blocks.get((x, y, z), ("",))]):
                    out.append(p)
                continue
            q = c.blocks.get(p)
            if q is None or q[0] == WATER and d != -1 or dict(q[1]).get("waterlogged") == "true":
                if sea is None or p[1] <= sea:
                    out.append(p)
    return out


def edge_ok(c):
    """Ar na borda do modelo só é aceito na boca 3x3 em volta de um jigsaw."""
    out = set()
    for (x, y, z), v in c.blocks.items():
        if v[0] == "minecraft:jigsaw":
            for a in range(-1, 2):
                for d in range(0, 3):
                    for ox, oz in ((x + a, z), (x, z + a)):
                        for s in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                            out.add((ox + s[0], y + d, oz + s[1]))
    return out


def soak(c, sea=None):
    """Define waterlogged: molhado quando toca água ou mar aberto e não toca ar seco."""
    known = states()
    for (x, y, z), (name, pt, nbt) in list(c.blocks.items()):
        if "waterlogged" not in known.get(name, {}):
            continue
        wet = air = False
        if sea is None or y <= sea:
            for a, d, e in N6:
                p = (x + a, y + d, z + e)
                q = c.blocks.get(p)
                if q is None or q[0] == WATER:
                    wet = wet or sea is None or p[1] <= sea
                elif q[0] == AIR and not (sea is not None and d == 1 and p[1] > sea):
                    air = True
        props = dict(pt)
        val = "true" if wet and not air else "false"
        if val not in known[name]["waterlogged"]:
            continue
        props["waterlogged"] = val
        c.blocks[(x, y, z)] = (name, tuple(sorted(props.items())), nbt)


def flood(c, box=None):
    """Troca o ar explícito por água: casco naufragado."""
    for p, v in list(c.blocks.items()):
        if v[0] == AIR and (box is None or all(box[i] <= p[i] <= box[i + 3] for i in range(3))):
            c.blocks[p] = (WATER, (), None)


def seal_report(c, slug, sea=None):
    bad = set(leaks(c, sea, edge_ok(c)))
    if bad:
        print(f"      vedação {slug}: {len(bad)} vazamentos, ex. {sorted(bad)[:8]}")
    return bad


# ----------------------------------------------------------------------------- leito e distância

def distance(c, cells):
    """Distância aproximada de cada coluna ao conjunto dado (chanfro 5-7)."""
    inf = 10 ** 6
    d = {(x, z): 0 if (x, z) in cells else inf for x in range(c.sx) for z in range(c.sz)}
    for xs, zs, nb in ((range(c.sx), range(c.sz), ((-1, 0, 5), (0, -1, 5), (-1, -1, 7), (-1, 1, 7))),
                       (range(c.sx - 1, -1, -1), range(c.sz - 1, -1, -1), ((1, 0, 5), (0, 1, 5), (1, 1, 7), (1, -1, 7)))):
        for _ in range(2):
            for x in xs:
                for z in zs:
                    for a, e, w in nb:
                        q = d.get((x + a, z + e), inf) + w
                        if q < d[(x, z)]:
                            d[(x, z)] = q
    return {p: v / 5 for p, v in d.items()}


def footprint(c, y1, y2):
    return {(x, z) for (x, y, z), v in c.blocks.items() if y1 <= y <= y2 and v[0] not in HOLLOW}


def apron(c, g, seed, r=6, mound=2, mix=("minecraft:sand", "minecraft:sand", "minecraft:gravel"), under="minecraft:sandstone",
          foot=None, spots=()):
    """Leito de contorno orgânico só em volta da peça, com sedimento encostado. Nada de laje retangular."""
    foot = foot or footprint(c, max(0, g - 1), g + 3)
    d = distance(c, foot | set(spots))
    for (x, z), v in d.items():
        reach_ = r * (.35 + .95 * noise(seed, x, z, 6))
        edge = min(x, z, c.sx - 1 - x, c.sz - 1 - z)
        if v > min(reach_, edge + 1.2):
            continue
        top = mix[int(noise(seed + 3, x, z, 4) * len(mix) * .999)]
        k.put(c, x, g, z, top, keep=True)
        for y in range(max(0, g - 1 - int((reach_ - v) / 2)), g):
            k.put(c, x, y, z, under, keep=True)
        h = round((1 - v / (r * .7)) * mound * (.4 + noise(seed + 7, x, z, 5))) if v else 0
        for y in range(g + 1, g + 1 + h):
            q = c.blocks.get((x, y, z))
            if q is None or q[0] == WATER:
                k.put(c, x, y, z, top)
            else:
                break


# ----------------------------------------------------------------------------- casco

class Hull:
    """Casco com proa lançada, bojo arredondado e popa afilada. Proa em u=0 (menor z), quilha em y=0."""

    def __init__(self, L, B, D, rake=5, bow=16, stern=10, counter=4, bilge=.28, fine=.75, square=.55, sheer=0):
        self.L, self.B, self.D, self.rake, self.bow, self.stern = L, B, D, rake, bow, stern
        self.counter, self.bilge, self.fine, self.square, self.sheer = counter, bilge, fine, square, sheer

    def top(self, u):
        """Altura do convés com tosamento para a proa."""
        t = max(0, 1 - u / (self.L * .3))
        return self.D + round(self.sheer * t * t)

    def half(self, u, y):
        v = min(1, max(0, y / self.D))
        t = (u - self.rake * (1 - v)) / self.bow
        q = (self.L - 1 - u - self.counter * (1 - v) ** 2) / self.stern
        if t < 0 or q < 0:
            return -1
        w = min(1, t) ** self.fine if t < 1 else 1
        w *= (self.square + (1 - self.square) * min(1, q) ** .5) if q < 1 else 1
        if v < self.bilge:
            w *= math.sqrt(max(0, 1 - ((self.bilge - v) / self.bilge) ** 2 * .75))
        return self.B / 2 * w

    def pred(self, cx, y0, z0, u1=0, u2=None, close=True):
        u2 = self.L - 1 if u2 is None else u2

        def f(x, y, z):
            u, v = z - z0, y - y0
            return u1 <= u <= u2 and 0 <= v <= self.top(u) and abs(x - cx) <= self.half(u, v)
        if close:
            return f
        return lambda x, y, z: f(x, y, min(max(z, z0 + u1), z0 + u2))


def shear(src, dst, dx=0, dy=0, dz=0, roll=0.0, pitch=0.0, yaw=0.0, cx=0, cz=0, skip=(AIR,)):
    """Copia um modelo com adernamento, caimento e guinada por cisalhamento inteiro (colunas ficam intactas)."""
    for (x, y, z), (name, pt, nbt) in src.blocks.items():
        if name in skip:
            continue
        x2 = x + dx + round(yaw * (z - cz))
        y2 = y + dy + round(roll * (x - cx)) + round(pitch * (z - cz))
        z2 = z + dz
        if k.inb(dst, x2, y2, z2):
            dst.blocks[(x2, y2, z2)] = (name, pt, nbt)
            if (x, y, z) in k.protected(src):
                k.protect(dst, (x2, y2, z2))
    dst.equipment |= getattr(src, "equipment", set())


# ----------------------------------------------------------------------------- miudezas reais

def valve_line(c, cells, block="factory_blocks:small_pipes"):
    for p in cells:
        k.put(c, *p, block)


def console(c, x1, x2, z, y, facing, top="computercraft:monitor_normal"):
    """Bancada de controle ao longo de X com telas reais e gabinetes de circuito."""
    for i, x in enumerate(range(x1, x2 + 1)):
        k.put(c, x, y, z, "factory_blocks:pgcircuit" if i % 2 else "factory_blocks:metalbox")
        k.put(c, x, y + 1, z, S("refurbished_furniture:television", facing=facing, powered=False) if i % 3 == 1
              else "factory_blocks:circuit" if i % 3 else S("refurbished_furniture:computer", facing=facing, powered=False))


def buoy_line(c, pts, y):
    for x, z in pts:
        k.put(c, x, y, z, "hybrid_aquatic:buoy")


def lamp(facing="down", color="yellow", lit=False):
    return S(f"createdeco:{color}_industrial_iron_lamp", facing=facing, inverted=False, lit=lit, waterlogged=False)


def pier(c, x1, z1, x2, z2, y, deep, deck="minecraft:spruce_planks", pile="minecraft:stripped_spruce_log", every=5, kerb=None):
    """Píer sobre estacas até a camada deep. Meio-fio opcional nas bordas longas."""
    along = x2 - x1 >= z2 - z1
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            i, e = (x - x1, z in (z1, z2)) if along else (z - z1, x in (x1, x2))
            k.put(c, x, y, z, deck(x, z) if callable(deck) else deck)
            if e and i % every == every // 2:
                k.fill(c, x, deep, z, x, y - 1, z, S(pile, axis="y") if pile.endswith("_log") else pile)
            elif e and kerb and i % every != 0:
                k.put(c, x, y + 1, z, kerb)


def house(c, x1, z1, x2, z2, y, h, wall, band=None, glass="minecraft:light_blue_stained_glass_pane", cut=2, cut_back=0,
          deck=None, step=3, win=(1, 2), pillar=None):
    """Tijupá de navio: paredes com cantos dianteiros chanfrados, faixa, janelas ritmadas e teto com aba.
    y é o nível dos pés; o teto fica em y+h."""
    def pred(x, v, z):
        if not (x1 <= x <= x2 and z1 <= z <= z2):
            return False
        side = min(x - x1, x2 - x)
        return side + (z - z1) >= cut and side + (z2 - z) >= cut_back
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if not pred(x, 0, z):
                continue
            edge = not all(pred(x + a, 0, z + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            corner = not all(pred(x + a, 0, z + e) for a in (-1, 0, 1) for e in (-1, 0, 1))
            for v in range(h):
                if not (edge or corner):
                    k.put(c, x, y + v, z, AIR)
                    continue
                i = (z - z1) if x in (x1, x2) else (x - x1)
                st_ = band if band and v == 0 else wall
                if v in win and i % step and pred(x - 1, 0, z) + pred(x + 1, 0, z) + pred(x, 0, z - 1) + pred(x, 0, z + 1) == 3:
                    st_ = glass
                elif pillar and i % step == 0:
                    st_ = pillar
                k.put(c, x, y + v, z, st_)
            k.put(c, x, y + h, z, deck or wall)
    return pred


def radar(c, x, y, z, h, mat="minecraft:white_concrete"):
    """Mastro treliçado com vergas, antena e luz de topo apagada."""
    k.fill(c, x, y, z, x, y + h, z, S("immersiveengineering:steel_post"))
    for d in (-2, -1, 1, 2):
        k.put(c, x + d, y + h - 3, z, S("minecraft:iron_bars"))
    for d in (-1, 0, 1):
        k.put(c, x + d, y + h - 1, z - 1, S("minecraft:smooth_quartz_slab", type="bottom", waterlogged=False) if d else mat)
    for d in (-2, 2):
        k.put(c, x + d, y + h - 2, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.put(c, x, y + h + 1, z, lamp("up", "red"))


def tier_rail(c, cells, y, rail=RAIL):
    for x, z in cells:
        k.put(c, x, y, z, rail, keep=True)


# ----------------------------------------------------------------------------- telhados e cópia girada

TURN = {"north": "east", "east": "south", "south": "west", "west": "north"}


def paste(src, dst, dx, dy, dz, turns=0, skip=()):
    """Copia um modelo com giro horário de 90 graus por volta, girando facing, axis e lados."""
    for (x, y, z), (name, pt, nbt) in src.blocks.items():
        if name in skip:
            continue
        props = dict(pt)
        a, b_ = x, z
        for i in range(turns % 4):
            a, b_ = (src.sz if i % 2 == 0 else src.sx) - 1 - b_, a
            q = dict(props)
            if props.get("facing") in TURN:
                q["facing"] = TURN[props["facing"]]
            if props.get("axis") in ("x", "z"):
                q["axis"] = "z" if props["axis"] == "x" else "x"
            for f, t in TURN.items():
                if f in props:
                    q[t] = props[f]
            props = q
        p = (a + dx, y + dy, b_ + dz)
        if k.inb(dst, *p):
            dst.blocks[p] = (name, tuple(sorted(props.items())), nbt)
            if (x, y, z) in k.protected(src):
                k.protect(dst, p)
    dst.equipment |= getattr(src, "equipment", set())


def roofs(c, rects, top, stairs, slab_, gable=None, over=1, inside=None):
    """Telhados de duas águas que se cruzam. rects=[(x1, z1, x2, z2, eixo)] das paredes; top = última fiada.
    Cada coluna fica com a água mais alta. Fecha as empenas com gable e não apaga o interior."""
    best, walls = {}, {}
    for x1, z1, x2, z2, axis in rects:
        for x in range(x1 - over, x2 + over + 1):
            for z in range(z1 - over, z2 + over + 1):
                a, b_ = (z - (z1 - over), z2 + over - z) if axis == "x" else (x - (x1 - over), x2 + over - x)
                h = min(a, b_)
                f = ("south" if a < b_ else "north") if axis == "x" else ("east" if a < b_ else "west")
                kind = "flat" if a == b_ else f
                if h > best.get((x, z), (-1,))[0]:
                    best[(x, z)] = (h, kind)
                end = x in (x1, x2) if axis == "x" else z in (z1, z2)
                if end and x1 <= x <= x2 and z1 <= z <= z2:
                    walls[(x, z)] = max(h, walls.get((x, z), 0))
    y0 = top + 1 - over
    for (x, z), (h, kind) in best.items():
        k.put(c, x, y0 + h, z, k.slab(slab_) if kind == "flat" else k.stair(stairs, kind))
        if gable and (x, z) in walls and walls[(x, z)] == h:
            for v in range(top + 1, y0 + h):
                k.put(c, x, v, z, gable(x, v, z) if callable(gable) else gable)
        elif inside is not None:
            for v in range(top + 1, y0 + h):
                k.put(c, x, v, z, inside, keep=False) if k.is_air(c, x, v, z) else None
    return {p: y0 + v[0] for p, v in best.items()}


def bank(c, g, q, seed, sand="minecraft:sand", sub="minecraft:sandstone", grass=.55, rise=1, grass_top="minecraft:grass_block"):
    """Margem orgânica. q(x, z) <= 1 é terra; perto de 1 vira praia ao nível da água g. Limpa o ar acima."""
    out = {}
    for x in range(c.sx):
        for z in range(c.sz):
            v = q(x, z) + (noise(seed, x, z, 7) - .5) * .35
            if v > 1:
                continue
            h = g + min(rise, int((1 - v) * 7))
            for y in range(max(0, g - 3 - int((1 - v) * 9)), h):
                k.put(c, x, y, z, sub)
            k.put(c, x, h, z, grass_top if 1 - v > (1 - grass) * .5 and h > g else sand)
            for y in range(h + 1, c.sy):
                k.put(c, x, y, z, AIR)
            out[(x, z)] = h
    return out


def yacht(L=14, B=5, color="blue", sail="furled", seed=1, trunk=True):
    """Veleiro com casco em bojo, cabine baixa, mastro, retranca e vela içada, ferrada ou ausente. Linha d'água em y=2."""
    s = canvas(B + 6, 20, L + 3)
    cx, wood = (B + 5) // 2, "minecraft:stripped_oak_wood"
    h = Hull(L, B, 3, rake=2, bow=8, stern=5, counter=1, bilge=.45, fine=.7, square=.6)
    hue = f"minecraft:{color}_concrete"
    skin(s, (0, 0, 0, s.sx - 1, 3, L - 1), h.pred(cx, 0, 1), lambda x, y, z: hue if y == 2 else "minecraft:red_terracotta" if y < 2 else "minecraft:white_concrete")
    for z in range(1, L + 1):
        for x in range(s.sx):
            w = h.half(z - 1, 3) - abs(x - cx)
            if w >= 1:
                k.put(s, x, 3, z, "minecraft:birch_planks" if z < L - 4 else AIR)
                if z >= L - 4:
                    k.put(s, x, 2, z, "minecraft:birch_planks")
            elif w >= 0:
                k.put(s, x, 3, z, "minecraft:white_concrete")
    k.fill(s, cx, 0, L // 2 - 1, cx, 0, L // 2 + 3, "minecraft:gray_concrete")
    if trunk:
        a, b_ = L // 2 - 1, L - 5
        k.fill(s, cx - 1, 4, a, cx + 1, 4, b_, "minecraft:white_concrete")
        for z in range(a + 1, b_, 2):
            for x in (cx - 1, cx + 1):
                k.put(s, x, 4, z, "minecraft:light_blue_stained_glass")
        k.fill(s, cx - 1, 5, a + 1, cx + 1, 5, b_, k.slab("minecraft:birch_slab"))
    m = L // 2 - 2
    k.fill(s, cx, 4, m, cx, 17, m, S("minecraft:stripped_birch_log", axis="y"))
    k.put(s, cx, 18, m, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    k.fill(s, cx, 7, m + 1, cx, 7, L - 2, S("minecraft:stripped_birch_log", axis="z"))
    if sail == "up":
        for y in range(8, 17):
            for z in range(m + 1, m + 1 + round((17 - y) * (L - 2 - m) / 9)):
                k.put(s, cx, y, z, "minecraft:white_wool" if y % 4 else f"minecraft:{color}_wool" if y == 12 else "minecraft:light_gray_wool")
    elif sail == "furled":
        k.fill(s, cx, 8, m + 1, cx, 8, L - 3, f"minecraft:{color}_wool")
    k.put(s, cx, 3, L - 1, S("minecraft:oak_fence"))
    k.fill(s, cx, 0, L + 1, cx, 2, L + 1, wood)
    return s


def hang(c, x, y, z, state, chain=True):
    """Pendura state em (x, y, z), com corrente até o primeiro bloco acima. Sem teto, não coloca nada."""
    for v in range(y + 1, c.sy):
        if not k.is_air(c, x, v, z):
            if chain:
                k.fill(c, x, y + 1, z, x, v - 1, z, S("minecraft:chain", axis="y", waterlogged=False))
                k.put(c, x, y, z, state)
            else:
                k.put(c, x, v - 1, z, state)
            return True
    return False



def rehang(c):
    """Prende por corrente toda lâmpada ou lanterna pendurada que ficou longe do teto."""
    for (x, y, z), v in list(c.blocks.items()):
        p = dict(v[1])
        if (p.get("hanging") == "true" or v[0].endswith("_lamp") and p.get("facing") == "down") and k.is_air(c, x, y + 1, z):
            hang(c, x, y, z, (v[0], p))


def prune(c, most=3, keep=("buoy", "sponge", "worm", "coral", "kelp")):
    """Remove migalhas soltas de até most blocos, trocando pelo meio em volta."""
    left = {p for p, v in c.blocks.items() if v[0] not in HOLLOW and v[0] != "minecraft:jigsaw"}
    while left:
        comp, i = [left.pop()], 0
        while i < len(comp):
            x, y, z = comp[i]
            i += 1
            for a in (-1, 0, 1):
                for d in (-1, 0, 1):
                    for e in (-1, 0, 1):
                        q = (x + a, y + d, z + e)
                        if q in left:
                            left.discard(q)
                            comp.append(q)
        if len(comp) <= most and not any(s in c.blocks[p][0] for p in comp for s in keep) and not any(c.blocks[p][2] for p in comp):
            for p in comp:
                near = [c.blocks.get((p[0] + a, p[1] + d, p[2] + e), ("",))[0] for a, d, e in N6]
                if WATER in near:
                    c.blocks[p] = (WATER, (), None)
                elif AIR in near:
                    c.blocks[p] = (AIR, (), None)
                else:
                    del c.blocks[p]


def eqf(c, x, y, z, block, facing=None):
    """eq() que só passa facing quando existe, põe as duas metades dos blocos altos e as nove partes do comedouro."""
    known = states().get(block) or {}
    kw = {"facing": facing} if "facing" in known and facing else {}
    if "part_x" in known:  # pegada 3x3 com centro em (x, z)
        for a in range(-1, 2):
            for e in range(-1, 2):
                old = k.get(c, x + a, y, z + e)
                if old != AIR and not k.is_air(c, x + a, y, z + e) and "leaves" not in old:
                    print(f"      comedouro cobre {old} em {(x + a, y, z + e)}")
                eq(c, x + a, y, z + e, block, part_x=a + 1, part_z=e + 1, **kw)
    elif known.get("half") and "upper" in known["half"]:
        eq(c, x, y, z, block, half="lower", **kw)
        eq(c, x, y + 1, z, block, half="upper", **kw)
    else:
        eq(c, x, y, z, block, **kw)


def ragged(c, g, seed, sides="nsew", deep=4, plants=2):
    """Desfaz a borda reta do terreno: apaga colunas de solo junto aos lados dados onde nada foi construído."""
    for x in range(c.sx):
        for z in range(c.sz):
            e = min([v for s, v in (("n", z), ("s", c.sz - 1 - z), ("w", x), ("e", c.sx - 1 - x)) if s in sides])
            if e > deep or e >= deep * noise(seed, x, z, 5) + noise(seed + 5, x, z, 2):
                continue
            col = [y for y in range(c.sy) if (x, y, z) in c.blocks and c.blocks[(x, y, z)][0] not in HOLLOW]
            if col and max(col) <= g + 1 + plants and not any(k.get(c, x, y, z) in ("minecraft:gravel", "minecraft:cobblestone") or "slab" in k.get(c, x, y, z) for y in col):
                for y in range(c.sy):
                    c.blocks.pop((x, y, z), None)
