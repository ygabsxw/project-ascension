#!/usr/bin/env python3
"""Fase 12 — família Urbano: bairro residencial, hospital, shopping, metrô, aldeia medieval e vila operária.

Cada construtor conta uma história em sua docstring e a materializa em pelo menos três pontos.
Auxiliares locais (casas com telhado de duas águas, ruas, escadas retas, divisão de cômodos)
ficam neste módulo para não alterar o kit compartilhado durante o trabalho em paralelo.
"""
from __future__ import annotations

import random

from nbt_lib import StructureCanvas
from .common import RURAL_TEMPERATE_BIOMES, URBAN_FLAT_BIOMES
from .common import (clear_above, cylinder, foundation, framed_shell, gable_roof, ladder_column, place_jigsaw,
                     place_safe_loot, ribbon_windows, streetlamp)
from .kit import (AIR, CW, CCW, H4, OPP, VEC, S, as_state, bench, car, crate_stack, door, fill, finish, get, hedge,
                  hvac, is_air, lantern, leaves, loot, overgrow_ground, pipe_run, plant, protect, protected, put, ring,
                  scatter_plants, shrub, slab, stair, street_lamp, tank, trapdoor, tree, truck, walls, water_tank,
                  weather, Building, HOSPITAL_WHITE, MODERN_OFFICE, BRICK_TOWNHOUSE, INDUSTRIAL_STEEL, CIVIC_STONE,
                  FLOWERS_TEMPERATE, CEILING_LIGHT_MODERN)
from .interiors import Room, corridor_dressing, furnish, place_room_loot, plan_corridor, ceiling_lights, rug, run

# =============================================================================
# Auxiliares locais
# =============================================================================

FOREST_HAMLET_BIOMES = [b for b in RURAL_TEMPERATE_BIOMES if b != "minecraft:plains"]


def _canvas(sx, sy, sz, g, top="minecraft:grass_block", sub="minecraft:dirt", deep="minecraft:stone"):
    """Terreno com chão na camada g e ar explícito acima (corta morros e árvores dentro da caixa)."""
    c = StructureCanvas(sx, sy, sz)
    if g >= 2:
        fill(c, 0, 0, 0, sx - 1, g - 2, sz - 1, deep)
    if g >= 1:
        fill(c, 0, g - 1, 0, sx - 1, g - 1, sz - 1, sub)
    fill(c, 0, g, 0, sx - 1, g, sz - 1, top)
    fill(c, 0, g + 1, 0, sx - 1, sy - 1, sz - 1, AIR)
    return c


def _win(c, x, y, z, h, kind, axis):
    """Janela de h blocos. kind: id mcwwindows *_window ou 'pane:<bloco>'. axis 'x' = parede ao longo de X."""
    if kind.startswith("pane:"):
        for dy in range(h):
            put(c, x, y + dy, z, S(kind[5:]))
        return
    facing = "north" if axis == "x" else "east"
    parts = {1: ["base"], 2: ["bottom", "top"], 3: ["bottom", "middle", "top"]}.get(h, ["bottom"] + ["middle"] * (h - 2) + ["top"])
    for dy, part in enumerate(parts):
        put(c, x, y + dy, z, S(kind, facing=facing, part=part, waterlogged=False))


def _stairs(c, x, z, d, y, n, block, under=None, width=1, side=None):
    """Lance reto de n degraus subindo para d a partir dos pés em y; limpa 3 de altura livre.
    width>1 alarga para o lado `side`. Retorna as células (x, z) ocupadas."""
    dx, dz = VEC[d]
    sx_, sz_ = VEC[side] if side else (0, 0)
    cells = []
    for w in range(width):
        for k in range(n):
            px, pz = x + dx * k + sx_ * w, z + dz * k + sz_ * w
            put(c, px, y + k, pz, stair(block, d))
            for yy in range(y + k + 1, y + k + 4):
                put(c, px, yy, pz, AIR)
            if under:
                for yy in range(y, y + k):
                    put(c, px, yy, pz, under)
            protect(c, (px, y + k, pz), (px, y + k + 1, pz), (px, y + k + 2, pz))
            cells.append((px, pz))
    return cells


def _ladder(c, x, z, y1, y2, facing):
    for y in range(y1, y2 + 1):
        put(c, x, y, z, S("minecraft:ladder", facing=facing, waterlogged=False))
        protect(c, (x, y, z))


def _room(c, rng, x1, z1, x2, z2, y, kind, doors, h=3, wood="oak", color="light_gray", used=(), light=None):
    r = Room(c, min(x1, x2), min(z1, z2), max(x1, x2), max(z1, z2), y, h, doors=list(doors), kind=kind,
             rng=random.Random(rng.random()), wood=wood, color=color)
    r.used |= set(used)
    furnish(r, light)
    return r


def _wall_with_door(c, x1, z1, x2, z2, y, h, wall, door_cells, door_block, facing):
    """Divisória de x1..x2 / z1..z2 (uma linha) com portas nas células indicadas."""
    prot = protected(c)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for yy in range(y, y + h):
                if (x, yy, z) not in prot:
                    put(c, x, yy, z, wall)
    for (dx_, dz_) in door_cells:
        if door_block:
            door(c, dx_, y, dz_, door_block, facing)
        else:
            put(c, dx_, y, dz_, AIR)
            put(c, dx_, y + 1, dz_, AIR)
            protect(c, (dx_, y, dz_), (dx_, y + 1, dz_))


def _gable(c, x1, z1, x2, z2, y0, base, axis="x", ov=1, gable=None, ridge=None, keep_out=None):
    """Telhado de duas águas mcwroofs sobre a planta externa x1..x2/z1..z2.
    y0 = camada do beiral (topo das paredes). axis = direção da cumeeira."""
    piece = lambda f: S(base + "_roof", facing=f, half="bottom", shape="straight", waterlogged=False)  # noqa: E731
    if axis == "x":
        a0, b0 = z1 - ov, z2 + ov
        k = 0
        while a0 + k <= b0 - k:
            y, a, b = y0 + k, a0 + k, b0 - k
            for x in range(x1 - ov, x2 + ov + 1):
                if a == b:
                    put(c, x, y, a, ridge or slab("minecraft:spruce_slab"))
                else:
                    put(c, x, y, a, piece("south"))
                    put(c, x, y, b, piece("north"))
            if k > 0 and gable:
                for gx in (x1, x2):
                    for z in range(max(a + 1, z1), min(b - 1, z2) + 1):
                        put(c, gx, y, z, gable)
            k += 1
        return y0 + k - 1
    a0, b0 = x1 - ov, x2 + ov
    k = 0
    while a0 + k <= b0 - k:
        y, a, b = y0 + k, a0 + k, b0 - k
        for z in range(z1 - ov, z2 + ov + 1):
            if a == b:
                put(c, a, y, z, ridge or slab("minecraft:spruce_slab"))
            else:
                put(c, a, y, z, piece("east"))
                put(c, b, y, z, piece("west"))
        if k > 0 and gable:
            for gz in (z1, z2):
                for x in range(max(a + 1, x1), min(b - 1, x2) + 1):
                    put(c, x, y, gz, gable)
        k += 1
    return y0 + k - 1


def _hip_flat(c, x1, z1, x2, z2, y, base, ov=1):
    """Beiral de mansarda simples: uma volta de peças de telhado e laje no meio (telhado baixo)."""
    piece = lambda f, sh="straight": S(base + "_roof", facing=f, half="bottom", shape=sh, waterlogged=False)  # noqa: E731
    xa, za, xb, zb = x1 - ov, z1 - ov, x2 + ov, z2 + ov
    for x in range(xa + 1, xb):
        put(c, x, y, za, piece("south"))
        put(c, x, y, zb, piece("north"))
    for z in range(za + 1, zb):
        put(c, xa, y, z, piece("east"))
        put(c, xb, y, z, piece("west"))
    put(c, xa, y, za, piece("south", "outer_left"))
    put(c, xb, y, za, piece("south", "outer_right"))
    put(c, xa, y, zb, piece("north", "outer_right"))
    put(c, xb, y, zb, piece("north", "outer_left"))


def _chimney(c, x, z, y1, y2, block="minecraft:bricks", cap="minecraft:brick_wall"):
    fill(c, x, y1, z, x, y2, z, block)
    put(c, x, y2 + 1, z, cap)


def _dormer(c, xc, zw, side, top, base, wall, window, ridge=None):
    """Água-furtada de 3 de largura saindo de um telhado de cumeeira em X. zw = plano da parede do lado `side`
    (south/north); top = camada do beiral. Janela de 2 blocos no meio."""
    inward = -1 if side == "south" else 1
    piece = lambda f: S(base + "_roof", facing=f, half="bottom", shape="straight", waterlogged=False)  # noqa: E731
    for k in range(0, 4):
        z = zw + inward * k
        for y in range(top + 1, top + 4):
            put(c, xc, y, z, AIR)
        for x in (xc - 1, xc + 1):
            fill(c, x, top + 1, z, x, top + 2, z, wall)
    for k in range(-1, 5):
        z = zw + inward * k
        put(c, xc - 2, top + 2, z, piece("east"))
        put(c, xc + 2, top + 2, z, piece("west"))
        put(c, xc - 1, top + 3, z, piece("east"))
        put(c, xc + 1, top + 3, z, piece("west"))
        put(c, xc, top + 4, z, ridge or slab("minecraft:spruce_slab"))
    put(c, xc, top + 3, zw, wall)
    _win(c, xc, top + 1, zw, 2, window, "x")
    put(c, xc, top, zw + (1 if side == "south" else -1), stair("minecraft:stone_brick_stairs", OPP[side], "top"), keep=True)


def _road(c, x1, z1, x2, z2, g, axis="x", rng=None, lines=True, asphalt="minecraft:gray_concrete"):
    """Pista de asfalto com faixa central tracejada e remendos."""
    rng = rng or random.Random(1)
    fill(c, x1, g, z1, x2, g, z2, asphalt)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            r = rng.random()
            if r < 0.06:
                put(c, x, g, z, "minecraft:andesite")
            elif r < 0.09:
                put(c, x, g, z, "minecraft:cobbled_deepslate")
    if lines:
        if axis == "x":
            zm = (z1 + z2) // 2
            for x in range(x1, x2 + 1):
                if x % 4 < 2:
                    put(c, x, g, zm, "minecraft:yellow_concrete")
        else:
            xm = (x1 + x2) // 2
            for z in range(z1, z2 + 1):
                if z % 4 < 2:
                    put(c, xm, g, z, "minecraft:yellow_concrete")


def _pave(c, x1, z1, x2, z2, y, block, rng=None, crack=None, p=0.12):
    rng = rng or random.Random(2)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            put(c, x, y, z, crack if crack and rng.random() < p else block)


def _fence_line(c, x1, z1, x2, z2, y, state, gaps=()):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x, z) not in gaps:
                put(c, x, y, z, state)


def _sandbags(c, x1, z1, x2, z2, y, h=2, gaps=()):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x, z) in gaps:
                continue
            for k in range(h):
                put(c, x, y + k, z, S("supplementaries:sack", open=False))


def _puddle(c, cx, cz, r, g, rng, block="minecraft:water", border=None):
    """Poça rasa rebaixada no chão (água na camada g)."""
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if dx * dx + dz * dz <= r * r + rng.random() * 1.5:
                x, z = cx + dx, cz + dz
                if 0 <= x < c.sx and 0 <= z < c.sz and is_air(c, x, g + 1, z):
                    put(c, x, g, z, block)
                    put(c, x, g - 1, z, border or "minecraft:mud")


def _clear_box(c, x1, y1, z1, x2, y2, z2):
    fill(c, x1, y1, z1, x2, y2, z2, AIR)


def _tilt(c, x, y, z, state):
    """Coloca um objeto 'tombado' só se a célula estiver livre (não bloqueia corredores marcados)."""
    if is_air(c, x, y, z) and (x, y, z) not in protected(c):
        put(c, x, y, z, state)


def _spill(c, rng, x1, z1, x2, z2, y, items, n):
    """Espalha detritos baixos (tapetes, livros, papéis) em células livres do piso."""
    for _ in range(n):
        x, z = rng.randint(min(x1, x2), max(x1, x2)), rng.randint(min(z1, z2), max(z1, z2))
        if is_air(c, x, y, z) and not is_air(c, x, y - 1, z) and (x, y, z) not in protected(c):
            put(c, x, y, z, rng.choice(items))


DEBRIS_HOME = ["minecraft:white_carpet", "minecraft:light_gray_carpet", "minecraft:moss_carpet",
               S("cluttered:book_open", facing="north", waterlogged=False), "supplementaries:book_pile",
               S("minecraft:candle", candles="1", lit=False, waterlogged=False)]


def _suv(c, x, g, z, facing, color, rng):
    """Carro abandonado (kit.car) com pneus murchos de laje."""
    car(c, x, g, z, facing, color, rng, wrecked=True)


