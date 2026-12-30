"""Auxiliares da frente TERRA: tubos, coberturas, torres, relevo e mobiliário de posto. Sem slugs."""
import math
import random

from structures_p19.base import *
from structures_p12.interiors import Room, furnish, place_room_loot

SIX = {"up": (0, 1, 0), "down": (0, -1, 0), "north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0)}
RING8 = [(-1, 0, "north"), (-1, -1, "north"), (0, -1, "east"), (1, -1, "east"), (1, 0, "south"), (1, 1, "south"), (0, 1, "west"), (-1, 1, "west")]
BARREL = S("minecraft:barrel", facing="up", open=False)


def pick(rng, *pairs):
    """Sorteio com peso: pick(rng, ("bloco", 3), "outro")."""
    names = [p if isinstance(p, tuple) and isinstance(p[1], (int, float)) else (p, 1) for p in pairs]
    return rng.choices([n for n, _ in names], [w for _, w in names])[0]


def pipe(c, pts, block="create:fluid_pipe", ends=(), keep=False):
    """Tubulação ligada por uma polilinha ortogonal. ends liga as pontas em direções extras (início, fim)."""
    cells = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(abs(q - p) for p, q in zip(a, b))
        cells += [tuple(p + (q - p) * i // n for p, q in zip(a, b)) for i in range(1, n + 1)]
    known = states()[block if ":" in block else "minecraft:" + block]
    for i, (x, y, z) in enumerate(cells):
        near = {cells[j] for j in (i - 1, i + 1) if 0 <= j < len(cells)}
        props = {}
        if "up" in known:
            props = {d: (x + v[0], y + v[1], z + v[2]) in near for d, v in SIX.items()}
            if ends and i == 0 and ends[0]:
                props[ends[0]] = True
            if len(ends) > 1 and i == len(cells) - 1 and ends[1]:
                props[ends[1]] = True
        elif "axis" in known:
            q = cells[i + 1] if i + 1 < len(cells) else cells[i - 1]
            props = {"axis": "x" if q[0] != x else "y" if q[1] != y else "z"}
        k.put(c, x, y, z, st(block, **props), keep=keep)
    return cells


def tube(c, a, b, r, state, core=None, r2=None, cap=None):
    """Cilindro oblíquo de a até b. core preenche o miolo; r2 afina a ponta; cap fecha as bocas."""
    ax, ay, az = a
    dx, dy, dz = (q - p for p, q in zip(a, b))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    m = math.ceil(max(r, r2 or 0)) + 1
    lo = [math.floor(min(p, q)) - m for p, q in zip(a, b)]
    hi = [math.ceil(max(p, q)) + m for p, q in zip(a, b)]
    for x in range(lo[0], hi[0] + 1):
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                t = ((x - ax) * dx + (y - ay) * dy + (z - az) * dz) / (L * L)
                if not -.02 <= t <= 1.02:
                    continue
                d = math.sqrt((x - ax - dx * t) ** 2 + (y - ay - dy * t) ** 2 + (z - az - dz * t) ** 2)
                rr = r + ((r2 - r) * t if r2 is not None else 0)
                if d <= rr + .3:
                    mouth = cap and (t * L < .8 or (1 - t) * L < .8)
                    s = cap if mouth and d <= rr - .6 else state if d > rr - .7 or core is None else core
                    k.put(c, x, y, z, s)


def vessel(c, x, y, z, w, h, block="create:fluid_tank", window=True):
    """Tanque w × w × h de bloco conectável (Create, TFMG), vazio."""
    for dx in range(w):
        for dz in range(w):
            for dy in range(h):
                shape = "plain"
                if window and 0 < dy < h - 1:
                    shape = {(0, 0): "window_nw", (1, 0): "window_ne", (0, 1): "window_sw", (1, 1): "window_se"}[dx, dz] if w == 2 else \
                        "window" if w == 1 or w == 3 and 1 in (dx, dz) and dx != dz else "plain"
                k.put(c, x + dx, y + dy, z + dz, st(block, top=dy == h - 1, bottom=dy == 0, shape=shape))


def spiral(c, cx, cz, y1, y2, block, post, landing, wall=None, r=2.7, band=None):
    """Escada helicoidal 3 × 3. Oito degraus por volta; patamar a oeste em y1, y1 + 8, ..."""
    if wall:
        cylinder(c, cx, y1, y2 + 4, cz, r, wall, AIR, band)
    for y in range(y1, y2 + 3):
        k.put(c, cx, y, cz, post)
    for i in range(y2 - y1 + 1):
        dx, dz, f = RING8[i % 8]
        y = y1 + i
        k.put(c, cx + dx, y, cz + dz, landing if i % 8 == 0 else k.stair(block, f))
        k.protect(c, *[(cx + dx, y + v, cz + dz) for v in range(4)])


def vault(c, x1, z1, x2, z2, y, axis, skin, rise, rib=None, every=4, ends=None, missing=None, inside=AIR):
    """Abóbada de berço sobre o retângulo; axis é a direção da cumeeira. ends fecha os tímpanos."""
    a1, a2, b1, b2 = (x1, x2, z1, z2) if axis == "x" else (z1, z2, x1, x2)
    half = (b2 - b1) / 2
    mid = (b1 + b2) / 2
    for a in range(a1, a2 + 1):
        for b in range(b1, b2 + 1):
            u = (b - mid) / (half + .3)
            for v in range(rise + 1):
                q = math.sqrt(u * u + (v / (rise + .3)) ** 2)
                if q > 1:
                    continue
                qi = math.sqrt(((b - mid) / max(.5, half - .7)) ** 2 + (v / max(.5, rise - .7)) ** 2)
                x, z = (a, b) if axis == "x" else (b, a)
                if qi > 1:
                    if missing and missing(x, y + v, z):
                        k.put(c, x, y + v, z, AIR)
                    else:
                        k.put(c, x, y + v, z, rib if rib and (a - a1) % every == 0 else skin)
                elif ends and a in (a1, a2):
                    k.put(c, x, y + v, z, ends)
                elif inside is not None:
                    k.put(c, x, y + v, z, inside)


def shed(c, x1, z1, x2, z2, y, high, block, slab_block, run=2, wall=None):
    """Telhado de uma água subindo na direção high, meio bloco a cada run/2. wall fecha as empenas."""
    dx, dz = VEC[high]
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            i = (x - x1) if dx > 0 else (x2 - x) if dx < 0 else (z - z1) if dz > 0 else (z2 - z)
            half = i * 2 // run
            h = y + half // 2
            for v in range(y, h):
                edge = x in (x1 + 1, x2 - 1) or z in (z1 + 1, z2 - 1)
                inner = x1 < x < x2 and z1 < z < z2
                if inner:
                    k.put(c, x, v, z, wall if wall and edge else AIR)
            k.put(c, x, h, z, block if half % 2 else k.slab(slab_block))


def lattice(c, x, z, y1, y2, w, leg, brace, taper=0, every=4, top=None):
    """Torre treliçada quadrada de lado w; perde um bloco por lado a cada taper camadas."""
    for y in range(y1, y2 + 1):
        s = min((y - y1) // taper, (w - 2) // 2) if taper else 0
        a, b, e, f = x + s, z + s, x + w - 1 - s, z + w - 1 - s
        n = e - a
        for px, pz in {(a, b), (e, b), (a, f), (e, f)}:
            k.put(c, px, y, pz, leg)
        if n < 2:
            continue
        p = (y - y1) % (2 * n)
        d = p if p <= n else 2 * n - p
        for i in {d, n - d}:
            if 0 < i < n:
                for px, pz in ((a + i, b), (a + i, f), (a, b + i), (e, b + i)):
                    k.put(c, px, y, pz, brace, keep=True)
        if (y - y1) % every == every - 1:
            k.ring(c, a, y, b, e, f, brace)
            for px, pz in ((a, b), (e, b), (a, f), (e, f)):
                k.put(c, px, y, pz, leg)
    if top:
        k.fill(c, x + s, y2 + 1, z + s, x + w - 1 - s, y2 + 1, z + w - 1 - s, top)


def path(c, pts, width, rng, blocks, y, wear=.12):
    """Caminho de largura irregular na camada y, só sobre solo existente."""
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(bz - az)) * 2 or 1
        for i in range(n + 1):
            px, pz = ax + (bx - ax) * i / n, az + (bz - az) * i / n
            for x in range(round(px) - width, round(px) + width + 1):
                for z in range(round(pz) - width, round(pz) + width + 1):
                    d = math.hypot(x - px, z - pz)
                    if d <= width / 2 + .3 and k.get(c, x, y, z) in k.SOIL + ("minecraft:snow_block", "minecraft:gravel", "minecraft:stone") and rng.random() > wear:
                        k.put(c, x, y, z, rng.choice(blocks))


def rock(c, x, y, z, r, blocks, rng, h=None):
    """Matacão arredondado, enterrado até a metade."""
    h = h or r
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            for dy in range(-h, h + 1):
                if (dx / (r + .3)) ** 2 + (dz / (r + .3)) ** 2 + (dy / (h + .3)) ** 2 <= 1 - rng.random() * .25:
                    k.put(c, x + dx, y + dy, z + dz, rng.choice(blocks), keep=True)


def relief(c, g, hfn, skin, under, rock_block, seed=1, margin=5, air=True):
    """Relevo próprio: altura g + hfn(x, z), contorno irregular e corpo de rocha até a base."""
    tops = {}
    for x in range(c.sx):
        for z in range(c.sz):
            d = min(x, z, c.sx - 1 - x, c.sz - 1 - z)
            if d < margin and noise(seed, x, z, 5) * margin > d + .8:
                continue
            h = max(1, min(c.sy - 2, round(g + hfn(x, z))))
            tops[x, z] = h
            for y in range(max(0, min(g, h) - 2 - min(g, d)), h + 1):
                k.put(c, x, y, z, skin(x, h, z) if y == h else under if y >= h - 2 else rock_block)
            if air:
                for y in range(h + 1, c.sy if d >= margin else min(c.sy, h + 8 + d)):
                    k.put(c, x, y, z, AIR)
    return tops


def mast(c, x, y1, y2, z, block="minecraft:iron_bars", tip=True):
    k.fill(c, x, y1, z, x, y2, z, block)
    if tip:
        k.put(c, x, y2 + 1, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))


def room(c, x1, z1, x2, z2, y, h, kind, light=None, doors=(), seed=1, wood="birch", color="light_gray", loot=None, barrel=False):
    """Mobilia uma sala de interiors.py. Guardar o baú antes evita sala sem espaço."""
    r = Room(c, x1, z1, x2, z2, y, h, doors=list(doors), kind=kind, rng=random.Random(seed), wood=wood, color=color)
    if loot:
        place_room_loot(r, loot, barrel)
    furnish(r, light)
    return r


def opening(c, x, y, z, door, facing, hinge="left"):
    """Porta simples com os dois lados livres."""
    dx, dz = VEC[facing]
    for i in (-1, 1):
        k.fill(c, x + dx * i, y, z + dz * i, x + dx * i, y + 1, z + dz * i, AIR)
        k.protect(c, (x + dx * i, y, z + dz * i), (x + dx * i, y + 1, z + dz * i))
    k.door(c, x, y, z, door, facing, hinge)


def wide_door(c, x, y, z, door, facing, dx, dz):
    opening(c, x, y, z, door, facing, "left" if facing in ("north", "east") else "right")
    opening(c, x + dx, y, z + dz, door, facing, "right" if facing in ("north", "east") else "left")


def wash(c, rng, amount=.2, box=None, metal_amount=1.2):
    """Desgaste leve do tempo em manchas: material envelhecido, sem ruína nem buraco. Chapa enferruja em poucos focos."""
    x1, y1, z1, x2, y2, z2 = box or (0, 0, 0, c.sx - 1, c.sy - 1, c.sz - 1)
    prot = k.protected(c)
    for p, (name, _, nbt) in list(c.blocks.items()):
        if name not in k.DECAY or nbt or p in prot or not (x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2):
            continue
        stain = noise(77, p[0] + p[1] * .7, p[2] - p[1] * .4, 4)
        metal = "sheetmetal" in name or "iron_block" in name
        if stain > (.8 if metal else .55) and rng.random() < amount * (metal_amount if metal else 2):
            c.blocks[p] = (rng.choices([a for a, _ in k.DECAY[name]], [b for _, b in k.DECAY[name]])[0], (), None)


def strata(c, y, state="minecraft:stone", old=("minecraft:dirt",), seed=4, alt=None):
    """Troca a terra funda por rocha, com limite ondulado, para o corpo casar com o subsolo."""
    for p, (name, _, nbt) in list(c.blocks.items()):
        if name in old and p[1] <= y - noise(seed, p[0], p[2], 6) * 2:
            c.blocks[p] = (alt if alt and noise(seed + 3, p[0] + p[1], p[2], 3) > .7 else state, (), nbt)


def hollow(c, y, keep=("minecraft:grass_block",)):
    """Remove a massa de solo abaixo de y: ali fica o subsolo do próprio mundo."""
    for p in [p for p, v in c.blocks.items() if p[1] < y]:
        del c.blocks[p]


def shell(c, x1, y1, z1, x2, y2, z2, wall, floor=None, ceil=None):
    """Sala escavada: casca com piso em y1 e teto em y2, ar por dentro."""
    k.fill(c, x1, y1, z1, x2, y2, z2, wall)
    k.fill(c, x1 + 1, y1 + 1, z1 + 1, x2 - 1, y2 - 1, z2 - 1, AIR)
    if floor:
        k.fill(c, x1 + 1, y1, z1 + 1, x2 - 1, y1, z2 - 1, floor)
    if ceil:
        k.fill(c, x1 + 1, y2, z1 + 1, x2 - 1, y2, z2 - 1, ceil)


def socket(c, x, y, z, side, target="minecraft:empty", name="minecraft:empty", pool=EMPTY):
    """Encaixe horizontal na borda. Pai: target e pool. Filho: name."""
    place_jigsaw(c, x, y, z, side + "_up", name, target, pool)


def sawtooth(c, x1, z1, x2, z2, y, tooth, rise, skin, slab_block, glass, wall):
    """Cobertura em dentes ao longo de X: rampa que sobe e face envidraçada vertical a leste."""
    for x in range(x1, x2 + 1):
        i = (x - x1) % tooth
        last = i == tooth - 1 or x == x2
        half = round((i + 1) * rise * 2 / tooth)
        h = y + half // 2
        for z in range(z1, z2 + 1):
            edge = z in (z1, z2)
            for v in range(y, h):
                k.put(c, x, v, z, wall if edge else glass if last else AIR)
            k.put(c, x, h, z, skin if half % 2 or last else k.slab(slab_block))


def tank_round(c, cx, y, cz, r, h, wall, band, cap, rail="minecraft:iron_bars", ladder_side="south"):
    """Tanque vertical com anéis de reforço, teto cônico, guarda-corpo e escada de marinheiro."""
    for v in range(h):
        disc(c, cx, y + v, cz, r - 1, AIR if v else wall)
        disc(c, cx, y + v, cz, r, band if v in (0, h - 1) or v % 4 == 3 else wall, r - .65)
    disc(c, cx, y + h, cz, r, cap)
    disc(c, cx, y + h + 1, cz, r * .45, cap)
    disc(c, cx, y + h + 1, cz, r, rail, r - .7, keep=True)
    dx, dz = VEC[ladder_side]
    for v in range(h + 1):
        k.put(c, cx + dx * (r + 1), y + v, cz + dz * (r + 1), S("minecraft:ladder", facing=ladder_side, waterlogged=False))
    k.put(c, cx + dx * r, y + h + 1, cz + dz * r, AIR)


def rail(c, x1, x2, y, z, axis="x", tie="create:track"):
    """Via do Create reta sobre lastro na camada y - 1."""
    for a in range(x1, x2 + 1):
        x, zz = (a, z) if axis == "x" else (z, a)
        k.put(c, x, y, zz, st(tie, shape=axis + "o", turn=False))


def tank_wagon(c, x, y, z, L, body, band, axis="x"):
    """Vagão-tanque de L blocos sobre truques, y é a camada logo acima do trilho."""
    def P(a, v, b, s):
        k.put(c, *((x + a, y + v, z + b) if axis == "x" else (x + b, y + v, z + a)), s)
    for a in range(L):
        for b in (-1, 0, 1):
            P(a, 1, b, "immersiveengineering:sheetmetal_steel" if b else "create:railway_casing")
        for v in range(2, 5):
            for b in (-1, 0, 1):
                P(a, v, b, band if a in (1, L - 2) else body)
        P(a, 5, 0, k.slab("minecraft:polished_deepslate_slab") if a not in (L // 2, L // 2 - 1) else band)
    for a in (2, L - 3):
        P(a, 0, 0, st("railways:doubleaxle_bogey", axis=axis))
    for a in (0, L - 1):
        P(a, 2, 1, "minecraft:iron_bars"), P(a, 2, -1, "minecraft:iron_bars"), P(a, 3, 1, AIR), P(a, 3, -1, AIR), P(a, 4, 1, AIR), P(a, 4, -1, AIR), P(a, 4, 0, AIR), P(a, 5, 0, AIR)


def shipping(c, x, y, z, axis, color, h=2):
    """Contêiner 2 × h × 6 do Create Deco, fechado."""
    for a in range(6):
        for b in range(2):
            for v in range(h):
                k.put(c, x + (a if axis == "x" else b), y + v, z + (b if axis == "x" else a), st(f"createdeco:{color}_shipping_container", axis=axis, large=False))


def person_door(c, x, y, z, door, facing):
    """Porta com verga limpa em parede de uma camada."""
    opening(c, x, y, z, door, facing)


def tidy(c, limit=60):
    """Remove torrões de terreno e plantas que ficaram soltos do corpo principal."""
    live = {p for p, v in c.blocks.items() if v[0] != AIR}
    while live:
        seen, todo = {next(iter(live))}, []
        todo += seen
        while todo:
            x, y, z = todo.pop()
            for dx, dy, dz in SIX.values():
                q = (x + dx, y + dy, z + dz)
                if q in live and q not in seen:
                    seen.add(q)
                    todo.append(q)
        live -= seen
        if len(seen) <= limit and any(c.blocks[p][0] in k.SOIL or c.blocks[p][0] in ("minecraft:stone", "minecraft:gravel", "minecraft:snow_block", "minecraft:end_stone") or "glass" in c.blocks[p][0] for p in seen):
            for p in seen:
                del c.blocks[p]


def seal(c, block, y1, y2):
    """Fecha frestas de sala enterrada: todo vizinho vazio de uma célula de ar, dentro do modelo, vira parede."""
    for (x, y, z), v in list(c.blocks.items()):
        if v[0] == AIR and y1 <= y <= y2:
            for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if q not in c.blocks and 0 <= q[0] < c.sx and 0 <= q[1] < c.sy and 0 <= q[2] < c.sz:
                    k.put(c, *q, block)
