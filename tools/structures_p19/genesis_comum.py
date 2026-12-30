"""Auxiliares da linha Genesis da fase 19: savana, sapê cônico, linha de genética atual e marcadores."""
from __future__ import annotations

from structures_p19.mar_comum import *
from structures_p12 import genesis as gn
from structures_p12.genesis import (GLASS, GLASS_BLOCK, GTILES, LOG, ORANGE, PLANK, PLANK_SLAB, PLANK_STAIRS, RBRICK, RSTONE,
                                    RSTONE_SLAB, RTILES, STEEL_BARS, STEEL_BLOCK, STEEL_SLAB, STEEL_STAIRS, TEAL, THATCH,
                                    THATCH_BLOCK, THATCH_CAP, TIMBER, OPS, PARK_LAB, PAVILION, SHED, VET, connect_extra,
                                    gable_low, hip_low, hip_roof, jeep, placard, spiral_tower)

JR = "jurassicreborn:"
CORR = JR + "corrugated_steel"
POST = S(TIMBER, axis="y")
CEIL = S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False)
SAVANNA = ["minecraft:savanna", "minecraft:savanna_plateau", "biomesoplenty:lush_savanna", "regions_unexplored:baobab_savanna",
           "bloomingnature:baobab_savanna"]
BARREL = S("minecraft:barrel", facing="up", open=False)
# Ordem do processo atual do Jurassic Reborn 1.4.2 (os blocos dna_extractor, dna_sequencer e afins são kits arquivados).
GENE_LINE = ["fossil_cleaner", "fossil_grinder", "dna_digitizer", "dna_assembler", "dna_processor", "dna_storage",
             "egg_processor", "incubator"]


def eqf(c, x, y, z, block, facing=None):
    """eq() que só passa facing quando o bloco tem a propriedade."""
    has = "facing" in (states().get(block) or {})
    eq(c, x, y, z, block, **({"facing": facing} if has and facing else {}))


def done(c, slug=None):
    k.finish(c)
    connect_extra(c)
    c.finished = True
    return c


def flat(block, kind="bottom"):
    return k.slab(block, kind)


def cone(c, cx, y, cz, r, body=THATCH_BLOCK, cap=THATCH_CAP, step=1.0, tip=None):
    """Cobertura cônica: anéis cheios e meia laje no beiral, vazia por dentro. Devolve a altura final."""
    v, rr = y, float(r)
    while rr > .8:
        disc(c, cx, v, cz, rr, flat(cap), rr - 1.0)
        disc(c, cx, v, cz, rr - 1, body, rr - 1 - max(1.2, step + .4))
        rr -= step
        v += 1
    k.put(c, cx, v, cz, body)
    k.put(c, cx, v + 1, cz, tip or "minecraft:lightning_rod")
    return v


def hip(c, x1, z1, x2, z2, wall_top, over=2, roof=THATCH, cap=THATCH_CAP, max_k=99, top=None):
    """Quatro águas sobre paredes x1..z2 cuja última fiada é wall_top. Só põe a casca: não abre nem apaga o interior."""
    x1, z1, x2, z2, y, i = x1 - over, z1 - over, x2 + over, z2 + over, wall_top + 1 - over, 0
    while x1 + i <= x2 - i and z1 + i <= z2 - i:
        a1, b1, a2, b2, v = x1 + i, z1 + i, x2 - i, z2 - i, y + i
        if a2 - a1 < 1 or b2 - b1 < 1 or i >= max_k:
            k.fill(c, a1, v, b1, a2, v, b2, top or flat(cap))
            break
        for x in range(a1, a2 + 1):
            k.put(c, x, v, b1, k.stair(roof, "south", shape="outer_left" if x == a1 else "outer_right" if x == a2 else "straight"))
            k.put(c, x, v, b2, k.stair(roof, "north", shape="outer_right" if x == a1 else "outer_left" if x == a2 else "straight"))
        for z in range(b1 + 1, b2):
            k.put(c, a1, v, z, k.stair(roof, "east"))
            k.put(c, a2, v, z, k.stair(roof, "west"))
        i += 1
    return y + i


def acacia(c, x, y, z, rng, h=None):
    """Acácia de copa plana com tronco bifurcado."""
    h = h or rng.randint(5, 7)
    log = S("minecraft:acacia_log", axis="y")
    k.fill(c, x, y, z, x, y + h - 3, z, log)
    d = rng.choice(H4)
    for (dx, dz), r, up in ((VEC[d], 3, 3), (VEC[OPP[d]], 2, 1)):
        px, pz, v = x, z, y + h - 3
        for i in range(up):
            px, pz, v = px + dx, pz + dz, v + 1
            k.put(c, px, v, pz, log)
            k.put(c, px, v - 1, pz, log, keep=True)
        for dy, q in ((0, r + .6), (1, r - .6)):
            for a in range(-r - 1, r + 2):
                for b_ in range(-r - 1, r + 2):
                    if math.hypot(a, b_) <= q + rng.random() * .5:
                        k.put(c, px + a, v + 1 + dy, pz + b_, k.leaves("minecraft:acacia_leaves"), keep=True)