class House:
    """Casa com planta externa x1..x2 / z1..z2, piso térreo na camada `base`, paredes de alvenaria
    e janelas recuadas mcwwindows. Andares com fh camadas (laje em base + i*fh)."""

    def __init__(self, c, rng, x1, z1, x2, z2, base, floors, m: dict, fh=4, ground=None):
        self.c, self.rng, self.m = c, rng, m
        self.x1, self.z1, self.x2, self.z2 = x1, z1, x2, z2
        self.base, self.floors, self.fh = base, floors, fh
        self.top = base + floors * fh
        self.ground = base - 1 if ground is None else ground
        self.ix1, self.iz1, self.ix2, self.iz2 = x1 + 1, z1 + 1, x2 - 1, z2 - 1
        self.doors = set()

    def fy(self, i):
        return self.base + i * self.fh

    def feet(self, i):
        return self.base + i * self.fh + 1

    def shell(self, deck=True):
        c, m = self.c, self.m
        fill(c, self.x1, self.ground, self.z1, self.x2, self.base, self.z2, m["plinth"])
        fill(c, self.ix1, self.base, self.iz1, self.ix2, self.base, self.iz2, m["floor"])
        fill(c, self.ix1, self.base + 1, self.iz1, self.ix2, self.top - 1, self.iz2, AIR)
        for i in range(self.floors):
            wall = m["wall"] if i == 0 else m.get("upper", m["wall"])
            for y in range(self.fy(i) + 1, self.fy(i + 1)):
                ring(c, self.x1, y, self.z1, self.x2, self.z2, wall)
            if i > 0:
                ring(c, self.x1, self.fy(i), self.z1, self.x2, self.z2, m.get("band", m["plinth"]))
                fill(c, self.ix1, self.fy(i), self.iz1, self.ix2, self.fy(i), self.iz2, m["floor"])
                if m.get("trim"):
                    self._outer_ring(self.fy(i), slab(m["trim"], "top"))
        ring(c, self.x1, self.top, self.z1, self.x2, self.z2, m.get("band", m["plinth"]))
        if deck:
            fill(c, self.ix1, self.top, self.iz1, self.ix2, self.top, self.iz2, m.get("deck", m["floor"]))
        if m.get("post"):
            for x, z in ((self.x1, self.z1), (self.x2, self.z1), (self.x1, self.z2), (self.x2, self.z2)):
                fill(c, x, self.base + 1, z, x, self.top, z, m["post"])
        return self

    def _outer_ring(self, y, state):
        for x in range(self.x1, self.x2 + 1):
            put(self.c, x, y, self.z1 - 1, state, keep=True)
            put(self.c, x, y, self.z2 + 1, state, keep=True)
        for z in range(self.z1, self.z2 + 1):
            put(self.c, self.x1 - 1, y, z, state, keep=True)
            put(self.c, self.x2 + 1, y, z, state, keep=True)

    def side_cells(self, side):
        if side in ("north", "south"):
            z = self.z1 if side == "north" else self.z2
            return [(x, z) for x in range(self.x1 + 1, self.x2)]
        x = self.x1 if side == "west" else self.x2
        return [(x, z) for z in range(self.z1 + 1, self.z2)]

    def windows(self, sides=H4, every=3, h=2, floors=None, skip=(), width=1, sill=True, boxes=False, kind=None):
        c, m = self.c, self.m
        kind = kind or m["window"]
        for side in sides:
            cells = self.side_cells(side)
            n = len(cells)
            if n < 3:
                continue
            axis = "x" if side in ("north", "south") else "z"
            span = every * ((n - 1 - width) // every)
            start = (n - width - span) // 2
            picks = []
            for s in range(start, n - width + 1, every):
                picks.extend(range(s, s + width))
            dx, dz = VEC[side]
            for i in floors if floors is not None else range(self.floors):
                y = self.fy(i) + 2 if self.fh >= 4 else self.fy(i) + 1
                hh = min(h, self.fh - 2) if self.fh >= 4 else 1
                for idx in picks:
                    if not 0 <= idx < n:
                        continue
                    x, z = cells[idx]
                    if (x, z, i) in skip or (i == 0 and any(abs(x - a) + abs(z - b) <= 1 for a, b in self.doors)):
                        continue
                    _win(c, x, y, z, hh, kind, axis)
                    if sill:
                        put(c, x + dx, y - 1, z + dz, stair(m["sill"], OPP[side], "top"), keep=True)
                    if boxes and i == 0:
                        put(c, x + dx, y - 1, z + dz, S("supplementaries:flower_box", face="wall", facing=side))
        return self

    def entry(self, side, at, block=None, steps=True, double=False):
        c = self.c
        inward = OPP[side]
        cells = [cell for cell in self.side_cells(side) if (cell[0] if side in ("north", "south") else cell[1]) in
                 ((at, at + 1) if double else (at,))]
        dx, dz = VEC[side]
        for k, (x, z) in enumerate(cells):
            door(c, x, self.base + 1, z, block or self.m["door"], inward, "left" if k == 0 else "right")
            self.doors.add((x, z))
            put(c, x, self.base + 3, z, self.m.get("lintel", self.m.get("band", self.m["plinth"])))
            protect(c, (x - dx, self.base + 1, z - dz), (x - dx, self.base + 2, z - dz))
            if steps:
                for s in range(self.base - self.ground):
                    put(c, x + dx * (s + 1), self.base - s, z + dz * (s + 1), stair(self.m["step"], inward))
                for s in range(1, self.base - self.ground + 2):
                    protect(c, (x + dx * s, self.base + 1 - s + 1, z + dz * s), (x + dx * s, self.base + 2 - s + 1, z + dz * s))
        return cells

    def porch(self, side, a, b, depth=2, posts="minecraft:oak_fence", roof_slab="minecraft:spruce_slab",
              floor="minecraft:spruce_planks", rail=True, y_roof=None):
        """Varanda coberta ao longo do lado `side`, entre as coordenadas a..b."""
        c = self.c
        dx, dz = VEC[side]
        yr = y_roof if y_roof is not None else self.base + 4
        for t in range(a, b + 1):
            for k in range(1, depth + 1):
                x, z = (t, (self.z2 if side == "south" else self.z1) + dz * k) if side in ("north", "south") \
                    else ((self.x2 if side == "east" else self.x1) + dx * k, t)
                fill(c, x, self.ground, z, x, self.base, z, floor if k else floor)
                put(c, x, yr, z, slab(roof_slab, "bottom"))
                edge = k == depth
                if edge and (t in (a, b) or (t - a) % 3 == 0):
                    fill(c, x, self.base + 1, z, x, yr - 1, z, posts)
                elif rail and edge and not any(abs((x if side in ("north", "south") else z) - (d[0] if side in ("north", "south") else d[1])) <= 1 for d in self.doors):
                    put(c, x, self.base + 1, z, posts)
        # eave slab row over the wall line
        return self

    def roof(self, axis="x", ov=1, base=None, gable=None, ridge=None):
        return _gable(self.c, self.x1, self.z1, self.x2, self.z2, self.top, base or self.m["roof"], axis, ov,
                      gable or self.m.get("gable", self.m.get("upper", self.m["wall"])), ridge or self.m.get("ridge"))

    def lights(self, floor, spots, state=None):
        y = self.fy(floor + 1) - 1
        for x, z in spots:
            if is_air(self.c, x, y, z):
                put(self.c, x, y, z, state or self.m.get("light", lantern(True)))


def _house_mats(**kw):
    m = dict(wall="minecraft:bricks", upper="minecraft:white_terracotta", plinth="minecraft:stone_bricks",
             band="minecraft:stripped_spruce_log", floor="minecraft:oak_planks", window="mcwwindows:oak_window",
             door="mcwdoors:oak_cottage_door", roof="mcwroofs:gray", ridge=slab("minecraft:deepslate_tile_slab"),
             sill="minecraft:stone_brick_stairs", step="minecraft:stone_brick_stairs", interior="minecraft:white_concrete",
             trim="minecraft:spruce_slab", wood="oak", color="light_gray", post=None,
             light=S("mcwlights:white_ceiling_light", lit=True, part="base"))
    m.update(kw)
    return m


def _house_plan(h: House, rng, front="south", xm=None, stair_from="west", attic_loot=None, ground_loot=None,
                upper_loot=None, kinds_ground=("living", "kitchen", "bathroom"), kinds_upper=("bedroom", "bedroom", "bathroom"),
                bungalow=False):
    """Planta típica de casa: térreo com sala (escada encostada na parede dos fundos), cozinha e lavabo;
    andar superior com hall da escada, dois quartos e banheiro; sótão com alçapão e escada de mão.
    Retorna dict com salas criadas."""
    c, m = h.c, h.m
    ix1, iz1, ix2, iz2 = h.ix1, h.iz1, h.ix2, h.iz2
    back_z = iz1 if front == "south" else iz2
    front_z = iz2 if front == "south" else iz1
    to_front = "south" if front == "south" else "north"
    xm = xm if xm is not None else max(ix1 + h.fh + 3, ix1 + (ix2 - ix1) * 11 // 20)
    wood, color = m["wood"], m["color"]
    light = m["light"]
    out = {}
    y0 = h.feet(0)
    n = h.fh
    used0, used1 = set(), set()
    # --- stairs along the back wall, west zone, running east (or mirrored)
    if not bungalow and h.floors > 1:
        if stair_from == "west":
            sx, d = ix1 + 1, "east"
        else:
            sx, d = xm - 2, "west"
        cells = _stairs(c, sx, back_z, d, y0, n, m.get("stair", "minecraft:spruce_stairs"), under=m.get("under", m["floor"]))
        used0 |= set(cells)
        ddx = VEC[d][0]
        approach = (sx - ddx, back_z)
        protect(c, (approach[0], y0, approach[1]), (approach[0], y0 + 1, approach[1]))
        used0.add(approach)
        top_exit = (sx + ddx * n, back_z)
        used1 |= set(cells)
        used1.add(top_exit)
        protect(c, (top_exit[0], h.feet(1), top_exit[1]), (top_exit[0], h.feet(1) + 1, top_exit[1]))
        # railing on the upper floor along the open side of the hole
        side_dz = 1 if front == "south" else -1
        for (px, pz) in cells[:-1]:
            put(c, px, h.feet(1), pz + side_dz, S(m.get("rail", "minecraft:spruce_fence")))
            used1.add((px, pz + side_dz))
        out["stairs"] = cells
    # --- ground floor partitions: x = xm wall; east zone split by z wall (kitchen back, bath front)
    zsplit = (iz1 + iz2) // 2 + (1 if front == "south" else 0)
    _wall_with_door(c, xm, iz1, xm, iz2, y0, 3, m["interior"], [(xm, (back_z + zsplit) // 2 if front == "south" else (zsplit + back_z) // 2)],
                    m.get("idoor", "mcwdoors:oak_four_panel_door"), "east")
    kz1, kz2 = (iz1, zsplit - 1) if front == "south" else (zsplit + 1, iz2)
    bz1, bz2 = (zsplit + 1, iz2) if front == "south" else (iz1, zsplit - 1)
    _wall_with_door(c, xm + 1, zsplit, ix2, zsplit, y0, 3, m["interior"], [((xm + 1 + ix2) // 2, zsplit)],
                    m.get("idoor", "mcwdoors:oak_four_panel_door"), to_front)
    door_k = (xm, (back_z + zsplit) // 2)
    out["living"] = _room(c, rng, ix1, iz1, xm - 1, iz2, y0, kinds_ground[0], [door_k] + [d for d in h.doors if ix1 - 1 <= d[0] <= xm],
                          wood=wood, color=color, used=used0, light=light)
    out["kitchen"] = _room(c, rng, xm + 1, kz1, ix2, kz2, y0, kinds_ground[1], [door_k, ((xm + 1 + ix2) // 2, zsplit)] +
                           [d for d in h.doors if d[0] > xm], wood=wood, color=color, light=light)
    out["bath0"] = _room(c, rng, xm + 1, bz1, ix2, bz2, y0, kinds_ground[2], [((xm + 1 + ix2) // 2, zsplit)] +
                         [d for d in h.doors if d[0] > xm], wood=wood, color=color, light=light)
    if ground_loot:
        place_room_loot(out["kitchen"], ground_loot, barrel=True)
    if h.floors < 2 or bungalow:
        _attic(h, rng, attic_loot, (ix1 + 1, front_z) if True else None)
        return out
    # --- upper floor: stair hall strip along back wall (2 deep), bedrooms in front, east zone split
    y1 = h.feet(1)
    hall_z2 = back_z + (1 if front == "south" else -1)
    wall_z = back_z + (2 if front == "south" else -2)
    _wall_with_door(c, ix1, wall_z, xm - 1, wall_z, y1, 3, m["interior"], [((ix1 + xm) // 2 + 1, wall_z)],
                    m.get("idoor", "mcwdoors:oak_four_panel_door"), to_front)
    _wall_with_door(c, xm, iz1, xm, iz2, y1, 3, m["interior"], [(xm, hall_z2)], m.get("idoor", "mcwdoors:oak_four_panel_door"), "east")
    _wall_with_door(c, xm + 1, zsplit, ix2, zsplit, y1, 3, m["interior"], [((xm + 1 + ix2) // 2, zsplit)],
                    m.get("idoor", "mcwdoors:oak_four_panel_door"), to_front)
    bz_a, bz_b = (wall_z + 1, iz2) if front == "south" else (iz1, wall_z - 1)
    out["bed1"] = _room(c, rng, ix1, bz_a, xm - 1, bz_b, y1, kinds_upper[0], [((ix1 + xm) // 2 + 1, wall_z)], wood=wood,
                        color=color, light=light)
    out["bed2"] = _room(c, rng, xm + 1, kz1, ix2, kz2, y1, kinds_upper[1], [(xm, hall_z2), ((xm + 1 + ix2) // 2, zsplit)],
                        wood=wood, color=rng.choice(["blue", "pink", "lime", "orange"]), light=light)
    out["bath1"] = _room(c, rng, xm + 1, bz1, ix2, bz2, y1, kinds_upper[2], [((xm + 1 + ix2) // 2, zsplit)],
                         wood=wood, color=color, light=light)
    hz1, hz2 = min(back_z, hall_z2), max(back_z, hall_z2)
    for x in range(ix1, xm):
        for z in range(hz1, hz2 + 1):
            if (x, z) not in used1 and is_air(c, x, y1, z) and not is_air(c, x, y1 - 1, z):
                put(c, x, y1, z, f"minecraft:{color}_carpet")
    put(c, (ix1 + xm) // 2, y1 + 2, (hz1 + hz2) // 2, light)
    if upper_loot:
        place_room_loot(out["bed1"], upper_loot)
    _attic(h, rng, attic_loot, (xm - 1, hall_z2), y_from=y1)
    return out


def _attic(h: House, rng, table, hatch, y_from=None):
    """Alçapão no teto do hall com escada de mão até o sótão; baú no sótão quando houver tabela."""
    c = h.c
    hx, hz = hatch
    y_from = y_from if y_from is not None else h.feet(h.floors - 1)
    if not is_air(c, hx, y_from, hz):
        return
    # ladder needs a wall behind: use the partition/outer wall next to the hatch cell
    face = None
    for d in H4:
        bx, bz = hx - VEC[d][0], hz - VEC[d][1]
        if not is_air(c, bx, y_from, bz) and not get(c, bx, y_from, bz).endswith(("_door", "_fence")):
            face = d
            break
    if face is None:
        return
    _ladder(c, hx, hz, y_from, h.top, face)
    put(c, hx, h.top + 1, hz, AIR)
    ax1, ax2 = h.ix1 + 1, h.ix2 - 1
    zc = (h.iz1 + h.iz2) // 2
    for x in range(ax1, ax2 + 1, 2):
        if rng.random() < 0.5:
            put(c, x, h.top + 1, zc, rng.choice([S("cluttered:cardboard_box_open", facing="north", open_state="closed", waterlogged=False),
                                                 "minecraft:white_carpet", S("supplementaries:sack", open=False)]), keep=True)
    if table:
        tx = ax2 if abs(ax2 - hx) > 2 else ax1
        put(c, tx, h.top + 1, zc, AIR)
        loot(c, tx, h.top + 1, zc, table, facing="west" if tx == ax2 else "east")


# =============================================================================
# 1. BAIRRO RESIDENCIAL (3 variações)
# =============================================================================

SUBURB_LOOT = "p12_city_residential"
SUBURB_ATTIC = "p12_suburb_attic"
SUBURB_VAULT = "p12_suburb_vault"
CEIL = CEILING_LIGHT_MODERN


def _yard_fence(c, x1, z1, x2, z2, y, kind="mcwfences:oak_picket_fence", gaps=()):
    st = S(kind)
    _fence_line(c, x1, z1, x2, z1, y, st, gaps)
    _fence_line(c, x1, z2, x2, z2, y, st, gaps)
    _fence_line(c, x1, z1, x1, z2, y, st, gaps)
    _fence_line(c, x2, z1, x2, z2, y, st, gaps)


def _mailbox(c, x, y, z, facing, wood="oak"):
    put(c, x, y, z, S(f"minecraft:{wood}_fence"))
    put(c, x, y + 1, z, S(f"refurbished_furniture:{wood}_mail_box", facing=facing, enabled=False))


def _rowboat(c, x, y, z, axis="x"):
    """Bote de resgate largado na rua (cenografia): casco de lajes e alçapões."""
    L = range(-2, 3)
    for k in L:
        px, pz = (x + k, z) if axis == "x" else (x, z + k)
        put(c, px, y, pz, slab("minecraft:oak_slab"))
        for s in (-1, 1):
            qx, qz = (px, pz + s) if axis == "x" else (px + s, pz)
            if abs(k) < 2:
                put(c, qx, y, qz, trapdoor("minecraft:oak_trapdoor", ("north" if s < 0 else "south") if axis == "x" else ("west" if s < 0 else "east"), "bottom", True))
    put(c, x, y + 1, z, S("minecraft:oak_pressure_plate", powered=False))


def _flood_line(c, h: House, rng, block="minecraft:mud_bricks", p=0.6):
    """Marca de enchente: a fiada de baixo das paredes do térreo fica manchada de lama."""
    y = h.base + 1
    for x in range(h.x1, h.x2 + 1):
        for z in (h.z1, h.z2):
            if not get(c, x, y, z).endswith(("_door", "_window")) and not is_air(c, x, y, z) and rng.random() < p:
                put(c, x, y, z, block)
    for z in range(h.z1, h.z2 + 1):
        for x in (h.x1, h.x2):
            if not get(c, x, y, z).endswith(("_door", "_window")) and not is_air(c, x, y, z) and rng.random() < p:
                put(c, x, y, z, block)


def _muddy_floor(c, rng, x1, z1, x2, z2, y, p=0.25):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if is_air(c, x, y, z) and (x, y, z) not in protected(c) and rng.random() < p:
                put(c, x, y, z, rng.choice(["minecraft:brown_carpet", "minecraft:moss_carpet", "minecraft:brown_carpet"]))


def build_residential_suburb_a() -> StructureCanvas:
    """Rua das Acácias, evacuada na enchente: três casas de frente para uma rua com poças e lama.
    A água subiu até a primeira fiada (marca de lama nas paredes, lama e tapetes podres no térreo),
    sacos de areia ainda barram a varanda da casa 1, um bote de resgate ficou na rua e a família
    da casa 2 pintou SOS no teto da garagem. Quem ficou se refugiou no sótão da casa 1: ali está o
    melhor baú (mantimentos de emergência), alcançado pela escada de mão do hall do andar de cima."""
    rng = random.Random(120201)
    g = 5
    c = _canvas(54, 28, 44, g)
    # --- street, curbs and sidewalks
    _road(c, 0, 33, 53, 39, g, "x", rng)
    _pave(c, 0, 32, 53, 32, g, "minecraft:smooth_stone")
    _pave(c, 0, 40, 53, 40, g, "minecraft:smooth_stone")
    _pave(c, 0, 30, 53, 31, g, "mcwpaths:andesite_running_bond", rng, "minecraft:cracked_stone_bricks", 0.06)
    _pave(c, 0, 41, 53, 42, g, "mcwpaths:andesite_running_bond", rng, "minecraft:cracked_stone_bricks", 0.06)
    for x in (9, 27, 45):
        street_lamp(c, x, g, 31, lit=False)
    for x in (4, 18, 36, 50):
        put(c, x, g, 42, "minecraft:grass_block")
        tree(c, x, g + 1, 42, "oak", random.Random(x), h=5)
    # flood leftovers on the street
    for cx, cz, r in ((6, 36, 2), (23, 34, 3), (40, 37, 2), (31, 41, 1)):
        _puddle(c, cx, cz, r, g, rng)
    _rowboat(c, 15, g + 1, 36, "x")
    # --- lots: picket fences, front paths, mailboxes
    for x in (18, 36):
        _fence_line(c, x, 1, x, 28, g + 1, S("mcwfences:oak_picket_fence"))
    _fence_line(c, 1, 1, 52, 1, g + 1, S("mcwfences:oak_picket_fence"))
    _fence_line(c, 1, 1, 1, 28, g + 1, S("mcwfences:oak_picket_fence"))
    _fence_line(c, 52, 1, 52, 28, g + 1, S("mcwfences:oak_picket_fence"))
    _fence_line(c, 1, 29, 52, 29, g + 1, S("mcwfences:oak_picket_fence"),
                gaps={(6, 29), (7, 29), (23, 29), (24, 29), (31, 29), (32, 29), (33, 29), (34, 29), (35, 29), (43, 29), (44, 29), (47, 29), (48, 29), (49, 29)})
    for x, z in ((5, 30), (23, 30), (42, 30)):
        _mailbox(c, x, g + 1, z, "south")

    # --- house 1: two-storey brick + birch clapboard, full porch, deep slate roof
    m1 = _house_mats(wall="minecraft:bricks", upper="minecraft:birch_planks", band="minecraft:stripped_birch_log",
                     roof="mcwroofs:deepslate", ridge=slab("minecraft:deepslate_tile_slab"), window="mcwwindows:birch_window",
                     door="mcwdoors:birch_cottage_door", gable="minecraft:birch_planks", trim="minecraft:birch_slab", sill="minecraft:birch_stairs",
                     wood="birch", color="light_blue", post=S("minecraft:stripped_birch_log", axis="y"))
    h1 = House(c, rng, 3, 11, 15, 19, g + 1, 2, m1, ground=g)
    h1.shell()
    h1.entry("south", 6)
    h1.entry("north", 12)
    h1.windows(boxes=True)
    h1.porch("south", 3, 15, 2)
    h1.roof("x")
    for xc in (6, 12):
        _dormer(c, xc, 19, "south", h1.top, m1["roof"], m1["upper"], m1["window"], m1["ridge"])
    _chimney(c, 16, 15, g + 1, h1.top + 7)
    _house_plan(h1, rng, "south", attic_loot=SUBURB_ATTIC, upper_loot=SUBURB_LOOT)
    _pave(c, 6, 22, 7, 29, g, "mcwpaths:brick_flagstone")
    _pave(c, 6, 20, 7, 21, g + 1, "minecraft:spruce_planks")
    _sandbags(c, 3, 22, 5, 22, g + 1, 2)
    _sandbags(c, 8, 22, 12, 22, g + 1, 1)
    put(c, 11, g + 2, 20, S("cluttered:briefcase_blank", facing="south", waterlogged=False))
    _flood_line(c, h1, rng)
    _muddy_floor(c, rng, h1.ix1, h1.iz1, h1.ix2, h1.iz2, h1.feet(0))
    # attic refuge: bedrolls and candles next to the best chest
    for x in (6, 8):
        put(c, x, h1.top + 1, 15, "minecraft:gray_carpet", keep=True)
    put(c, 10, h1.top + 1, 15, S("minecraft:candle", candles="3", lit=False, waterlogged=False), keep=True)
    # backyard: shed and abandoned vegetable beds
    shed = House(c, rng, 3, 3, 7, 7, g, 1, _house_mats(wall="minecraft:spruce_planks", plinth="minecraft:cobblestone",
                 band="minecraft:spruce_planks", roof="mcwroofs:spruce", window="mcwwindows:spruce_window",
                 ridge=slab("minecraft:spruce_slab"), floor="minecraft:spruce_planks"), fh=4, ground=g)
    shed.shell(deck=False)
    shed.entry("east", 5, block="mcwdoors:spruce_barn_door", steps=False)
    shed.roof("z")
    for x, z, st in ((4, 4, S("refurbished_furniture:workbench", facing="south", powered=False)),
                     (6, 4, S("minecraft:barrel", facing="up", open=False)), (4, 6, "minecraft:composter")):
        put(c, x, g + 1, z, st)
    loot(c, 6, g + 1, 6, SUBURB_LOOT, facing="west", barrel=True)
    for x in range(10, 16):
        for z in range(3, 8):
            put(c, x, g, z, S("minecraft:farmland", moisture="7") if z != 5 else "minecraft:coarse_dirt")
            if z != 5 and rng.random() < 0.7:
                put(c, x, g + 1, z, S(rng.choice(["minecraft:potatoes", "minecraft:wheat"]), age=str(rng.randint(2, 7))))
    put(c, 9, g, 5, "minecraft:water")

    # --- house 2: bungalow in sandstone, garage with SOS on the flat roof, carport car
    m2 = _house_mats(wall="minecraft:smooth_sandstone", upper="minecraft:smooth_sandstone", plinth="minecraft:sandstone",
                     band="minecraft:cut_sandstone", roof="mcwroofs:brown_terracotta", ridge=slab("minecraft:granite_slab"),
                     window="mcwwindows:oak_window", door="mcwdoors:oak_four_panel_door", gable="minecraft:cut_sandstone",
                     trim="minecraft:sandstone_slab", sill="minecraft:sandstone_stairs", step="minecraft:sandstone_stairs",
                     wood="oak", color="orange")
    h2 = House(c, rng, 20, 11, 30, 21, g + 1, 1, m2, ground=g)
    h2.shell()
    h2.entry("south", 23)
    h2.entry("north", 27)
    h2.windows(boxes=True)
    h2.porch("south", 20, 26, 2)
    h2.roof("x")
    _dormer(c, 25, 21, "south", h2.top, m2["roof"], m2["gable"], m2["window"], m2["ridge"])
    put(c, 30, g + 2, 16, AIR)
    put(c, 30, g + 3, 16, AIR)
    h2.doors.add((30, 16))
    protect(c, (29, g + 2, 16), (29, g + 3, 16))
    _house_plan(h2, rng, "south", bungalow=True, kinds_ground=("living", "kitchen", "bedroom"), attic_loot=None,
                ground_loot=SUBURB_LOOT)
    _pave(c, 23, 24, 24, 29, g, "mcwpaths:sandstone_flagstone")
    _pave(c, 23, 22, 24, 23, g + 1, "minecraft:spruce_planks")
    # garage block x 31..35
    fill(c, 31, g, 10, 35, g, 21, "minecraft:smooth_stone")
    walls(c, 31, g + 1, 10, 35, g + 4, 21, "minecraft:smooth_sandstone")
    fill(c, 32, g + 1, 11, 34, g + 4, 20, AIR)
    fill(c, 31, g + 5, 10, 35, g + 5, 21, "minecraft:smooth_stone")
    fill(c, 32, g + 1, 21, 34, g + 3, 21, AIR)
    for x in (32, 33, 34):
        put(c, x, g + 4, 21, trapdoor("minecraft:iron_trapdoor", "south", "top", False))
    door(c, 31, g + 2, 16, "mcwdoors:metal_door", "west")
    put(c, 32, g + 1, 16, stair("minecraft:stone_stairs", "west"))
    _suv(c, 33, g, 14, "north", "red", rng)
    for z in (19, 20):
        put(c, 32, g + 1, z, S("minecraft:barrel", facing="up", open=False))
    put(c, 34, g + 1, 20, S("cluttered:bicycle_blue", facing="west", part="1"))
    # SOS letters on the flat garage roof (no parapet: the letters use the whole 5-wide deck)
    _sos_roof(c, 31, g + 6, 10)
    _ladder(c, 36, 19, g + 1, g + 5, "east")
    loot(c, 33, g + 6, 21, SUBURB_LOOT, facing="south")
    put(c, 31, g + 6, 21, S("minecraft:white_banner"))
    # driveway and family car loaded for evacuation
    _pave(c, 31, 22, 35, 32, g, "minecraft:smooth_stone", rng, "minecraft:andesite", 0.1)
    _suv(c, 33, g, 26, "south", "light_blue", rng)
    put(c, 33, g + 4, 25, S("cluttered:briefcase_blank", facing="east", waterlogged=False))
    put(c, 33, g + 4, 26, S("supplementaries:sack", open=False))
    # backyard: swamped pool
    fill(c, 21, g - 2, 3, 28, g, 7, "minecraft:smooth_quartz")
    fill(c, 22, g - 1, 4, 27, g, 6, "minecraft:water")
    put(c, 22, g - 2, 4, "minecraft:mud")
    for x, z in ((23, 4), (26, 5), (24, 6), (27, 4)):
        put(c, x, g + 1, z, "minecraft:lily_pad")
    for x in range(22, 28):
        if rng.random() < 0.5:
            put(c, x, g - 2, 5, "minecraft:mud")
    for z in (3, 7):
        for x in (21, 28):
            put(c, x, g + 1, z, S("minecraft:iron_bars"))
    put(c, 30, g + 1, 5, S("refurbished_furniture:red_grill", facing="west"))
    bench(c, 30, g + 1, 3, "west", 2, "oak")

    # --- house 3: two-storey with a front gable wing and bay, white terracotta, black roof
    m3 = _house_mats(wall="minecraft:stone_bricks", upper="minecraft:white_concrete", band="minecraft:stripped_dark_oak_log", post=S("minecraft:stripped_dark_oak_log", axis="y"),
                     roof="mcwroofs:black", ridge=slab("minecraft:blackstone_slab"), window="mcwwindows:dark_oak_window",
                     door="mcwdoors:dark_oak_glass_door", gable="minecraft:white_concrete", trim="minecraft:dark_oak_slab",
                     sill="minecraft:dark_oak_stairs", wood="dark_oak", color="green")
    h3 = House(c, rng, 38, 9, 50, 17, g + 1, 2, m3, ground=g)
    h3.shell()
    h3.entry("north", 47)
    h3.windows(sides=("north", "east", "west"), boxes=True)
    h3.windows(sides=("south",), floors=(1,))
    h3.roof("x")
    wing = House(c, rng, 40, 17, 46, 23, g + 1, 1, m3, ground=g)
    wing.shell()
    wing.entry("south", 43, double=True)
    wing.windows(sides=("east", "west"), boxes=True)
    wing.roof("z")
    # opening between wing and main house
    for x in (42, 43, 44):
        fill(c, x, h3.feet(0), 17, x, h3.feet(0) + 2, 17, AIR)
    fill(c, 41, h3.base, 18, 45, h3.base, 22, m3["floor"])
    _chimney(c, 51, 12, g + 1, h3.top + 7, "minecraft:stone_bricks", "minecraft:stone_brick_wall")
    _house_plan(h3, rng, "south", stair_from="west", upper_loot=SUBURB_LOOT,
                kinds_ground=("kitchen", "office", "bathroom"))
    _room(c, rng, 41, 18, 45, 22, wing.feet(0), "living", [(43, 23), (44, 23), (43, 17), (42, 17), (44, 17)],
          wood="dark_oak", color="green", light=m3["light"])
    _pave(c, 43, 24, 44, 29, g, "mcwpaths:stone_flagstone")
    # backyard: trampoline, swing frame, toys
    for x in range(41, 45):
        for z in range(3, 6):
            put(c, x, g + 1, z, S("refurbished_furniture:white_trampoline", shape="default"))
    for x in (47, 50):
        fill(c, x, g + 1, 4, x, g + 3, 4, S("minecraft:spruce_fence"))
    fill(c, 47, g + 4, 4, 50, g + 4, 4, S("decorative_blocks:spruce_beam", axis="x"))
    for x in (48, 49):
        put(c, x, g + 3, 4, S("minecraft:chain", axis="y", waterlogged=False))
        put(c, x, g + 2, 4, S("minecraft:chain", axis="y", waterlogged=False))
        put(c, x, g + 1, 4, slab("minecraft:spruce_slab"))
    put(c, 39, g + 1, 20, S("cluttered:bicycle_yellow", facing="north", part="1"))
    _suv(c, 48, g, 24, "south", "white", rng)
    _pave(c, 47, 21, 49, 32, g, "minecraft:smooth_stone", rng, "minecraft:andesite", 0.1)

    # --- landscaping and abandonment
    overgrow_ground(c, 1, 1, 52, 28, g, rng, 0.32, trees=3, tree_kinds=("oak", "birch"))
    for x, z in ((2, 24), (16, 26), (19, 24), (37, 26), (51, 22)):
        shrub(c, x, g + 1, z, rng, "minecraft:oak_leaves", 1)
    weather(c, rng, 0.45, climate="temperate", glass_loss=0.25)
    return finish(c)


def _townhouse(c, rng, a, z1, z2, base, g, m, sick=False, loot_upper=None, loot_attic=None, door_x=3):
    """Sobrado geminado de 8 de largura (paredes compartilhadas): sala na frente, cozinha e escada nos fundos,
    hall, banheiro e quarto em cima. Retorna o House."""
    h = House(c, rng, a, z1, a + 7, z2, base, 2, m, ground=g)
    h.shell()
    fd = h.entry("south", a + door_x)
    h.entry("north", a + 6, block="mcwdoors:spruce_four_panel_door", steps=True)
    h.windows(sides=("south", "north"), every=2, boxes=not sick, sill=False)
    ix1, ix2, iz1, iz2 = h.ix1, h.ix2, h.iz1, h.iz2
    y0, y1 = h.feet(0), h.feet(1)
    wood, color, light = m["wood"], m["color"], m["light"]
    idoor = m.get("idoor", "mcwdoors:spruce_four_panel_door")
    # stairs along the back wall, rising east
    cells = _stairs(c, ix1 + 1, iz1, "east", y0, 4, "minecraft:spruce_stairs", under="minecraft:spruce_planks")
    protect(c, (ix1, y0, iz1), (ix1, y0 + 1, iz1), (ix1 + 5, y1, iz1), (ix1 + 5, y1 + 1, iz1))
    for (px, pz) in cells[:-1]:
        put(c, px, y1, pz + 1, S("minecraft:spruce_fence"))
    zp = iz1 + 4
    _wall_with_door(c, ix1, zp, ix2, zp, y0, 3, m["interior"], [(ix1 + 3, zp)], idoor, "south")
    _room(c, rng, ix1, zp + 1, ix2, iz2, y0, "living", [(ix1 + 3, zp), (a + door_x, z2)], wood=wood, color=color,
          used=set(), light=light)
    _room(c, rng, ix1, iz1 + 1, ix2, zp - 1, y0, "kitchen", [(ix1 + 3, zp), (a + 6, z1)], wood=wood, color=color,
          used=set(cells) | {(ix1, iz1)}, light=light)
    # upper: hall strip (iz1..iz1+1), partition, bath/study, bedroom
    zw = iz1 + 2
    _wall_with_door(c, ix1, zw, ix2, zw, y1, 3, m["interior"], [(ix1 + 4, zw)], idoor, "south")
    zb = zw + 3
    _wall_with_door(c, ix1, zb, ix2, zb, y1, 3, m["interior"], [(ix1 + 1, zb)], idoor, "south")
    _room(c, rng, ix1, zw + 1, ix2, zb - 1, y1, "bathroom", [(ix1 + 4, zw), (ix1 + 1, zb)], wood=wood, color=color, light=light)
    bed = _room(c, rng, ix1, zb + 1, ix2, iz2, y1, "bedroom", [(ix1 + 1, zb)], wood=wood,
                color=rng.choice(["red", "blue", "green", "yellow"]), light=light)
    put(c, ix1 + 3, y1 + 2, iz1 + 1, light)
    if loot_upper:
        place_room_loot(bed, loot_upper)
    # attic hatch from the hall: ladder on the partition wall
    _ladder(c, ix2, iz1 + 1, y1, h.top, "north")
    if loot_attic:
        loot(c, ix1 + 1, h.top + 1, (iz1 + iz2) // 2, loot_attic, facing="east")
        put(c, ix1 + 2, h.top + 1, (iz1 + iz2) // 2, "minecraft:gray_carpet")
        put(c, ix1 + 3, h.top + 1, (iz1 + iz2) // 2, S("minecraft:candle", candles="2", lit=False, waterlogged=False))
    if sick:
        # boarded windows and the red cloth of the quarantine on the door
        for x in range(a + 1, a + 7):
            for y in (h.fy(0) + 2, h.fy(0) + 3, h.fy(1) + 2, h.fy(1) + 3):
                if get(c, x, y, z2).endswith("_window"):
                    put(c, x, y, z2 + 1, trapdoor("minecraft:spruce_trapdoor", "south", "bottom", True))
        bx, bz = fd[0]
        put(c, bx - 1, base + 3, bz + 1, S("minecraft:red_wall_banner", facing="south"))
        put(c, bx + 1, base + 2, bz + 1, S("supplementaries:notice_board", facing="south", has_book=False))
    return h


def _firewall(c, x, z1, z2, top, ridge_z, block="minecraft:bricks", cap="minecraft:brick_slab"):
    """Empena corta-fogo entre sobrados: parede que acompanha o telhado um bloco acima, com chaminé na cumeeira."""
    for z in range(z1 - 1, z2 + 2):
        hgt = top + min(z - (z1 - 1), (z2 + 1) - z)
        fill(c, x, top, z, x, hgt, z, block)
        put(c, x, hgt + 1, z, slab(cap))
    fill(c, x, top, ridge_z, x, top + (z2 - z1) // 2 + 4, ridge_z, block)
    for d in (-1, 1):
        put(c, x, top + (z2 - z1) // 2 + 4, ridge_z + d, block)
    put(c, x, top + (z2 - z1) // 2 + 5, ridge_z, S("minecraft:flower_pot"))


def build_residential_suburb_b() -> StructureCanvas:
    """Vila Geminada sob quarentena: quatro sobrados de tijolo com empenas corta-fogo, lavanderia comum nos
    fundos e, do outro lado da rua, o posto de triagem montado durante a epidemia (tenda com macas, caixas de
    remédios e caminhão do exército). A rua foi fechada por cavaletes e sacos de areia; o sobrado 3 foi
    lacrado (janelas pregadas, pano vermelho e aviso na porta). O morador do sobrado 4 escondeu as reservas
    no sótão (melhor baú), acessível pela escada de mão do hall do primeiro andar."""
    rng = random.Random(120202)
    g = 5
    c = _canvas(36, 30, 48, g)
    # --- street (along x) and sidewalks
    _pave(c, 0, 24, 35, 25, g, "mcwpaths:brick_flagstone", rng, "minecraft:cracked_stone_bricks", 0.05)
    _pave(c, 0, 26, 35, 26, g, "minecraft:smooth_stone")
    _road(c, 0, 27, 35, 32, g, "x", rng)
    _pave(c, 0, 33, 35, 33, g, "minecraft:smooth_stone")
    _pave(c, 0, 34, 35, 35, g, "mcwpaths:andesite_running_bond", rng, "minecraft:cracked_stone_bricks", 0.05)
    for x in (2, 17, 33):
        street_lamp(c, x, g, 25, lit=False)
    # --- four terraced townhouses x 3..31, z 10..20
    doors = ["mcwdoors:spruce_classic_door", "mcwdoors:dark_oak_glass_door", "mcwdoors:spruce_four_panel_door",
             "mcwdoors:oak_cottage_door"]
    colors = ["brown", "blue", "red", "green"]
    houses = []
    for i in range(4):
        a = 3 + 7 * i
        m = _house_mats(wall="minecraft:bricks", upper="minecraft:bricks" if i % 2 == 0 else "immersiveengineering:clinker_brick",
                        band="minecraft:stone_bricks", plinth="minecraft:stone_bricks", roof="mcwroofs:gray",
                        ridge=slab("minecraft:deepslate_tile_slab"), window="mcwwindows:spruce_window", door=doors[i],
                        trim="minecraft:stone_brick_slab", sill="minecraft:stone_brick_stairs", wood="spruce",
                        color=colors[i], floor="minecraft:spruce_planks", interior="minecraft:white_terracotta",
                        lintel="minecraft:chiseled_stone_bricks")
        houses.append(_townhouse(c, rng, a, 10, 20, g + 2, g, m, sick=(i == 2),
                                 loot_upper=SUBURB_LOOT if i in (0, 2) else None,
                                 loot_attic=SUBURB_ATTIC if i == 3 else None, door_x=3 if i % 2 == 0 else 4))
    top = houses[0].top
    _gable(c, 3, 10, 31, 20, top, "mcwroofs:gray", "x", 1, "minecraft:bricks", slab("minecraft:deepslate_tile_slab"))
    for i in range(1, 4):
        _firewall(c, 3 + 7 * i, 10, 20, top, 15)
    for xe in (3, 31):
        _firewall(c, xe, 10, 20, top, 15)
    for i in (0, 2):
        _dormer(c, 3 + 7 * i + 4, 20, "south", top, "mcwroofs:gray", "minecraft:bricks", "mcwwindows:spruce_window",
                slab("minecraft:deepslate_tile_slab"))
    # front areas: iron railings, little gardens, stoops already built by entry()
    for i in range(4):
        a = 3 + 7 * i
        dx = a + (3 if i % 2 == 0 else 4)
        _fence_line(c, a, 23, a + 7, 23, g + 1, S("minecraft:iron_bars"), gaps={(dx, 23)})
        for x in range(a + 1, a + 7):
            for z in (21, 22):
                if abs(x - dx) > 0 and is_air(c, x, g + 1, z):
                    plant(c, x, g + 1, z, rng.choice(FLOWERS_TEMPERATE))
        _pave(c, dx, 21, dx, 23, g, "mcwpaths:brick_flagstone")
    # door marked with a white X chalk on house 4 (inspected, cleared): placard
    put(c, 3 + 21 + 5, g + 4, 21, S("createdeco:yellow_placard", facing="south", waterlogged=False))
    # mattress and belongings dragged out of house 3 onto the sidewalk
    put(c, 19, g + 1, 24, S("minecraft:white_bed", facing="east", part="foot", occupied=False))
    put(c, 20, g + 1, 24, S("minecraft:white_bed", facing="east", part="head", occupied=False))
    protect(c, (19, g + 1, 24), (20, g + 1, 24))
    put(c, 21, g + 1, 25, S("cluttered:cardboard_box_open", facing="north", open_state="full", waterlogged=False))
    put(c, 16, g + 1, 25, S("refurbished_furniture:recycle_bin", facing="south", open=True))
    # --- backyard: shared laundry court with clotheslines and sheds
    _pave(c, 3, 1, 31, 8, g, "minecraft:gravel")
    _pave(c, 4, 7, 30, 9, g, "mcwpaths:cobblestone_square_paving")
    for x in range(3, 32, 7):
        _fence_line(c, x, 1, x, 8, g + 1, S("minecraft:spruce_fence"), gaps={(x, 5)})
    _fence_line(c, 3, 1, 31, 1, g + 1, S("minecraft:spruce_fence"))
    for i in range(4):
        a = 3 + 7 * i
        fill(c, a + 2, g + 1, 3, a + 2, g + 3, 3, S("minecraft:spruce_fence"))
        fill(c, a + 5, g + 1, 3, a + 5, g + 3, 3, S("minecraft:spruce_fence"))
        for x in (a + 3, a + 4):
            put(c, x, g + 3, 3, S("supplementaries:bunting_white", axis="x"))
        put(c, a + 1, g + 1, 6, S("minecraft:barrel", facing="up", open=False) if i != 1 else "minecraft:composter")
        if i == 1:
            loot(c, a + 6, g + 1, 2, SUBURB_LOOT, facing="south", barrel=True)
        if i == 3:
            for x in range(a + 2, a + 6):
                for z in (5, 6):
                    put(c, x, g, z, S("minecraft:farmland", moisture="5"))
                    put(c, x, g + 1, z, S("minecraft:wheat", age=str(rng.randint(3, 7))))
    # --- across the street: quarantine checkpoint and triage tent on the lawn (z 36..47)
    fill(c, 0, g, 36, 35, g, 47, "minecraft:grass_block")
    _pave(c, 6, 36, 29, 37, g, "minecraft:gravel")
    # barricade: cheval de frise across both ends of the street, sandbags, gap for the truck
    for x in (1, 34):
        _fence_line(c, x, 27, x, 32, g + 1, S("mcwfences:iron_cheval_de_frise"), gaps={(x, 29), (x, 30)} if x == 34 else ())
        _sandbags(c, x + (1 if x == 1 else -1), 27, x + (1 if x == 1 else -1), 28, g + 1, 2)
    for z in (24, 25, 34, 35):
        _sandbags(c, 1, z, 1, z, g + 1, 1)
    truck(c, 10, g, 30, "east", "green", rng, cargo="createdeco:green_shipping_container")
    # tent x 12..26, z 39..46: white wool ridge tent over spruce frame with cots
    tx1, tx2, tz1, tz2 = 12, 26, 39, 46
    _pave(c, tx1, tz1, tx2, tz2, g, "minecraft:spruce_planks")
    zc = (tz1 + tz2) // 2
    for x in range(tx1, tx2 + 1):
        for z in range(tz1, tz2 + 1):
            dz = min(z - tz1, tz2 - z)
            hgt = g + 1 + min(dz + 1, 4)
            if x in (tx1, tx2):
                fill(c, x, g + 1, z, x, hgt, z, "minecraft:white_wool")
            put(c, x, hgt, z, "minecraft:white_wool")
    for x in (tx1, tx2):
        fill(c, x, g + 1, zc, x, g + 3, zc + 1, AIR)
    for z in range(tz1 + 1, tz2):
        hgt = g + 1 + min(min(z - tz1, tz2 - z) + 1, 4)
        fill(c, tx1 + 1, g + 1, z, tx2 - 1, hgt - 1, z, AIR)
    for x in range(tx1 + 1, tx2):
        for z in (tz1, tz2):
            put(c, x, g + 1, z, "minecraft:white_wool")
    put(c, (tx1 + tx2) // 2, g + 5, zc, "minecraft:red_wool")
    put(c, (tx1 + tx2) // 2 - 1, g + 5, zc, "minecraft:red_wool")
    put(c, (tx1 + tx2) // 2 + 1, g + 5, zc, "minecraft:red_wool")
    cot_rng = random.Random(5)
    for x in range(tx1 + 2, tx2 - 1, 2):
        for z, f in ((tz1 + 1, "north"), (tz2 - 1, "south")):
            if cot_rng.random() < 0.85:
                fz = z + (1 if f == "north" else -1)
                put(c, x, g + 1, fz, S("minecraft:white_bed", facing=f, part="foot", occupied=False))
                put(c, x, g + 1, z, S("minecraft:white_bed", facing=f, part="head", occupied=False))
                protect(c, (x, g + 1, fz), (x, g + 1, z))
    for x in range(tx1 + 2, tx2 - 1, 4):
        put(c, x + 1, g + 1, tz1 + 1, S("minecraft:iron_bars"))
        put(c, x + 1, g + 2, tz1 + 1, "supplementaries:jar")
        put(c, x + 1, g + 4, zc, lantern(True))
    loot(c, tx2 - 1, g + 1, zc + 1, "p12_city_hospital", facing="west")
    put(c, tx2 - 1, g + 1, zc - 1, S("refurbished_furniture:birch_storage_cabinet", facing="west", hinge="left", open=True))
    put(c, tx1 + 1, g + 1, zc - 1, S("mcwfurnitures:birch_modern_desk", facing="east", connection="single"))
    put(c, tx1 + 1, g + 2, zc - 1, S("cluttered:book_open", facing="east", waterlogged=False))
    # supply crates and a field table by the tent
    for x, z in ((9, 40), (9, 41), (10, 40), (29, 44), (30, 44), (29, 45)):
        crate_stack(c, x, g + 1, z, rng, 2)
    put(c, 30, g + 1, 40, S("refurbished_furniture:oak_table", north=False, south=False, east=False, west=False))
    put(c, 30, g + 2, 40, "supplementaries:jar")
    for x in (5, 31):
        fill(c, x, g + 1, 38, x, g + 4, 38, S("minecraft:iron_bars"))
        put(c, x, g + 5, 38, S("minecraft:lantern", hanging=False, waterlogged=False))
    _fence_line(c, 2, 46, 33, 46, g + 1, S("mcwfences:mesh_metal_fence", fencepart="bottom"))
    # --- landscaping and decay
    overgrow_ground(c, 0, 36, 35, 47, g, rng, 0.3, trees=2)
    overgrow_ground(c, 0, 1, 35, 9, g, rng, 0.25)
    weather(c, rng, 0.45, climate="temperate", glass_loss=0.3)
    return finish(c)


def _scorch(c, rng, x1, y1, z1, x2, y2, z2, p=0.55):
    """Fuligem e carvão: paredes e pisos atingidos pelo incêndio."""
    burnt = {"minecraft:white_concrete": "minecraft:gray_concrete", "minecraft:light_gray_concrete": "minecraft:gray_concrete",
             "minecraft:smooth_quartz": "minecraft:smooth_basalt", "minecraft:stripped_spruce_log": "minecraft:polished_basalt",
             "minecraft:birch_planks": "minecraft:blackstone", "minecraft:spruce_planks": "minecraft:blackstone",
             "minecraft:smooth_stone": "minecraft:blackstone", "minecraft:grass_block": "minecraft:coarse_dirt"}
    for (x, y, z), (name, pt, nbt) in list(c.blocks.items()):
        if not (x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2) or nbt or (x, y, z) in protected(c):
            continue
        if name in burnt and rng.random() < p:
            new = burnt[name]
            if new == "minecraft:polished_basalt":
                c.blocks[(x, y, z)] = (new, (("axis", "y"),), None)
            else:
                c.blocks[(x, y, z)] = (new, (), None)
        elif any(w in name for w in ("_window", "glass_pane", "_carpet", "sofa", "couch", "curtain", "_chair", "_table",
                                     "flower", "grass", "fern", "leaves")) and rng.random() < p:
            c.blocks[(x, y, z)] = (AIR, (), None)
            if is_air(c, x, y, z) and not is_air(c, x, y - 1, z) and rng.random() < 0.5 and not get(c, x, y - 1, z).endswith(("_pane", "_window")):
                put(c, x, y, z, S("supplementaries:ash", layers=str(rng.randint(1, 2))))


def _burnt_tree(c, x, y, z, rng):
    """Tronco carbonizado: base de basalto, fuste de carvalho-escuro e galhos secos sem folhas."""
    h = rng.randint(4, 7)
    put(c, x, y, z, S("minecraft:basalt", axis="y"))
    fill(c, x, y + 1, z, x, y + h - 1, z, S("minecraft:dark_oak_log", axis="y"))
    for d in rng.sample(list(H4), 2):
        dx, dz = VEC[d]
        put(c, x + dx, y + h - 2, z + dz, S("minecraft:dark_oak_log", axis="x" if dx else "z"))
        put(c, x + dx, y + h - 1, z + dz, S("minecraft:dark_oak_fence"))
    put(c, x, y - 1, z, "minecraft:coarse_dirt")
def build_residential_suburb_c() -> StructureCanvas:
    """Casa Moderna do Morro, atingida pelo incêndio florestal: volumes brancos de laje plana, o andar de cima
    em balanço sobre o terraço e a piscina usada pelos bombeiros. O fogo veio pelo leste: garagem e ala leste
    carbonizadas (fuligem, cinzas, árvores queimadas, carro calcinado), enquanto o jardim oeste sobreviveu.
    O caminhão dos bombeiros ficou na entrada com a mangueira ainda mergulhada na piscina. A família desceu
    ao porão: na sala-cofre, atrás da adega e do home theater, está o melhor baú."""
    rng = random.Random(120203)
    g = 5
    c = _canvas(44, 22, 44, g)
    W, ACC, GL = "minecraft:white_concrete", "minecraft:stripped_spruce_log", "minecraft:light_gray_stained_glass_pane"
    WOOD = S("minecraft:stripped_spruce_log", axis="y")
    FL = "minecraft:smooth_quartz"
    y0, y1 = g + 1, g + 5
    # --- basement shell x 9..26, z 10..21, floor g-4, feet g-3
    yb = g - 3
    fill(c, 9, g - 5, 10, 26, g, 21, "minecraft:light_gray_concrete")
    fill(c, 10, yb, 11, 25, g - 1, 20, AIR)
    fill(c, 10, yb - 1, 11, 25, yb - 1, 20, "minecraft:polished_andesite")
    # --- ground floor volume x 8..27 z 10..21
    fill(c, 8, g, 10, 27, g, 21, "minecraft:light_gray_concrete")
    fill(c, 9, g, 11, 26, g, 20, FL)
    for y in range(y0, y0 + 3):
        ring(c, 8, y, 10, 27, 21, W)
    # upper volume cantilevered south (z 10..24)
    fill(c, 8, g + 4, 10, 27, g + 4, 24, "minecraft:light_gray_concrete")
    fill(c, 9, g + 4, 11, 26, g + 4, 23, "minecraft:birch_planks")
    for y in range(y1, y1 + 3):
        ring(c, 8, y, 10, 27, 24, W)
    fill(c, 9, y1, 11, 26, y1 + 2, 23, AIR)
    # roof slab with a thin overhanging edge
    fill(c, 8, g + 8, 10, 27, g + 8, 24, "minecraft:light_gray_concrete")
    for x in range(7, 29):
        for z in range(9, 26):
            if x in (7, 28) or z in (9, 25):
                put(c, x, g + 8, z, slab("minecraft:smooth_quartz_slab", "top"))
    ring(c, 8, g + 9, 10, 27, 24, slab("minecraft:smooth_quartz_slab"))
    # wood-clad west end of the upper volume and timber fins on the south
    for z in range(10, 25):
        for y in range(y1, y1 + 3):
            put(c, 8, y, z, WOOD)
    for x in range(9, 27, 3):
        fill(c, x, y1, 25, x, y1 + 2, 25, WOOD)
    # glazing: ground south curtain wall (living), upper ribbon windows
    for x in range(9, 21):
        for y in range(y0, y0 + 3):
            put(c, x, y, 21, S(GL))
    for x in (12, 16, 20):
        fill(c, x, y0, 21, x, y0 + 2, 21, W)
    for x in range(9, 27):
        if x % 3:
            fill(c, x, y1, 24, x, y1 + 1, 24, S(GL))
    for z in range(12, 20):
        if z % 3:
            fill(c, 27, y0 + 1, z, 27, y0 + 1, z, S(GL))
            fill(c, 27, y1, z, 27, y1 + 1, z, S(GL))
            fill(c, 8, y0 + 1, z, 8, y0 + 1, z, S(GL))
    for x in range(10, 26, 4):
        fill(c, x, y0 + 1, 10, x + 1, y0 + 1, 10, S(GL))
        fill(c, x, y1, 10, x + 1, y1 + 1, 10, S(GL))
    # main entrance on the north (driveway side) and terrace doors on the south
    door(c, 18, y0, 10, "mcwdoors:dark_oak_modern_door", "south")
    for x in (14, 15):
        door(c, x, y0, 21, "mcwdoors:birch_glass_door", "north", "left" if x == 14 else "right")
    protect(c, (18, y0, 11), (18, y0 + 1, 11), (14, y0, 20), (15, y0, 20), (14, y0 + 1, 20), (15, y0 + 1, 20))
    put(c, 18, g, 9, "minecraft:smooth_stone")
    for x in (17, 18, 19):
        put(c, x, g + 4, 8, slab("minecraft:smooth_quartz_slab", "top"))
        put(c, x, g + 4, 9, slab("minecraft:smooth_quartz_slab", "top"))
    # slender columns under the cantilever
    for x in (8, 17, 27):
        fill(c, x, y0, 24, x, y0 + 2, 24, S("minecraft:quartz_pillar", axis="y"))
    fill(c, 9, g, 22, 26, g, 24, "minecraft:spruce_planks")
    # --- stairs: basement -> ground (z 11, x 15..18 rising east), ground -> upper (z 11, x 10..13 rising east)
    bst = _stairs(c, 15, 11, "east", yb, 4, "minecraft:polished_andesite_stairs", under="minecraft:light_gray_concrete")
    ust = _stairs(c, 10, 11, "east", y0, 4, "minecraft:smooth_quartz_stairs", under="minecraft:white_concrete")
    for px, pz in bst[:-1]:
        put(c, px, y0, pz + 1, S("minecraft:iron_bars"))
    for px, pz in ust[:-1]:
        put(c, px, y1, pz + 1, S("minecraft:iron_bars"))
    protect(c, (14, yb, 11), (14, yb + 1, 11), (19, y0, 11), (19, y0 + 1, 11), (9, y0, 11), (9, y0 + 1, 11), (14, y1, 11), (14, y1 + 1, 11))
    stair_used = set(bst) | set(ust) | {(15, 12), (16, 12), (17, 12), (10, 12), (11, 12), (12, 12), (14, 11), (19, 11), (9, 11)}
    # --- ground floor: open living/dining (x 9..20), kitchen and laundry east (x 22..26)
    _wall_with_door(c, 21, 11, 21, 20, y0, 3, W, [(21, 13), (21, 18)], None, "east")
    _wall_with_door(c, 22, 16, 26, 16, y0, 3, W, [], None, "south")
    living = _room(c, rng, 9, 11, 20, 20, y0, "living", [(14, 21), (15, 21), (18, 10), (21, 13), (21, 18)], wood="birch",
                   color="white", used=stair_used, light=CEIL)
    for x in (16, 18):
        if living.free(x, 16):
            living.place(x, 16, S("refurbished_furniture:birch_table", north=False, south=False, east=x == 16, west=x == 18))
    for x, z, f in ((16, 15, "south"), (18, 15, "south"), (16, 17, "north"), (18, 17, "north")):
        if living.free(x, z):
            living.place(x, z, S("refurbished_furniture:birch_chair", facing=f, tucked=False))
    _room(c, rng, 22, 11, 26, 15, y0, "kitchen", [(21, 13), (27, 15)], wood="birch", color="white", light=CEIL)
    _room(c, rng, 22, 17, 26, 20, y0, "bathroom", [(21, 18)], wood="birch", color="white", light=CEIL)
    # --- upper floor: corridor plan
    rooms, corr = plan_corridor(c, 9, 11, 26, 23, y1, 3, "x", 2, 6, W, "mcwdoors:birch_modern_door", rng,
                                ["bedroom", "bathroom", "bedroom", "office", "bedroom"], skip=set(ust) | {(14, 11)},
                                light=CEIL, wood="birch", color="light_gray", loot_rooms=[SUBURB_LOOT])
    corridor_dressing(c, corr, y1, 3, rng, CEIL)
    # --- basement: wine cellar, home cinema, panic room (x 10..25, z 11..20)
    _wall_with_door(c, 10, 14, 25, 14, yb, 3, "minecraft:light_gray_concrete", [(12, 14), (22, 14)], "mcwdoors:dark_oak_modern_door", "south")
    _wall_with_door(c, 18, 15, 18, 20, yb, 3, "minecraft:light_gray_concrete", [], None, "east")
    hall = Room(c, 10, 11, 25, 13, yb, 3)
    ceiling_lights(hall, CEIL, 4)
    put(c, 24, yb, 12, S("minecraft:barrel", facing="up", open=False))
    put(c, 25, yb, 12, S("refurbished_furniture:light_fridge", facing="west", open=False))
    put(c, 25, yb + 1, 12, S("refurbished_furniture:light_freezer", facing="west", open=False))
    cin = _room(c, rng, 10, 15, 17, 20, yb, "living", [(12, 14)], wood="dark_oak", color="red", light=None)
    for x in range(11, 17):
        put(c, x, yb + 2, 20, "minecraft:black_concrete")
    ceiling_lights(cin, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False), 4)
    # wine cellar racks inside the panic-room antechamber (x 19..25, z 15..20)
    for z in (16, 18, 20):
        for x in (19, 20):
            put(c, x, yb, z, S("minecraft:barrel", facing="east", open=False))
            put(c, x, yb + 1, z, S("minecraft:barrel", facing="east", open=False))
    # panic room: reinforced cell x 24..25, z 16..20 behind a metal door
    _wall_with_door(c, 23, 15, 23, 20, yb, 3, "minecraft:polished_deepslate", [(23, 17)], "mcwdoors:metal_reinforced_door", "east")
    put(c, 24, yb, 20, S("supplementaries:safe", facing="north", open=False))
    loot(c, 25, yb, 19, SUBURB_VAULT, facing="west")
    put(c, 25, yb, 16, S("minecraft:white_bed", facing="north", part="foot", occupied=False))
    put(c, 25, yb, 15, S("minecraft:white_bed", facing="north", part="head", occupied=False))
    protect(c, (25, yb, 16), (25, yb, 15))
    put(c, 24, yb, 16, S("minecraft:barrel", facing="up", open=False))
    put(c, 24, yb + 2, 18, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    put(c, 24, yb, 18, S("cluttered:briefcase_blank", facing="west", waterlogged=False))
    loot(c, 21, yb, 20, SUBURB_LOOT, facing="north", barrel=True)
    # --- garage x 28..36, z 12..21 (burnt)
    fill(c, 28, g, 12, 36, g, 21, "minecraft:smooth_stone")
    walls(c, 28, y0, 12, 36, y0 + 2, 21, W)
    fill(c, 29, y0, 13, 35, y0 + 2, 20, AIR)
    fill(c, 28, g + 4, 12, 36, g + 4, 21, "minecraft:light_gray_concrete")
    ring(c, 28, g + 5, 12, 36, 21, slab("minecraft:smooth_quartz_slab"))
    fill(c, 30, y0, 21, 34, y0 + 2, 21, AIR)
    door(c, 28, y0, 15, "mcwdoors:metal_door", "west")
    put(c, 27, y0, 15, AIR)
    put(c, 27, y0 + 1, 15, AIR)
    car(c, 32, g, 16, "south", "black", rng)
    # --- exterior: pool, deck, loungers, driveway, fire truck and hose
    fill(c, 9, g, 26, 26, g, 33, "minecraft:smooth_stone")
    fill(c, 11, g - 2, 27, 24, g, 31, "minecraft:light_blue_terracotta")
    fill(c, 12, g - 1, 28, 23, g, 30, "minecraft:water")
    for x in (12, 15, 18):
        put(c, x, y0, 32, S("refurbished_furniture:white_sofa", facing="north", shape="default"))
    put(c, 21, y0, 32, S("minecraft:white_bed", facing="east", part="foot", occupied=False))
    put(c, 22, y0, 32, S("minecraft:white_bed", facing="east", part="head", occupied=False))
    for x in (10, 25):
        fill(c, x, y0, 33, x, y0 + 2, 33, S("minecraft:birch_fence"))
        fill(c, x - 1, y0 + 3, 32, x + 1, y0 + 3, 34, "minecraft:white_wool")
    # terrace furniture under the cantilever
    for x, st in ((10, S("another_furniture:gray_sofa", facing="south", type="left")),
                  (11, S("another_furniture:gray_sofa", facing="south", type="middle")),
                  (12, S("another_furniture:gray_sofa", facing="south", type="right")),
                  (22, S("refurbished_furniture:black_grill", facing="south")),
                  (24, S("refurbished_furniture:blue_cooler", facing="south", open=True))):
        put(c, x, y0, 22, st)
    put(c, 11, y0, 23, S("mcwfurnitures:birch_coffee_table", connection="with_leg"))
    # driveway from the north edge to the garage and entrance
    _pave(c, 29, 1, 35, 11, g, "minecraft:smooth_stone", rng, "minecraft:andesite", 0.1)
    _pave(c, 17, 2, 19, 9, g, "mcwpaths:stone_flagstone")
    _pave(c, 20, 6, 28, 7, g, "mcwpaths:stone_flagstone")
    truck(c, 32, g, 5, "north", "red", rng, cargo="createdeco:red_shipping_container")
    for z in range(9, 26):
        if is_air(c, 37, g + 1, z):
            put(c, 37, g + 1, z, S("minecraft:chain", axis="z", waterlogged=False))
    for x in range(23, 38):
        if is_air(c, x, g + 1, 26):
            put(c, x, g + 1, 26, S("minecraft:chain", axis="x", waterlogged=False))
    put(c, 22, g + 1, 26, S("minecraft:chain", axis="x", waterlogged=False))
    for z in range(5, 9):
        put(c, 37, g + 1, z, S("minecraft:chain", axis="z", waterlogged=False))
    put(c, 36, g + 1, 5, S("minecraft:chain", axis="x", waterlogged=False))
    # hedges and gate around the lot (west survived), lamps along the driveway
    hedge(c, 2, g + 1, 2, 2, 40)
    hedge(c, 2, g + 1, 40, 27, 40)
    for x, z in ((17, 1), (19, 1)):
        fill(c, x, g + 1, z, x, g + 2, z, "minecraft:stone_bricks")
        put(c, x, g + 3, z, lantern(False))
    for z in (2, 8):
        street_lamp(c, 28, g, z, lit=False)
    for x, z, k in ((5, 8, "birch"), (5, 18, "oak"), (5, 30, "birch"), (13, 37, "oak")):
        tree(c, x, g + 1, z, k, random.Random(x * 7 + z))
    # --- the fire: east third scorched, burnt trees, ash
    _scorch(c, rng, 22, g, 0, 43, g + 9, 43, 0.6)
    _scorch(c, rng, 28, g, 0, 43, g + 9, 43, 0.85)
    for x, z in ((40, 6), (39, 17), (41, 27), (38, 35), (33, 38), (24, 37)):
        _burnt_tree(c, x, g + 1, z, random.Random(x + z))
    for _ in range(18):
        x, z = rng.randint(28, 43), rng.randint(0, 43)
        if is_air(c, x, g + 1, z) and get(c, x, g, z) in ("minecraft:coarse_dirt", "minecraft:grass_block"):
            put(c, x, g + 1, z, S("supplementaries:ash", layers=str(rng.randint(1, 3))))
    for x in range(29, 36):
        for z in range(13, 21):
            if rng.random() < 0.35:
                put(c, x, g + 4, z, AIR)
    overgrow_ground(c, 3, 1, 21, 39, g, rng, 0.3)
    weather(c, rng, 0.35, climate="temperate", glass_loss=0.2, roof_holes=False)
    return finish(c)


def _sos_roof(c, x1, y, z1):
    """Letras S O S em lã branca sobre uma laje de 5 de largura (X) e 11 de comprimento (Z)."""
    glyphs = {"S": ["###", "#..", "###", "..#", "###"], "O": ["###", "#.#", "#.#", "#.#", "###"]}
    z = z1
    for ch in "SOS":
        for r, row in enumerate(glyphs[ch]):
            for col, px in enumerate(row):
                if px == "#":
                    put(c, x1 + 4 - r, y, z + col, "minecraft:white_carpet")
        z += 4


# =============================================================================
# 2. HOSPITAL ABANDONADO (2 variações)
# =============================================================================
HOSP_LOOT, HOSP_PHARM, HOSP_VAULT = "p12_city_hospital", "p12_hospital_pharmacy", "p12_hospital_vault"
CHECKPOINT_LOOT = "p12_quarantine_checkpoint"
H_WALL, H_ACC, H_DOOR = "minecraft:white_concrete", "minecraft:light_blue_terracotta", "mcwdoors:metal_hospital_door"
def _dress_corridor(c, corr, y, h, rng, light):
    """corridor_dressing do kit seguido de limpeza das células do corredor em frente às portas
    (a decoração às vezes cai bem na frente de uma porta e tranca o cômodo)."""
    corridor_dressing(c, corr, y, h, rng, light)
    x1, z1, x2, z2 = corr
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if "door" in get(c, x, y, z) and not (x1 <= x <= x2 and z1 <= z <= z2):
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, nz = x + dx, z + dz
                    if x1 <= nx <= x2 and z1 <= nz <= z2:
                        put(c, nx, y, nz, AIR)
                        put(c, nx, y + 1, nz, AIR)
def _bed(c, x, y, z, facing, color="white"):
    """Cama simples: pé em (x, z), cabeceira no sentido `facing`."""
    dx, dz = VEC[facing]
    put(c, x, y, z, S(f"minecraft:{color}_bed", facing=facing, part="foot", occupied=False))
    put(c, x + dx, y, z + dz, S(f"minecraft:{color}_bed", facing=facing, part="head", occupied=False))
    protect(c, (x, y, z), (x + dx, y, z + dz))
def _bag(c, x, y, z, facing, color="gray"):
    """Saco de dormir/maca de campanha no chão (2 células)."""
    dx, dz = VEC[facing]
    if is_air(c, x, y, z) and is_air(c, x + dx, y, z + dz):
        put(c, x, y, z, S(f"camping:sleeping_bag_{color}", facing=facing, part="foot", occupied=False))
        put(c, x + dx, y, z + dz, S(f"camping:sleeping_bag_{color}", facing=facing, part="head", occupied=False))
def _iv_stand(c, x, y, z):
    """Suporte de soro: haste de grade, corrente e frasco."""
    put(c, x, y, z, S("minecraft:iron_bars"))
    put(c, x, y + 1, z, S("minecraft:chain", axis="y", waterlogged=False))
    put(c, x, y + 2, z, "supplementaries:jar")
def _curtain(c, x, y, z, facing, color="light_blue"):
    put(c, x, y, z, S(f"another_furniture:{color}_curtain", facing=facing, horizontal="single", open=False, vertical="down"))
    put(c, x, y + 1, z, S(f"another_furniture:{color}_curtain", facing=facing, horizontal="single", open=False, vertical="up"))
def _ambulance(c, x, g, z, facing, rng):
    """Ambulância 3x7: baú branco com faixa vermelha, cabine envidraçada, giroflex apagado e porta traseira aberta."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    for L in range(-3, 4):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            put(c, px, g + 1, pz, slab("minecraft:blackstone_slab") if L in (-2, 2) and W else "minecraft:white_concrete")
            if L <= 0:
                put(c, px, g + 2, pz, "minecraft:red_concrete" if W else AIR)
                put(c, px, g + 3, pz, "minecraft:white_concrete")
            elif L == 1:
                put(c, px, g + 2, pz, "minecraft:tinted_glass" if W else "minecraft:white_concrete")
                put(c, px, g + 3, pz, slab("minecraft:smooth_quartz_slab"))
            elif L == 2:
                put(c, px, g + 2, pz, slab("minecraft:smooth_quartz_slab"))
    for W, col in ((-1, "minecraft:red_stained_glass"), (1, "minecraft:blue_stained_glass")):
        put(c, x + rdx * W, g + 4, z + rdz * W, col)
    put(c, x - fdx * 3, g + 2, z - fdz * 3, AIR)
    put(c, x - fdx, g + 2, z - fdz, "minecraft:white_carpet")
    put(c, x, g + 2, z, "minecraft:white_carpet")
def _field_tent(c, x1, z1, x2, g, wool="minecraft:white_wool", door_x=None, cross=True):
    """Tenda de campanha com cumeeira em X, 5 de largura (z1..z1+4): paredes de 2, telhado em degraus de lã.
    Pontas abertas no centro; cruz vermelha no telhado."""
    z2 = z1 + 4
    for x in range(x1, x2 + 1):
        fill(c, x, g + 1, z1, x, g + 2, z1, wool)
        fill(c, x, g + 1, z2, x, g + 2, z2, wool)
        put(c, x, g + 3, z1 + 1, wool)
        put(c, x, g + 3, z2 - 1, wool)
        put(c, x, g + 4, z1 + 2, wool)
        fill(c, x, g + 1, z1 + 1, x, g + 2, z2 - 1, AIR)
        put(c, x, g + 3, z1 + 2, AIR)
    for x in (x1, x2):
        fill(c, x, g + 1, z1 + 1, x, g + 2, z2 - 1, wool)
        put(c, x, g + 3, z1 + 2, wool)
        fill(c, x, g + 1, z1 + 2, x, g + 2, z1 + 2, AIR)
        protect(c, (x, g + 1, z1 + 2), (x, g + 2, z1 + 2))
    if cross:
        xm = (x1 + x2) // 2
        for dx in (-1, 0, 1):
            put(c, xm + dx, g + 4, z1 + 2, "minecraft:red_wool")
        put(c, xm, g + 3, z1 + 1, "minecraft:red_wool")
        put(c, xm, g + 3, z2 - 1, "minecraft:red_wool")
    fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:spruce_planks")
def _q_fence(c, rng, x1, z1, x2, z2, g, gaps=(), fallen=0.08):
    """Cerca de quarentena: tela metálica de 2 de altura, arame farpado no topo e postes a cada 4 células.
    Trechos derrubados (fallen) deixam a tela caída no chão."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x, z) in gaps:
                continue
            k = x + z
            if k % 4 == 0:
                fill(c, x, g + 1, z, x, g + 3, z, S("minecraft:andesite_wall"))
                continue
            if rng.random() < fallen:
                put(c, x, g + 1, z, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=False,
                                     powered=False, waterlogged=False))
                continue
            for y in (g + 1, g + 2):
                put(c, x, y, z, S("createdeco:iron_mesh_fence", up="true"))
            put(c, x, g + 3, z, S("createaddition:barbed_wire", facing="north" if x1 == x2 else "east",
                                  vertical=False, waterlogged=False))
def _jersey(c, x1, z1, x2, z2, g, gaps=()):
    """Barreiras de concreto tipo New Jersey com faixa de alerta."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x, z) not in gaps:
                put(c, x, g + 1, z, "factory_blocks:hazard" if (x + z) % 3 == 0 else "minecraft:smooth_stone")
                put(c, x, g + 2, z, slab("minecraft:smooth_stone_slab"))
def _helipad(c, cx, y, cz, r=6):
    """Heliponto pintado na laje: anel amarelo, H branco e balizas apagadas."""
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            d = (dx * dx + dz * dz) ** 0.5
            if r - 0.6 <= d <= r + 0.4:
                put(c, cx + dx, y, cz + dz, "minecraft:yellow_concrete")
            elif d < r - 0.6:
                put(c, cx + dx, y, cz + dz, "minecraft:gray_concrete")
    for dz in range(-3, 4):
        put(c, cx - 2, y, cz + dz, "minecraft:white_concrete")
        put(c, cx + 2, y, cz + dz, "minecraft:white_concrete")
    for dx in (-1, 0, 1):
        put(c, cx + dx, y, cz, "minecraft:white_concrete")
    for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r), (4, 4), (-4, 4), (4, -4), (-4, -4)):
        put(c, cx + dx, y, cz + dz, S("minecraft:redstone_lamp", lit=False))
def _windsock(c, x, y, z, d="east"):
    fill(c, x, y, z, x, y + 3, z, S("minecraft:iron_bars"))
    dx, dz = VEC[d]
    put(c, x + dx, y + 3, z + dz, "minecraft:orange_wool")
    put(c, x + 2 * dx, y + 3, z + 2 * dz, "minecraft:white_wool")
    put(c, x + 3 * dx, y + 2, z + 3 * dz, "minecraft:orange_wool")
def _red_cross(c, x, y, z, axis="z", size=2):
    """Cruz vermelha sobre fundo branco na fachada (plano x=const se axis='z')."""
    for a in range(-size - 1, size + 2):
        for b in range(-size - 1, size + 2):
            px, pz = (x, z + a) if axis == "z" else (x + a, z)
            cross = (abs(a) <= size and abs(b) <= size // 2) or (abs(b) <= size and abs(a) <= size // 2)
            put(c, px, y + b, pz, "minecraft:red_concrete" if cross else "minecraft:white_concrete")
def _sign(c, x, y, z, facing, kind="attention"):
    put(c, x, y, z, S(f"immersiveengineering:warning_sign_{kind}", facing=facing))
def build_abandoned_hospital_a() -> StructureCanvas:
    """Hospital Regional São Lucas, centro de quarentena da epidemia. A emergência lotou: o pronto-socorro virou
    sala de triagem em zonas vermelha, amarela e verde, e as macas transbordaram para os corredores das
    enfermarias. O exército cercou o terreno com tela e arame farpado, montou um posto de controle e tendas de
    descontaminação no pátio leste. Os últimos pacientes saíram de helicóptero pelo heliponto do telhado. A
    escada do subsolo foi lacrada; só o poço do elevador, com a escada de manutenção, desce ao necrotério, à
    sala do gerador alagada e ao cofre de medicamentos controlados, onde está o melhor baú."""
    rng = random.Random(120301)
    g = 5
    c = _canvas(60, 27, 54, g)
    st = HOSPITAL_WHITE
    yb = g - 3
    # --- subsolo (pés em g-3): necrotério, gerador alagado, depósito, cofre
    fill(c, 19, g - 4, 7, 46, g - 1, 21, "minecraft:light_gray_concrete")
    fill(c, 20, yb, 8, 45, g - 1, 20, AIR)
    fill(c, 20, yb - 1, 8, 45, yb - 1, 20, "minecraft:polished_andesite")
    # --- bloco principal: 3 pavimentos, 42 x 17
    b = Building(c, 6, 6, 47, 22, g, 3, 4, st, rng)
    b.shell()
    skip = {(x, 21, 0) for x in range(16, 38)}
    b.windows(pattern="bay", floors=[0], skip=skip)
    b.windows(pattern="ribbon", floors=[1, 2], sides=("north", "south", "west"))
    b.windows(pattern="pairs", floors=[1, 2], sides=("east",))
    core = b.stair_core(8, 8, "x")
    shaft = {(44, 8), (45, 8), (44, 9), (45, 9)}
    conn = {(26, 16), (27, 16)}
    kinds = [["pharmacy", "clinic", "office", "storage", "clinic", "bathroom", "office", "clinic"],
             ["ward", "ward", "bathroom", "ward", "clinic", "ward", "storage", "ward"]]
    floor_rooms = []
    for i in range(2):
        y = b.fy(i) + 1
        rooms, corr = plan_corridor(c, 8, 8, 45, 20, y, 3, "x", 2, 6, st.interior, H_DOOR, rng, kinds[i],
                                    skip=core | shaft | (conn if i == 0 else set()), light=CEIL, wood="birch",
                                    color="light_blue", loot_rooms=[HOSP_LOOT] if i == 0 else [HOSP_LOOT, HOSP_LOOT])
        _dress_corridor(c, corr, y, 3, rng, CEIL)
        floor_rooms.append(rooms)
    for r in floor_rooms[0]:
        if r.kind == "pharmacy":
            place_room_loot(r, HOSP_PHARM)
            break
    # macas excedentes no corredor do 1º andar (fora das portas)
    y1 = b.fy(1) + 1
    for x in range(15, 42, 5):
        if all(is_air(c, xx, y1, 13) and "door" not in get(c, xx, y1, 12) for xx in (x, x + 1)):
            _bed(c, x, y1, 13, "west", "light_blue")
            if is_air(c, x + 2, y1, 13) and "door" not in get(c, x + 2, y1, 12):
                _iv_stand(c, x + 2, y1, 13)
    # --- 2º andar: enfermarias e UTI a oeste, centro cirúrgico a leste
    y2 = b.fy(2) + 1
    rooms2, corr2 = plan_corridor(c, 8, 8, 29, 20, y2, 3, "x", 2, 6, st.interior, H_DOOR, rng,
                                  ["ward", "office", "bathroom", "storage"], skip=core, light=CEIL, wood="birch",
                                  color="light_blue", loot_rooms=[HOSP_LOOT])
    _dress_corridor(c, corr2, y2, 3, rng, CEIL)
    _wall_with_door(c, 30, 8, 30, 12, y2, 3, st.interior, [], None, "east")
    _wall_with_door(c, 30, 15, 30, 20, y2, 3, st.interior, [], None, "east")
    _wall_with_door(c, 31, 12, 43, 12, y2, 3, st.interior, [], None, "south")
    _wall_with_door(c, 43, 8, 43, 11, y2, 3, st.interior, [], None, "east")
    _wall_with_door(c, 31, 15, 45, 15, y2, 3, st.interior, [], None, "south")
    _wall_with_door(c, 37, 16, 37, 20, y2, 3, st.interior, [], None, "east")
    for x in (36, 37):
        door(c, x, y2, 12, H_DOOR, "south", "left" if x == 36 else "right")
    for x in (32, 33, 34, 40, 41):
        put(c, x, y2 + 1, 12, S("minecraft:light_blue_stained_glass_pane"))
    # sala de cirurgia
    for x in (35, 36, 37):
        put(c, x, y2, 9, slab("minecraft:smooth_quartz_slab", "top"))
        put(c, x, y2 + 1, 9, "minecraft:white_carpet")
    put(c, 36, y2 + 2, 9, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    put(c, 33, y2 + 2, 10, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    put(c, 39, y2 + 2, 10, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    put(c, 39, y2, 8, "factory_blocks:metalbox")
    put(c, 39, y2 + 1, 8, S("refurbished_furniture:computer", facing="south", powered=False))
    put(c, 40, y2, 8, S("minecraft:iron_bars"))
    put(c, 40, y2 + 1, 8, S("minecraft:chain", axis="y", waterlogged=False))
    put(c, 33, y2, 8, S("refurbished_furniture:birch_desk", facing="south", left=False, right=False))
    put(c, 33, y2 + 1, 8, S("cluttered:vial_stand", facing="south", waterlogged=False))
    for x in (31, 32):
        put(c, x, y2, 8, S("refurbished_furniture:white_basin", facing="south"))
    for x, z in ((36, 10), (37, 10), (34, 9)):
        put(c, x, y2, z, "minecraft:red_carpet")
    _iv_stand(c, 38, y2, 10)
    _spill(c, rng, 31, 8, 42, 11, y2, ["minecraft:white_carpet", "minecraft:light_blue_carpet", "supplementaries:book_pile"], 5)
    ceiling_lights(Room(c, 31, 13, 45, 14, y2, 3), CEIL, 5)
    _room(c, rng, 31, 16, 36, 20, y2, "pharmacy", [(33, 15)], wood="birch", color="white", light=CEIL)
    door(c, 33, y2, 15, H_DOOR, "south")
    put(c, 31, y2, 20, "minecraft:cauldron")
    loot(c, 32, y2, 20, HOSP_PHARM, facing="north")
    _room(c, rng, 38, 16, 45, 20, y2, "ward", [(41, 15)], wood="birch", color="white", light=CEIL)
    door(c, 41, y2, 15, H_DOOR, "south")
    # --- poço do elevador com escada de manutenção (único acesso ao subsolo)
    levels = [yb, b.fy(0) + 1, b.fy(1) + 1, y2]
    for y in levels:
        fill(c, 43, y, 8, 43, y + 2, 9, st.interior)
        fill(c, 44, y, 10, 45, y + 2, 10, st.interior)
        fill(c, 44, y, 8, 44, y + 2, 9, AIR)
        put(c, 44, y, 10, AIR)
        put(c, 44, y + 1, 10, AIR)
        protect(c, (44, y, 10), (44, y + 1, 10), (44, y, 9), (44, y + 1, 9))
        _sign(c, 45, y + 1, 11, "south", "falling")
    for y in (g, b.fy(1), b.fy(2)):
        fill(c, 45, y, 9, 45, y, 9, "minecraft:white_concrete")
    _ladder(c, 45, 8, yb, b.fy(2), "west")
    put(c, 44, yb, 8, "minecraft:iron_block")
    put(c, 44, yb + 1, 8, S("minecraft:iron_trapdoor", facing="south", half="bottom", open=False, powered=False, waterlogged=False))
    # alçapão lacrado da escada do subsolo, junto ao núcleo de escadas
    put(c, 10, g, 11, S("minecraft:iron_trapdoor", facing="north", half="top", open=False, powered=False, waterlogged=False))
    put(c, 11, g + 1, 11, S("supplementaries:sack", open=False))
    put(c, 12, g + 1, 11, S("minecraft:chain", axis="x", waterlogged=False))
    # --- subsolo: corredor z 13..14
    _wall_with_door(c, 20, 12, 42, 12, yb, 3, "minecraft:light_gray_concrete", [], None, "south")
    _wall_with_door(c, 20, 15, 45, 15, yb, 3, "minecraft:light_gray_concrete", [], None, "south")
    _wall_with_door(c, 30, 8, 30, 11, yb, 3, "minecraft:light_gray_concrete", [], None, "east")
    _wall_with_door(c, 42, 8, 42, 11, yb, 3, "minecraft:light_gray_concrete", [], None, "east")
    _wall_with_door(c, 27, 16, 27, 20, yb, 3, "minecraft:polished_deepslate", [], None, "east")
    ceiling_lights(Room(c, 20, 13, 45, 14, yb, 3), CEIL, 5)
    store = _room(c, rng, 20, 8, 29, 11, yb, "storage", [(25, 12)], wood="birch", light=CEIL)
    door(c, 25, yb, 12, H_DOOR, "north")
    place_room_loot(store, HOSP_LOOT, barrel=True)
    gen = _room(c, rng, 31, 8, 41, 11, yb, "generator", [(36, 12)], light=CEIL)
    door(c, 36, yb, 12, "mcwdoors:metal_reinforced_door", "north")
    _sign(c, 35, yb + 1, 13, "north", "electric")
    for x in range(31, 42):
        for z in range(8, 12):
            if is_air(c, x, yb, z) and (x, z) != (36, 11):
                put(c, x, yb, z, "minecraft:water")
    # rampa de escombros da escada lacrada no fim oeste do corredor
    for z in (13, 14):
        put(c, 20, yb, z, "minecraft:gravel")
        put(c, 20, yb + 1, z, "minecraft:cobblestone")
        put(c, 20, yb + 2, z, "minecraft:gravel")
        put(c, 21, yb, z, stair("minecraft:cobblestone_stairs", "west"))
    # necrotério: gavetas frias na parede sul, mesas de autópsia, sacos de corpos
    morgue = Room(c, 28, 16, 45, 20, yb, 3, doors=[(36, 15)])
    door(c, 36, yb, 15, H_DOOR, "south")
    for x in range(29, 45):
        if x in (36,):
            continue
        for y in (yb, yb + 1):
            put(c, x, y, 20, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=True, powered=False, waterlogged=False))
        put(c, x, yb + 2, 20, "minecraft:polished_andesite")
    for x in (32, 33, 40, 41):
        put(c, x, yb, 18, slab("minecraft:smooth_stone_slab", "top"))
    put(c, 33, yb + 1, 18, "minecraft:white_carpet")
    _bag(c, 29, yb, 17, "east", "black")
    _bag(c, 43, yb, 17, "west", "black")
    _bag(c, 38, yb, 16, "east", "black")
    ceiling_lights(morgue, CEIL, 4)
    # cofre de controlados: atrás do necrotério, porta reforçada
    door(c, 27, yb, 18, "mcwdoors:metal_reinforced_door", "west")
    loot(c, 20, yb, 18, HOSP_VAULT, facing="east")
    put(c, 20, yb, 17, S("supplementaries:safe", facing="east", open=False))
    for z in (16, 20):
        for x in (21, 22, 23, 24):
            put(c, x, yb, z, S("refurbished_furniture:birch_storage_cabinet", facing="south" if z == 16 else "north",
                               hinge="left", open=rng.random() < 0.5))
            put(c, x, yb + 1, z, S("cluttered:assorted_glass_jars", facing="south" if z == 16 else "north", waterlogged=False))
    put(c, 23, yb + 2, 18, S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=False))
    _sign(c, 28, yb + 1, 17, "east", "attention")
    # --- telhado: heliponto, casa de máquinas, acesso por escada de marinheiro
    b.flat_roof(parapet=True, details=False)
    t = b.top
    _helipad(c, 37, t, 14, 6)
    _windsock(c, 45, t + 1, 20)
    hvac(c, 18, t + 1, 10, 3, 2, rng)
    hvac(c, 22, t + 1, 16, 2, 2, rng)
    walls(c, 7, t + 1, 10, 10, t + 3, 13, st.wall)
    fill(c, 7, t + 4, 10, 10, t + 4, 13, "minecraft:light_gray_concrete")
    fill(c, 8, t + 1, 11, 9, t + 3, 12, AIR)
    door(c, 9, t + 1, 13, H_DOOR, "south")
    _ladder(c, 8, 11, y2, t + 1, "east")
    for x, z in ((34, 11), (40, 17)):
        crate_stack(c, x, t + 1, z, rng, 2)
    put(c, 37, t + 1, 17, "minecraft:white_carpet")
    put(c, 37, t + 1, 18, "minecraft:white_carpet")
    _sandbags(c, 31, 20, 33, 20, t + 1, 1)
    loot(c, 41, t + 1, 11, HOSP_LOOT, facing="west", barrel=True)
    _red_cross(c, 47, g + 8, 14, "z", 2)
    # --- pronto-socorro / triagem (térreo sul, pé-direito 5)
    x1, x2, z1, z2 = 16, 37, 23, 34
    fill(c, x1, g, z1, x2, g, z2, "minecraft:light_gray_concrete")
    fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:polished_diorite")
    for y in range(g + 1, g + 6):
        ring(c, x1, y, z1, x2, z2, H_WALL)
    ring(c, x1, g + 1, z1, x2, z2, H_ACC)
    fill(c, x1, g + 6, z1, x2, g + 6, z2, "minecraft:light_gray_concrete")
    ring(c, x1, g + 7, z1, x2, z2, S("minecraft:diorite_wall"))
    for z in range(z1 + 2, z2 - 1, 2):
        for x in (x1, x2):
            fill(c, x, g + 2, z, x, g + 4, z, S("minecraft:light_blue_stained_glass_pane"))
    # ligação com o bloco principal
    for z in (21, 22, 23):
        fill(c, 26, g + 1, z, 27, g + 3, z, AIR)
        fill(c, 26, g, z, 27, g, z, "minecraft:polished_diorite")
        protect(c, (26, g + 1, z), (27, g + 1, z), (26, g + 2, z), (27, g + 2, z))
    fill(c, 25, g + 1, 22, 25, g + 3, 22, H_WALL)
    fill(c, 28, g + 1, 22, 28, g + 3, 22, H_WALL)
    fill(c, 25, g + 4, 22, 28, g + 4, 22, "minecraft:light_gray_concrete")
    for x in (26, 27):
        door(c, x, g + 1, 21, H_DOOR, "south", "left" if x == 26 else "right")
    # baia das ambulâncias (cortinas de tiras) e entrada de pedestres
    fill(c, 19, g + 1, z2, 23, g + 3, z2, AIR)
    for x in range(19, 24):
        put(c, x, g + 3, z2, S("immersiveengineering:strip_curtain", ceiling_attached=True, facing="south"))
        protect(c, (x, g + 1, z2), (x, g + 2, z2))
    fill(c, 19, g + 4, z2, 23, g + 4, z2, "factory_blocks:hazard")
    for x in (31, 32):
        door(c, x, g + 1, z2, "mcwdoors:birch_glass_door", "north", "left" if x == 31 else "right")
        protect(c, (x, g + 1, z2 - 1), (x, g + 2, z2 - 1))
    # zona vermelha (leitos com cortinas), zona amarela (macas), zona verde (espera) e recepção
    for x in (18, 20, 22):
        _bed(c, x, g + 1, 25, "north", "white")
        if x != 22:
            _iv_stand(c, x + 1, g + 1, 26)
    for x in (19, 21, 23):
        _curtain(c, x, g + 1, 24, "south", "red")
        _curtain(c, x, g + 1, 25, "south", "red")
    for x in (29, 31, 33, 35):
        _bed(c, x, g + 1, 25, "north", "yellow")
    for x in (30, 34):
        _curtain(c, x, g + 1, 24, "south", "yellow")
    for x in range(17, 25):
        put(c, x, g, 28, "minecraft:red_terracotta")
    for x in range(28, 37):
        put(c, x, g, 28, "minecraft:yellow_terracotta")
    for x in range(17, 26):
        put(c, x, g, 33, "minecraft:lime_terracotta")
    for z in (30, 32):
        for x in range(18, 25):
            if x != 21:
                put(c, x, g + 1, z, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    _bag(c, 25, g + 1, 30, "south", "green")
    _bag(c, 17, g + 1, 29, "east", "gray")
    for x in range(29, 35):
        put(c, x, g + 1, 31, S("mcwfurnitures:birch_counter", facing="north"))
    put(c, 30, g + 2, 31, S("refurbished_furniture:computer", facing="south", powered=False))
    put(c, 33, g + 2, 31, "another_furniture:service_bell")
    put(c, 31, g + 1, 32, S("refurbished_furniture:birch_chair", facing="north", tucked=False))
    loot(c, 34, g + 1, 33, HOSP_LOOT, facing="north")
    put(c, 29, g + 1, 33, S("refurbished_furniture:birch_storage_cabinet", facing="north", hinge="left", open=True))
    _sign(c, 30, g + 3, 23, "south", "attention")
    _spill(c, rng, 17, 26, 36, 33, g + 1, ["minecraft:white_carpet", "minecraft:light_blue_carpet",
                                           S("cluttered:book_open", facing="north", waterlogged=False)], 10)
    ceiling_lights(Room(c, 17, 24, 36, 33, g + 1, 5), CEIL, 4)
    # marquise da ambulância
    fill(c, 17, g + 5, 35, 26, g + 5, 41, slab("minecraft:smooth_quartz_slab", "top"))
    for x, z in ((17, 41), (26, 41)):
        fill(c, x, g + 1, z, x, g + 4, z, S("minecraft:quartz_pillar", axis="y"))
    fill(c, 17, g, 35, 26, g, 45, "minecraft:gray_concrete")
    _ambulance(c, 21, g, 38, "south", rng)
    # --- rua, calçada e estacionamento
    _road(c, 0, 47, 59, 52, g, "x", rng)
    _pave(c, 0, 45, 59, 46, g, "minecraft:smooth_stone", rng, "minecraft:cobblestone", 0.08)
    for x in (6, 34, 52):
        street_lamp(c, x, g, 45, lit=False)
    _pave(c, 1, 24, 13, 42, g, "minecraft:gray_concrete", rng, "minecraft:andesite", 0.1)
    for z in range(25, 42, 4):
        fill(c, 4, g, z, 10, g, z, "minecraft:white_concrete")
    car(c, 7, g, 27, "east", "red", rng)
    car(c, 7, g, 35, "west", "light_gray", rng)
    car(c, 8, g, 39, "east", "blue", rng)
    # --- cerca de quarentena, posto de controle e descontaminação
    gate = {(x, 43) for x in range(17, 27)}
    _q_fence(c, rng, 1, 43, 58, 43, g, gaps=gate)
    _q_fence(c, rng, 0, 24, 0, 42, g)
    _q_fence(c, rng, 59, 24, 59, 42, g)
    _jersey(c, 17, 44, 26, 44, g, gaps={(x, 44) for x in range(19, 25)})
    fill(c, 18, g + 1, 43, 18, g + 2, 43, S("minecraft:andesite_wall"))
    for k, y in enumerate(range(g + 3, g + 7)):
        put(c, 18, y, 43, "minecraft:red_wool" if k % 2 == 0 else "minecraft:white_wool")
    _sandbags(c, 14, 42, 16, 42, g + 1, 2)
    _sandbags(c, 27, 42, 27, 39, g + 1, 2)
    # guarita
    walls(c, 28, g + 1, 38, 31, g + 3, 41, "minecraft:green_terracotta")
    fill(c, 29, g + 1, 39, 30, g + 3, 40, AIR)
    fill(c, 28, g + 4, 38, 31, g + 4, 41, slab("minecraft:smooth_stone_slab"))
    for x in (29, 30):
        put(c, x, g + 2, 41, S("minecraft:glass_pane"))
    door(c, 31, g + 1, 39, "mcwdoors:metal_door", "east")
    loot(c, 29, g + 1, 39, CHECKPOINT_LOOT, facing="south")
    put(c, 30, g + 1, 40, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    # tendas de descontaminação no pátio leste
    _field_tent(c, 41, 25, 49, g)
    _field_tent(c, 41, 32, 49, g)
    for x in (43, 45, 47):
        _bag(c, x, g + 1, 26, "south", "light_gray" if x != 45 else "gray")
        if x != 45:
            _bag(c, x, g + 1, 33, "south", "light_gray")
    _iv_stand(c, 44, g + 1, 34)
    put(c, 46, g + 1, 35, S("refurbished_furniture:birch_crate", open=True))
    truck(c, 54, g, 32, "north", "green", rng, cargo="createdeco:green_shipping_container")
    for x, z in ((51, 26), (52, 38), (40, 39)):
        crate_stack(c, x, g + 1, z, rng, 2)
    _puddle(c, 45, 40, 1, g, rng)
    # --- paisagismo: gramado norte, sebes, árvores e bancos
    hedge(c, 2, g + 1, 2, 57, 2)
    for x, k in ((3, "oak"), (16, "birch"), (30, "oak"), (52, "birch")):
        tree(c, x, g + 1, 4 if x % 2 else 3, k, random.Random(x))
    for x in (2, 53, 57):
        tree(c, x, g + 1, 20, "oak", random.Random(x + 99))
    bench(c, 38, g + 1, 42, "north", 2, "spruce")
    overgrow_ground(c, 0, 0, 59, 23, g, rng, 0.35)
    overgrow_ground(c, 38, 24, 58, 42, g, rng, 0.25)
    weather(c, rng, 0.45, climate="temperate", glass_loss=0.35, roof_holes=False)
    return finish(c)
HOSP_TOWER = HOSPITAL_WHITE.with_(wall="minecraft:light_gray_concrete", accent="minecraft:cyan_terracotta",
                                  pilaster="minecraft:white_concrete", glass="minecraft:cyan_stained_glass_pane",
                                  lobby_floor="minecraft:polished_andesite", ledges=True)
def _helicopter_wreck(c, x1, y, z1, rng, table):
    """Helicóptero de resgate caído de barriga: cabine 6x4 (bico a oeste), cauda partida pendurada no
    parapeito leste, rotor torto e uma pá cravada na laje. Dentro, a maca e o baú de resgate."""
    x2, z2 = x1 + 5, z1 + 3
    for xx in range(x1, x2 + 1):
        for zz in range(z1, z2 + 1):
            for yy in range(y, y + 3):
                edge = xx in (x1, x2) or zz in (z1, z2)
                put(c, xx, yy, zz, ("minecraft:white_concrete" if yy == y + 1 else "minecraft:red_concrete") if edge else AIR)
            put(c, xx, y + 3, zz, slab("minecraft:smooth_stone_slab") if xx in (x1, x2) or zz in (z1, z2) else "minecraft:red_concrete")
    for zz in (z1 + 1, z1 + 2):
        fill(c, x1, y + 1, zz, x1, y + 2, zz, "minecraft:light_blue_stained_glass")
        put(c, x1 - 1, y, zz, slab("minecraft:smooth_stone_slab"))
    put(c, x1 + 1, y + 1, z1, "minecraft:tinted_glass")
    put(c, x1 + 1, y + 1, z2, AIR)
    for xx in (x1 + 2, x1 + 3):
        put(c, xx, y, z2, AIR)
        put(c, xx, y + 1, z2, AIR)
        protect(c, (xx, y, z2), (xx, y + 1, z2))
    # esquis: o do sul amassado
    fill(c, x1, y, z1 - 1, x2, y, z1 - 1, S("minecraft:iron_bars"))
    for xx in (x1, x1 + 4):
        put(c, xx, y, z2 + 1, S("minecraft:iron_bars"))
    # cauda: viga para leste, partida no parapeito
    zc = z1 + 1
    for k, xx in enumerate(range(x2 + 1, x2 + 9)):
        yy = y + 2 if k < 6 else y + 1 - (k - 6)
        put(c, xx, yy, zc, "minecraft:red_concrete" if k % 3 else "minecraft:white_concrete")
    put(c, x2 + 8, y, zc + 1, S("minecraft:iron_bars"))
    put(c, x2 + 8, y - 1, zc + 1, S("minecraft:iron_bars"))
    # mastro e rotor
    mx = x1 + 3
    put(c, mx, y + 4, zc, S("minecraft:chain", axis="y", waterlogged=False))
    for xx in range(mx - 4, mx + 5):
        if xx != mx:
            put(c, xx, y + 5, zc, slab("minecraft:polished_blackstone_slab"))
    put(c, mx, y + 5, zc, "minecraft:iron_block")
    for zz in range(zc + 1, zc + 4):
        put(c, mx, y + 5, zz, slab("minecraft:polished_blackstone_slab"))
    for k, zz in enumerate(range(zc - 1, zc - 4, -1)):
        put(c, mx - k, y + 4 - k, zz, slab("minecraft:polished_blackstone_slab"))
    # interior: banco do piloto, maca, baú de resgate
    put(c, x1 + 1, y, z1 + 1, S("refurbished_furniture:birch_chair", facing="west", tucked=False))
    put(c, x1 + 3, y, z1 + 1, "minecraft:white_carpet")
    put(c, x1 + 2, y, z1 + 1, "minecraft:white_carpet")
    loot(c, x1 + 4, y, z1 + 1, table, facing="south")
    put(c, x1 + 4, y, z1 + 2, S("cluttered:briefcase_blank", facing="west", waterlogged=False))
def build_abandoned_hospital_b() -> StructureCanvas:
    """Torre Médica Santa Clara, seis andares. Na evacuação, o helicóptero de resgate perdeu o rotor e caiu
    sobre o heliponto: a cauda ficou pendurada no parapeito, uma pá despencou no estacionamento e o fogo
    enegreceu o último andar. Sem saída pelo alto, o exército transferiu os pacientes para um hospital de
    campanha no estacionamento, cercado por um muro de contêineres com arame farpado; um contêiner
    refrigerado virou necrotério. O gerador a diesel do subsolo ainda tem combustível derramado. O melhor
    baú é a maleta de resgate dentro do helicóptero, no alto da torre, depois de seis lances de escada e da
    escada de marinheiro da casa de máquinas."""
    rng = random.Random(120302)
    g = 5
    c = _canvas(48, 36, 48, g)
    st = HOSP_TOWER
    yb = g - 3
    # --- subsolo: sala do gerador e depósito
    fill(c, 5, g - 4, 7, 24, g - 1, 21, "minecraft:light_gray_concrete")
    fill(c, 6, yb, 8, 23, g - 1, 20, AIR)
    fill(c, 6, yb - 1, 8, 23, yb - 1, 20, "minecraft:polished_andesite")
    # --- torre: 6 pavimentos de 4
    b = Building(c, 4, 6, 25, 22, g, 6, 4, st, rng, bay=3)
    b.shell()
    b.windows(pattern="pairs", floors=[0])
    b.windows(pattern="bay", floors=[1, 2, 3, 4, 5])
    b.entrance("south", 15, 2, canopy=True, door_block="mcwdoors:birch_glass_door")
    core = b.stair_core(6, 8, "x")
    bst = _stairs(c, 18, 8, "west", yb, 4, "minecraft:polished_andesite_stairs", under="minecraft:light_gray_concrete")
    protect(c, (19, yb, 8), (19, yb + 1, 8), (14, g + 1, 8), (14, g + 2, 8))
    for x in (16, 17, 18):
        put(c, x, g + 1, 9, S("minecraft:iron_bars"))
    put(c, 19, g + 1, 8, S("minecraft:iron_bars"))
    # --- térreo: saguão de triagem em planta livre
    y0 = g + 1
    lobby = Room(c, 6, 8, 23, 20, y0, 3)
    ceiling_lights(lobby, CEIL, 4)
    for z in range(15, 20):
        for x in (7, 9):
            if z != 17:
                put(c, x, y0, z, S("refurbished_furniture:birch_chair", facing="east", tucked=False))
    for x in range(17, 22):
        put(c, x, y0, 16, S("mcwfurnitures:birch_counter", facing="south"))
    put(c, 17, y0 + 1, 16, S("refurbished_furniture:computer", facing="south", powered=False))
    put(c, 20, y0 + 1, 16, "another_furniture:service_bell")
    put(c, 19, y0, 15, S("refurbished_furniture:birch_chair", facing="south", tucked=False))
    loot(c, 21, y0, 15, HOSP_LOOT, facing="south")
    for z in (9, 12):
        _bed(c, 22, y0, z, "east", "white")
        _curtain(c, 22, y0, z + 1, "west", "cyan")
        _curtain(c, 23, y0, z + 1, "west", "cyan")
    _iv_stand(c, 21, y0, 10)
    _bag(c, 12, y0, 12, "east", "gray")
    _bag(c, 12, y0, 14, "east", "light_gray")
    _bag(c, 10, y0, 11, "south", "gray")
    _spill(c, rng, 6, 10, 23, 20, y0, ["minecraft:white_carpet", "minecraft:cyan_carpet",
                                       S("cluttered:book_open", facing="north", waterlogged=False)], 10)
    _sign(c, 13, y0 + 1, 8, "south", "attention")
    # --- andares 1-5
    plans = [(["pharmacy", "lab", "storage", "office"], [HOSP_PHARM]),
             (["ward", "ward", "bathroom", "ward"], [HOSP_LOOT]),
             (["ward", "clinic", "ward", "bathroom"], [HOSP_LOOT]),
             (["ward", "ward", "clinic", "storage"], [HOSP_PHARM]),
             (["office", "living", "kitchen", "office"], [HOSP_LOOT])]
    for i, (kinds, lt) in enumerate(plans, start=1):
        y = b.fy(i) + 1
        rooms, corr = plan_corridor(c, 6, 8, 23, 20, y, 3, "x", 2, 5, st.interior, st.door, rng, kinds, skip=core,
                                    light=CEIL, wood="birch", color="cyan", loot_rooms=lt)
        _dress_corridor(c, corr, y, 3, rng, CEIL)
        if i in (2, 3):
            for x in (13, 19):
                if all(is_air(c, xx, y, 13) and "door" not in get(c, xx, y, 12) for xx in (x, x + 1)):
                    _bed(c, x, y, 13, "west", "light_blue")
    # --- subsolo: gerador a diesel com combustível derramado
    _wall_with_door(c, 6, 10, 23, 10, yb, 3, "minecraft:light_gray_concrete", [], None, "south")
    gen = _room(c, rng, 6, 11, 23, 20, yb, "generator", [(20, 10)], light=CEIL)
    door(c, 20, yb, 10, "mcwdoors:metal_reinforced_door", "north")
    _sign(c, 21, yb + 1, 9, "north", "electric")
    for x, z in ((8, 18), (11, 19), (15, 17), (19, 19)):
        if gen.free(x, z):
            put(c, x, yb, z, S("minecraft:barrel", facing="up", open=False))
    for _ in range(14):
        x, z = rng.randint(7, 22), rng.randint(12, 19)
        if is_air(c, x, yb, z):
            put(c, x, yb, z, "minecraft:black_carpet")
    place_room_loot(gen, HOSP_LOOT, barrel=True)
    for x in (8, 13, 22):
        put(c, x, yb + 2, 9, CEIL)
    for x in (8, 10, 12):
        crate_stack(c, x, yb, 8, rng, 2)
    # --- telhado: heliponto com o helicóptero caído, casa de máquinas, fuligem
    b.flat_roof(parapet=True, details=False)
    t = b.top
    _helipad(c, 15, t, 14, 5)
    walls(c, 5, t + 1, 9, 8, t + 3, 12, st.wall)
    fill(c, 5, t + 4, 9, 8, t + 4, 12, "minecraft:light_gray_concrete")
    fill(c, 6, t + 1, 10, 7, t + 3, 11, AIR)
    door(c, 7, t + 1, 12, st.door, "south")
    _ladder(c, 6, 10, b.fy(5) + 1, t + 1, "east")
    _helicopter_wreck(c, 12, t + 1, 12, rng, HOSP_VAULT)
    hvac(c, 20, t + 1, 18, 2, 2, rng)
    _scorch(c, rng, 5, b.fy(5), 7, 24, t + 6, 21, 0.4)
    for x, z in ((18, 10), (11, 18), (20, 15)):
        if is_air(c, x, t + 1, z):
            put(c, x, t + 1, z, S("minecraft:campfire", facing="north", lit=False))
    # pá do rotor caída no estacionamento
    for k in range(6):
        put(c, 28 + k, g + 1, 3, slab("minecraft:polished_blackstone_slab"))
    for x in range(27, 35):
        put(c, x, g, 2, "minecraft:coarse_dirt")
        put(c, x, g, 4, "minecraft:coarse_dirt")
    # --- rua e calçada
    _road(c, 0, 41, 47, 46, g, "x", rng)
    _pave(c, 0, 39, 47, 40, g, "minecraft:smooth_stone", rng, "minecraft:cobblestone", 0.08)
    for x in (6, 22, 40):
        street_lamp(c, x, g, 39, lit=False)
    _pave(c, 12, 23, 17, 38, g, "mcwpaths:andesite_running_bond", rng, "minecraft:cracked_stone_bricks", 0.08)
    # --- hospital de campanha no estacionamento
    _pave(c, 27, 1, 46, 36, g, "minecraft:gray_concrete", rng, "minecraft:andesite", 0.08)
    for zt in (6, 14, 22):
        _field_tent(c, 28, zt, 37, g)
    for x in (30, 32, 34):
        for zt in (6, 14, 22):
            _bag(c, x, g + 1, zt + 1, "south", "light_gray" if (x + zt) % 3 else "gray")
    for zt in (6, 14, 22):
        _iv_stand(c, 36, g + 1, zt + 1)
    loot(c, 36, g + 1, 17, HOSP_PHARM, facing="north")
    # contêiner refrigerado convertido em necrotério
    for x in range(40, 46):
        for z in range(5, 9):
            for yy in (g + 1, g + 2):
                edge = x in (40, 45) or z in (5, 8)
                put(c, x, yy, z, S("createdeco:white_shipping_container", axis="x", large=False) if edge else AIR)
    fill(c, 40, g + 1, 6, 40, g + 2, 7, AIR)
    protect(c, (40, g + 1, 6), (40, g + 2, 6))
    _bag(c, 42, g + 1, 6, "east", "black")
    _bag(c, 42, g + 1, 7, "east", "black")
    put(c, 46, g + 1, 6, "factory_blocks:metalbox")
    put(c, 46, g + 2, 6, S("factory_blocks:fan", facing="west", on=False))
    # gerador de reboque, caixa d'água, caminhão militar, ambulância
    for x in (41, 42, 43):
        put(c, x, g + 1, 13, "factory_blocks:metalbox")
    put(c, 43, g + 2, 13, "factory_blocks:exhaust")
    for z in range(10, 13):
        put(c, 39, g + 1, z, S("minecraft:chain", axis="z", waterlogged=False))
    water_tank(c, 42, g + 1, 18, rng)
    truck(c, 43, g, 28, "north", "green", rng, cargo="createdeco:green_shipping_container")
    _ambulance(c, 32, g, 31, "west", rng)
    # muro de contêineres na frente e no leste, com portão de barreiras
    for x in range(27, 47):
        if 32 <= x <= 35:
            continue
        for yy in (g + 1, g + 2):
            put(c, x, yy, 37, S("createdeco:green_shipping_container" if (x // 6) % 2 else "createdeco:red_shipping_container",
                                axis="x", large=False))
        put(c, x, g + 3, 37, S("createaddition:barbed_wire", facing="east", vertical=False, waterlogged=False))
    for z in range(1, 37):
        if z in (19, 20):
            continue
        put(c, 47, g + 1, z, S("createdeco:green_shipping_container", axis="z", large=False))
        put(c, 47, g + 2, z, S("createaddition:barbed_wire", facing="north", vertical=False, waterlogged=False))
    _jersey(c, 31, 38, 36, 38, g, gaps={(x, 38) for x in range(32, 36)})
    _sandbags(c, 28, 35, 30, 35, g + 1, 2)
    loot(c, 29, g + 1, 34, CHECKPOINT_LOOT, facing="north")
    _sandbags(c, 28, 33, 28, 34, g + 1, 2)
    _sign(c, 31, g + 3, 38, "south", "attention")
    for x, z in ((39, 24), (44, 23), (38, 33)):
        crate_stack(c, x, g + 1, z, rng, 2)
    # --- paisagismo: gramado oeste e norte
    hedge(c, 1, g + 1, 1, 1, 37)
    hedge(c, 1, g + 1, 1, 25, 1)
    for x, z, k in ((2, 6, "oak"), (2, 20, "birch"), (2, 33, "oak"), (22, 3, "birch"), (9, 3, "oak")):
        tree(c, x, g + 1, z, k, random.Random(x * 31 + z))
    bench(c, 7, g + 1, 30, "east", 2, "spruce")
    bench(c, 21, g + 1, 30, "west", 2, "spruce")
    overgrow_ground(c, 0, 0, 26, 38, g, rng, 0.35)
    weather(c, rng, 0.45, climate="temperate", glass_loss=0.35, roof_holes=False)
    return finish(c)
# =============================================================================
# 3. SHOPPING / CENTRO COMERCIAL (2 variações)
# =============================================================================
MALL_LOOT, MALL_FOOD, MALL_CACHE = "p12_city_commercial", "p12_mall_food", "p12_mall_cache"
MALL = MODERN_OFFICE.with_(wall="minecraft:white_terracotta", accent="minecraft:orange_terracotta",
                           pilaster="minecraft:smooth_sandstone", glass="minecraft:gray_stained_glass_pane",
                           floor="minecraft:polished_diorite", lobby_floor="minecraft:polished_diorite",
                           door="mcwdoors:metal_windowed_door", interior="minecraft:white_concrete")
GLYPHS = {"S": ["###", "#..", "###", "..#", "###"], "O": ["###", "#.#", "#.#", "#.#", "###"],
          "M": ["#.#", "###", "#.#", "#.#", "#.#"], "A": [".#.", "#.#", "###", "#.#", "#.#"],
          "L": ["#..", "#..", "#..", "#..", "###"], "C": ["###", "#..", "#..", "#..", "###"],
          "I": ["###", ".#.", ".#.", ".#.", "###"], "N": ["#.#", "###", "###", "#.#", "#.#"],
          "E": ["###", "#..", "##.", "#..", "###"], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
          "T": ["###", ".#.", ".#.", ".#.", ".#."], "U": ["#.#", "#.#", "#.#", "#.#", "###"],
          "P": ["##.", "#.#", "##.", "#..", "#.."], "K": ["#.#", "##.", "#..", "##.", "#.#"],
          "H": ["#.#", "#.#", "###", "#.#", "#.#"], "G": ["###", "#..", "#.#", "#.#", "###"]}
def _letters(c, text, x0, ytop, z, block, step=4, dx=1, fallen=(), rng=None):
    """Letreiro de letras 3x5 no plano z (avança em +x). `fallen` = índices de letras caídas/faltando."""
    x = x0
    for i, ch in enumerate(text):
        if ch != " " and i not in fallen:
            for r, row in enumerate(GLYPHS[ch]):
                for col, px in enumerate(row):
                    if px == "#":
                        put(c, x + col * dx, ytop - r, z, block)
        x += step * dx
def _shopfront(c, rng, x1, x2, z, y, h, door_cells, sign, smashed=0.4, glass="minecraft:glass_pane", facing="south"):
    """Vitrine na linha z: vidro do chão até y+h-2, faixa de letreiro colorida em y+h-1, portas abertas.
    smashed = fração de vidro quebrado (com cacos/grades caídas no chão do lado de fora)."""
    out = 1 if facing == "south" else -1
    for x in range(x1, x2 + 1):
        put(c, x, y + h - 1, z, sign)
        for yy in range(y, y + h - 1):
            if (x, z) in door_cells:
                put(c, x, yy, z, AIR)
            elif rng.random() < smashed:
                put(c, x, yy, z, AIR)
            else:
                put(c, x, yy, z, S(glass))
        if (x, z) not in door_cells and is_air(c, x, y, z):
            put(c, x, y, z, S("minecraft:iron_bars") if rng.random() < 0.5 else S(glass))
    for (dx_, dz_) in door_cells:
        protect(c, (dx_, y, dz_), (dx_, y + 1, dz_), (dx_, y, dz_ + out), (dx_, y + 1, dz_ + out))
    for x in range(x1, x2 + 1):
        if rng.random() < 0.5 and (x, z) not in door_cells:
            put(c, x, y + h - 1, z + out, S("supplementaries:awning_" + rng.choice(["red", "orange", "yellow", "white", "lime"]),
                                         facing=facing, slanted=True, bottom=False), keep=True)
def _rack(c, x, y, z, rng):
    """Arara de roupas: poste de cerca com estandarte colorido (peça pendurada)."""
    put(c, x, y, z, rng.choice(["minecraft:red_banner", "minecraft:blue_banner", "minecraft:white_banner",
                                "minecraft:black_banner", "minecraft:yellow_banner", "minecraft:green_banner"]))
def _table4(c, x, y, z, wood="birch", chairs=True):
    put(c, x, y, z, S(f"refurbished_furniture:{wood}_table", north=False, south=False, east=False, west=False))
    if chairs:
        for d in H4:
            dx, dz = VEC[d]
            if is_air(c, x + dx, y, z + dz):
                put(c, x + dx, y, z + dz, S(f"refurbished_furniture:{wood}_chair", facing=OPP[d], tucked=False))
def build_shopping_arcade_a() -> StructureCanvas:
    """Shopping Atlântico, galeria fechada de dois pisos. No colapso, o shopping foi saqueado: vitrines
    estilhaçadas, prateleiras do mercado reviradas, a praça de alimentação abandonada com as mesas postas.
    Um grupo de sobreviventes se trancou no andar de cima da loja de departamentos: derrubou a escada
    rolante interna e barricou a passagem para a galeria com armários e sacos de areia; eles subiam por uma
    escada de marinheiro escondida no estoque da loja, onde ficou o esconderijo com o melhor baú. A
    claraboia rachou e um carvalho cresceu do canteiro do átrio até atravessar o vidro."""
    rng = random.Random(120401)
    g = 5
    c = _canvas(62, 26, 52, g)
    st = MALL
    b = Building(c, 2, 6, 49, 37, g, 2, 5, st, rng, bay=4)
    b.shell()
    b.windows(pattern="pairs", floors=[1], sides=("south", "west", "north"))
    y0, y1, t = g + 1, g + 6, b.top
    # --- vazio do átrio e claraboia elevada
    fill(c, 20, g + 5, 17, 31, g + 5, 26, AIR)
    for x in range(19, 33):
        for z in range(16, 28):
            if x in (19, 32) or z in (16, 27):
                put(c, x, y1, z, S("minecraft:glass_pane"))
                put(c, x, t + 1, z, S("minecraft:light_blue_stained_glass_pane"))
            else:
                put(c, x, t, z, AIR)
            put(c, x, t + 2, z, slab("minecraft:smooth_stone_slab") if x % 4 == 0 or x in (19, 32) or z in (16, 27)
                else ("minecraft:glass" if rng.random() > 0.15 else AIR))
    # --- partições: loja de departamentos (x 4..15), lojas norte/sul, bloco leste (x 36..47)
    for y in (y0, y1):
        _wall_with_door(c, 16, 8, 16, 35, y, 4, st.interior, [], None, "east")
        _wall_with_door(c, 35, 8, 35, 35, y, 4, st.interior, [], None, "east")
        for x in (22, 28):
            _wall_with_door(c, x, 8, x, 12, y, 4, st.interior, [], None, "east")
            _wall_with_door(c, x, 31, x, 35, y, 4, st.interior, [], None, "east")
    fill(c, 16, y0, 19, 16, y0 + 2, 24, AIR)
    fill(c, 35, y0, 24, 35, y0 + 2, 27, AIR)
    fill(c, 35, y1, 16, 35, y1 + 2, 27, AIR)
    for z in range(19, 25):
        protect(c, (16, y0, z), (16, y0 + 1, z))
    for z in range(24, 28):
        protect(c, (35, y0, z), (35, y0 + 1, z))
    # vitrines e lojas (térreo e piso superior)
    signs = ["minecraft:red_terracotta", "minecraft:cyan_terracotta", "minecraft:yellow_terracotta",
             "minecraft:lime_terracotta", "minecraft:magenta_terracotta", "minecraft:blue_terracotta"]
    shops = {0: [(17, 21, "shop"), (23, 27, "cafe"), (29, 34, "shop")], 1: [(17, 21, "shop"), (23, 27, "arcade"), (29, 34, "pharmacy")]}
    south = {0: [(17, 21, "pharmacy"), (29, 34, "shop")], 1: [(17, 21, "shop"), (23, 27, "office"), (29, 34, "shop")]}
    k = 0
    for lv, y in ((0, y0), (1, y1)):
        for xa, xb, kind in shops[lv]:
            dx_ = (xa + xb) // 2
            _shopfront(c, rng, xa, xb, 13, y, 4, {(dx_, 13), (dx_ + 1, 13)}, signs[k % 6], facing="south")
            k += 1
            if kind == "arcade":
                for x in range(xa, xb + 1, 2):
                    put(c, x, y, 8, "minecraft:black_concrete")
                    put(c, x, y + 1, 8, S("refurbished_furniture:television", facing="south", powered=False))
                    put(c, x, y, 9, S("refurbished_furniture:light_blue_stool"))
                put(c, xa, y, 12, S("mcwfurnitures:oak_counter", facing="east"))
                continue
            r = _room(c, rng, xa, 8, xb, 12, y, kind, [(dx_, 13), (dx_ + 1, 13)], h=4, wood="oak", light=CEIL)
            if (lv, xa) in ((0, 29), (1, 17)):
                place_room_loot(r, MALL_LOOT)
        for xa, xb, kind in south[lv]:
            dx_ = (xa + xb) // 2
            _shopfront(c, rng, xa, xb, 30, y, 4, {(dx_, 30), (dx_ + 1, 30)}, signs[k % 6], facing="north")
            k += 1
            r = _room(c, rng, xa, 31, xb, 35, y, kind, [(dx_, 30), (dx_ + 1, 30)], h=4, wood="birch", light=CEIL)
            if (lv, xa) in ((0, 17), (1, 29)):
                place_room_loot(r, MALL_LOOT)
    # passagem da entrada principal (térreo, x 23..27) com portas de vidro na fachada sul
    fill(c, 23, y0, 30, 27, y0 + 3, 35, AIR)
    for x in range(24, 27):
        fill(c, x, y0, 36, x, y0 + 2, 37, AIR)
        door(c, x, y0, 36, "mcwdoors:birch_glass_door", "north", "left" if x % 2 else "right")
        protect(c, (x, y0, 35), (x, y0 + 1, 35), (x, y0, 37), (x, y0 + 1, 37))
    # --- átrio: escada rolante, chafariz seco, canteiro com o carvalho, quiosques e bancos
    _stairs(c, 26, 21, "west", y0, 5, "minecraft:quartz_stairs", under="minecraft:smooth_stone", width=2, side="south")
    fill(c, 20, g + 5, 21, 21, g + 5, 22, st.floor)
    fill(c, 19, y1, 21, 19, y1, 22, AIR)
    for x in range(20, 27):
        for z in (20, 23):
            put(c, x, y1 if x <= 21 else y0 + (26 - x) + 1, z, S("minecraft:glass_pane"), keep=True)
    for x in range(26, 31):
        for z in range(23, 27):
            edge = x in (26, 30) or z in (23, 26)
            put(c, x, g, z, "minecraft:polished_diorite" if edge else "minecraft:mud")
            put(c, x, y0, z, slab("minecraft:smooth_quartz_slab") if edge else
                ("minecraft:water" if rng.random() < 0.4 else "minecraft:moss_carpet"))
    put(c, 28, y0, 24, "minecraft:chiseled_quartz_block")
    put(c, 28, y0 + 1, 24, S("minecraft:end_rod", facing="up"))
    for x in range(21, 25):
        for z in range(24, 28):
            edge = x in (21, 24) or z in (24, 27)
            put(c, x, g, z, "minecraft:dirt" if not edge else "minecraft:stone_bricks")
            if edge:
                put(c, x, y0, z, slab("minecraft:stone_brick_slab"))
            else:
                put(c, x, y0, z, "minecraft:moss_carpet")
    tree(c, 22, y0, 25, "oak", random.Random(9), h=11)
    for x in range(20, 32):
        for z in range(17, 27):
            if get(c, x, t + 2, z) == "minecraft:glass" and any(get(c, x + a, t + 3, z + b).endswith("leaves")
                                                                for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(c, x, t + 2, z, AIR)
    for x, z in ((19, 18), (31, 18)):
        put(c, x, y0, z, S("mcwfurnitures:oak_counter", facing="south"))
        put(c, x + 1, y0, z, S("mcwfurnitures:oak_counter", facing="south"))
        put(c, x, y0 + 2, z, S("supplementaries:awning_red", facing="south", slanted=False, bottom=False))
        put(c, x + 1, y0 + 2, z, S("supplementaries:awning_red", facing="south", slanted=False, bottom=False))
    for z in (19, 27):
        bench(c, 29, y0, z, "north" if z == 27 else "south", 2, "spruce")
    _spill(c, rng, 17, 14, 34, 29, y0, ["minecraft:white_carpet", "supplementaries:book_pile", "minecraft:light_gray_carpet",
                                        S("cluttered:cardboard_box_open", facing="north", open_state="empty", waterlogged=False)], 14)
    ceiling_lights(Room(c, 17, 14, 34, 15, y1, 4), CEIL, 5)
    ceiling_lights(Room(c, 17, 28, 34, 29, y1, 4), CEIL, 5)
    # trecho desabado da galeria sul (entulho no térreo)
    for x in range(23, 28):
        for z in (28, 29):
            put(c, x, g + 5, z, AIR)
            if rng.random() < 0.6:
                put(c, x, y0, z, rng.choice([slab("minecraft:smooth_stone_slab"), "minecraft:gravel",
                                             slab("minecraft:polished_diorite_slab")]))
        put(c, x, y1, 27, S("minecraft:glass_pane"))
    # --- loja de departamentos: térreo (araras, manequins, provadores), escada rolante destruída
    _wall_with_door(c, 4, 11, 15, 11, y0, 4, st.interior, [(10, 11)], "mcwdoors:metal_windowed_door", "south")
    for x in range(6, 15, 2):
        for z in range(13, 34, 3):
            if not (12 <= x and 25 <= z <= 31):
                _rack(c, x, y0, z, rng)
    for x in (7, 11):
        put(c, x, y0, 35, S("cluttered:sewing_mannequin", facing="north", part="1"))
        put(c, x, y0 + 1, 35, S("cluttered:sewing_mannequin", facing="north", part="2"))
    for z in (14, 16, 18):
        _curtain(c, 4, y0, z, "east", "red")
    put(c, 12, y0, 27, stair("minecraft:quartz_stairs", "east"))
    put(c, 13, y0, 27, "minecraft:smooth_stone")
    put(c, 13, y0 + 1, 27, stair("minecraft:quartz_stairs", "east"))
    for x in range(12, 16):
        for z in range(25, 31):
            if is_air(c, x, y0, z) and rng.random() < 0.4:
                put(c, x, y0, z, rng.choice(["minecraft:gravel", slab("minecraft:smooth_stone_slab"), "minecraft:cobblestone"]))
    ceiling_lights(Room(c, 4, 12, 15, 35, y0, 4), CEIL, 4)
    for x in (7, 9, 12, 14):
        crate_stack(c, x, y0, 8, rng, 3)
    _ladder(c, 4, 9, y0, y1, "east")
    put(c, 4, g + 5, 9, S("minecraft:ladder", facing="east", waterlogged=False))
    # piso superior: acampamento dos sobreviventes e barricada para a galeria
    fill(c, 16, y1, 19, 16, y1 + 2, 24, AIR)
    for z in range(19, 25):
        put(c, 16, y1, z, S("minecraft:barrel", facing="up", open=False) if z % 2 else "minecraft:oak_planks")
        put(c, 16, y1 + 1, z, S("supplementaries:sack", open=False) if z % 2 == 0 else "minecraft:oak_planks")
        if z in (20, 23):
            put(c, 17, y1, z, S("refurbished_furniture:oak_storage_cabinet", facing="east", hinge="left", open=False))
    fill(c, 12, g + 5, 25, 15, g + 5, 30, AIR)
    for x in range(12, 16):
        put(c, x, y1, 24, S("minecraft:oak_fence"))
        put(c, x, y1, 31, S("minecraft:oak_fence"))
    for z in range(25, 31):
        put(c, 11, y1, z, S("minecraft:oak_fence"))
    for x, z, f in ((5, 14, "east"), (5, 17, "east"), (5, 20, "east"), (9, 14, "west"), (9, 20, "west")):
        _bag(c, x, y1, z, f, rng.choice(["green", "brown", "gray"]))
    put(c, 7, y1 - 1, 23, "minecraft:cobblestone")
    put(c, 7, y1, 23, S("minecraft:campfire", facing="north", lit=False))
    for x, z in ((6, 22), (8, 22), (6, 24), (8, 24)):
        put(c, x, y1, z, S("refurbished_furniture:oak_chair", facing="north" if z == 24 else "south", tucked=False))
    for x in (4, 5):
        for z in (30, 31, 32):
            put(c, x, y1, z, S("minecraft:barrel", facing="up", open=False))
    put(c, 4, y1 + 1, 31, "minecraft:cauldron")
    put(c, 14, y1 + 1, 8, S("cluttered:bulletin_board_cluttered", facing="south", part="1"))
    put(c, 15, y1 + 1, 8, S("cluttered:bulletin_board_cluttered", facing="south", part="2"))
    put(c, 13, y1, 9, S("refurbished_furniture:oak_desk", facing="south", left=False, right=False))
    put(c, 13, y1 + 1, 9, "supplementaries:book_pile")
    loot(c, 6, y1, 8, MALL_CACHE, facing="south")
    put(c, 7, y1, 8, S("supplementaries:safe", facing="south", open=False))
    loot(c, 10, y1, 34, MALL_LOOT, facing="north", barrel=True)
    ceiling_lights(Room(c, 4, 8, 15, 35, y1, 4), lantern(True), 5)
    # --- bloco leste térreo: estoque (doca) e supermercado saqueado
    _wall_with_door(c, 36, 21, 47, 21, y0, 4, st.interior, [(41, 21)], None, "south")
    door(c, 35, y0, 18, "mcwdoors:metal_windowed_door", "east")
    for z in (11, 16):
        fill(c, 48, y0, z, 48, y0 + 2, z + 2, AIR)
        for zz in range(z, z + 3):
            put(c, 48, y0 + 2, zz, S("mcwdoors:garage_gray_door", facing="east", open=False, part="top"))
            protect(c, (48, y0, zz), (48, y0 + 1, zz), (47, y0, zz), (47, y0 + 1, zz))
    for x in range(37, 47, 3):
        for z in (9, 19):
            crate_stack(c, x, y0, z, rng, 3)
    loot(c, 46, y0, 9, MALL_LOOT, facing="west", barrel=True)
    ceiling_lights(Room(c, 36, 8, 47, 20, y0, 4), CEIL, 5)
    for z in (24, 27, 30, 33):
        for x in range(39, 47):
            f = "north" if z % 2 else "south"
            if rng.random() < 0.85:
                put(c, x, y0, z, S("another_furniture:birch_shelf", facing=f, horizontal="single"))
                put(c, x, y0 + 1, z, S("another_furniture:birch_shelf", facing=f, horizontal="single"))
            else:
                _tilt(c, x, y0, z + (1 if z % 2 else -1), S("minecraft:barrel", facing="east", open=False))
    for z in range(29, 35, 2):
        put(c, 37, y0, z, S("mcwfurnitures:birch_counter", facing="west"))
    _spill(c, rng, 36, 22, 47, 35, y0, [S("cluttered:cardboard_box_open", facing="north", open_state="empty", waterlogged=False),
                                        "minecraft:brown_carpet", "supplementaries:book_pile"], 12)
    ceiling_lights(Room(c, 36, 22, 47, 35, y0, 4), CEIL, 4)
    # piso superior leste: administração e praça de alimentação
    _wall_with_door(c, 36, 13, 47, 13, y1, 4, st.interior, [(41, 13)], "mcwdoors:metal_windowed_door", "south")
    adm = _room(c, rng, 36, 8, 47, 12, y1, "office", [(41, 13)], h=4, wood="birch", light=CEIL)
    place_room_loot(adm, MALL_LOOT)
    for z in range(15, 35):
        if z % 5 == 0:
            put(c, 46, y1, z, st.interior)
            put(c, 46, y1 + 1, z, st.interior)
            continue
        put(c, 46, y1, z, S("mcwfurnitures:birch_counter", facing="west"))
        app = rng.choice([S("refurbished_furniture:light_stove", facing="west", open=False),
                          S("refurbished_furniture:white_grill", facing="west"),
                          S("refurbished_furniture:light_fridge", facing="west", open=rng.random() < 0.4),
                          S("refurbished_furniture:white_kitchen_sink", facing="west")])
        put(c, 47, y1, z, app)
        put(c, 46, y1 + 3, z, S("supplementaries:awning_" + ["red", "yellow", "lime", "orange"][(z // 5) % 4],
                                facing="west", slanted=True, bottom=False))
    for x in range(38, 44, 3):
        for z in range(16, 34, 3):
            _table4(c, x, y1, z, "birch", chairs=rng.random() < 0.8)
    loot(c, 47, y1, 35, MALL_FOOD, facing="north")
    loot(c, 47, y1, 14, MALL_FOOD, facing="south", barrel=True)
    _spill(c, rng, 36, 14, 45, 35, y1, ["minecraft:white_carpet", "minecraft:yellow_carpet",
                                        S("cluttered:cardboard_box_open", facing="north", open_state="empty", waterlogged=False)], 10)
    ceiling_lights(Room(c, 36, 14, 47, 35, y1, 4), CEIL, 4)
    for hx, hz, w, d in ((7, 12, 3, 2), (40, 10, 3, 3), (42, 28, 2, 2), (10, 28, 2, 3)):
        hvac(c, hx, t + 1, hz, w, d, rng)
    pipe_run(c, 36, t + 1, 11, 39, 11)
    # --- fachada: letreiro, marquise, entrada da loja de departamentos
    _letters(c, "SHOPPING", 10, g + 10, 38, "minecraft:orange_concrete", fallen={3})
    fill(c, 9, g + 5, 38, 41, g + 5, 38, "minecraft:white_concrete")
    for x in range(21, 30):
        for z in (38, 39, 40):
            put(c, x, g + 4, z, slab("minecraft:smooth_quartz_slab", "top"))
    for x in (21, 29):
        fill(c, x, y0, 40, x, g + 3, 40, S("minecraft:quartz_pillar", axis="y"))
    for x in (8, 9):
        fill(c, x, y0, 36, x, y0 + 2, 37, AIR)
        door(c, x, y0, 36, "mcwdoors:birch_glass_door", "north", "left" if x == 8 else "right")
        protect(c, (x, y0, 35), (x, y0 + 1, 35), (x, y0, 37), (x, y0 + 1, 37))
    for x in range(4, 16):
        if x not in (8, 9) and rng.random() > 0.3:
            fill(c, x, y0, 36, x, y0 + 2, 36, S(st.glass))
    # --- estacionamento sul
    _pave(c, 0, 38, 61, 51, g, "minecraft:gray_concrete", rng, "minecraft:andesite", 0.08)
    _pave(c, 3, 38, 48, 39, g, "mcwpaths:andesite_running_bond", rng, "minecraft:cracked_stone_bricks", 0.06)
    for x in range(4, 60, 4):
        fill(c, x, g, 43, x, g, 46, "minecraft:white_concrete")
    for x, z, f, col in ((6, 45, "north", "red"), (14, 45, "south", "white"), (34, 45, "north", "blue"),
                         (46, 45, "north", "yellow"), (54, 45, "south", "gray")):
        car(c, x, g, z, f, col, rng)
    for x in (2, 20, 32, 50):
        street_lamp(c, x, g, 48, lit=False)
    for x in range(1, 61, 9):
        shrub(c, x, g + 1, 50, rng)
    # --- doca de carga (leste)
    _pave(c, 49, 4, 61, 24, g, "minecraft:gray_concrete", rng, "minecraft:cobblestone", 0.1)
    fill(c, 49, g + 1, 9, 49, g + 1, 20, "minecraft:smooth_stone")
    for z in (10, 15, 20):
        put(c, 49, g + 2, z, "minecraft:black_concrete")
    truck(c, 55, g, 12, "east", "white", rng, cargo="createdeco:white_shipping_container")
    for x, z in ((52, 17), (53, 18), (52, 19)):
        crate_stack(c, x, g + 1, z, rng, 2)
    walls(c, 57, g + 1, 20, 59, g + 2, 22, "minecraft:green_concrete")
    fill(c, 58, g + 2, 21, 58, g + 2, 21, AIR)
    # --- fundos e laterais
    _pave(c, 0, 0, 61, 4, g, "minecraft:gray_concrete", rng, "minecraft:andesite", 0.1)
    hedge(c, 0, g + 1, 5, 48, 5)
    for z in (12, 24, 33):
        tree(c, 0, g + 1, z, "oak", random.Random(z))
    overgrow_ground(c, 0, 0, 61, 51, g, rng, 0.2)
    weather(c, rng, 0.5, climate="temperate", glass_loss=0.35, roof_holes=False)
    return finish(c)
def build_shopping_arcade_b() -> StructureCanvas:
    """Centro Comercial Boa Vista, galeria a céu aberto. Uma passagem coberta de vidro liga duas fileiras de
    lojas ao Cine Boa Vista, ao norte, e à praça de alimentação, ao sul. Quando a cidade caiu, o cinema virou
    abrigo coletivo: sacos de dormir entre as poltronas e no palco, avisos no mural do saguão; a praça de
    alimentação virou cozinha comunitária, com caldeirões sobre fogueiras. Um carro arrombou a vitrine da
    farmácia na noite do saque. O projecionista guardou o melhor baú na cabine de projeção, acessível só
    pela escada de marinheiro do depósito de limpeza."""
    rng = random.Random(120402)
    g = 5
    c = _canvas(56, 20, 60, g)
    y0 = g + 1
    BRICK, TRIM = "minecraft:bricks", "minecraft:smooth_sandstone"
    # --- fileiras de lojas (oeste x 12..21, leste x 30..39), z 18..47, pé-direito 4
    for xa, xb in ((12, 21), (30, 39)):
        fill(c, xa, g, 18, xb, g, 47, "minecraft:polished_andesite")
        for y in range(y0, y0 + 4):
            ring(c, xa, y, 18, xb, 47, BRICK)
        ring(c, xa, y0 + 3, 18, xb, 47, TRIM)
        fill(c, xa, g + 5, 18, xb, g + 5, 47, "minecraft:gray_concrete")
        ring(c, xa, g + 6, 18, xb, 47, S("minecraft:sandstone_wall"))
        fill(c, xa + 1, y0, 19, xb - 1, y0 + 3, 46, AIR)
    west = [(19, 23, "shop"), (25, 29, "pharmacy"), (31, 35, "cafe"), (37, 41, "shop"), (43, 46, "office")]
    east = [(19, 23, "shop"), (25, 29, "shop"), (31, 46, "market")]
    signs = ["minecraft:red_terracotta", "minecraft:green_terracotta", "minecraft:yellow_terracotta",
             "minecraft:blue_terracotta", "minecraft:orange_terracotta", "minecraft:cyan_terracotta"]
    k = 0
    for row, (xa, xb), front, facing in ((west, (12, 21), 21, "east"), (east, (30, 39), 30, "west")):
        for za, zb, kind in row:
            if zb < 46:
                _wall_with_door(c, xa + 1, zb + 1, xb - 1, zb + 1, y0, 4, BRICK, [], None, "south")
            dz_ = (za + zb) // 2
            doors = {(front, dz_), (front, dz_ + 1)}
            for z in range(za, zb + 1):
                put(c, front, y0 + 3, z, signs[k % 6])
                for yy in range(y0, y0 + 3):
                    put(c, front, yy, z, AIR if (front, z) in doors or rng.random() < 0.35 else S("minecraft:glass_pane"))
                if rng.random() < 0.6 and (front, z) not in doors:
                    put(c, front + (1 if facing == "east" else -1), y0 + 3, z,
                        S("supplementaries:awning_" + ["red", "white", "lime", "yellow"][k % 4], facing=facing, slanted=True, bottom=False))
            for (fx, fz) in doors:
                protect(c, (fx, y0, fz), (fx, y0 + 1, fz), (fx + (1 if facing == "east" else -1), y0, fz),
                        (fx + (1 if facing == "east" else -1), y0 + 1, fz))
            k += 1
            rx1, rx2 = xa + 1, xb - 1
            if kind == "market":
                for x in range(rx1 + 1, rx2 - 1, 2):
                    for z in range(za + 1, zb - 1):
                        if z % 4 and rng.random() < 0.85:
                            put(c, x, y0, z, S("another_furniture:spruce_shelf", facing="east" if x % 4 else "west", horizontal="single"))
                            put(c, x, y0 + 1, z, S("another_furniture:spruce_shelf", facing="east" if x % 4 else "west", horizontal="single"))
                for z in (za + 1, za + 3):
                    put(c, rx2, y0, z, S("mcwfurnitures:spruce_counter", facing="west"))
                ceiling_lights(Room(c, rx1, za, rx2, zb, y0, 4), CEIL, 4)
                _spill(c, rng, rx1, za, rx2, zb, y0, [S("cluttered:cardboard_box_open", facing="north", open_state="empty",
                                                         waterlogged=False), "minecraft:brown_carpet", "supplementaries:book_pile"], 10)
                loot(c, rx1, y0, zb, MALL_LOOT, facing="east", barrel=True)
                continue
            r = _room(c, rng, rx1, za, rx2, zb, y0, kind, list(doors), h=4, wood="spruce", light=CEIL)
            if kind in ("pharmacy", "office") or (kind == "shop" and za == 37):
                place_room_loot(r, MALL_LOOT)
    # --- galeria coberta (x 22..29): arcos de aço e telhado de vidro em duas águas
    _pave(c, 22, 17, 29, 48, g, "minecraft:smooth_sandstone", rng,
          "minecraft:sandstone", 0.12)
    profile = {22: 6, 23: 7, 24: 8, 25: 9, 26: 9, 27: 8, 28: 7, 29: 6}
    for z in range(17, 49):
        for x, h in profile.items():
            arch = z % 5 == 2
            put(c, x, g + h, z, "minecraft:polished_deepslate" if arch else
                ("minecraft:glass" if rng.random() > 0.18 else AIR))
        if z % 5 == 2:
            for x in (22, 29):
                if (x, y0, z) not in protected(c):
                    fill(c, x, y0, z, x, g + 5, z, S("minecraft:polished_deepslate_wall"))
            for x in (25, 26):
                put(c, x, g + 8, z, lantern(True))
    for z in (20, 32, 38, 44):
        bench(c, 23, y0, z, "east", 2, "dark_oak")
        bench(c, 28, y0, z + 3, "west", 2, "dark_oak")
    for z in (24, 36):
        for x in (25, 26):
            for zz in (z, z + 1):
                put(c, x, g, zz, "minecraft:dirt")
                put(c, x, y0, zz, "minecraft:moss_carpet")
        tree(c, 25, y0, z, "birch", random.Random(z), h=7)
    car(c, 24, g, 27, "west", "orange", rng)
    for z in (26, 27, 28):
        put(c, 21, y0, z, AIR)
        put(c, 21, y0 + 1, z, AIR)
    _spill(c, rng, 22, 17, 29, 48, y0, ["supplementaries:book_pile", "minecraft:white_carpet", "minecraft:light_gray_carpet"], 12)
    # --- Cine Boa Vista (x 12..39, z 1..16): saguão ao sul, sala em degraus descendo para a tela ao norte
    CW_, CA = "minecraft:red_terracotta", "minecraft:black_terracotta"
    fill(c, 12, g - 5, 1, 39, g - 1, 10, "minecraft:stone")
    fill(c, 12, g, 1, 39, g, 16, "minecraft:polished_blackstone")
    for y in range(g - 4, g + 10):
        ring(c, 12, y, 1, 39, 16, CW_ if y > g else "minecraft:polished_deepslate")
    ring(c, 12, g + 5, 1, 39, 16, CA)
    ring(c, 12, g + 9, 1, 39, 16, TRIM)
    fill(c, 13, g + 9, 2, 38, g + 9, 15, "minecraft:gray_concrete")
    fill(c, 13, y0, 11, 38, g + 8, 15, AIR)
    # sala: fileiras z 9..5 com piso em g, g-1 ... g-4; palco z 3..4 em g-4; tela na parede z=2
    fill(c, 13, g - 4, 2, 38, g + 8, 9, AIR)
    for z in range(2, 10):
        fl = g - max(0, min(4, 9 - z))
        fill(c, 13, g - 5, z, 38, fl, z, "minecraft:polished_deepslate")
        if 5 <= z <= 9:
            for x in list(range(14, 24)) + list(range(28, 38)):
                put(c, x, fl + 1, z, S("another_furniture:red_sofa", facing="north",
                                       type="left" if x in (14, 28) else "right" if x in (23, 37) else "middle"))
    for z in range(5, 10):
        fl = g - (9 - z)
        for x in range(24, 28):
            put(c, x, fl, z, stair("minecraft:polished_deepslate_stairs", "south") if z < 9 else "minecraft:polished_deepslate")
            fill(c, x, fl + 1, z, x, fl + 3, z, AIR)
            protect(c, (x, fl, z), (x, fl + 1, z), (x, fl + 2, z))
    for x in range(24, 28):
        put(c, x, g - 4, 4, "minecraft:polished_deepslate")
        protect(c, (x, g - 3, 4), (x, g - 2, 4))
    fill(c, 14, g - 3, 2, 37, g + 6, 2, "minecraft:white_concrete")
    fill(c, 13, g - 3, 2, 13, g + 6, 2, "minecraft:red_wool")
    fill(c, 38, g - 3, 2, 38, g + 6, 2, "minecraft:red_wool")
    for x, z in ((15, 3), (17, 4), (30, 3), (33, 4), (35, 3)):
        _bag(c, x, g - 3, z, "east", rng.choice(["gray", "green", "brown", "blue"]))
    put(c, 21, g - 4, 3, "minecraft:cobblestone")
    put(c, 21, g - 3, 3, S("minecraft:campfire", facing="north", lit=False))
    for x in (19, 23):
        put(c, x, g - 3, 3, S("minecraft:barrel", facing="up", open=False))
    for z in (6, 8):
        for x in (16, 20, 31, 35):
            fl = g - (9 - z)
            if rng.random() < 0.6:
                put(c, x, fl + 1, z, "minecraft:gray_carpet")
    loot(c, 37, g - 3, 4, MALL_LOOT, facing="west", barrel=True)
    for x in range(14, 38, 6):
        put(c, x, g + 8, 6, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    # divisória sala/saguão com duas portas no alto da plateia
    fill(c, 13, y0, 10, 38, g + 8, 10, CW_)
    for x in (25, 26):
        door(c, x, y0, 10, "mcwdoors:metal_windowed_door", "south",
             "left" if x == 25 else "right")
        protect(c, (x, y0, 11), (x, y0 + 1, 11))
    # cabine de projeção sobre o saguão (z 11..13, piso g+5), janelinhas para a sala
    fill(c, 13, g + 5, 11, 38, g + 5, 13, "minecraft:dark_oak_planks")
    fill(c, 13, g + 5, 14, 38, g + 5, 15, slab("minecraft:dark_oak_slab", "top"))
    fill(c, 22, g + 6, 11, 31, g + 8, 13, AIR)
    walls(c, 21, g + 6, 10, 32, g + 8, 14, CA)
    fill(c, 22, g + 6, 11, 31, g + 8, 13, AIR)
    for x in (24, 27):
        put(c, x, g + 7, 10, S("minecraft:glass_pane"))
        put(c, x, g + 6, 11, "factory_blocks:metalbox")
        put(c, x, g + 7, 11, S("minecraft:end_rod", facing="north"))
    loot(c, 30, g + 6, 11, MALL_CACHE, facing="south")
    put(c, 29, g + 6, 11, S("supplementaries:safe", facing="south", open=False))
    put(c, 23, g + 6, 13, S("refurbished_furniture:dark_oak_desk", facing="north", left=False, right=False))
    put(c, 23, g + 7, 13, "supplementaries:book_pile")
    put(c, 26, g + 8, 12, lantern(True))
    fill(c, 13, g + 6, 11, 20, g + 6, 15, AIR)
    fill(c, 33, g + 6, 11, 38, g + 6, 15, AIR)
    # depósito de limpeza (x 13..15, z 11..13) com a escada de marinheiro
    walls(c, 13, y0, 11, 16, y0 + 3, 14, CA)
    fill(c, 14, y0, 12, 15, y0 + 3, 13, AIR)
    door(c, 15, y0, 14, "mcwdoors:metal_windowed_door", "south")
    protect(c, (15, y0, 15), (15, y0 + 1, 15))
    _ladder(c, 14, 12, y0, g + 6, "south")
    put(c, 15, y0, 12, S("minecraft:barrel", facing="up", open=False))
    fill(c, 14, g + 5, 12, 14, g + 5, 12, S("minecraft:ladder", facing="south", waterlogged=False))
    fill(c, 15, g + 6, 11, 21, g + 8, 13, AIR)
    fill(c, 14, g + 6, 11, 20, g + 6, 11, CA)
    for x in range(15, 21):
        put(c, x, g + 5, 12, "minecraft:dark_oak_planks")
        put(c, x, g + 5, 13, "minecraft:dark_oak_planks")
    fill(c, 21, g + 6, 12, 21, g + 7, 12, AIR)
    protect(c, (21, g + 6, 12), (21, g + 7, 12))
    # saguão: bilheteria, bombonière, mural de avisos, sacos de dormir
    for x in range(30, 37):
        put(c, x, y0, 12, S("mcwfurnitures:dark_oak_counter", facing="south"))
    put(c, 31, y0 + 1, 12, S("supplementaries:jar"))        # pote de doces da bombonière
    put(c, 34, y0 + 1, 12, S("refurbished_furniture:computer", facing="south", powered=False))
    for x in (18, 19):
        put(c, x, y0 + 1, 11, S("cluttered:bulletin_board_cluttered", facing="south", part="1" if x == 18 else "2"))
    _bag(c, 20, y0, 13, "east", "green")
    _bag(c, 22, y0, 14, "east", "gray")
    ceiling_lights(Room(c, 16, 11, 38, 15, y0, 4), S("refurbished_furniture:dark_ceiling_light", face="ceiling",
                                                     facing="north", powered=False), 4)
    # fachada do cinema: portas, marquise com letreiro caído
    for x in range(23, 29):
        fill(c, x, y0, 16, x, y0 + 2, 16, AIR)
        if x in (24, 25, 26, 27):
            door(c, x, y0, 16, "mcwdoors:birch_glass_door", "north", "left" if x % 2 == 0 else "right")
        protect(c, (x, y0, 15), (x, y0 + 1, 15), (x, y0, 17), (x, y0 + 1, 17))
    fill(c, 19, g + 4, 17, 32, g + 4, 19, slab("minecraft:smooth_quartz_slab", "top"))
    fill(c, 19, g + 5, 17, 32, g + 5, 17, "minecraft:black_concrete")
    for x in range(19, 33, 2):
        put(c, x, g + 3, 19, S("minecraft:redstone_lamp", lit=False))
    _letters(c, "CINE", 19, g + 10, 16, "minecraft:yellow_concrete", fallen={2})
    for x, z in ((27, 20), (28, 21), (27, 21)):
        put(c, x, y0, z, slab("minecraft:smooth_stone_slab"))
    put(c, 27, y0, 19, "minecraft:yellow_concrete")
    put(c, 28, y0, 20, "minecraft:yellow_concrete")
    # --- praça de alimentação ao sul (z 49..58): pérgola, quiosques, cozinha comunitária
    _pave(c, 12, 48, 39, 58, g, "mcwpaths:brick_flagstone", rng, "minecraft:cracked_stone_bricks", 0.08)
    for x in range(14, 38, 4):
        for z in (50, 56):
            fill(c, x, y0, z, x, g + 3, z, S("minecraft:dark_oak_fence"))
    for x in range(14, 38):
        for z in range(50, 57):
            if x % 2 == 0 or z in (50, 56):
                put(c, x, g + 4, z, slab("minecraft:dark_oak_slab"))
    for x in range(16, 36, 4):
        for z in (52, 54):
            if rng.random() < 0.8:
                _table4(c, x, y0, z, "dark_oak", chairs=rng.random() < 0.7)
    for x in (13, 38):
        for z in range(50, 57, 3):
            put(c, x, y0, z, S("mcwfurnitures:dark_oak_counter", facing="east" if x == 13 else "west"))
            put(c, x, g + 3, z, S("supplementaries:awning_orange", facing="east" if x == 13 else "west", slanted=True, bottom=False))
    for x in (20, 24, 28):
        put(c, x, g, 58, "minecraft:cobblestone")
        put(c, x, y0, 58, S("minecraft:campfire", facing="north", lit=False))
        put(c, x, y0 + 1, 58, "minecraft:cauldron")
        put(c, x + 1, y0, 58, S("minecraft:barrel", facing="up", open=False))
    loot(c, 32, y0, 58, MALL_FOOD, facing="north")
    loot(c, 13, y0, 57, MALL_FOOD, facing="east", barrel=True)
    # --- doca de carga e beco de serviço (leste)
    _pave(c, 40, 17, 55, 50, g, "minecraft:gray_concrete", rng, "minecraft:cobblestone", 0.1)
    for z in (37, 38, 39):
        fill(c, 39, y0, z, 39, y0 + 1, z, AIR)
        put(c, 39, y0 + 2, z, S("mcwdoors:garage_gray_door", facing="east", open=False, part="top"))
        protect(c, (39, y0, z), (39, y0 + 1, z), (38, y0, z), (38, y0 + 1, z))
    fill(c, 40, y0, 35, 40, y0, 41, "minecraft:smooth_stone")
    for z in (35, 41):
        put(c, 40, y0 + 1, z, "minecraft:black_concrete")
    truck(c, 47, g, 38, "east", "blue", rng)
    for x, z in ((42, 26), (43, 27), (42, 44), (44, 46)):
        crate_stack(c, x, y0, z, rng, 2)
    walls(c, 50, y0, 22, 52, y0 + 1, 24, "minecraft:green_concrete")
    fill(c, 51, y0 + 1, 23, 51, y0 + 1, 23, AIR)
    walls(c, 50, y0, 28, 52, y0 + 1, 30, "minecraft:green_concrete")
    # --- estacionamento oeste e rua ao sul
    _pave(c, 0, 17, 11, 58, g, "minecraft:gray_concrete", rng, "minecraft:andesite", 0.08)
    for z in range(20, 56, 4):
        fill(c, 2, g, z, 8, g, z, "minecraft:white_concrete")
    for z, f, col in ((22, "east", "red"), (30, "west", "light_blue"), (42, "east", "white"), (50, "east", "lime")):
        car(c, 5, g, z, f, col, rng)
    for z in (18, 34, 50):
        street_lamp(c, 11, g, z, lit=False)
    hedge(c, 0, g + 1, 0, 55, 0)
    for x in (3, 46, 52):
        tree(c, x, y0, 6, "oak", random.Random(x))
    overgrow_ground(c, 0, 0, 55, 59, g, rng, 0.25)
    weather(c, rng, 0.5, climate="temperate", glass_loss=0.3, roof_holes=False)
    return finish(c)
# =============================================================================
# 5. ESTAÇÃO DE METRÔ (2 variações). Superfície comum na camada MG = 22 -> start_y = -23.
# Toda a parte subterrânea fica encapsulada em rocha dentro do próprio modelo.
# =============================================================================
MG = 22
METRO_LOOT, METRO_STAFF, METRO_CACHE = "p12_metro_station", "p12_metro_staff", "p12_metro_cache"
RUBBLE = ["minecraft:cobblestone", "minecraft:gravel", "minecraft:stone", "minecraft:andesite", "minecraft:tuff",
          "minecraft:cobbled_deepslate", "minecraft:mossy_cobblestone", "minecraft:cracked_stone_bricks"]
def _rubble(c, rng, x1, x2, z1, z2, y1, ytop):
    """Desabamento: entulho misto. ytop(x, z) dá o topo de cada coluna (topo irregular, rampa de escombros)."""
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            for y in range(y1, ytop(x, z) + 1):
                put(c, x, y, z, rng.choice(RUBBLE))
def _bore(c, x1, x2, z1, z2, y1, y2, lining, bed="minecraft:gravel"):
    """Túnel de via: ar em y1..y2 sobre z1..z2, cantos superiores chanfrados, revestimento e leito de brita."""
    for x in range(x1, x2 + 1):
        fill(c, x, y1 - 1, z1 - 1, x, y2 + 1, z2 + 1, lining)
        fill(c, x, y1, z1, x, y2, z2, AIR)
        put(c, x, y2, z1, lining)
        put(c, x, y2, z2, lining)
        fill(c, x, y1 - 1, z1, x, y1 - 1, z2, bed)
def _sleepers(c, x1, x2, y, zc):
    for x in range(x1, x2 + 1, 2):
        fill(c, x, y, zc - 1, x, y, zc + 1, S("minecraft:stripped_dark_oak_log", axis="z"))
def _metro_car(c, rng, x1, x2, f, zc, side="south", body="minecraft:white_concrete", stripe="minecraft:blue_concrete",
               open_doors=True, cab=None, gangways=(), broken=0.12, bogies=True):
    """Vagão de 5 de largura (zc±2): piso na camada f, faixa em f+1, janelas em f+2, teto em f+4.
    Portas duplas em x1+3..4 e x2-4..3 dos dois lados (abertas do lado da plataforma se open_doors).
    cab = 'west'/'east': extremidade com para-brisa, painel e banco do maquinista atrás de divisória.
    gangways = extremidades com passagem de intercomunicação. Retorna a célula do maquinista (x, z)."""
    zn, zs = zc - 2, zc + 2
    fill(c, x1, f, zn, x2, f, zs, "minecraft:gray_concrete")
    fill(c, x1 + 1, f, zn + 1, x2 - 1, f, zs - 1, "minecraft:polished_andesite")
    doors = {x1 + 3, x1 + 4, x2 - 4, x2 - 3}
    for x in range(x1, x2 + 1):
        for z in (zn, zs):
            put(c, x, f + 1, z, stripe)
            if x in (x1, x2):
                put(c, x, f + 2, z, body)
            else:
                put(c, x, f + 2, z, S("minecraft:glass_pane") if rng.random() > broken else AIR)
            put(c, x, f + 3, z, body)
            put(c, x, f + 4, z, slab("minecraft:smooth_stone_slab"))
    for x in (x1, x2):
        for z in range(zn + 1, zs):
            put(c, x, f + 1, z, stripe)
            put(c, x, f + 2, z, body)
            put(c, x, f + 3, z, body)
    fill(c, x1 + 1, f + 1, zn + 1, x2 - 1, f + 3, zs - 1, AIR)
    fill(c, x1, f + 4, zn + 1, x2, f + 4, zs - 1, "minecraft:light_gray_concrete")
    for x in range(x1 + 2, x2 - 1, 4):
        put(c, x, f + 4, zc, S("minecraft:redstone_lamp", lit=False))
    # portas
    for wall_z, plat in ((zs, side == "south"), (zn, side == "north")):
        for i, x in enumerate(sorted(doors)):
            hinge = "left" if i % 2 == 0 else "right"
            opened = open_doors and plat
            put(c, x, f + 1, wall_z, S("create:train_door", facing="south" if wall_z == zs else "north", half="lower",
                                       hinge=hinge, open=opened, visible=True))
            put(c, x, f + 2, wall_z, S("create:train_door", facing="south" if wall_z == zs else "north", half="upper",
                                       hinge=hinge, open=opened, visible=True))
            protect(c, (x, f + 1, wall_z), (x, f + 2, wall_z))
            if plat:
                protect(c, (x, f + 1, wall_z - 1 if wall_z == zs else wall_z + 1))
    # passagens nas extremidades
    for end in gangways:
        ex = x1 if end == "west" else x2
        fill(c, ex, f + 1, zc, ex, f + 2, zc, AIR)
        protect(c, (ex, f + 1, zc), (ex, f + 2, zc))
    # cabine
    drv = None
    cab_cells = set()
    if cab:
        e, k = (x1, 1) if cab == "west" else (x2, -1)
        for z in range(zn + 1, zs):
            put(c, e, f + 2, z, S("minecraft:black_stained_glass_pane"))
        put(c, e, f + 1, zn + 1, S("minecraft:redstone_lamp", lit=False))
        put(c, e, f + 1, zs - 1, S("minecraft:redstone_lamp", lit=False))
        put(c, e + k, f + 1, zn + 1, slab("minecraft:polished_blackstone_slab", "top"))
        put(c, e + k, f + 2, zn + 1, S("minecraft:lever", face="floor", facing="east" if k == 1 else "west", powered=False))
        put(c, e + k, f + 1, zs - 1, stair("minecraft:dark_prismarine_stairs", "east" if k == 1 else "west"))
        p = e + 2 * k
        put(c, p, f + 1, zn + 1, stripe)
        put(c, p, f + 2, zn + 1, body)
        put(c, p, f + 1, zs - 1, stripe)
        put(c, p, f + 2, zs - 1, body)
        protect(c, (p, f + 1, zc), (p, f + 2, zc))
        drv = (e + k, zc)
        cab_cells = {e + k, p}
    # bancos ao longo das paredes, alças penduradas no corredor
    for x in range(x1 + 1, x2):
        if x in doors or x in cab_cells:
            continue
        put(c, x, f + 1, zn + 1, stair("minecraft:dark_prismarine_stairs", "north"))
        put(c, x, f + 1, zs - 1, stair("minecraft:dark_prismarine_stairs", "south"))
        if x % 2 == 0:
            put(c, x, f + 3, zc, S("minecraft:chain", axis="y", waterlogged=False))
    if bogies:
        for x in (x1 + 1, x1 + 2, x2 - 2, x2 - 1):
            for z in (zn + 1, zs - 1):
                put(c, x, f - 1, z, "minecraft:polished_blackstone")
    return drv
def _gangway(c, x, f, zc):
    put(c, x, f, zc, "minecraft:black_concrete")
    for z in (zc - 1, zc + 1):
        fill(c, x, f + 1, z, x, f + 2, z, "minecraft:black_wool")
    put(c, x, f + 3, zc, "minecraft:black_wool")
    fill(c, x, f + 1, zc, x, f + 2, zc, AIR)
    protect(c, (x, f + 1, zc), (x, f + 2, zc))
def _turnstiles(c, rng, x, z1, z2, y, gates, wide=()):
    """Linha de bloqueios no plano x: gabinetes de aço com leitor, braços (portões) entre eles.
    gates = células z dos braços; wide = portão de emergência aberto. O resto é vidro."""
    for z in range(z1, z2 + 1):
        if z in wide:
            put(c, x, y, z, S("immersiveengineering:steel_fence_gate", facing="east", in_wall=False, open=True))
            protect(c, (x, y, z), (x, y + 1, z))
        elif z in gates:
            roll = rng.random()
            if roll < 0.55:
                put(c, x, y, z, S("immersiveengineering:steel_fence_gate", facing="east", in_wall=False, open=True))
            elif roll < 0.8:
                put(c, x, y, z, AIR)
            else:
                put(c, x, y, z, S("immersiveengineering:steel_fence_gate", facing="east", in_wall=False, open=False))
            protect(c, (x, y, z), (x, y + 1, z), (x - 1, y, z), (x + 1, y, z))
        elif any(abs(z - gz) == 1 for gz in gates):
            put(c, x, y, z, "minecraft:iron_block")
            put(c, x, y + 1, z, S("minecraft:heavy_weighted_pressure_plate", power="0"))
        else:
            put(c, x, y, z, S("minecraft:glass_pane"))
            put(c, x, y + 1, z, S("minecraft:glass_pane") if rng.random() < 0.7 else AIR)
def _totem(c, x, y, z, panel="minecraft:blue_concrete", glyph="minecraft:white_concrete"):
    """Totem com o 'M' do metrô: poste de 2 e painel 5x6 no plano z (letra 3x5 centralizada)."""
    fill(c, x + 2, y, z, x + 2, y + 1, z, S("minecraft:polished_deepslate_wall"))
    fill(c, x, y + 2, z, x + 4, y + 7, z, panel)
    _letters(c, "M", x + 1, y + 6, z, glyph)
def _newsstand(c, rng, x1, z1, g, facing="south", color="green"):
    """Banca de jornal 5x4 de chapa colorida com toldo, balcão e pilhas de jornal."""
    x2, z2 = x1 + 4, z1 + 3
    fill(c, x1, g + 1, z1, x2, g + 3, z2, f"minecraft:{color}_concrete")
    fill(c, x1 + 1, g + 1, z1 + 1, x2 - 1, g + 3, z2 - 1, AIR)
    fill(c, x1, g + 4, z1, x2, g + 4, z2, slab("minecraft:smooth_stone_slab"))
    fz = z2 if facing == "south" else z1
    for x in range(x1 + 1, x2):
        put(c, x, g + 1, fz, S("mcwfurnitures:spruce_counter", facing=facing))
        put(c, x, g + 2, fz, AIR)
        put(c, x, g + 3, fz + (1 if facing == "south" else -1), S(f"supplementaries:awning_{color}", facing=facing,
                                                                   slanted=True, bottom=False))
    for x in range(x1 + 1, x2):
        put(c, x, g + 1, z1 + 1 if facing == "south" else z2 - 1,
            S("cluttered:newspaper_pile_tall" if rng.random() < 0.5 else "cluttered:newspaper_pile_short",
              facing=facing, waterlogged=False))
    put(c, x2, g + 1, (z1 + z2) // 2, AIR)
    put(c, x2, g + 2, (z1 + z2) // 2, AIR)
    protect(c, (x2, g + 1, (z1 + z2) // 2), (x2, g + 2, (z1 + z2) // 2))
def build_metro_station_ruin_a() -> StructureCanvas:
    """Estação Aurora, Linha Azul: estação moderna de plataforma central sob uma praça.
    Na noite do apagão o último trem parou com as portas abertas e os passageiros fugiram a pé pelos túneis;
    o túnel oeste desabou logo depois. Dias mais tarde a adutora rompeu sob o túnel leste: o leito cedeu e o
    vagão de cauda afundou numa cratera alagada, com a maleta do maquinista (melhor baú) presa na cabine
    submersa. As bombas da galeria de serviço nunca religaram. Sobreviventes acamparam na ponta oeste da
    plataforma; as catracas do mezanino foram arrombadas e a bilheteria, saqueada. O chefe da estação desceu
    pela escada de marinheiro do seu escritório até a galeria de serviço e deixou o diário na mesa."""
    rng = random.Random(120501)
    g = MG
    c = _canvas(64, 31, 40, g)
    fill(c, 0, 0, 0, 63, 3, 39, "minecraft:deepslate")
    for _ in range(40):
        x, y, z = rng.randint(0, 63), rng.randint(4, 18), rng.randint(0, 39)
        fill(c, x, y, z, min(63, x + 2), y + 1, min(39, z + 1), rng.choice(["minecraft:tuff", "minecraft:andesite",
                                                                            "minecraft:diorite", "minecraft:gravel"]))
    # --- superfície pavimentada primeiro (escadas e respiros cortam o piso depois)
    _pave(c, 0, 6, 34, 26, g, "minecraft:polished_andesite", rng, "minecraft:cracked_stone_bricks", 0.1)
    for x in range(0, 35, 4):
        for z in (6, 26):
            put(c, x, g, z, "minecraft:stone_bricks")
    _road(c, 0, 30, 63, 36, g, "x", rng)
    _pave(c, 0, 27, 63, 29, g, "minecraft:smooth_stone", rng, "minecraft:cobblestone", 0.08)
    _pave(c, 0, 37, 63, 39, g, "minecraft:smooth_stone", rng, "minecraft:cobblestone", 0.08)
    fill(c, 2, g, 12, 12, g, 19, "minecraft:polished_andesite")
    TILE, BAND, DADO, CEILB = "minecraft:quartz_bricks", "minecraft:blue_concrete", "minecraft:polished_andesite", "minecraft:smooth_quartz"
    LINING = "minecraft:deepslate_bricks"
    TB, PF, PY, MY = 5, 7, 8, 15  # topo do leito, topo da plataforma, pés na plataforma, pés no mezanino
    # --- salão das plataformas: x 8..47, z 5..26
    for y in range(4, 14):
        ring(c, 7, y, 4, 48, 27, DADO if y <= 7 else BAND if y == 11 else TILE)
    fill(c, 8, 6, 5, 47, 13, 26, AIR)
    fill(c, 8, 4, 5, 47, 4, 26, "minecraft:stone")
    fill(c, 8, TB, 5, 47, TB, 26, "minecraft:gravel")
    # abóbada sobre a parte leste (x 29..47), mezanino sobre a oeste (x 8..28)
    fill(c, 29, 14, 4, 47, 18, 27, CEILB)
    vh = lambda z: 13 + min(4, min(z - 4, 27 - z))  # noqa: E731
    for x in range(29, 48):
        for z in range(5, 27):
            fill(c, x, 14, z, x, vh(z), z, AIR)
            if x % 6 == 5:
                put(c, x, vh(z), z, "minecraft:light_gray_concrete")
    # túneis: oeste desabado, leste norte alagado (cratera), leste sul com saída de emergência
    for zc, (za, zb) in ((8, (5, 10)), (23, (21, 26))):
        _bore(c, 0, 6, za, zb, 6, 12, LINING)
        _bore(c, 49, 63, za, zb, 6, 12, LINING)
        fill(c, 7, 6, za, 7, 12, zb, AIR)
        fill(c, 48, 6, za, 48, 12, zb, AIR)
        for x in (7, 48):
            put(c, x, 12, za, LINING)
            put(c, x, 12, zb, LINING)
        _sleepers(c, 0, 63, TB, zc)
        for x in range(0, 64):
            put(c, x, 6, zc, S("minecraft:rail", shape="east_west"))
    # plataforma central z 11..20
    fill(c, 8, 4, 11, 47, PF, 20, "minecraft:smooth_stone")
    _pave(c, 8, 12, 47, 19, PF, "minecraft:smooth_stone", rng, "minecraft:polished_andesite", 0.18)
    for x in range(8, 48):
        for z in (11, 20):
            put(c, x, PF, z, "minecraft:yellow_terracotta")
            put(c, x, 6, z, "minecraft:polished_blackstone")
    # degraus de serviço na ponta leste, descendo para o leito da via sul
    for z in range(16, 21):
        put(c, 46, PF, z, AIR)
        put(c, 46, 6, z, stair("minecraft:polished_andesite_stairs", "west"))
        fill(c, 47, 6, z, 47, PF, z, AIR)
        put(c, 47, TB, z, "minecraft:smooth_stone")
        protect(c, (46, 7, z), (47, 6, z), (47, 7, z))
    fill(c, 46, PY, 15, 47, PY, 15, S("minecraft:iron_bars"))
    fill(c, 47, PY, 11, 47, PY, 14, S("minecraft:iron_bars"))
    _sign(c, 47, 9, 13, "west", "attention")
    # pilares
    for x in range(11, 46, 6):
        for z in (13, 18):
            fill(c, x, PY, z, x, 13 if x < 29 else vh(z), z, S("minecraft:quartz_pillar", axis="y"))
    # sinalização nas paredes de via: painéis com o nome da estação, cartazes, faixa azul
    for x0 in (12, 30, 40):
        for x in range(x0, x0 + 3):
            put(c, x, 9, 26, S("dndecor:blue_display_board", facing="north", up=True, down=False, waterlogged=False))
            put(c, x, 10, 26, S("dndecor:blue_display_board", facing="north", up=False, down=True, waterlogged=False))
    for x in (20, 26, 35, 45):
        put(c, x, 9, 26, S("cluttered:cauldron_poster", face="wall", facing="north"))
    # --- teto do salão sob o mezanino e luzes
    fill(c, 8, 14, 5, 28, 14, 26, CEILB)
    for x in (9, 13, 21, 25):
        for z in (12, 19):
            put(c, x, 13, z, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    for x in (10, 16, 22):
        for z in (8, 23):
            put(c, x, 13, z, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    for x in (32, 38, 44):
        for z in (15, 16):
            fill(c, x, 15, z, x, 17, z, S("minecraft:chain", axis="y", waterlogged=False))
            put(c, x, 14, z, lantern(True, soul=x == 38))
    # respiro de ventilação: grelha na praça sobre a abóbada (luz do dia entra na plataforma)
    fill(c, 37, 18, 13, 41, 21, 18, TILE)
    fill(c, 38, 18, 14, 40, 21, 17, AIR)
    fill(c, 38, g, 14, 40, g, 17, "factory_blocks:grate")
    # --- mezanino (x 8..27, z 5..26, pés em 15) com bilheteria, catracas e acesso à plataforma
    fill(c, 7, 14, 4, 28, 19, 27, TILE)
    fill(c, 8, 15, 5, 27, 18, 26, AIR)
    _pave(c, 8, 5, 27, 26, 14, "minecraft:polished_diorite", rng, "minecraft:diorite", 0.1)
    fill(c, 8, 19, 5, 27, 19, 26, CEILB)
    ring(c, 7, 15, 4, 28, 27, BAND)
    for z in range(9, 23):
        if z % 3:
            fill(c, 28, 16, z, 28, 17, z, S("minecraft:light_gray_stained_glass_pane"))
    put(c, 28, 17, 7, S("supplementaries:clock_block", facing="west", two_faced=False))
    _stairs(c, 26, 15, "west", PY, 7, "minecraft:smooth_quartz_stairs", under=CEILB, width=2, side="south")
    fill(c, 21, 14, 15, 26, 14, 16, AIR)
    for k in range(7):
        for z in (14, 17):
            fill(c, 26 - k, PY, z, 26 - k, min(13, PY + k + 1), z, S("minecraft:glass_pane"))
    for x in range(21, 28):
        put(c, x, MY, 14, S("minecraft:iron_bars"))
        put(c, x, MY, 17, S("minecraft:iron_bars"))
    put(c, 27, MY, 15, S("minecraft:iron_bars"))
    put(c, 27, MY, 16, S("minecraft:iron_bars"))
    # escada para a superfície (sobe para oeste, sai no quiosque)
    cells = _stairs(c, 13, 15, "west", MY, 8, "minecraft:smooth_quartz_stairs", under=TILE, width=2, side="south")
    for k in range(8):
        x = 13 - k
        for z in (14, 17):
            for y in range(MY + k, MY + k + 4):
                if y > 18 or x < 8:
                    if y < g:
                        put(c, x, y, z, TILE)
            if x >= 8 and MY + k + 1 <= 18:
                put(c, x, MY + k + 1, z, S("minecraft:iron_bars"))
    for (x, z) in cells:
        k = 13 - x
        if MY + k + 4 < g:
            put(c, x, MY + k + 4, z, TILE)
    # catracas em x = 16 (área paga a leste)
    _turnstiles(c, rng, 16, 5, 26, MY, gates={10, 12, 14, 16, 18, 20}, wide={23, 24})
    # bilheteria saqueada (x 8..12, z 5..9)
    fill(c, 12, MY, 5, 12, 18, 9, TILE)
    fill(c, 8, MY, 9, 12, 18, 9, TILE)
    for z in (6, 7, 8):
        put(c, 12, MY, z, S("mcwfurnitures:spruce_counter", facing="east"))
        put(c, 12, MY + 1, z, S("minecraft:glass_pane") if z != 7 else AIR)
    door(c, 10, MY, 9, "mcwdoors:metal_windowed_door", "south")
    protect(c, (10, MY, 10), (10, MY + 1, 10))
    put(c, 11, MY, 6, S("refurbished_furniture:dark_oak_desk", facing="east", left=False, right=False))
    put(c, 11, MY + 1, 6, S("refurbished_furniture:computer", facing="east", powered=False))
    put(c, 9, MY, 6, S("supplementaries:safe", facing="east", open=True))
    loot(c, 9, MY, 8, METRO_LOOT, facing="east", barrel=True)
    put(c, 11, MY, 8, "supplementaries:book_pile")
    put(c, 10, 18, 7, CEIL)
    # máquinas de bilhete e mural de avisos na área livre
    for x in (9, 11, 13):
        put(c, x, MY, 26, "minecraft:light_blue_concrete")
        put(c, x, MY + 1, 26, S("refurbished_furniture:computer", facing="north", powered=False))
    for z, part in ((20, "1"), (21, "2")):
        put(c, 8, MY + 1, z, S("cluttered:bulletin_board_cluttered", facing="east", part=part))
    for z in (12, 13, 18, 19):
        crate_stack(c, 14, MY, z, rng, 2)
    # área paga: mapa da linha, bancos, máquina de chiclete, lixo
    for x in range(19, 26):
        put(c, x, MY + 1, 5, S("dndecor:blue_display_board", facing="south", up=True, down=False, waterlogged=False))
        put(c, x, MY + 2, 5, S("dndecor:blue_display_board", facing="south", up=False, down=True, waterlogged=False))
    bench(c, 18, MY, 9, "east", 3, "spruce")
    bench(c, 18, MY, 21, "east", 3, "spruce")
    put(c, 27, MY, 6, S("cluttered:gumball_machine_red", facing="west", part="1"))
    put(c, 27, MY + 1, 6, S("cluttered:gumball_machine_red", facing="west", part="2"))
    put(c, 27, MY, 25, "minecraft:cauldron")
    for x in range(10, 27, 5):
        for z in (7, 12, 20, 24):
            if not (8 <= x <= 12 and z <= 9):
                put(c, x, 18, z, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    _spill(c, rng, 8, 5, 27, 26, MY, [S("cluttered:newspaper_pile_short", facing="north", waterlogged=False),
                                       "minecraft:white_carpet", S("cluttered:briefcase_blank", facing="east", waterlogged=False),
                                       "supplementaries:book_pile"], 16)
    # escritório do chefe da estação (x 8..14, z 28..31), com alçapão e escada de marinheiro para a galeria
    fill(c, 7, 14, 27, 15, 19, 32, TILE)
    fill(c, 8, MY, 28, 14, 18, 31, AIR)
    fill(c, 8, 14, 28, 14, 14, 31, "minecraft:spruce_planks")
    door(c, 12, MY, 27, "mcwdoors:metal_windowed_door", "north")
    protect(c, (12, MY, 26), (12, MY + 1, 26), (12, MY, 28), (12, MY + 1, 28))
    put(c, 13, MY, 30, S("refurbished_furniture:dark_oak_desk", facing="north", left=False, right=False))
    put(c, 13, MY + 1, 30, "supplementaries:book_pile")
    put(c, 13, MY, 29, S("refurbished_furniture:dark_oak_chair", facing="south", tucked=False))
    for x in (11, 12, 13):
        put(c, x, MY + 1, 31, S("refurbished_furniture:television", facing="north", powered=False))
        put(c, x, MY, 31, "factory_blocks:metalbox")
    put(c, 14, MY, 28, S("supplementaries:safe", facing="west", open=False))
    loot(c, 14, MY, 29, METRO_STAFF, facing="west")
    put(c, 11, 18, 29, CEIL)
    # --- galeria de serviço (z 30..31, x 9..60, pés em 6) e salas técnicas ao sul (z 33..38)
    fill(c, 8, TB, 29, 61, 9, 39, "minecraft:polished_andesite")
    fill(c, 9, 6, 30, 60, 8, 31, AIR)
    fill(c, 9, TB, 30, 60, TB, 31, "minecraft:gray_concrete")
    fill(c, 9, 9, 30, 60, 9, 31, "minecraft:smooth_stone")
    pipe_run(c, 10, 8, 31, 60, 31)
    put(c, 9, 14, 31, AIR)
    fill(c, 9, 9, 31, 9, 13, 31, AIR)
    _ladder(c, 9, 31, 6, 14, "north")
    for x in range(12, 60, 8):
        put(c, x, 8, 30, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    put(c, 30, 8, 30, CEIL)
    for x, za in ((46, 27), (55, 27)):
        fill(c, x, 6, 28, x, 7, 29, AIR)
        door(c, x, 6, za, "mcwdoors:metal_door", "south")
        protect(c, (x, 6, za - 1), (x, 7, za - 1), (x, 6, 28), (x, 7, 28), (x, 6, 29), (x, 7, 29), (x, 6, 30), (x, 7, 30))
        _sign(c, x + 1, 8, za - 1 if za == 27 else za, "north", "attention")
    rooms = [((10, 16), "locker"), ((18, 26), "control"), ((28, 36), "storage"), ((38, 47), "pump"), ((49, 58), "generator")]
    for (rx1, rx2), kind in rooms:
        dx_ = (rx1 + rx2) // 2
        fill(c, rx1, 6, 33, rx2, 8, 38, AIR)
        put(c, dx_, 6, 32, AIR)
        put(c, dx_, 7, 32, AIR)
        door(c, dx_, 6, 32, "mcwdoors:metal_door", "south")
        protect(c, (dx_, 6, 31), (dx_, 7, 31), (dx_, 6, 33), (dx_, 7, 33))
        r = _room(c, rng, rx1, 33, rx2, 38, 6, kind, [(dx_, 32)], h=3, wood="spruce", color="gray",
                  light=S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
        if kind == "control":
            place_room_loot(r, METRO_STAFF)
        elif kind in ("storage", "locker"):
            place_room_loot(r, METRO_LOOT, barrel=kind == "storage")
        elif kind == "pump":
            for x in range(rx1 + 1, rx2):
                for z in (37, 38):
                    if is_air(c, x, 6, z):
                        put(c, x, TB, z, "minecraft:water")
                        put(c, x, TB - 1, z, "minecraft:mud")
    # --- trem parado na via norte: frente a oeste (x 12), cauda afundada na cratera leste
    _metro_car(c, rng, 12, 23, PF, 8, "south", cab="west", gangways=("east",))
    _gangway(c, 24, PF, 8)
    _metro_car(c, rng, 25, 36, PF, 8, "south", gangways=("west", "east"), broken=0.25)
    _gangway(c, 37, PF, 8)
    _metro_car(c, rng, 38, 49, PF, 8, "south", gangways=("west", "east"), broken=0.3)
    put(c, 50, 7, 8, S("minecraft:chain", axis="x", waterlogged=False))
    # cratera: leito cedido (fundo em y 1), água y 2..5; vagão de cauda afundado com a cabine submersa
    fill(c, 50, 1, 4, 61, 5, 11, LINING)
    fill(c, 50, 2, 5, 61, 5, 10, AIR)
    fill(c, 50, 1, 5, 61, 1, 10, "minecraft:mud")
    for x in range(50, 62):
        put(c, x, 6, 8, AIR)
        fill(c, x, TB, 5, x, TB, 10, AIR)
    _metro_car(c, rng, 51, 61, 2, 8, "south", open_doors=False, cab="east", gangways=("west",), broken=0.6, bogies=False)
    fill(c, 55, 6, 8, 56, 6, 8, AIR)
    _rubble(c, rng, 62, 63, 5, 10, 2, lambda x, z: 12 - (1 if (x + z) % 3 == 0 else 0))
    for x in range(50, 62):
        for z in range(5, 11):
            for y in range(2, 6):
                if is_air(c, x, y, z):
                    put(c, x, y, z, "minecraft:water")
    # Rasgo na cobertura junto à cabine. Mesmo sem nadar por baixo dos bancos há saída.
    fill(c, 57, 3, 8, 59, 5, 9, "minecraft:water")
    fill(c, 57, 6, 8, 59, 8, 9, AIR)
    loot(c, 60, 3, 8, METRO_CACHE, facing="west", waterlogged=True)
    put(c, 60, 4, 7, "minecraft:water")
    for x, z in ((52, 5), (57, 10), (59, 5)):
        put(c, x, 2, z, "minecraft:seagrass")
    for x, z, h in ((44, 7, 1), (45, 9, 2), (47, 6, 1), (46, 15, 1), (43, 21, 1), (51, 6, 2), (54, 9, 1), (58, 7, 2)):
        top = (vh(z) if x <= 47 else 12)
        put(c, x, top, z, S("minecraft:pointed_dripstone", thickness="tip" if h == 1 else "frustum", vertical_direction="down"))
        if h == 2:
            put(c, x, top - 1, z, S("minecraft:pointed_dripstone", thickness="tip", vertical_direction="down"))
    for x in range(40, 48):
        for z in range(5, 11):
            if get(c, x, TB, z) == "minecraft:gravel" and rng.random() < 0.5:
                put(c, x, TB, z, "minecraft:mud")
    # túnel oeste desabado (rampa de escombros sobre a via) e fim do túnel leste-sul
    _rubble(c, rng, 0, 6, 5, 10, 6, lambda x, z: 12 if x <= 2 else 12 - 2 * (x - 2) + (1 if (x * z) % 3 == 0 else 0))
    _rubble(c, rng, 0, 4, 21, 26, 6, lambda x, z: 12 if x <= 1 else 12 - 2 * (x - 1))
    _rubble(c, rng, 59, 63, 21, 26, 6, lambda x, z: 12 if x >= 61 else 12 - 2 * (61 - x))
    # --- interior do trem e acampamento dos sobreviventes
    for x in (16, 29, 33, 42, 46):
        put(c, x, PY, 7, S("cluttered:briefcase_blank" if x % 2 else "cluttered:briefcase_rover", facing="south", waterlogged=False))
    put(c, 30, PY, 7, AIR)
    loot(c, 30, PY, 7, METRO_LOOT, facing="south")
    for x, z, col in ((9, 13, "green"), (9, 16, "gray"), (12, 17, "blue"), (15, 12, "brown"), (18, 16, "red")):
        _bag(c, x, PY, z, "east", col)
    put(c, 13, PF, 15, "minecraft:cobblestone")
    put(c, 13, PY, 15, S("minecraft:campfire", facing="north", lit=False))
    for x in (12, 14):
        put(c, x, PY, 14, S("minecraft:barrel", facing="up", open=False))
    loot(c, 8, PY, 12, METRO_LOOT, facing="east", barrel=True)
    put(c, 8, PY, 19, S("camping:large_backpack", facing="east", unrolled=False))
    put(c, 10, PY, 19, S("camping:small_backpack", facing="north"))
    for z in (12, 19):
        crate_stack(c, 19, PY, z, rng, 2)
    put(c, 9, PY + 2, 18, lantern(False))
    put(c, 9, PY + 1, 18, "minecraft:spruce_planks")
    for x, z in ((31, 15), (37, 15), (43, 15)):
        bench(c, x, PY, z, "north", 2, "spruce")
        bench(c, x, PY, z + 1, "south", 2, "spruce")
    _spill(c, rng, 20, 12, 45, 19, PY, [S("cluttered:newspaper_pile_short", facing="north", waterlogged=False),
                                         "minecraft:moss_carpet", "minecraft:white_carpet"], 14)
    for x in range(26, 46):
        if rng.random() < 0.25:
            put(c, x, 6, rng.choice([22, 24, 25]), rng.choice(["minecraft:gravel", S("cluttered:newspaper_pile_short", facing="east",
                                                                                     waterlogged=False)]), keep=True)
    # --- superfície: praça com quiosque de vidro, totem, banca, respiro; rua com ônibus parado
    for x in range(36, 64, 9):
        street_lamp(c, x, g, 28, lit=False)
    street_lamp(c, 16, g, 28, lit=False)
    car(c, 12, g, 32, "east", "red", rng)
    car(c, 30, g, 35, "west", "gray", rng)
    car(c, 54, g, 32, "east", "white", rng)
    truck(c, 42, g, 34, "west", "yellow", rng, cargo="minecraft:yellow_concrete")
    # ponto de ônibus
    fill(c, 22, g + 1, 29, 26, g + 1, 29, AIR)
    for x in (22, 26):
        fill(c, x, g + 1, 29, x, g + 2, 29, S("minecraft:polished_deepslate_wall"))
    fill(c, 22, g + 3, 28, 26, g + 3, 29, slab("minecraft:smooth_stone_slab"))
    fill(c, 23, g + 2, 28, 25, g + 2, 28, S("minecraft:glass_pane"))
    bench(c, 23, g + 1, 28, "south", 3, "spruce")
    # quiosque de acesso (x 2..12, z 12..19)
    for x in range(2, 13):
        for z in range(12, 20):
            if x in (2, 12) or z in (12, 19):
                post = (x - 2) % 5 == 0 and z in (12, 19) or (z - 12) % 7 == 0 and x in (2, 12)
                for y in range(g + 1, g + 4):
                    put(c, x, y, z, "minecraft:polished_deepslate" if post else S("minecraft:light_blue_stained_glass_pane"))
    fill(c, 1, g + 4, 11, 13, g + 4, 20, "minecraft:light_gray_concrete")
    ring(c, 1, g + 4, 11, 13, 20, BAND)
    fill(c, 2, g + 1, 15, 2, g + 2, 16, AIR)
    protect(c, (2, g + 1, 15), (2, g + 2, 15), (2, g + 1, 16), (2, g + 2, 16), (1, g + 1, 15), (1, g + 1, 16))
    for x in (3, 4, 5):
        for z in (15, 16):
            protect(c, (x, g + 1, z), (x, g + 2, z))
    for x in range(6, 11):
        for z in (14, 17):
            put(c, x, g + 1, z, S("minecraft:iron_bars"))
    put(c, 10, g + 1, 15, S("minecraft:iron_bars"))
    put(c, 10, g + 1, 16, S("minecraft:iron_bars"))
    for x in (4, 9):
        put(c, x, g + 3, 13, CEIL)
    for x in (4, 5, 6):
        put(c, x, g + 2, 18, S("dndecor:blue_display_board", facing="north", up=False, down=False, waterlogged=False))
    _totem(c, 15, g + 1, 22)
    _newsstand(c, rng, 20, 12, g, "south", "green")
    for x, z in ((18, 9), (28, 20), (31, 10)):
        bench(c, x, g + 1, z, "south", 2, "dark_oak")
    for x, z in ((26, 8), (32, 22)):
        put(c, x, g, z, "minecraft:grass_block")
        tree(c, x, g + 1, z, "oak", random.Random(x * 7 + z))
    # parque tomado pelo mato a leste
    overgrow_ground(c, 35, 0, 63, 26, g, rng, 0.35, trees=5)
    overgrow_ground(c, 0, 0, 34, 5, g, rng, 0.3)
    for x, z in ((44, 6), (52, 12), (58, 22)):
        bench(c, x, g + 1, z, "south", 2, "spruce")
    weather(c, rng, 0.45, climate="temperate", glass_loss=0.25, roof_holes=False)
    # Poço de resgate dos bombeiros no parque, desembarque sobre a escotilha do vagão.
    fill(c, 57, 6, 8, 59, g+3, 9, AIR)
    fill(c, 57, 6, 7, 59, g, 7, LINING)
    for y in range(6, g+1):
        put(c, 58, y, 8, S("minecraft:ladder", facing="south", waterlogged=False))
    for x in (56,60):
        fill(c, x, g+1, 7, x, g+1, 10, "minecraft:iron_bars")
        put(c, x, g+2, 8, lantern())
    put(c, 58, g, 7, "minecraft:yellow_concrete")
    return finish(c)
def _work_loco(c, rng, x1, x2, f, zc, side="south"):
    """Locomotiva diesel de manutenção (amarela): capô com grelha e escapamento, passadiço com guarda-corpo,
    cabine na ponta leste com porta aberta para a plataforma. Retorna a célula interna da cabine."""
    zn, zs = zc - 2, zc + 2
    fill(c, x1, f, zn, x2, f, zs, "minecraft:black_concrete")
    for x in (x1, x2):
        for z in (zn, zs):
            put(c, x, f + 1, z, "minecraft:yellow_terracotta")
    hx2 = x2 - 4
    fill(c, x1 + 1, f + 1, zn + 1, hx2, f + 2, zs - 1, "minecraft:yellow_terracotta")
    fill(c, x1 + 1, f + 3, zn + 1, hx2, f + 3, zs - 1, slab("minecraft:smooth_stone_slab"))
    for x in range(x1 + 2, hx2, 2):
        put(c, x, f + 2, zn + 1, "factory_blocks:vent")
        put(c, x, f + 2, zs - 1, "factory_blocks:vent")
    put(c, x1 + 3, f + 3, zc, S("minecraft:polished_blackstone_wall"))
    put(c, x1 + 3, f + 4, zc, S("minecraft:polished_blackstone_wall"))
    for x in range(x1 + 1, hx2 + 1):
        for z in (zn, zs):
            put(c, x, f + 1, z, S("minecraft:iron_bars"))
    put(c, x1, f + 1, zc, S("minecraft:redstone_lamp", lit=False))
    put(c, x1, f + 2, zc, "minecraft:black_concrete")
    # cabine x2-3..x2
    fill(c, x2 - 3, f + 1, zn, x2, f + 3, zs, "minecraft:yellow_concrete")
    fill(c, x2 - 2, f + 1, zn + 1, x2 - 1, f + 3, zs - 1, AIR)
    for z in range(zn + 1, zs):
        put(c, x2, f + 2, z, S("minecraft:black_stained_glass_pane"))
        put(c, x2 - 3, f + 2, z, S("minecraft:black_stained_glass_pane"))
    for x in (x2 - 2, x2 - 1):
        put(c, x, f + 2, zn, S("minecraft:black_stained_glass_pane"))
    put(c, x2, f + 1, zc, S("minecraft:redstone_lamp", lit=False))
    fill(c, x2 - 3, f + 4, zn, x2, f + 4, zs, "minecraft:black_concrete")
    dz = zs if side == "south" else zn
    put(c, x2 - 2, f + 1, dz, AIR)
    put(c, x2 - 2, f + 2, dz, AIR)
    protect(c, (x2 - 2, f + 1, dz), (x2 - 2, f + 2, dz), (x2 - 2, f + 1, dz + (1 if side == "south" else -1)))
    put(c, x2 - 1, f + 1, zn + 1, slab("minecraft:polished_blackstone_slab", "top"))
    put(c, x2 - 1, f + 2, zn + 1, S("minecraft:lever", face="floor", facing="east", powered=False))
    put(c, x2 - 1, f + 1, zs - 1, stair("minecraft:spruce_stairs", "west"))
    for x in (x1 + 1, x1 + 2, x2 - 2, x2 - 1):
        for z in (zn + 1, zs - 1):
            put(c, x, f - 1, z, "minecraft:polished_blackstone")
    return (x2 - 2, zc)
def _flatcar(c, rng, x1, x2, f, zc, load="sleepers"):
    """Vagão-prancha com estacas e carga (dormentes empilhados ou trilhos e brita)."""
    zn, zs = zc - 2, zc + 2
    fill(c, x1, f, zn, x2, f, zs, "minecraft:dark_oak_planks")
    for x in (x1, x2):
        for z in (zn, zs):
            put(c, x, f + 1, z, S("minecraft:dark_oak_fence"))
    for x in range(x1 + 1, x2):
        for z in range(zn, zs + 1):
            if load == "sleepers" and zn < z < zs and x < x2 - 2:
                put(c, x, f + 1, z, S("minecraft:stripped_dark_oak_log", axis="z"))
                if x % 3 and rng.random() < 0.8:
                    put(c, x, f + 2, z, S("minecraft:stripped_dark_oak_log", axis="z"))
            elif load == "rails" and z == zc:
                put(c, x, f + 1, z, S("minecraft:rail", shape="east_west"))
    if load == "rails":
        for x in range(x1 + 1, x2, 3):
            put(c, x, f + 1, zn + 1, "minecraft:gravel")
            put(c, x, f + 1, zs - 1, "minecraft:gravel")
    for x in (x1 + 1, x2 - 1):
        for z in (zn + 1, zs - 1):
            put(c, x, f - 1, z, "minecraft:polished_blackstone")
def _bunk(c, x, y, z, facing="east", color="brown"):
    """Beliche: cama baixa em y, estrado de laje em y+1, cama alta em y+2 (2 células no sentido facing)."""
    dx, dz = VEC[facing]
    _bed(c, x, y, z, facing, color)
    for k in (0, 1):
        put(c, x + dx * k, y + 1, z + dz * k, slab("minecraft:spruce_slab", "top"))
    _bed(c, x, y + 2, z, facing, color)
def build_metro_station_ruin_b() -> StructureCanvas:
    """Estação Imperial (1912), Linha 1: estação histórica de abóbada de tijolos, plataformas laterais e
    passarela de ferro sobre as vias. Na guerra virou abrigo da Defesa Civil: beliches nas plataformas,
    posto da Cruz Vermelha, cozinha de sopa, gerador e caixa d'água no saguão, sacos de areia na entrada
    de cobre e vidro da praça. O túnel oeste foi emparedado; o leste desabou. Um vagão antigo e um trem de
    manutenção ficaram presos nas vias. A galeria de drenagem atrás da parede norte alagou quando as bombas
    pararam; só por ela, nadando, se chega à escada de marinheiro da cabine de sinalização suspensa sobre o
    túnel oeste, onde o sinaleiro guardou o melhor baú."""
    rng = random.Random(120502)
    g = MG
    c = _canvas(56, 31, 52, g)
    fill(c, 0, 0, 0, 55, 3, 51, "minecraft:deepslate")
    for _ in range(36):
        x, y, z = rng.randint(0, 55), rng.randint(4, 18), rng.randint(0, 51)
        fill(c, x, y, z, min(55, x + 2), y + 1, min(51, z + 1), rng.choice(["minecraft:tuff", "minecraft:andesite",
                                                                            "minecraft:granite", "minecraft:gravel"]))
    W, VAULT, BANDG, STB = "minecraft:calcite", "minecraft:bricks", "minecraft:green_terracotta", "minecraft:stone_bricks"
    COPPER = "minecraft:oxidized_cut_copper"
    TB, PF, PY = 8, 10, 11
    # --- superfície pavimentada primeiro: praça, calçada e rua de paralelepípedo com trilhos de bonde
    _pave(c, 0, 21, 55, 44, g, "minecraft:polished_andesite", rng, "minecraft:stone_bricks", 0.3)
    _pave(c, 0, 45, 55, 46, g, "minecraft:smooth_stone", rng, "minecraft:cobblestone", 0.08)
    _pave(c, 0, 47, 55, 51, g, "minecraft:cobblestone", rng, "minecraft:mossy_cobblestone", 0.15)
    for x in range(0, 56):
        put(c, x, g + 1, 48, S("minecraft:rail", shape="east_west"))
    # --- salão: abóbada de tijolos, x 4..47, z 6..25 (plataforma norte 6..10, vias 11..20, plataforma sul 21..25)
    fill(c, 3, 7, 5, 48, 20, 26, VAULT)
    vh = lambda z: min(19, 13 + min(z - 5, 26 - z))  # noqa: E731
    for z in range(6, 26):
        fill(c, 4, 9, z, 47, vh(z), z, AIR)
    for x in (3, 48):
        fill(c, x, 7, 6, x, 14, 25, W)
    for z in (5, 26):
        for y in range(8, 14):
            fill(c, 3, y, z, 48, y, z, BANDG if y in (9, 13) else W)
    fill(c, 4, 7, 11, 47, TB, 20, "minecraft:gravel")
    for zp in ((6, 10), (21, 25)):
        fill(c, 4, 7, zp[0], 47, PF, zp[1], "minecraft:stone")
        for x in range(4, 48):
            for z in range(zp[0], zp[1] + 1):
                put(c, x, PF, z, "minecraft:white_terracotta" if (x + z) % 2 else "minecraft:gray_terracotta")
    for x in range(4, 48):
        for z in (10, 21):
            put(c, x, PF, z, "minecraft:smooth_stone")
            put(c, x, 9, z, "minecraft:polished_blackstone")
    # túneis de via dupla: oeste emparedado pela Defesa Civil, leste desabado
    _bore(c, 0, 2, 11, 20, 9, 14, VAULT)
    _bore(c, 49, 55, 11, 20, 9, 14, VAULT)
    for x in (3, 48):
        fill(c, x, 9, 11, x, 14, 20, AIR)
        put(c, x, 14, 11, VAULT)
        put(c, x, 14, 20, VAULT)
    for zc in (13, 18):
        _sleepers(c, 0, 55, TB, zc)
        for x in range(0, 56):
            put(c, x, 9, zc, S("minecraft:rail", shape="east_west"))
    for x in (0, 1, 2):
        for z in range(11, 21):
            for y in range(9, 15):
                put(c, x, y, z, "minecraft:cracked_stone_bricks" if rng.random() < 0.3 else STB)
    _sandbags(c, 4, 11, 4, 20, 9, h=2, gaps=())
    _rubble(c, rng, 51, 55, 11, 20, 9, lambda x, z: 14 if x >= 53 else 14 - 2 * (53 - x))
    # luzes: arandelas sob a abóbada e lanternas penduradas sobre as vias
    for x in range(8, 46, 6):
        for z in (6, 25):
            put(c, x, 14, z, S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False))
    for x in (12, 34, 42):
        for z in (15, 16):
            fill(c, x, 17, z, x, 19, z, S("minecraft:chain", axis="y", waterlogged=False))
            put(c, x, 16, z, lantern(True))
    for x0 in (14, 36):
        for x in range(x0, x0 + 3):
            for z, fc in ((6, "south"), (25, "north")):
                put(c, x, 12, z, S("dndecor:blue_display_board", facing=fc, up=False, down=False, waterlogged=False))
    # --- passarela de ferro sobre as vias (deck y 15, x 21..25) com escadas para as duas plataformas
    fill(c, 21, 15, 11, 25, 15, 20, "minecraft:spruce_planks")
    for x in (21, 25):
        fill(c, x, 14, 11, x, 14, 20, slab("minecraft:polished_blackstone_slab", "top"))
        fill(c, x, 16, 11, x, 16, 20, S("minecraft:iron_bars"))
    _stairs(c, 22, 6, "south", PY, 5, "minecraft:spruce_stairs", width=3, side="east")
    _stairs(c, 22, 25, "north", PY, 5, "minecraft:spruce_stairs", width=3, side="east")
    for k in range(5):
        for x in (21, 25):
            put(c, x, PY + k + 1, 6 + k, S("minecraft:iron_bars"))
            put(c, x, PY + k + 1, 25 - k, S("minecraft:iron_bars"))
    # --- vagão antigo (via norte, portas para a plataforma norte) e trem de manutenção (via sul)
    _metro_car(c, rng, 6, 17, PF, 13, "north", body="minecraft:green_terracotta", stripe="minecraft:spruce_planks",
               cab="west", gangways=("east",), broken=0.3)
    _metro_car(c, rng, 27, 38, PF, 13, "north", body="minecraft:green_terracotta", stripe="minecraft:spruce_planks",
               cab="east", gangways=("west",), broken=0.2)
    for x, z, col in ((9, 14, "gray"), (13, 14, "brown"), (30, 14, "green")):
        _bag(c, x, PY, z, "east", col)
    loot(c, 34, PY, 14, METRO_LOOT, facing="north")
    _work_loco(c, rng, 38, 47, PF, 18, "south")
    _flatcar(c, rng, 27, 36, PF, 18, "sleepers")
    put(c, 37, PF, 18, S("minecraft:chain", axis="x", waterlogged=False))
    loot(c, 45, PY, 17, METRO_LOOT, facing="west", barrel=True)
    # draisina abandonada na ponta oeste da via sul
    fill(c, 6, PF, 17, 9, PF, 19, slab("minecraft:spruce_slab", "top"))
    put(c, 7, PY, 18, S("minecraft:spruce_fence"))
    put(c, 8, PY, 18, S("minecraft:lever", face="floor", facing="east", powered=False))
    # --- plataforma norte: beliches do abrigo e posto da Cruz Vermelha
    for x in (5, 8, 11, 14, 17, 27, 30, 33):
        _bunk(c, x, PY, 6, "east", rng.choice(["brown", "gray", "green", "light_gray"]))
    for x in (6, 9, 12, 15, 28, 31):
        if rng.random() < 0.6:
            put(c, x, PY, 7, rng.choice(["minecraft:brown_carpet", S("camping:small_backpack", facing="south"),
                                         S("cluttered:briefcase_rover", facing="south", waterlogged=False)]))
    _red_cross(c, 41, 12, 5, axis="x", size=1)
    for x in (38, 41, 44):
        _bed(c, x, PY, 7, "east", "white")
        _curtain(c, x + 2, PY, 7, "east", "white")
    _iv_stand(c, 40, PY, 9)
    _iv_stand(c, 43, PY, 9)
    loot(c, 37, PY, 6, "p12_city_hospital", facing="south")
    put(c, 46, PY, 6, S("supplementaries:sack", open=False))
    # --- plataforma sul: cozinha de sopa, mesas, rações e mural de desaparecidos
    for x in (30, 33, 36):
        put(c, x, PF, 25, "minecraft:cobblestone")
        put(c, x, PY, 25, S("minecraft:campfire", facing="north", lit=False))
        put(c, x, PY + 1, 25, "minecraft:cauldron")
        put(c, x + 1, PY, 25, S("minecraft:barrel", facing="up", open=False))
    for x in (29, 34):
        _table4(c, x, PY, 23, "spruce", chairs=True)
    for x in (12, 14, 16):
        crate_stack(c, x, PY, 25, rng, 2)
    loot(c, 18, PY, 25, METRO_LOOT, facing="north", barrel=True)
    for x, part in ((40, "1"), (41, "2")):
        put(c, x, PY + 1, 25, S("cluttered:bulletin_board_cluttered", facing="north", part=part))
    for x in range(42, 47):
        put(c, x, PY, 23, rng.choice(["minecraft:red_carpet", "minecraft:yellow_carpet", "minecraft:light_blue_carpet"]))
    _spill(c, rng, 4, 21, 47, 25, PY, ["minecraft:white_carpet", S("cluttered:newspaper_pile_short", facing="north",
                                                                   waterlogged=False), "supplementaries:book_pile"], 10)
    # --- saguão / bilheteria (x 16..34, z 27..37, pés em 16) convertido em dormitório
    SY = 16
    fill(c, 15, 15, 26, 35, 20, 38, W)
    fill(c, 16, SY, 27, 34, 19, 37, AIR)
    for x in range(16, 35):
        for z in range(27, 38):
            put(c, x, 15, z, "minecraft:white_terracotta" if (x + z) % 2 else "minecraft:gray_terracotta")
    fill(c, 16, 20, 27, 34, 20, 37, VAULT)
    ring(c, 15, SY, 26, 35, 38, BANDG)
    fill(c, 15, SY, 27, 15, SY + 2, 28, AIR)
    _turnstiles(c, rng, 20, 27, 37, SY, gates={29, 31, 33, 35})
    # bilheteria de madeira (x 29..33, z 28..31)
    walls(c, 29, SY, 27, 33, SY + 2, 31, "minecraft:dark_oak_planks")
    fill(c, 30, SY, 28, 32, SY + 2, 30, AIR)
    for z in (28, 29, 30):
        put(c, 29, SY, z, S("mcwfurnitures:spruce_counter", facing="west"))
        put(c, 29, SY + 1, z, S("minecraft:glass_pane") if z != 29 else AIR)
    fill(c, 29, SY + 3, 27, 33, SY + 3, 31, slab("minecraft:dark_oak_slab"))
    door(c, 31, SY, 31, "mcwdoors:spruce_classic_door", "south")
    protect(c, (31, SY, 32), (31, SY + 1, 32))
    put(c, 32, SY, 28, S("refurbished_furniture:dark_oak_desk", facing="west", left=False, right=False))
    put(c, 32, SY + 1, 28, "supplementaries:book_pile")
    put(c, 30, SY, 30, S("supplementaries:safe", facing="north", open=True))
    loot(c, 32, SY, 30, METRO_STAFF, facing="west")
    # escada para a superfície (sobe para o sul, x 24..25)
    _stairs(c, 24, 38, "south", SY, 7, "minecraft:stone_brick_stairs", under=W, width=2, side="east")
    for k in range(7):
        for x in (23, 26):
            for y in range(SY + k, SY + k + 4):
                if y < g:
                    put(c, x, y, 38 + k, W)
        if SY + k + 4 < g:
            fill(c, 24, SY + k + 4, 38 + k, 25, SY + k + 4, 38 + k, W)
    for x in (23, 26):
        _sandbags(c, x, 36, x, 37, SY, h=2)
    # dormitório: beliches, mesa de cadastro, caixa d'água, gerador
    for x, z in ((27, 37), (30, 37), (33, 35), (27, 35), (21, 36)):
        _bunk(c, x, SY, z, "east", rng.choice(["brown", "gray", "green"]))
    for x, part in ((21, "1"), (22, "2")):
        put(c, x, SY + 1, 27, S("cluttered:bulletin_board_cluttered", facing="south", part=part))
    _table4(c, 22, SY, 29, "spruce", chairs=True)
    put(c, 22, SY + 1, 29, "supplementaries:book_pile")
    for x in (33, 34):
        put(c, x, SY, 33, S("minecraft:water_cauldron", level="3"))
    for x in (16, 17):
        for z in (35, 36):
            put(c, x, SY, z, "create:industrial_iron_block")
            put(c, x, SY + 1, z, "factory_blocks:gears" if (x + z) % 2 else "factory_blocks:large_plating")
    put(c, 16, SY + 2, 35, "factory_blocks:exhaust")
    put(c, 18, SY, 37, S("minecraft:barrel", facing="up", open=False))
    put(c, 19, SY, 37, S("minecraft:barrel", facing="up", open=False))
    loot(c, 16, SY, 37, METRO_LOOT, facing="east", barrel=True)
    for x in (18, 24, 30):
        for z in (29, 34):
            put(c, x, 19, z, CEIL if x == 24 else S("refurbished_furniture:dark_ceiling_light", face="ceiling",
                                                     facing="north", powered=False))
    # --- passagem e escada do saguão para a plataforma sul (x 10..15, z 27..28)
    fill(c, 9, 10, 26, 15, 19, 29, W)
    fill(c, 10, PY, 27, 10, PY + 2, 28, AIR)
    fill(c, 10, PF, 27, 10, PF, 28, "minecraft:gray_terracotta")
    _stairs(c, 11, 27, "east", PY, 5, "minecraft:stone_brick_stairs", under=STB, width=2, side="south")
    fill(c, 10, PY, 26, 10, PY + 1, 26, AIR)
    door(c, 10, PY, 26, "mcwdoors:spruce_classic_door", "south")
    protect(c, (10, PY, 25), (10, PY + 1, 25))
    # --- galeria de drenagem alagada (z 1..3, x 2..47) atrás da parede norte
    fill(c, 1, 4, 0, 48, 10, 4, STB)
    fill(c, 2, 5, 1, 44, 9, 3, AIR)
    fill(c, 2, 4, 1, 40, 4, 3, "minecraft:mud")
    fill(c, 41, 5, 1, 44, 6, 3, STB)
    _stairs(c, 43, 2, "east", 7, 4, "minecraft:stone_brick_stairs", under=STB, width=2, side="south")
    fill(c, 47, PY, 2, 47, PY + 2, 4, AIR)
    fill(c, 47, PF, 2, 47, PF, 4, STB)
    door(c, 47, PY, 5, "minecraft:iron_door", "north")
    protect(c, (47, PY, 6), (47, PY + 1, 6), (47, PY, 4), (47, PY + 1, 4))
    for x in range(2, 41):
        for z in (1, 2, 3):
            for y in (5, 6):
                if is_air(c, x, y, z):
                    put(c, x, y, z, "minecraft:water")
    pipe_run(c, 4, 9, 3, 44, 3)
    for x in (10, 22, 34):
        put(c, x, 8, 1, S("minecraft:glow_lichen", north=True, south=False, east=False, west=False, up=False, down=False))
    put(c, 42, 7, 1, "factory_blocks:large_pipes")
    put(c, 42, 8, 1, "factory_blocks:piping")
    # escada de marinheiro no fundo oeste e corredor seco até a cabine de sinalização
    fill(c, 2, 10, 1, 2, 17, 1, AIR)
    _ladder(c, 2, 1, 5, 16, "east")
    fill(c, 2, 16, 2, 2, 17, 12, AIR)
    put(c, 2, 18, 6, lantern(True))
    door(c, 3, 16, 12, "mcwdoors:spruce_classic_door", "east")
    protect(c, (2, 16, 12), (2, 17, 12), (4, 16, 12), (4, 17, 12))
    # cabine de sinalização suspensa (x 4..7, z 11..20, piso y 15) sobre a boca do túnel oeste
    fill(c, 4, 15, 11, 7, 15, 20, "minecraft:spruce_planks")
    for z in (11, 20):
        fill(c, 4, 16, z, 7, 18, z, "minecraft:dark_oak_planks")
    for z in range(12, 20):
        put(c, 7, 16, z, "minecraft:dark_oak_planks")
        put(c, 7, 17, z, S("minecraft:glass_pane"))
        put(c, 7, 18, z, "minecraft:dark_oak_planks")
    fill(c, 4, 19, 11, 7, 19, 20, "minecraft:dark_oak_planks")
    fill(c, 4, 16, 12, 6, 18, 19, AIR)
    for z in (17, 19):
        put(c, 7, 14, z, stair("minecraft:dark_oak_stairs", "west", "top"))
    for z in range(13, 19):
        put(c, 6, 16, z, slab("minecraft:spruce_slab", "top"))
        put(c, 6, 17, z, S("minecraft:lever", face="floor", facing="east", powered=z % 2 == 0))
    for z in range(13, 19):
        put(c, 4, 17, z, S("dndecor:blue_display_board", facing="east", up=True, down=False, waterlogged=False))
        put(c, 4, 18, z, S("dndecor:blue_display_board", facing="east", up=False, down=True, waterlogged=False))
    put(c, 4, 16, 14, S("refurbished_furniture:spruce_chair", facing="east", tucked=False))
    put(c, 4, 16, 16, "supplementaries:book_pile")
    put(c, 4, 16, 15, lantern(False))
    loot(c, 4, 16, 18, METRO_CACHE, facing="east")
    put(c, 5, 18, 15, lantern(True))
    # --- superfície: pavilhão de cobre e vidro sobre a escada, letreiro METRO, sacos de areia, banca, respiro
    for x, z in ((21, 39), (28, 39), (21, 42), (28, 42), (21, 46), (28, 46)):
        fill(c, x, g + 1, z, x, g + 3, z, COPPER)
    fill(c, 21, g + 4, 39, 28, g + 4, 45, "minecraft:green_stained_glass")
    ring(c, 21, g + 4, 39, 28, 45, slab("minecraft:oxidized_cut_copper_slab"))
    for z in range(41, 45):
        for x in (23, 26):
            put(c, x, g + 1, z, "minecraft:oxidized_copper_grate")
    put(c, 24, g + 1, 40, "minecraft:oxidized_copper_grate")
    put(c, 25, g + 1, 40, "minecraft:oxidized_copper_grate")
    for z in (40, 41, 43, 44, 45):
        for x in (21, 28):
            put(c, x, g + 1, z, S("minecraft:iron_bars"))
    for x in (14, 34):
        fill(c, x, g + 1, 46, x, g + 2, 46, COPPER)
    fill(c, 14, g + 3, 46, 34, g + 8, 46, "minecraft:green_terracotta")
    _letters(c, "METRO", 15, g + 7, 46, "minecraft:yellow_terracotta", fallen={})
    for x in (14, 34):
        put(c, x, g + 3, 46, S("minecraft:oxidized_copper_bulb", lit=False, powered=False))
    fill(c, 22, g + 1, 46, 27, g + 2, 46, AIR)
    for x in range(22, 28):
        protect(c, (x, g + 1, 46), (x, g + 2, 46), (x, g + 1, 45), (x, g + 2, 45))
    _sandbags(c, 18, 38, 31, 38, g + 1, h=2)
    _sandbags(c, 18, 39, 18, 44, g + 1, h=2, gaps={(18, 42)})
    _sandbags(c, 31, 39, 31, 44, g + 1, h=2, gaps={(31, 42)})
    _newsstand(c, rng, 37, 40, g, "south", "lime")
    # torre de ventilação do abrigo sobre a abóbada (x 9..11, z 14..16)
    fill(c, 9, g + 1, 14, 11, g + 3, 16, "minecraft:bricks")
    fill(c, 9, g + 4, 14, 11, g + 4, 16, "factory_blocks:grate")
    for x, z in ((10, 14), (10, 16), (9, 15), (11, 15)):
        put(c, x, g + 2, z, "factory_blocks:vent")
    fill(c, 10, 20, 15, 10, g + 3, 15, AIR)
    # parque ao norte tomado pelo mato, bancos, postes, carros na rua
    for x in (4, 11, 37, 47, 54):
        street_lamp(c, x, g, 45, lit=False)
    car(c, 8, g, 50, "east", "black", rng)
    car(c, 44, g, 50, "west", "brown", rng)
    for x, z in ((6, 24), (44, 26), (50, 36)):
        put(c, x, g, z, "minecraft:grass_block")
        tree(c, x, g + 1, z, "oak", random.Random(x * 5 + z))
    for x, z in ((14, 28), (38, 30), (46, 22)):
        bench(c, x, g + 1, z, "south", 2, "dark_oak")
    overgrow_ground(c, 0, 0, 55, 20, g, rng, 0.35, trees=6)
    weather(c, rng, 0.45, climate="temperate", glass_loss=0.25, roof_holes=False)
    return finish(c)


# --- legado (a substituir)
# =============================================================================
# 6. MEDIEVAL HAMLET (3 variations)
# =============================================================================

from .campus import district

def build_medieval_hamlet_a():
    return district(0, industry=False, data=False)

def build_medieval_hamlet_b():
    return district(1, industry=False, data=False)

def build_medieval_hamlet_c():
    return district(2, industry=False, data=False)

def build_industrial_village_a():
    return district(0, industry=True, data=False)

def build_industrial_village_b():
    return district(1, industry=True, data=False)

def build_industrial_village_c():
    return district(2, industry=True, data=False)

# =============================================================================
# Loot próprio da família (mesclado em P12_LOOT_TABLES por __init__.py)
# =============================================================================
def _lp(rmin, rmax, items):
    return {"rolls": {"min": rmin, "max": rmax}, "entries": [
        {"type": "minecraft:item", "name": i, "weight": w,
         "functions": [{"function": "minecraft:set_count", "count": {"min": a, "max": b}}]} for i, w, a, b in items]}
def _bonus(entries):
    return {"rolls": 1, "entries": [{"type": "minecraft:item", "name": i, "weight": w} if i else
                                    {"type": "minecraft:empty", "weight": w} for i, w in entries]}
EXTRA_LOOT: dict[str, dict] = {
    # --- Bairro residencial: sótão (lembranças da família) e sala-cofre da casa moderna (melhor baú)
    "p12_suburb_attic": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:writable_book", 14, 1, 2), ("minecraft:candle", 16, 2, 5), ("minecraft:gold_nugget", 16, 4, 12),
                   ("minecraft:white_wool", 14, 2, 6), ("minecraft:leather", 12, 2, 4), ("minecraft:spyglass", 6, 1, 1),
                   ("minecraft:compass", 8, 1, 1), ("minecraft:name_tag", 6, 1, 1), ("minecraft:leather_horse_armor", 6, 1, 1)]),
        _bonus([("minecraft:music_disc_cat", 15), ("minecraft:emerald", 25), (None, 60)])]},
    "p12_suburb_vault": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("minecraft:gold_ingot", 18, 2, 6), ("minecraft:emerald", 16, 2, 6), ("minecraft:iron_ingot", 16, 3, 8),
                   ("minecraft:golden_carrot", 12, 2, 5), ("minecraft:dried_kelp", 14, 4, 10), ("minecraft:honey_bottle", 10, 1, 3),
                   ("minecraft:clock", 6, 1, 1), ("minecraft:map", 4, 1, 1)]),
        _bonus([("minecraft:diamond", 30), ("minecraft:golden_apple", 20), ("minecraft:experience_bottle", 20), (None, 30)])]},
    # --- Hospital: farmácia, cofre de controlados / maleta do helicóptero (melhor baú) e posto militar
    "p12_hospital_pharmacy": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:glass_bottle", 20, 3, 8), ("minecraft:honey_bottle", 14, 1, 3), ("minecraft:sugar", 14, 2, 6),
                   ("minecraft:glistering_melon_slice", 10, 1, 3), ("minecraft:fermented_spider_eye", 8, 1, 2),
                   ("minecraft:milk_bucket", 8, 1, 1), ("minecraft:paper", 16, 3, 8), ("minecraft:white_wool", 12, 2, 5)]),
        _bonus([("minecraft:golden_carrot", 25), ("minecraft:ghast_tear", 8), (None, 67)])]},
    "p12_hospital_vault": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("minecraft:golden_carrot", 16, 2, 5), ("minecraft:glistering_melon_slice", 14, 2, 4),
                   ("minecraft:honey_bottle", 12, 2, 4), ("minecraft:ghast_tear", 6, 1, 2), ("minecraft:gold_ingot", 14, 2, 5),
                   ("minecraft:experience_bottle", 10, 2, 5), ("minecraft:rabbit_foot", 8, 1, 2), ("minecraft:phantom_membrane", 8, 1, 3)]),
        _bonus([("minecraft:golden_apple", 35), ("minecraft:totem_of_undying", 6), ("minecraft:enchanted_golden_apple", 2), (None, 57)])]},
    "p12_quarantine_checkpoint": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:arrow", 18, 6, 16), ("minecraft:bread", 18, 2, 6), ("minecraft:cooked_beef", 12, 2, 4),
                   ("minecraft:dried_kelp", 14, 4, 10), ("minecraft:iron_ingot", 12, 2, 5), ("minecraft:torch", 14, 4, 12),
                   ("minecraft:compass", 4, 1, 1), ("minecraft:map", 4, 1, 1)]),
        _bonus([("minecraft:crossbow", 12), ("minecraft:shield", 12), ("minecraft:iron_helmet", 8), (None, 68)])]},
    # --- Shopping: despensa da praça de alimentação / cozinha comunitária e esconderijo dos sobreviventes (melhor baú)
    "p12_mall_food": {"type": "minecraft:chest", "pools": [
        _lp(3, 6, [("minecraft:cookie", 16, 3, 8), ("minecraft:bread", 16, 2, 5), ("minecraft:baked_potato", 14, 2, 5),
                   ("minecraft:pumpkin_pie", 10, 1, 3), ("minecraft:mushroom_stew", 8, 1, 1), ("minecraft:beetroot_soup", 8, 1, 1),
                   ("minecraft:apple", 12, 2, 4), ("minecraft:sugar", 10, 2, 6), ("minecraft:glass_bottle", 10, 2, 5)]),
        _bonus([("minecraft:cake", 20), ("minecraft:honey_bottle", 20), (None, 60)])]},
    "p12_mall_cache": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("minecraft:emerald", 18, 3, 8), ("minecraft:gold_ingot", 16, 2, 6), ("minecraft:iron_ingot", 16, 3, 8),
                   ("minecraft:golden_carrot", 12, 2, 5), ("minecraft:dried_kelp", 12, 4, 10), ("minecraft:bundle", 6, 1, 1),
                   ("minecraft:spyglass", 6, 1, 1), ("minecraft:lead", 8, 1, 2), ("minecraft:experience_bottle", 8, 2, 5)]),
        _bonus([("minecraft:diamond", 30), ("minecraft:music_disc_mall", 12), ("minecraft:jukebox", 8),
                ("minecraft:golden_apple", 15), (None, 35)])]},
}
# =============================================================================
# EXPORTED URBANO SPECS (7 types, 27 distinct .nbt templates)
# =============================================================================

URBANO_SPECS: list[dict] = [
    {
        "id": "residential_suburb",
        "category": "urbano",
        "title": "Bairro Residencial Abandonado",
        "biomes": URBAN_FLAT_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -6,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 66,
        "separation": 28,
        "salt": 120102,
        "loot_table": "ascension:chests/p12_city_residential",
        "additional_loot_tables": ["ascension:chests/p12_suburb_attic", "ascension:chests/p12_suburb_vault"],
        "elements": [
            ("residential_suburb_a", 3, build_residential_suburb_a),
            ("residential_suburb_b", 2, build_residential_suburb_b),
            ("residential_suburb_c", 2, build_residential_suburb_c),
        ],
    },
    {
        "id": "abandoned_hospital",
        "category": "urbano",
        "title": "Hospital Regional Abandonado",
        "biomes": URBAN_FLAT_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -6,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 74,
        "separation": 32,
        "salt": 120103,
        "loot_table": "ascension:chests/p12_city_hospital",
        "additional_loot_tables": ["ascension:chests/p12_hospital_pharmacy", "ascension:chests/p12_hospital_vault",
                                   "ascension:chests/p12_quarantine_checkpoint"],
        "elements": [
            ("abandoned_hospital_a", 3, build_abandoned_hospital_a),
            ("abandoned_hospital_b", 2, build_abandoned_hospital_b),
        ],
    },
    {
        "id": "shopping_arcade",
        "category": "urbano",
        "title": "Shopping e Centro Comercial Abandonado",
        "biomes": URBAN_FLAT_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -6,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 72,
        "separation": 32,
        "salt": 120104,
        "loot_table": "ascension:chests/p12_city_commercial",
        "additional_loot_tables": ["ascension:chests/p12_mall_food", "ascension:chests/p12_mall_cache"],
        "elements": [
            ("shopping_arcade_a", 3, build_shopping_arcade_a),
            ("shopping_arcade_b", 2, build_shopping_arcade_b),
        ],
    },
    {
        "id": "metro_station_ruin",
        "category": "urbano",
        "title": "Estação de Metrô Subterrânea",
        "biomes": URBAN_FLAT_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -(MG + 1),
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 70,
        "separation": 30,
        "salt": 120105,
        "loot_table": "ascension:chests/p12_metro_station",
        "additional_loot_tables": ["ascension:chests/p12_metro_staff", "ascension:chests/p12_metro_cache",
                                   "ascension:chests/p12_city_hospital"],
        "elements": [
            ("metro_station_ruin_a", 3, build_metro_station_ruin_a),
            ("metro_station_ruin_b", 2, build_metro_station_ruin_b),
        ],
    },
    {
        "id": "medieval_hamlet",
        "category": "urbano",
        "title": "Vila Medieval em Ruínas",
        "biomes": RURAL_TEMPERATE_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 62,
        "separation": 26,
        "salt": 120106,
        "loot_table": "ascension:chests/p12_medieval_hamlet",
        "additional_loot_tables": [],
        "elements": [
            ("medieval_hamlet_a", 3, build_medieval_hamlet_a),
            ("medieval_hamlet_b", 2, build_medieval_hamlet_b),
            ("medieval_hamlet_c", 2, build_medieval_hamlet_c),
        ],
    },
    {
        "id": "industrial_village",
        "category": "urbano",
        "title": "Vila Operária Industrial",
        "biomes": RURAL_TEMPERATE_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 68,
        "separation": 28,
        "salt": 120107,
        "loot_table": "ascension:chests/p12_industrial_village",
        "additional_loot_tables": [],
        "elements": [
            ("industrial_village_a", 3, build_industrial_village_a),
            ("industrial_village_b", 2, build_industrial_village_b),
            ("industrial_village_c", 2, build_industrial_village_c),
        ],
    },
]

# Pertences da equipe de plantão e maleta do maquinista resgatada no túnel.
EXTRA_LOOT.update({
    METRO_STAFF: {"type":"minecraft:chest","pools":[_lp(3,5,[
        ("minecraft:paper",10,2,6),("minecraft:clock",3,1,1),("minecraft:bread",8,1,3),
        ("minecraft:torch",10,4,10),("minecraft:book",5,1,2),("minecraft:iron_ingot",6,1,3)])]},
    METRO_CACHE: {"type":"minecraft:chest","pools":[_lp(4,6,[
        ("minecraft:powered_rail",6,2,5),("minecraft:rail",10,6,14),("minecraft:redstone",8,4,9),
        ("minecraft:gold_ingot",5,1,3),("minecraft:detector_rail",4,1,3)]),
        _bonus([("minecraft:name_tag",3),("minecraft:diamond",1),("minecraft:compass",3)])]}
})


# Os três cenários continuam no centro. Só os anexos usam a despensa simples.
from . import suburbio

suburbio.configurar(next(s for s in URBANO_SPECS if s["id"] == suburbio.ID))
EXTRA_LOOT[suburbio.FRACO] = {"type": "minecraft:chest", "pools": [_lp(1, 2, [
    ("minecraft:apple", 8, 1, 2), ("minecraft:bread", 6, 1, 1),
    ("minecraft:paper", 5, 1, 2), ("minecraft:stick", 4, 1, 3),
    ("minecraft:string", 2, 1, 1)])]}


from . import cidades

for _spec in URBANO_SPECS:
    if _spec["id"] in cidades.BAIRROS:
        cidades.configurar(_spec)