def boulder(c, x, g, z, r, rng, mix=("minecraft:granite", "minecraft:granite", "minecraft:terracotta", "minecraft:coarse_dirt")):
    """Afloramento de rocha arredondada, enterrado no chão."""
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            for dy in range(0, r + 1):
                if math.sqrt(dx * dx + dz * dz * 1.3 + (dy * 1.35) ** 2) <= r + .3 * rng.random():
                    k.put(c, x + dx, g + dy, z + dz, rng.choice(mix[:3]))


def grasses(c, g, rng, density=.4, kinds=("minecraft:short_grass", "minecraft:short_grass", "minecraft:dead_bush"), tall="minecraft:tall_grass", box=None):
    """Capim nas células de solo a céu aberto."""
    x1, z1, x2, z2 = box or (0, 0, c.sx - 1, c.sz - 1)
    prot = k.protected(c)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if k.get(c, x, g, z) not in gn.SOILS or not k.is_air(c, x, g + 1, z) or (x, g + 1, z) in prot or rng.random() > density:
                continue
            if tall and rng.random() < .22 and k.is_air(c, x, g + 2, z):
                k.put(c, x, g + 1, z, S(tall, half="lower"))
                k.put(c, x, g + 2, z, S(tall, half="upper"))
            elif k.get(c, x, g, z) in ("minecraft:grass_block", "minecraft:moss_block", "minecraft:dirt"):
                k.put(c, x, g + 1, z, rng.choice(kinds[:2]))
            else:
                k.put(c, x, g + 1, z, kinds[-1])


def pond(c, cx, cz, rx, rz, g, seed, depth=2, shore="minecraft:mud", bed="minecraft:clay"):
    """Bebedouro irregular com margem de lama. Água no nível g. Devolve as colunas de água."""
    out = set()
    for x in range(cx - rx - 3, cx + rx + 4):
        for z in range(cz - rz - 3, cz + rz + 4):
            if not k.inb(c, x, g, z):
                continue
            q = math.hypot((x - cx) / rx, (z - cz) / rz) + (noise(seed, x, z, 5) - .5) * .55
            if q <= 1:
                deep = min(depth, 1 + int((1 - q) * 3.2))
                for y in range(g - deep, g):
                    k.put(c, x, y, z, bed)
                for y in range(g - deep + 1, g + 1):
                    k.put(c, x, y, z, WATER)
                k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
                out.add((x, z))
            elif q < 1.28 and k.get(c, x, g, z) in gn.SOILS:
                k.put(c, x, g, z, shore if q < 1.14 else "minecraft:coarse_dirt")
    return out


def track(c, pts, g, w=2, mix=("minecraft:packed_mud", "minecraft:coarse_dirt", "minecraft:dirt_path", "minecraft:gravel"), seed=4):
    """Pista de terra de traçado livre por pontos (x, z)."""
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(bz - az), 1)
        for i in range(n + 1):
            px, pz = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            for dx in range(-w, w + 1):
                for dz in range(-w, w + 1):
                    x, z = round(px) + dx, round(pz) + dz
                    if math.hypot(dx, dz) <= w + .3 and k.get(c, x, g, z) in gn.SOILS:
                        k.put(c, x, g, z, mix[int(noise(seed, x, z, 2.5) * len(mix) * .999)])
                        k.fill(c, x, g + 1, z, x, g + 3, z, AIR)
                        k.protect(c, (x, g + 1, z))


def marker(c, x, y, z, color="magenta"):
    """Marcador de montagem manual: o jogador troca pelo bloco indicado no manual."""
    k.put(c, x, y, z, f"minecraft:{color}_wool")


def gene_bench(c, cells, y, facing, names=GENE_LINE, base="minecraft:smooth_quartz"):
    """Máquinas da linha atual na ordem do processo, sobre a célula dada, com placa de luz por cima."""
    for (x, z), n in zip(cells, names):
        eqf(c, x, y, z, JR + n, facing)


def paving(c, x1, z1, x2, z2, g, a=GTILES, b_=RTILES, n=7):
    """Piso com juntas escuras e base de terra. Limpa a vegetação por cima."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if k.inb(c, x, g, z):
                k.put(c, x, g, z, b_ if (x - x1) % n == 0 or (z - z1) % n == 0 else a)
                k.fill(c, x, g + 1, z, x, g + 3, z, AIR)


def roundrect(cx, cz, hx, hz, r):
    """pred(x, z) de retângulo com cantos em arco."""
    def f(x, z):
        return math.hypot(max(abs(x - cx) - (hx - r), 0), max(abs(z - cz) - (hz - r), 0)) <= r + .35
    return f


def outline(c, f):
    """Borda de uma planta f(x, z), ordenada em volta do centro, com o vizinho externo de cada célula."""
    cells = [(x, z) for x in range(c.sx) for z in range(c.sz) if f(x, z)]
    edge = [p for p in cells if not all(f(p[0] + a, p[1] + b_) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    mx, mz = sum(p[0] for p in cells) / len(cells), sum(p[1] for p in cells) / len(cells)
    return cells, sorted(edge, key=lambda p: math.atan2(p[1] - mz, p[0] - mx)), (mx, mz)


def aquarium(c, cx, cz, r, y1, y2, rng, base="minecraft:prismarine", rim=TEAL, live=True, glass=GLASS_BLOCK):
    """Tanque cilíndrico de vidro com fundo de areia, coral e plantas. Água de y1+1 a y2-1; tampa aberta."""
    disc(c, cx, y1, cz, r, base)
    for y in range(y1 + 1, y2 + 1):
        disc(c, cx, y, cz, r - 1, WATER if y < y2 else AIR)
        disc(c, cx, y, cz, r, glass, r - .65)
    disc(c, cx, y2, cz, r, rim, r - .65)
    disc(c, cx, y1 + 1, cz, r - 1, "minecraft:sand")
    n = math.ceil(r)
    for dx in range(-n, n + 1):
        for dz in range(-n, n + 1):
            if math.hypot(dx, dz) <= r - .7 and rng.random() < .55:
                x, z = cx + dx, cz + dz
                if k.get(c, x, y1 + 1, z) != "minecraft:sand":
                    continue
                if rng.random() < .4:
                    k.put(c, x, y1 + 2, z, rng.choice(["minecraft:tube_coral_block", "minecraft:brain_coral_block", "minecraft:fire_coral_block"] if live
                                                      else ["minecraft:dead_tube_coral_block", "minecraft:dead_brain_coral_block"]))
                else:
                    k.put(c, x, y1 + 2, z, "minecraft:seagrass")


def jrfence(c, x1, z1, x2, z2, y, h, tier="high", every=4, gaps=()):
    """Cerca elétrica real do Jurassic Reborn: base contínua em y, polos empilhados e fios na mesma altura dos polos."""
    along = z1 == z2
    n = x2 - x1 if along else z2 - z1
    a, b_ = ("west", "east") if along else ("north", "south")
    name = f"{JR}{tier}_security_fence_"
    for i in range(n + 1):
        x, z = (x1 + i, z1) if along else (x1, z1 + i)
        if (x, z) in gaps:
            continue
        lo, hi = i > 0, i < n
        pole = i % every == 0 or i == n
        side = {d: False for d in H4}
        side[a], side[b_] = lo, hi
        k.put(c, x, y, z, st(name + "base", pole=pole, **side))
        for v in range(y + 1, y + 1 + h):
            k.put(c, x, v, z, st(name + "pole", active=False, **side) if pole else st(name + "wire", up="down", **side))


def panel_wall(c, x1, z1, x2, z2, y, h, wall, base=RSTONE, top=None, post=POST, every=5, glass=None, win=(2, 3), relief=1):
    """Fachadas de um retângulo com sapata, montantes salientes, viga de topo e janelas entre montantes."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x not in (x1, x2) and z not in (z1, z2):
                continue
            along = z in (z1, z2)
            i, n = (x - x1, x2 - x1) if along else (z - z1, z2 - z1)
            p = i % every == 0 or i == n
            k.put(c, x, y, z, base)
            k.fill(c, x, y + 1, z, x, y + h - 1, z, post if p else wall)
            if top:
                k.put(c, x, y + h - 1, z, post if p else top)
            if p and relief:
                ox, oz = (0, -1 if z == z1 else 1) if along else (-1 if x == x1 else 1, 0)
                k.fill(c, x + ox, y - 1, z + oz, x + ox, y + h - 1, z + oz, post)
            elif glass and 1 < i % every < every - 0 and i < n - 1:
                for v in win:
                    k.put(c, x, y + v, z, glass)


def spiral(c, x, z, y1, y2, rng, **kw):
    """spiral_tower com a terceira casa do topo aberta, para sobrar altura livre no último giro."""
    n = spiral_tower(c, x, z, y1, y2, rng, **kw)
    dx, dz = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))[(n - 3) % 8]
    k.fill(c, x + dx, y2, z + dz, x + dx, y2 + 2, z + dz, AIR)
    return n
