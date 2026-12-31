#!/usr/bin/env python3
"""Fase 12 — família Industrial: 6 tipos de estrutura, 14 modelos .nbt.

Toda a maquinaria é cenográfica (factory_blocks, createdeco, chapas do IE, ferro industrial
do Create, TFMG decorativo); nada aqui cai como máquina funcional, gera FE ou EMC.
Os auxiliares locais (cilindros, torres hiperboloides, passarelas, racks de tubos,
transformadores, barricadas) ficam neste módulo para não tocar no kit compartilhado.
"""
from __future__ import annotations

import math
import random

from nbt_lib import StructureCanvas

from .common import INDUSTRIAL_OPEN_BIOMES, MINING_HIGHLAND_BIOMES, RIVER_VALLEY_BIOMES
from .interiors import Room, corridor_dressing, furnish, place_room_loot, plan_corridor
from .kit import (AIR, CW, CCW, H4, INDUSTRIAL_STEEL, LAB_CLEAN, MODERN_OFFICE, OPP, VEC, Building, S, car,
                  crate_stack, door, fill, finish, get, hvac, is_air, lantern, loot, overgrow_ground, plant, protect,
                  protected, put, ring, scatter_plants, shrub, slab, stair, street_lamp, tree, trapdoor, truck,
                  walls, weather, window_column)

# =============================================================================
# Paletas locais
# =============================================================================

CONC = "immersiveengineering:concrete"
CONC_T = "immersiveengineering:concrete_tile"
CONC_R = "immersiveengineering:concrete_reinforced"
CONC_L = "immersiveengineering:concrete_leaded"
STEEL = "immersiveengineering:sheetmetal_steel"
IRON_SHEET = "immersiveengineering:sheetmetal_iron"
IND = "create:industrial_iron_block"
ASPHALT = "tfmg:asphalt"
FENCE = "immersiveengineering:steel_fence"
GATE = "immersiveengineering:steel_fence_gate"
CATWALK = "createdeco:industrial_iron_catwalk"
RAIL_BLK = "createdeco:industrial_iron_catwalk_railing"
CAT_STAIRS = "createdeco:industrial_iron_catwalk_stairs"
LPIPE = "factory_blocks:large_pipes"
RED_LAMP = "alexscaves:radon_lamp_red"
WATER = "minecraft:water"

PLANT_CONCRETE = INDUSTRIAL_STEEL.with_(
    wall=CONC, accent=CONC_T, pilaster="immersiveengineering:concrete_pillar", base=CONC_R,
    base_slab="immersiveengineering:slab_concrete_reinforced", trim_slab="immersiveengineering:slab_concrete_tile",
    cornice="immersiveengineering:stairs_concrete", parapet="minecraft:andesite_wall", floor="minecraft:polished_andesite",
    ceiling=CONC, roof=CONC, interior="minecraft:light_gray_concrete", door="mcwdoors:metal_reinforced_door")

PLANT_OFFICE = MODERN_OFFICE.with_(
    wall="minecraft:white_concrete", accent="minecraft:light_gray_concrete", pilaster="minecraft:smooth_stone",
    door="mcwdoors:metal_windowed_door", glass="minecraft:light_blue_stained_glass_pane", furniture_wood="spruce",
    rug="gray")

STEEL_SHED = INDUSTRIAL_STEEL.with_(wall="immersiveengineering:sheetmetal_colored_light_gray",
                                    accent="immersiveengineering:sheetmetal_colored_blue",
                                    pilaster=IND, floor=CONC, roof=IRON_SHEET)

BRICK_WORKS = INDUSTRIAL_STEEL.with_(
    wall="minecraft:bricks", accent="immersiveengineering:clinker_brick", pilaster="minecraft:stone_bricks",
    base="minecraft:stone_bricks", base_slab="minecraft:stone_brick_slab", trim_slab="minecraft:stone_brick_slab",
    cornice="minecraft:stone_brick_stairs", parapet="minecraft:brick_wall", floor="minecraft:polished_andesite",
    ceiling="minecraft:spruce_planks", roof="minecraft:gray_concrete", interior="minecraft:white_terracotta",
    door="mcwdoors:metal_door")

EMERGENCY_LIGHT = S(RED_LAMP)
HALL_LIGHT = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=True, waterlogged=False)
HALL_LIGHT_OFF = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False)


# =============================================================================
# Primitivas geométricas
# =============================================================================

def _circle(r: float):
    """Células (dx, dz) de um disco de raio r."""
    lim = int(math.ceil(r)) + 1
    r2 = r * r + r * 0.6
    return [(dx, dz) for dx in range(-lim, lim + 1) for dz in range(-lim, lim + 1) if dx * dx + dz * dz <= r2]


def _vcyl(c, cx, cz, y1, y2, r, wall, inner=AIR, thick=1, band=None, band_every=0, band_off=0):
    """Cilindro vertical com parede de espessura `thick`; inner=None preserva o miolo."""
    ro2 = r * r + r * 0.6
    ri = r - thick
    ri2 = ri * ri + ri * 0.6 if ri > 0 else -1
    lim = int(r) + 1
    for y in range(y1, y2 + 1):
        st = band if band and band_every and (y - y1 - band_off) % band_every == 0 else wall
        for dx in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d2 = dx * dx + dz * dz
                if d2 > ro2:
                    continue
                if d2 > ri2:
                    put(c, cx + dx, y, cz + dz, st)
                elif inner is not None:
                    put(c, cx + dx, y, cz + dz, inner)


def _dome(c, cx, cz, y0, r, rh, block, thick=1.6, clear=True, ring_block=None):
    """Cúpula elipsoidal acima de y0 (base em y0, topo em y0 + rh)."""
    lim = int(r) + 1
    for dy in range(0, rh + 1):
        for dx in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                h2 = dx * dx + dz * dz
                v = h2 / (r * r) + dy * dy / (rh * rh)
                if v > 1.0:
                    continue
                ri, rhi = r - thick, rh - thick
                vi = 2.0 if (ri <= 0 or rhi <= 0) else h2 / (ri * ri) + dy * dy / (rhi * rhi)
                if vi > 1.0:
                    put(c, cx + dx, y0 + dy, cz + dz, ring_block if (ring_block and dy == 0) else block)
                elif clear:
                    put(c, cx + dx, y0 + dy, cz + dz, AIR)


def _hcyl(c, axis, a1, a2, cy, cv, r, block, cap=None, hollow=False):
    """Cilindro horizontal ao longo de `axis` ('x' ou 'z'), centro (cy, cv)."""
    cells = _circle(r) if r > 0 else [(0, 0)]
    inner = set(_circle(r - 1)) if hollow and r > 1 else set()
    for a in range(min(a1, a2), max(a1, a2) + 1):
        end = a in (a1, a2)
        for dy, dv in cells:
            st = cap if (end and cap) else block
            if (dy, dv) in inner and not end:
                st = AIR
            if axis == "x":
                put(c, a, cy + dy, cv + dv, st)
            else:
                put(c, cv + dv, cy + dy, a, st)


def _fpipe(axis):
    """Tubo de fluido do Create reto ao longo do eixo."""
    flags = {d: False for d in ("north", "south", "east", "west", "up", "down")}
    if axis == "x":
        flags["east"] = flags["west"] = True
    elif axis == "z":
        flags["north"] = flags["south"] = True
    else:
        flags["up"] = flags["down"] = True
    return S("create:fluid_pipe", **flags)


def _line(c, x1, y1, z1, x2, y2, z2, state):
    fill(c, x1, y1, z1, x2, y2, z2, state)


def _girder(vertical=True, axis="x"):
    if vertical:
        return S("create:metal_girder", top=True, bottom=True, x=False, z=False)
    return S("create:metal_girder", top=False, bottom=False, x=axis == "x", z=axis == "z")


# =============================================================================
# Terreno, pisos, cercas
# =============================================================================

def _ground(c, g, top="minecraft:grass_block", rng=None, mix=None, base="minecraft:stone", under="minecraft:dirt"):
    """Fundação rasa (0..g-1) e camada de superfície em g, com manchas opcionais."""
    fill(c, 0, 0, 0, c.sx - 1, 0, c.sz - 1, base)
    if g > 1:
        fill(c, 0, 1, 0, c.sx - 1, g - 1, c.sz - 1, under)
    fill(c, 0, g, 0, c.sx - 1, g, c.sz - 1, top)
    if rng and mix:
        for x in range(c.sx):
            for z in range(c.sz):
                r = rng.random()
                acc = 0.0
                for blk, p in mix:
                    acc += p
                    if r < acc:
                        put(c, x, g, z, blk)
                        break


def _pave(c, x1, z1, x2, z2, y, block, rng=None, crack=0.0, cracks=("minecraft:gravel", "minecraft:coarse_dirt", "minecraft:moss_block")):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            st = block
            if rng and crack and rng.random() < crack:
                st = rng.choice(cracks)
            put(c, x, y, z, st)


def _road(c, x1, z1, x2, z2, g, axis, rng, crack=0.06, center=True):
    """Asfalto com faixa central tracejada e bordas de concreto."""
    _pave(c, x1, z1, x2, z2, g, ASPHALT, rng, crack, ("minecraft:gravel", "minecraft:coarse_dirt", "minecraft:moss_block",
                                                      "minecraft:cobblestone"))
    if center:
        if axis == "x":
            zm = (z1 + z2) // 2
            for x in range(x1, x2 + 1):
                if x % 4 < 2 and get(c, x, g, zm) == ASPHALT:
                    put(c, x, g, zm, "minecraft:white_concrete")
        else:
            xm = (x1 + x2) // 2
            for z in range(z1, z2 + 1):
                if z % 4 < 2 and get(c, xm, g, z) == ASPHALT:
                    put(c, xm, g, z, "minecraft:white_concrete")


def _parking(c, x1, z1, x2, z2, g, rng, rows_axis="x", cars=6, colors=("red", "blue", "white", "gray", "black", "green")):
    """Estacionamento com vagas pintadas e carros abandonados."""
    _pave(c, x1, z1, x2, z2, g, ASPHALT, rng, 0.08)
    spots = []
    if rows_axis == "x":
        for row_z, face in ((z1 + 2, "north"), (z2 - 2, "south")):
            for x in range(x1 + 1, x2, 4):
                put(c, x, g, row_z - 2 if face == "north" else row_z + 2, "minecraft:white_concrete")
                for dz in range(-2, 3):
                    put(c, x, g, row_z + dz, "minecraft:white_concrete")
                spots.append((x + 2, row_z, face))
    else:
        for row_x, face in ((x1 + 2, "west"), (x2 - 2, "east")):
            for z in range(z1 + 1, z2, 4):
                for dx in range(-2, 3):
                    put(c, row_x + dx, g, z, "minecraft:white_concrete")
                spots.append((row_x, z + 2, face))
    rng.shuffle(spots)
    for x, z, face in spots[:cars]:
        if x + 1 <= x2 and z + 1 <= z2:
            car(c, x, g, z, face, rng.choice(colors), rng)
    return spots


def _fence_line(c, x1, z1, x2, z2, g, skip=(), h=2, block=FENCE):
    skip = set(skip)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if (x, z) in skip:
                continue
            for y in range(g + 1, g + 1 + h):
                if is_air(c, x, y, z):
                    put(c, x, y, z, block)


def _perimeter(c, x1, z1, x2, z2, g, gaps=(), h=2, block=FENCE, signs=8):
    """Cerca perimetral com brechas (portões) e placas de advertência a cada `signs` postes."""
    gaps = set(gaps)
    _fence_line(c, x1, z1, x2, z1, g, gaps, h, block)
    _fence_line(c, x1, z2, x2, z2, g, gaps, h, block)
    _fence_line(c, x1, z1, x1, z2, g, gaps, h, block)
    _fence_line(c, x2, z1, x2, z2, g, gaps, h, block)


def _gate(c, x, z, g, facing, open_=True):
    put(c, x, g + 1, z, S(GATE, facing=facing, in_wall=False, open=open_))
    protect(c, (x, g + 1, z), (x, g + 2, z))


def _decal(c, x, y, z, facing, kind="radioactive"):
    """Decalque do Create Deco preso à parede atrás (facing = para onde a placa olha)."""
    put(c, x, y, z, S(f"createdeco:decal_{kind}", face="wall", facing=facing))


def _placard(c, x, y, z, facing, color="yellow"):
    put(c, x, y, z, S(f"createdeco:{color}_placard", face="wall", facing=facing, powered=False, waterlogged=False))


def _floodmast(c, x, z, g, h=7, facing="south", lit=False):
    fill(c, x, g + 1, z, x, g + h, z, _girder())
    put(c, x, g + h + 1, z, S("immersiveengineering:floodlight", active=lit, facing=facing))


def _rubble(c, x1, z1, x2, z2, y, rng, density=0.35, blocks=None):
    """Entulho caminhável (lajes e tapetes) sobre o piso na camada y."""
    blocks = blocks or [slab("minecraft:cobblestone_slab"), slab("minecraft:andesite_slab"), slab("minecraft:stone_slab"),
                        "minecraft:gray_carpet", slab("minecraft:smooth_stone_slab")]
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if rng.random() < density and is_air(c, x, y, z) and (x, y, z) not in protected(c) and not is_air(c, x, y - 1, z):
                put(c, x, y, z, rng.choice(blocks))


def _vines_on(c, x1, y1, z1, x2, y2, z2, rng, p=0.08):
    """Trepadeiras pendendo de faces externas numa caixa."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(y2, y1 - 1, -1):
                if not is_air(c, x, y, z):
                    continue
                for d in H4:
                    dx, dz = VEC[d]
                    nb = get(c, x + dx, y, z + dz)
                    if nb.endswith(("_concrete", "concrete", "_block", "sheetmetal_steel", "bricks")) and rng.random() < p:
                        props = {s: False for s in ("north", "east", "south", "west", "up")}
                        props[d] = True
                        for k in range(rng.randint(2, 6)):
                            if is_air(c, x, y - k, z):
                                put(c, x, y - k, z, S("minecraft:vine", **props))
                        break


# =============================================================================
# Passarelas, escadas de serviço, racks
# =============================================================================

def _catwalk(c, x1, z1, x2, z2, y, rails=True):
    """Piso de passarela (placa no topo da célula y, anda-se em y+1) com guarda-corpos externos."""
    cells = [(x, z) for x in range(min(x1, x2), max(x1, x2) + 1) for z in range(min(z1, z2), max(z1, z2) + 1)]
    for x, z in cells:
        put(c, x, y, z, S(CATWALK))
        for k in (1, 2):
            if get(c, x, y + k, z).startswith(RAIL_BLK):
                put(c, x, y + k, z, AIR)
    if rails:
        _rails_around(c, cells, y)


def _rails_around(c, cells, y):
    cs = set(cells)
    for x, z in cells:
        for d in H4:
            dx, dz = VEC[d]
            nx, nz = x + dx, z + dz
            if (nx, nz) in cs:
                continue
            if not is_air(c, nx, y, nz) or not is_air(c, nx, y + 1, nz) and get(c, nx, y + 1, nz) != RAIL_BLK:
                continue
            props = dict(c.blocks[(nx, y + 1, nz)][1]) if get(c, nx, y + 1, nz) == RAIL_BLK else {}
            props[OPP[d]] = "true"
            put(c, nx, y + 1, nz, (RAIL_BLK, props))


def _cat_stairs(c, x, z, y_from, y_to, facing):
    """Escada de passarela subindo em `facing`: degraus de y_from até y_to (topo em y_to + 1)."""
    dx, dz = VEC[facing]
    px, pz = x, z
    for y in range(y_from, y_to + 1):
        put(c, px, y, pz, S(CAT_STAIRS, facing=facing, railing_left=True, railing_right=True))
        for k in range(1, 4):
            if get(c, px, y + k, pz) in (CATWALK,) or not is_air(c, px, y + k, pz):
                put(c, px, y + k, pz, AIR)
        protect(c, (px, y + 1, pz), (px, y + 2, pz), (px, y + 3, pz))
        px, pz = px + dx, pz + dz
    return px, pz


def _stair_run(c, x, z, y_from, y_to, facing, block="minecraft:polished_andesite_stairs", width=2, support=None):
    """Escada maciça reta (degraus de y_from a y_to) com 3 de altura livre e apoio por baixo."""
    dx, dz = VEC[facing]
    wx, wz = VEC[CW[facing]]
    px, pz = x, z
    for y in range(y_from, y_to + 1):
        for w in range(width):
            qx, qz = px + wx * w, pz + wz * w
            put(c, qx, y, qz, stair(block, facing))
            if support:
                fill(c, qx, y_from - 1 if y > y_from else y, qz, qx, y - 1, qz, support)
            for k in range(1, 4):
                put(c, qx, y + k, qz, AIR)
            protect(c, (qx, y, qz), (qx, y + 1, qz), (qx, y + 2, qz))
        px, pz = px + dx, pz + dz
    return px, pz


def _ladder(c, x, z, y1, y2, facing):
    """Escada de mão (facing = lado livre); só para manutenção."""
    for y in range(y1, y2 + 1):
        put(c, x, y, z, S("minecraft:ladder", facing=facing, waterlogged=False))
        protect(c, (x, y, z))


def _pipe_rack(c, axis, a1, a2, v, g, y, width=4, pipes=None, step=6, catwalk=True):
    """Rack de tubulação: pórticos de viga metálica a cada `step`, tubos sobre a viga em y+1
    e passarela de inspeção ao lado (em y)."""
    pipes = pipes or [LPIPE, "pipe", LPIPE]
    for a in range(min(a1, a2), max(a1, a2) + 1, step):
        for side in (v, v + width - 1):
            x, z = (a, side) if axis == "x" else (side, a)
            fill(c, x, g + 1, z, x, y - 1, z, _girder())
        for w in range(width):
            x, z = (a, v + w) if axis == "x" else (v + w, a)
            put(c, x, y, z, _girder(False, "z" if axis == "x" else "x"))
    for k, kind in enumerate(pipes):
        if k >= width:
            break
        for a in range(min(a1, a2), max(a1, a2) + 1):
            x, z = (a, v + k) if axis == "x" else (v + k, a)
            put(c, x, y + 1, z, _fpipe(axis) if kind == "pipe" else kind)
    if catwalk:
        cv = v + width
        if axis == "x":
            _catwalk(c, a1, cv, a2, cv, y)
        else:
            _catwalk(c, cv, a1, cv, a2, y)


# =============================================================================
# Equipamentos cenográficos
# =============================================================================

def _cooling_tower(c, cx, cz, y0, h, rb, rw, rt, rng, collapse=None, shell=CONC,
                   rim="minecraft:white_concrete", legs=4, basin=True):
    """Torre de resfriamento hiperboloide: pilares em V abertos na base (entrada de ar),
    bacia de água, enchimento de grade e casca fina. collapse=(ângulo, abertura, profundidade)."""
    waist = 0.74
    ys = []
    for dy in range(h + 1):
        t = dy / h
        if t <= waist:
            u = (waist - t) / waist
            rad = rw + (rb - rw) * u * u
        else:
            u = (t - waist) / (1 - waist)
            rad = rw + (rt - rw) * u * u
        ys.append(rad)
    lim = rb + 2
    for dy, rad in enumerate(ys):
        y = y0 + dy
        ro2 = (rad + 0.55) ** 2
        ri2 = (rad - 0.6) ** 2
        for dx in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d2 = dx * dx + dz * dz
                if d2 > ro2:
                    continue
                if d2 < ri2:
                    continue
                ang = math.atan2(dz, dx)
                if dy <= legs:
                    # pilares diagonais: 24 apoios alternando a fase a cada camada
                    k = (ang / (2 * math.pi) * 24 + dy * 0.5) % 1.0
                    if k < 0.34:
                        put(c, cx + dx, y, cz + dz, CONC)
                    continue
                if collapse:
                    a0, span, depth = collapse
                    da = (ang - a0 + math.pi) % (2 * math.pi) - math.pi
                    if abs(da) < span and dy > h - depth * (1 - abs(da) / span) - rng.random() * 2:
                        continue
                st = rim if dy >= h - 1 else (shell if dy != legs + 1 else CONC_T)
                put(c, cx + dx, y, cz + dz, st)
    if basin:
        r0 = ys[0] - 1
        for dx, dz in _circle(r0):
            put(c, cx + dx, y0 - 1, cz + dz, CONC)
            put(c, cx + dx, y0, cz + dz, WATER)
        for dx, dz in _circle(r0 + 1.2):
            if (dx, dz) not in set(_circle(r0)):
                put(c, cx + dx, y0, cz + dz, CONC)
        # enchimento (grade sobre pilaretes) e tubos distribuidores
        fy = y0 + legs + 2
        rr = ys[legs + 2] - 1.5
        for dx, dz in _circle(rr):
            if (dx + dz) % 2 == 0:
                put(c, cx + dx, fy, cz + dz, "factory_blocks:grate")
            if dx % 5 == 0 and dz % 5 == 0:
                fill(c, cx + dx, y0 + 1, cz + dz, cx + dx, fy - 1, cz + dz, CONC)
        for dz in range(-int(rr), int(rr) + 1):
            put(c, cx, fy + 1, cz + dz, _fpipe("z"))
        for dx in range(-int(rr), int(rr) + 1):
            put(c, cx + dx, fy + 1, cz, _fpipe("x"))
        put(c, cx, fy + 1, cz, LPIPE)
    if collapse:
        a0, span, depth = collapse
        # escombros da casca caídos ao pé da torre, pelo lado de fora
        for _ in range(int(span * 40)):
            ang = a0 + rng.uniform(-span, span)
            dist = ys[0] + rng.uniform(1, 6)
            x, z = int(round(cx + math.cos(ang) * dist)), int(round(cz + math.sin(ang) * dist))
            if is_air(c, x, y0, z) or get(c, x, y0 - 1, z) != AIR:
                if is_air(c, x, y0, z):
                    put(c, x, y0, z, rng.choice([shell, slab("minecraft:andesite_slab"), "minecraft:gravel",
                                                  slab("minecraft:smooth_stone_slab"), "minecraft:andesite"]))
    return ys


def _transformer(c, x, z, g, axis="x", color="gray"):
    """Transformador de potência: base, tanque, radiadores, buchas e conservador (5x4)."""
    L, W = (5, 3) if axis == "x" else (3, 5)
    fill(c, x - 1, g, z - 1, x + L, g, z + W, CONC_R)
    fill(c, x, g + 1, z, x + L - 1, g + 3, z + W - 1, f"immersiveengineering:sheetmetal_colored_{color}")
    if axis == "x":
        for xx in range(x, x + L):
            for zz in (z - 1, z + W):
                fill(c, xx, g + 1, zz, xx, g + 3, zz, S("minecraft:iron_bars"))
        for k, xx in enumerate((x + 1, x + 2, x + 3)):
            put(c, xx, g + 4, z + 1, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
            put(c, xx, g + 5, z + 1, S("minecraft:end_rod", facing="up"))
        _hcyl(c, "x", x, x + 1, g + 4, z + W - 1, 0, "immersiveengineering:sheetmetal_colored_light_gray")
    else:
        for zz in range(z, z + W):
            for xx in (x - 1, x + L):
                fill(c, xx, g + 1, zz, xx, g + 3, zz, S("minecraft:iron_bars"))
        for zz in (z + 1, z + 2, z + 3):
            put(c, x + 1, g + 4, zz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
            put(c, x + 1, g + 5, zz, S("minecraft:end_rod", facing="up"))
        _hcyl(c, "z", z, z + 1, g + 4, x + L - 1, 0, "immersiveengineering:sheetmetal_colored_light_gray")
    _decal(c, x + (L // 2 if axis == "x" else -2), g + 2, z + (-2 if axis == "x" else W // 2),
           "north" if axis == "x" else "west", "electrical")


def _pylon(c, x, z, g, h=20, arm=5, axis="x"):
    """Torre de transmissão treliçada: quatro pernas que afinam, travessas e mísulas com isoladores."""
    half = 2
    y = g + 1
    seg = max(3, h // 4)
    while y <= g + h:
        lvl = (y - g - 1) // seg
        hw = max(0, half - lvl)
        for dx in (-hw, hw):
            for dz in (-hw, hw):
                put(c, x + dx, y, z + dz, S(FENCE))
        if (y - g - 1) % seg == 0 and hw > 0:
            for k in range(-hw, hw + 1):
                for a, b in ((k, -hw), (k, hw), (-hw, k), (hw, k)):
                    put(c, x + a, y, z + b, S(FENCE))
        y += 1
    top = g + h
    for k in range(-arm, arm + 1):
        ax, az = (x + k, z) if axis == "x" else (x, z + k)
        put(c, ax, top - 2, az, S(FENCE))
        if abs(k) in (arm, arm - 2):
            put(c, ax, top - 3, az, S("minecraft:end_rod", facing="down"))
    fill(c, x, top, z, x, top + 2, z, S(FENCE))
    put(c, x, top + 3, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    _decal(c, x, g + 2, z - half - 1 if half else z - 1, "north", "electrical")


def _barricade(c, cells, g, rng, signs=True):
    """Barreira de isolamento: blocos zebrados, grades, tábuas cruzadas e placas de radiação."""
    for i, (x, z) in enumerate(cells):
        if not is_air(c, x, g + 1, z):
            continue
        roll = (i // 2) % 4
        if roll == 0:
            put(c, x, g + 1, z, S("alexscaves:hazmat_warning_block", axis="y"))
            put(c, x, g + 2, z, S("minecraft:iron_bars"))
        elif roll == 1:
            put(c, x, g + 1, z, "factory_blocks:hazard")
            if rng.random() < 0.5:
                put(c, x, g + 2, z, S("minecraft:spruce_fence"))
        elif roll == 2:
            put(c, x, g + 1, z, S("minecraft:spruce_fence"))
            put(c, x, g + 2, z, slab("minecraft:spruce_slab", "bottom"))
        else:
            put(c, x, g + 1, z, S("tfmg:yellow_caution_block", facing="north"))
            put(c, x, g + 2, z, S("minecraft:iron_bars"))


def _barricade_box(c, x1, z1, x2, z2, g, rng, gap=None):
    cells = []
    for x in range(x1, x2 + 1):
        cells += [(x, z1), (x, z2)]
    for z in range(z1 + 1, z2):
        cells += [(x1, z), (x2, z)]
    if gap:
        cells = [p for p in cells if p not in set(gap)]
    _barricade(c, cells, g, rng)
    # placas de radiação voltadas para fora
    for x in range(x1 + 2, x2 - 1, 5):
        _decal(c, x, g + 2, z2 + 1, "south", "radioactive") if is_air(c, x, g + 2, z2 + 1) else None
        _decal(c, x, g + 2, z1 - 1, "north", "radioactive") if is_air(c, x, g + 2, z1 - 1) else None


def _decon_tent(c, x, z, g, rng, axis="z", color="yellow", L=7):
    """Tenda de descontaminação (5 de largura): paredes de lã, cumeeira, chuveiro, banco e trajes largados."""
    wool = f"minecraft:{color}_wool"
    for k in range(L):
        for w in range(5):
            px, pz = (x + w, z + k) if axis == "z" else (x + k, z + w)
            put(c, px, g, pz, "minecraft:white_concrete" if (w + k) % 2 else "minecraft:light_gray_concrete")
        a = [(x, z + k), (x + 4, z + k)] if axis == "z" else [(x + k, z), (x + k, z + 4)]
        b = [(x + 1, z + k), (x + 3, z + k)] if axis == "z" else [(x + k, z + 1), (x + k, z + 3)]
        m = (x + 2, z + k) if axis == "z" else (x + k, z + 2)
        for px, pz in a:
            fill(c, px, g + 1, pz, px, g + 2, pz, wool)
        for px, pz in b:
            put(c, px, g + 3, pz, wool)
        put(c, m[0], g + 4, m[1], "minecraft:white_wool")
    # chuveiro e bancos no meio, trajes largados
    mx, mz = (x + 2, z + L // 2) if axis == "z" else (x + L // 2, z + 2)
    put(c, mx, g + 3, mz, S("minecraft:chain", axis="y"))
    put(c, mx, g + 1, mz, S("minecraft:water_cauldron", level="2"))
    for w in (1, 3):
        px, pz = (x + w, z + 1) if axis == "z" else (x + 1, z + w)
        put(c, px, g + 1, pz, S("minecraft:yellow_carpet"))
    bx, bz = (x + 1, z + L - 2) if axis == "z" else (x + L - 2, z + 1)
    put(c, bx, g + 1, bz, S("refurbished_furniture:recycle_bin", facing="east" if axis == "z" else "south", open=True))
    sx, sz = (x + 3, z + L - 2) if axis == "z" else (x + L - 2, z + 3)
    put(c, sx, g + 1, sz, S("alexscaves:hazmat_block", axis="y"))


def _bus(c, x, g, z, facing, color="yellow", rng=None):
    """Ônibus de evacuação 3 x 11, janelas contínuas."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    rng = rng or random.Random(x * 7 + z)
    for L in range(-5, 6):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            wheel = L in (-4, 3) and W != 0
            put(c, px, g + 1, pz, "minecraft:black_concrete" if wheel else f"minecraft:{color}_concrete")
            if W == 0 and -5 < L < 5:
                put(c, px, g + 2, pz, AIR if rng.random() < 0.6 else "minecraft:gray_carpet")
            else:
                put(c, px, g + 2, pz, "minecraft:tinted_glass" if (L not in (-5, 5) or W == 0) and rng.random() > 0.25 else AIR)
            put(c, px, g + 3, pz, "minecraft:white_concrete")
        # porta lateral aberta
    px, pz = x + fdx * 4 + rdx * 1, z + fdz * 4 + rdz * 1
    put(c, px, g + 2, pz, AIR)
    put(c, x + fdx * 5, g + 2, z + fdz * 5, "minecraft:tinted_glass")


def _tank_car(c, x, g, z, axis="x", L=9, color="black"):
    """Vagão-tanque sobre trilhos: tanque cilíndrico em truques."""
    a1 = (x if axis == "x" else z)
    a2 = a1 + L - 1
    v = z if axis == "x" else x
    for a in (a1 + 1, a2 - 1):
        px, pz = (a, v) if axis == "x" else (v, a)
        put(c, px, g + 2, pz, IND)
    _hcyl(c, axis, a1, a2, g + 4, v, 1.0, f"minecraft:{color}_concrete", cap="minecraft:gray_concrete")
    mid = (a1 + a2) // 2
    px, pz = (mid, v) if axis == "x" else (v, mid)
    put(c, px, g + 6, pz, S("minecraft:iron_trapdoor", facing="north", half="bottom", open=False, powered=False, waterlogged=False))


def _rails(c, x1, z1, x2, z2, y, axis, bed="minecraft:gravel"):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            put(c, x, y - 1, z, bed)
            put(c, x, y, z, S("minecraft:rail", shape="east_west" if axis == "x" else "north_south", waterlogged=False))


def _hazmat_pile(c, x, y, z, rng):
    put(c, x, y, z, rng.choice(["minecraft:yellow_carpet", "minecraft:yellow_carpet", "minecraft:lime_carpet"]))


def _console(c, x1, z1, x2, z2, y, facing, rng, scram=None):
    """Mesa de comando inclinada: base de painel, monitores e botoeiras; facing = para onde o operador olha."""
    cells = [(x, z) for x in range(min(x1, x2), max(x1, x2) + 1) for z in range(min(z1, z2), max(z1, z2) + 1)]
    for i, (x, z) in enumerate(cells):
        put(c, x, y, z, rng.choice(["factory_blocks:pgcircuit", "factory_blocks:wireframe", "factory_blocks:bwireframe"]))
        roll = rng.random()
        if (x, z) == scram:
            put(c, x, y + 1, z, S("minecraft:polished_blackstone_button", face="floor", facing=facing, powered=True))
            put(c, x, y, z, "minecraft:red_concrete")
        elif roll < 0.45:
            put(c, x, y + 1, z, S("refurbished_furniture:computer", facing=OPP[facing], powered=False))
        elif roll < 0.7:
            put(c, x, y + 1, z, S("minecraft:lever", face="floor", facing=facing, powered=rng.random() < 0.5))
        elif roll < 0.85:
            put(c, x, y + 1, z, S("create:clipboard", face="floor", facing=facing, waterlogged=False, written=True))
        else:
            put(c, x, y + 1, z, S("handcrafted:white_cup", facing=facing, pieces="1", waterlogged=False))


def _mimic_wall(c, cells, y, h, facing, rng, alarm=0.25):
    """Painel sinótico na parede: circuitos, telas e lâmpadas de alarme vermelhas."""
    for x, z in cells:
        for k in range(h):
            r = rng.random()
            if r < alarm:
                st = RED_LAMP
            elif r < 0.55:
                st = rng.choice(["factory_blocks:circuit", "factory_blocks:gcircuit", "factory_blocks:bcircuit"])
            elif r < 0.75:
                st = S("refurbished_furniture:television", facing=facing, powered=False)
            else:
                st = rng.choice(["factory_blocks:pgcircuit", "factory_blocks:wireframe", "factory_blocks:pwireframe"])
            put(c, x, y + k, z, st)


def _chairs_scattered(c, cells, y, rng, wood="spruce"):
    for x, z in cells:
        if is_air(c, x, y, z) and (x, y, z) not in protected(c):
            put(c, x, y, z, S(f"refurbished_furniture:{wood}_chair", facing=rng.choice(H4), tucked=False))


def _papers(c, x1, z1, x2, z2, y, rng, p=0.08):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            if rng.random() < p and is_air(c, x, y, z) and not is_air(c, x, y - 1, z) and (x, y, z) not in protected(c):
                put(c, x, y, z, rng.choice(["minecraft:white_carpet", "minecraft:white_carpet", "minecraft:light_gray_carpet"]))


def _high_windows(b: Building, y, h, sides=H4, every=1):
    """Fita de janelas altas (galpões) entre pilastras, na altura y..y+h-1."""
    for side in sides:
        cells, pil = b.bays(side)
        axis = "x" if side in ("north", "south") else "z"
        for idx, (x, z) in enumerate(cells):
            if idx in pil or idx % every:
                continue
            window_column(b.c, x, y, z, h, b.style, axis)


def _roller_door(c, cells, y1, y2, open_rows=0):
    """Portão de enrolar: trapdoors de ferro fechadas, com as `open_rows` inferiores abertas (vão)."""
    for x, z in cells:
        for y in range(y1, y2 + 1):
            if y < y1 + open_rows:
                put(c, x, y, z, AIR)
                protect(c, (x, y, z))
            else:
                put(c, x, y, z, "immersiveengineering:sheetmetal_colored_light_gray" if y == y2 else
                    "factory_blocks:vrust" if (x + z + y) % 7 == 0 else "immersiveengineering:sheetmetal_iron")


def _room(c, x1, z1, x2, z2, y, h, kind, rng, doors=(), wood="spruce", color="gray", light=None):
    r = Room(c, x1, z1, x2, z2, y, h, doors=list(doors), kind=kind, rng=random.Random(rng.random()), wood=wood, color=color)
    furnish(r, light)
    return r


def _partition(c, x1, y1, z1, x2, y2, z2, block, doors=(), door_block="mcwdoors:metal_door"):
    """Parede interna com portas (lista de (x, z, facing))."""
    prot = protected(c)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(y1, y2 + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                if (x, y, z) not in prot:
                    put(c, x, y, z, block)
    for dx_, dz_, f in doors:
        put(c, dx_, y1, dz_, AIR)
        put(c, dx_, y1 + 1, dz_, AIR)
        door(c, dx_, y1, dz_, door_block, f)


def _lights_grid(c, x1, z1, x2, z2, y, state, step=4, rng=None, off=None, p_off=0.0):
    for x in range(min(x1, x2) + step // 2, max(x1, x2) + 1, step):
        for z in range(min(z1, z2) + step // 2, max(z1, z2) + 1, step):
            if is_air(c, x, y, z):
                st = off if (off and rng and rng.random() < p_off) else state
                put(c, x, y, z, st)


def _green(c, x1, z1, x2, z2, g, rng, density=0.3, trees=0, kinds=("birch", "oak"), climate="temperate"):
    """overgrow_ground + limpeza das células protegidas (portas, escadas): o arbusto do kit usa
    keep=True e ignora a proteção, o que pode tapar uma entrada."""
    overgrow_ground(c, x1, z1, x2, z2, g, rng, density, climate=climate, trees=trees, tree_kinds=kinds)
    _unblock(c)


def _unblock(c):
    for p in list(protected(c)):
        v = c.blocks.get(p)
        if v and any(w in v[0] for w in ("leaves", "_log", "moss_block", "vine")):
            c.blocks[p] = (AIR, (), None)


def _done(c, rng=None):
    _unblock(c)
    return finish(c)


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
    # --- Usina nuclear (Era V–VI, sem urânio nem antimatéria)
    "p12_nuclear_core": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("mekanism:alloy_infused", 16, 2, 5), ("mekanism:alloy_reinforced", 8, 1, 2),
                   ("mekanism:hdpe_sheet", 14, 2, 6), ("mekanism:ingot_lead", 18, 4, 10),
                   ("immersiveengineering:plate_steel", 16, 3, 8), ("mekanism:basic_control_circuit", 12, 1, 3),
                   ("immersiveengineering:component_electronic_adv", 8, 1, 2), ("mekanism:dust_fluorite", 12, 3, 8)]),
        _bonus([("ascension:ancient_telemetry_chip", 45), ("mekanism:geiger_counter", 20), (None, 35)])]},
    "p12_nuclear_control": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("mekanism:basic_control_circuit", 14, 1, 3), ("immersiveengineering:component_electronic", 16, 2, 4),
                   ("immersiveengineering:electron_tube", 14, 2, 5), ("ae2:printed_silicon", 10, 1, 3),
                   ("minecraft:paper", 18, 4, 12), ("minecraft:redstone", 16, 6, 14), ("minecraft:clock", 6, 1, 1)]),
        _bonus([("mekanism:dosimeter", 25), ("ascension:ancient_telemetry_chip", 20), (None, 55)])]},
    "p12_nuclear_hazmat": {"type": "minecraft:chest", "pools": [
        _lp(2, 4, [("mekanism:hazmat_mask", 12, 1, 1), ("mekanism:hazmat_gown", 10, 1, 1),
                   ("mekanism:hazmat_pants", 10, 1, 1), ("mekanism:hazmat_boots", 12, 1, 1),
                   ("minecraft:milk_bucket", 10, 1, 1), ("minecraft:bread", 16, 2, 5), ("minecraft:white_wool", 14, 2, 6),
                   ("minecraft:leather_boots", 8, 1, 1)]),
        _bonus([("mekanism:dosimeter", 20), (None, 80)])]},
    "p12_nuclear_workshop": {"type": "minecraft:chest", "pools": [
        _lp(3, 6, [("immersiveengineering:plate_steel", 16, 2, 6), ("immersiveengineering:wire_copper", 16, 4, 10),
                   ("immersiveengineering:component_steel", 12, 1, 3), ("immersiveengineering:stick_steel", 14, 3, 8),
                   ("create:fluid_pipe", 14, 4, 10), ("mekanism:ingot_steel", 16, 2, 6),
                   ("immersiveengineering:hammer", 4, 1, 1), ("immersiveengineering:wirecoil_copper", 8, 1, 3)])]},
    "p12_nuclear_admin": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:paper", 20, 4, 12), ("minecraft:book", 14, 1, 3), ("minecraft:map", 8, 1, 1),
                   ("minecraft:emerald", 8, 1, 3), ("minecraft:cooked_beef", 12, 2, 4), ("minecraft:apple", 12, 2, 5),
                   ("minecraft:compass", 6, 1, 1), ("minecraft:iron_ingot", 14, 2, 6)])]},
}


# =============================================================================
# 1. USINA NUCLEAR ABANDONADA — componentes
# =============================================================================

def _arc_cells(cx, cz, rad, a0, span, step=0.04):
    out = []
    a = a0 - span
    while a <= a0 + span:
        p = (int(round(cx + math.cos(a) * rad)), int(round(cz + math.sin(a) * rad)))
        if p not in out:
            out.append(p)
        a += step
    return out


def _containment(c, cx, cz, g, r, wall_h, rng, deck=8, airlock="south", breach=None, core_loot=None,
                 dome_block="minecraft:white_concrete", breach_ring=5, breach_span=0.55):
    """Prédio de contenção: cilindro de concreto de parede dupla com cúpula, salão do reator
    (blindagem biológica, cavidade de recarga com núcleo azul, geradores de vapor, pressurizador,
    bombas), piso de operação, máquina de recarga (pórtico das barras de controle), ponte rolante
    polar com passarela de manutenção e câmara de acesso (airlock). breach=ângulo da ruptura."""
    top = g + wall_h
    dy = g + deck
    # laje de base e fuste
    for dx, dz in _circle(r + 1.5):
        put(c, cx + dx, g, cz + dz, CONC_R)
    _vcyl(c, cx, cz, g + 1, top, r, CONC, inner=AIR, thick=2, band=CONC_T, band_every=7, band_off=4)
    for dx, dz in _circle(r - 2):
        put(c, cx + dx, g, cz + dz, CONC_T)
    # contrafortes verticais nos quatro quadrantes
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        for rad in (r + 0.6,):
            x, z = int(round(cx + math.cos(a) * rad)), int(round(cz + math.sin(a) * rad))
            fill(c, x, g + 1, z, x, top - 1, z, "immersiveengineering:concrete_pillar")
    rh = int(r * 0.72)
    _dome(c, cx, cz, top, r, rh, dome_block, thick=1.7, ring_block=CONC_T)
    put(c, cx, top + rh, cz, CONC_T)
    put(c, cx, top + rh + 1, cz, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # blindagem biológica + cavidade de recarga (água sobre o núcleo azul)
    _vcyl(c, cx, cz, g + 1, dy, 5, CONC_L, inner=None, thick=2)
    for ddx, ddz in _circle(3):
        put(c, cx + ddx, g + 1, cz + ddz, CONC_L)
        d2 = ddx * ddx + ddz * ddz
        put(c, cx + ddx, g + 2, cz + ddz, "minecraft:sea_lantern" if d2 <= 2 or (ddx + ddz) % 2 == 0 else "minecraft:cyan_stained_glass")
        fill(c, cx + ddx, g + 3, cz + ddz, cx + ddx, dy, cz + ddz, WATER)
    # piso de operação
    inner = r - 2
    for ddx, ddz in _circle(inner):
        d2 = ddx * ddx + ddz * ddz
        if d2 > 5 * 5 + 3:
            put(c, cx + ddx, dy, cz + ddz, CONC_T)
    # geradores de vapor A/B e pressurizador atravessando o piso
    sgs = [(cx - 7, cz - 4), (cx + 7, cz - 4)]
    for sx, sz in sgs:
        _vcyl(c, sx, sz, g + 1, dy + 5, 2, "minecraft:white_concrete", inner=IRON_SHEET, thick=1,
              band=IRON_SHEET, band_every=5)
        _dome(c, sx, sz, dy + 5, 2, 2, "minecraft:white_concrete", thick=2, clear=False)
        for ddx, ddz in _circle(3):
            if is_air(c, sx + ddx, dy + 1, sz + ddz) and get(c, sx + ddx, dy, sz + ddz) == CONC_T and ddx * ddx + ddz * ddz > 6:
                put(c, sx + ddx, dy + 1, sz + ddz, S("minecraft:iron_bars"))
        # perna quente até a blindagem
        a1, a2 = (sx + 3, cx - 5) if sx < cx else (cx + 5, sx - 3)
        _hcyl(c, "x", a1, a2, g + 3, sz + 1, 1, IND)
    px, pz = cx + 1, cz - 9
    _vcyl(c, px, pz, g + 1, dy + 5, 1, "minecraft:white_concrete", inner=None)
    put(c, px, dy + 6, pz, "minecraft:white_concrete")
    # bombas de refrigeração do reator
    for bx in (cx - 8, cx + 7):
        fill(c, bx, g + 1, cz + 3, bx + 1, g + 3, cz + 4, IND)
        fill(c, bx, g + 4, cz + 3, bx + 1, g + 4, cz + 4, "immersiveengineering:sheetmetal_colored_blue")
        put(c, bx, g + 5, cz + 3, S("factory_blocks:fan", facing="north", on=False))
    # escada de acesso ao piso de operação (concreto, 2 de largura)
    _stair_run(c, cx - 6, cz + 7, g + 1, dy, "east", "minecraft:polished_andesite_stairs", 2, support=CONC)
    for x in range(cx - 7, cx + 3):
        for z in (cz + 6, cz + 9):
            if get(c, x, dy, z) == CONC_T and is_air(c, x, dy + 1, z):
                put(c, x, dy + 1, z, S("minecraft:iron_bars"))
    # cabeça do vaso no suporte, com mecanismos das barras de controle
    hx, hz = cx - 6, cz + 2
    _dome(c, hx, hz, dy + 1, 2, 2, IND, thick=2.5, clear=False)
    for ddx, ddz in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)):
        put(c, hx + ddx, dy + 4 if (ddx, ddz) != (0, 0) else dy + 4, hz + ddz,
            S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        put(c, hx + ddx, dy + 5, hz + ddz, S("minecraft:end_rod", facing="up"))
    _decal(c, hx - 3, dy + 2, hz, "west", "radioactive") if is_air(c, hx - 3, dy + 2, hz) else None
    # máquina de recarga: pórtico sobre a cavidade, mastro com conjunto içado
    for z in (cz - 4, cz + 4):
        for x in range(cx - 4, cx + 5):
            if get(c, x, dy, z) == CONC_T:
                put(c, x, dy + 1, z, S("minecraft:rail", shape="east_west", waterlogged=False))
    for z in (cz - 4, cz + 4):
        fill(c, cx, dy + 1, z, cx, dy + 4, z, IND)
    fill(c, cx, dy + 5, cz - 4, cx + 1, dy + 5, cz + 4, "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, cx, dy + 6, cz - 1, cx + 1, dy + 7, cz, "minecraft:light_gray_concrete")
    put(c, cx, dy + 6, cz, "minecraft:glass")
    fill(c, cx, dy + 1, cz + 1, cx, dy + 4, cz + 1, S("minecraft:chain", axis="y"))
    fill(c, cx, g + 4, cz + 1, cx, dy, cz + 1, S("minecraft:iron_bars", waterlogged=True))
    put(c, cx, g + 3, cz + 1, "minecraft:light_blue_stained_glass")
    # ponte rolante polar
    ry = top - 4
    for ddx, ddz in _circle(inner):
        d = math.sqrt(ddx * ddx + ddz * ddz)
        if inner - 1.2 <= d <= inner + 0.3:
            put(c, cx + ddx, ry, cz + ddz, IND)
    for x in range(cx - inner + 1, cx + inner):
        for z in (cz - 2, cz + 2):
            put(c, x, ry + 1, z, "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, cx + 2, ry + 2, cz - 2, cx + 4, ry + 3, cz + 2, "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, cx + 3, dy + 7, cz, cx + 3, ry, cz, S("minecraft:chain", axis="y"))
    fill(c, cx + 3, dy + 6, cz, cx + 3, dy + 6, cz, IND)
    for x in range(cx - inner + 3, cx + inner - 2, 4):
        put(c, x, ry, cz - 2 if x % 8 else cz + 2, HALL_LIGHT)
    # passarela de manutenção da ponte polar (anel), acesso por escada de mão no piso
    ring_cells = []
    for ddx, ddz in _circle(inner - 1.2):
        d = math.sqrt(ddx * ddx + ddz * ddz)
        if inner - 3.0 <= d < inner - 1.2:
            ring_cells.append((cx + ddx, cz + ddz))
    cy_ring = ry - 3
    rc = set(ring_cells)
    for x, z in ring_cells:
        put(c, x, cy_ring, z, S(CATWALK))
    inner_rail = set()
    for x, z in ring_cells:
        for d in H4:
            nx, nz = x + VEC[d][0], z + VEC[d][1]
            dd = math.sqrt((nx - cx) ** 2 + (nz - cz) ** 2)
            if (nx, nz) not in rc and dd < inner - 3.0 and is_air(c, nx, cy_ring, nz):
                inner_rail.add((nx, nz, OPP[d]))
    for nx, nz, side in inner_rail:
        props = dict(c.blocks[(nx, cy_ring + 1, nz)][1]) if get(c, nx, cy_ring + 1, nz) == RAIL_BLK else {}
        props[side] = "true"
        put(c, nx, cy_ring + 1, nz, (RAIL_BLK, props))
    # escada de mão contra a parede oeste, do piso de operação até o anel (patamar de passarela)
    wx_ = cx - inner
    while is_air(c, wx_ - 1, dy + 2, cz):
        wx_ -= 1
    for y in range(dy + 1, cy_ring + 2):
        put(c, wx_, y, cz, S("minecraft:ladder", facing="east", waterlogged=False))
        protect(c, (wx_, y, cz))
    for x in range(wx_ + 1, cx):
        if (x, cz) in rc:
            break
        put(c, x, cy_ring, cz, S(CATWALK))
        put(c, x, cy_ring + 1, cz, AIR)
        put(c, x, cy_ring + 2, cz, AIR)
    if core_loot:
        # caixa do turno de recarga, presa no anel do lado oposto à escada
        best = None
        for x, z in ring_cells:
            if z < cz - inner + 4 and is_air(c, x, cy_ring + 1, z) and is_air(c, x, cy_ring + 2, z):
                best = (x, z)
                break
        if best:
            loot(c, best[0], cy_ring + 1, best[1], core_loot, facing="south")
    # iluminação de emergência nas paredes (vermelha) e luz geral sob o piso
    for k in range(10):
        a = k * math.pi / 5
        x, z = int(round(cx + math.cos(a) * (inner + 1))), int(round(cz + math.sin(a) * (inner + 1)))
        put(c, x, dy + 3, z, RED_LAMP)
        put(c, x, g + 4, z, RED_LAMP)
    _lights_grid(c, cx - inner + 1, cz - inner + 1, cx + inner - 1, cz + inner - 1, dy - 1, HALL_LIGHT_OFF, 6)
    # material de recarga largado no piso de operação
    for k, (ox, oz) in enumerate(((-3, 8), (2, -8), (8, 3), (-9, -1))):
        x, z = cx + ox, cz + oz
        if get(c, x, dy, z) == CONC_T and is_air(c, x, dy + 1, z):
            crate_stack(c, x, dy + 1, z, rng, 1 + k % 2)
    _papers(c, cx - inner, cz - inner, cx + inner, cz + inner, dy + 1, rng, 0.03)
    for k in range(8):
        a = rng.uniform(0, 2 * math.pi)
        x, z = int(round(cx + math.cos(a) * 7)), int(round(cz + math.sin(a) * 7))
        if get(c, x, dy, z) == CONC_T and is_air(c, x, dy + 1, z):
            _hazmat_pile(c, x, dy + 1, z, rng)
    # anel de tubulação e bandejas de cabos no nível inferior
    for ddx, ddz in _circle(inner):
        d = math.sqrt(ddx * ddx + ddz * ddz)
        if inner - 0.6 <= d <= inner + 0.4:
            put(c, cx + ddx, dy - 2, cz + ddz, LPIPE)
            put(c, cx + ddx, dy - 1, cz + ddz, "factory_blocks:cables")
    # câmara de acesso de pessoal
    if airlock == "south":
        z0 = cz + r
        fill(c, cx - 2, g, z0 - 1, cx + 2, g + 5, z0 + 4, CONC)
        fill(c, cx - 1, g + 1, z0 - 2, cx + 1, g + 3, z0 + 3, AIR)
        for z in range(z0 - 2, z0 + 4):
            put(c, cx - 1, g, z, CONC_T)
            put(c, cx, g, z, CONC_T)
            put(c, cx + 1, g, z, CONC_T)
        fill(c, cx - 1, g + 1, z0 + 4, cx + 1, g + 3, z0 + 4, AIR)
        put(c, cx - 1, g + 1, z0 + 4, CONC)
        put(c, cx + 1, g + 1, z0 + 4, CONC)
        fill(c, cx - 1, g + 2, z0 + 4, cx + 1, g + 3, z0 + 4, CONC)
        door(c, cx, g + 1, z0 + 4, "mcwdoors:metal_reinforced_door", "north")
        put(c, cx, g + 1, z0 + 4, S("mcwdoors:metal_reinforced_door", facing="north", half="lower", hinge="left", open=True, powered=False))
        put(c, cx, g + 2, z0 + 4, S("mcwdoors:metal_reinforced_door", facing="north", half="upper", hinge="left", open=True, powered=False))
        fill(c, cx - 1, g + 2, z0 + 1, cx + 1, g + 3, z0 + 1, CONC)
        put(c, cx - 1, g + 1, z0 + 1, CONC)
        put(c, cx + 1, g + 1, z0 + 1, CONC)
        door(c, cx, g + 1, z0 + 1, "mcwdoors:metal_reinforced_door", "north")
        put(c, cx, g + 4, z0 + 2, RED_LAMP)
        for x in (cx - 2, cx + 2):
            fill(c, x, g + 1, z0 + 5, x, g + 4, z0 + 5, S("alexscaves:hazmat_warning_block", axis="y"))
        fill(c, cx - 2, g + 5, z0 + 5, cx + 2, g + 5, z0 + 5, S("alexscaves:hazmat_warning_block", axis="x"))
        _decal(c, cx - 2, g + 3, z0 + 6, "south", "radioactive")
        _decal(c, cx + 2, g + 3, z0 + 6, "south", "no_entry")
    # ruptura da parede (vapor) — vedada às pressas com grade, tábuas e lona
    if breach is not None:
        for y in range(g + 4, g + 15):
            span = 0.16 + 0.05 * math.sin((y - g) * 1.3)
            for x, z in _arc_cells(cx, cz, r - 0.5, breach, span) + _arc_cells(cx, cz, r - 1.5, breach, span):
                d = math.sqrt((x - cx) ** 2 + (z - cz) ** 2)
                if d > r - 1.0:
                    roll = rng.random()
                    put(c, x, y, z, S("minecraft:iron_bars") if roll < 0.35 else
                        "minecraft:spruce_planks" if roll < 0.6 else "minecraft:yellow_wool" if roll < 0.85 else AIR)
                else:
                    put(c, x, y, z, AIR)
        # escombros e fuligem por dentro, laje rachada
        for k in range(70):
            a = breach + rng.uniform(-0.5, 0.5)
            d = rng.uniform(inner - 6, inner - 0.5)
            x, z = int(round(cx + math.cos(a) * d)), int(round(cz + math.sin(a) * d))
            if get(c, x, g, z) == CONC_T:
                put(c, x, g, z, rng.choice(["minecraft:blackstone", "minecraft:coal_block", "minecraft:cobbled_deepslate",
                                             "immersiveengineering:concrete_brick_cracked"]))
            if is_air(c, x, g + 1, z) and rng.random() < 0.4 and (x, g + 1, z) not in protected(c):
                put(c, x, g + 1, z, rng.choice([slab("minecraft:cobblestone_slab"), slab("minecraft:blackstone_slab"),
                                                 "minecraft:black_carpet"]))
        for k in range(60):
            a = breach + rng.uniform(-0.6, 0.6)
            d = rng.uniform(r + 1, r + 7)
            x, z = int(round(cx + math.cos(a) * d)), int(round(cz + math.sin(a) * d))
            if is_air(c, x, g + 1, z):
                put(c, x, g + 1, z, rng.choice([CONC, slab("minecraft:andesite_slab"), "minecraft:gravel",
                                                 slab("minecraft:smooth_stone_slab"), "immersiveengineering:concrete_brick_cracked"]))
        # cerca de isolamento em arco do lado de fora
        _barricade(c, _arc_cells(cx, cz, r + breach_ring, breach, breach_span, 0.03), g, rng)
        for k in (-0.6, 0.0, 0.6):
            a = breach + k * breach_span
            x, z = int(round(cx + math.cos(a) * (r + breach_ring + 1))), int(round(cz + math.sin(a) * (r + breach_ring + 1)))
            if is_air(c, x, g + 1, z):
                put(c, x, g + 1, z, S("alexscaves:hazmat_warning_block", axis="y"))
                _decal(c, x + (1 if math.cos(a) > 0.3 else 0), g + 1, z + (1 if math.sin(a) > 0.3 else 0),
                       "east" if math.cos(a) > 0.3 else "south", "radioactive")


def _fuel_building(c, x1, z1, x2, z2, g, rng, loot_table=None):
    """Prédio do combustível usado: piscina elevada iluminada por baixo (água azul), racks,
    ponte de manuseio com um conjunto preso no mastro, escada até o deck."""
    b = Building(c, x1, z1, x2, z2, g, 1, 12, PLANT_CONCRETE, rng)
    b.shell()
    _high_windows(b, g + 8, 2, ("east", "west"), every=3)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    sx = ix2 - 1                                   # duas colunas de escada no lado leste
    b.entrance("south", sx + 1, 2, canopy=False)
    deck = g + 5
    px1, px2, pz1, pz2 = ix1 + 2, sx - 3, iz1 + 3, iz2 - 4
    fill(c, ix1, g + 1, iz1, ix2, deck, iz2, CONC)
    # piscina
    for x in range(px1, px2 + 1):
        for z in range(pz1, pz2 + 1):
            put(c, x, g, z, "minecraft:sea_lantern" if (x + z) % 2 == 0 else "minecraft:cyan_stained_glass")
            for y in range(g + 1, deck + 1):
                rack = y <= g + 2 and (x - px1) % 2 == 1 and (z - pz1) % 3 != 0
                put(c, x, y, z, S("minecraft:iron_bars", waterlogged=True) if rack else WATER)
    ring(c, px1 - 1, deck + 1, pz1 - 1, px2 + 1, pz2 + 1, S("minecraft:iron_bars"))
    # escada
    fill(c, sx, g + 1, iz2 - 5, sx + 1, deck, iz2, AIR)
    _stair_run(c, sx, iz2 - 1, g + 1, deck, "north", "minecraft:polished_andesite_stairs", 2, support=CONC)
    fill(c, sx, deck + 1, iz2 - 6, sx + 1, deck + 3, iz2, AIR)
    # trilhos e ponte de manuseio
    for x in (px1 - 1, px2 + 1):
        for z in range(pz1 - 1, pz2 + 2):
            put(c, x, deck + 1, z, S("minecraft:rail", shape="north_south", waterlogged=False))
    bz = (pz1 + pz2) // 2 - 2
    for x in (px1 - 2, px2 + 2):
        fill(c, x, deck + 1, bz, x, deck + 3, bz, IND)
    fill(c, px1 - 2, deck + 4, bz, px2 + 2, deck + 4, bz + 1, "immersiveengineering:sheetmetal_colored_yellow")
    mx = (px1 + px2) // 2
    fill(c, mx, deck + 5, bz, mx + 1, deck + 6, bz + 1, "minecraft:light_gray_concrete")
    fill(c, mx, deck + 1, bz + 1, mx, deck + 3, bz + 1, S("minecraft:chain", axis="y"))
    fill(c, mx, g + 3, bz + 1, mx, deck, bz + 1, S("minecraft:iron_bars", waterlogged=True))
    put(c, mx, deck + 1, bz + 1, S("minecraft:chain", axis="y"))
    # placas e luzes
    _lights_grid(c, ix1, iz1, ix2, iz2, b.top - 1, HALL_LIGHT, 4, rng, HALL_LIGHT_OFF, 0.5)
    for z in (pz1 + 1, pz2 - 1):
        _decal(c, ix1, deck + 2, z, "east", "radioactive")
    put(c, ix1, deck + 1, iz1, S("alexscaves:metal_barrel", facing="up", open=False))
    put(c, ix1 + 1, deck + 1, iz1, S("alexscaves:rusty_barrel", facing="up", open=False))
    if loot_table:
        loot(c, ix1, deck + 1, iz2, loot_table, facing="east")
    b.flat_roof(details=True)
    return b


def _pump_house(c, x1, z1, x2, z2, g, rng, canal_x2, loot_table=None):
    """Casa de bombas na tomada d'água: três bombas verticais, motores, recalque saindo pelo telhado."""
    b = Building(c, x1, z1, x2, z2, g, 1, 8, STEEL_SHED, rng)
    b.shell()
    _high_windows(b, g + 5, 2, ("south", "north", "east"), every=2)
    mid = (b.wx1 + b.wx2) // 2
    b.entrance("south", mid, 2, canopy=True)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    pz = iz1 + 3
    for k, bx in enumerate(range(ix1 + 1, ix2 - 1, 4)):
        fill(c, bx, g + 1, pz, bx + 1, g + 1, pz + 1, CONC_R)
        fill(c, bx, g + 2, pz, bx + 1, g + 3, pz + 1, IND)
        fill(c, bx, g + 4, pz, bx + 1, g + 5, pz + 1, "immersiveengineering:sheetmetal_colored_blue")
        put(c, bx, g + 6, pz, S("factory_blocks:fan", facing="south", on=False))
        put(c, bx + 1, g + 6, pz + 1, "factory_blocks:exhaust")
        # sucção pelo canal
        for x in range(canal_x2 - 3, bx):
            if not (b.wx1 < x < bx) or is_air(c, x, g + 2, pz) or x == b.wx1:
                put(c, x, 1 if x <= canal_x2 else g + 2, pz, LPIPE)
        fill(c, canal_x2 - 3, 1, pz, canal_x2 - 3, g + 1, pz, LPIPE)
        fill(c, b.wx1, g + 2, pz, bx - 1, g + 2, pz, LPIPE)
        put(c, bx, g + 2, pz - 1, S("create:copper_valve_handle", facing="north", waterlogged=False))
    # coletor de recalque sob o telhado
    fill(c, ix1 + 1, g + 7, pz, ix2, g + 7, pz, LPIPE)
    for bx in range(ix1 + 1, ix2 - 1, 4):
        put(c, bx + 1, g + 6, pz, LPIPE) if is_air(c, bx + 1, g + 6, pz) else None
    # painel elétrico, bancada e loot
    room = Room(c, ix1, pz + 3, ix2, iz2, g + 1, 6, doors=[(mid, b.wz2), (mid - 1, b.wz2)], kind="workshop",
                rng=random.Random(rng.random()), wood="spruce")
    furnish(room, None)
    for x in range(ix1, ix1 + 4):
        put(c, x, g + 1, pz + 2, "factory_blocks:metalbox")
        put(c, x, g + 2, pz + 2, "factory_blocks:wireframe")
    if loot_table:
        place_room_loot(room, loot_table)
    _lights_grid(c, ix1, iz1, ix2, iz2, g + 7, HALL_LIGHT, 5, rng, HALL_LIGHT_OFF, 0.5)
    b.flat_roof(details=False)
    return b, pz


def _intake(c, x1, x2, z1, z2, g, rng):
    """Grades de tomada d'água no canal e pórtico de içamento das telas."""
    for z in (z1, z2):
        for x in range(x1, x2 + 1):
            fill(c, x, 1, z, x, g + 1, z, S("minecraft:iron_bars", waterlogged=True))
            put(c, x, g + 1, z, S("minecraft:iron_bars"))
    for z in (z1 + 1, z2 - 1):
        for x in (x1 - 1, x2 + 1):
            fill(c, x, g + 1, z, x, g + 7, z, _girder())
        fill(c, x1 - 1, g + 8, z, x2 + 1, g + 8, z, "immersiveengineering:sheetmetal_colored_yellow")
    mx = (x1 + x2) // 2
    fill(c, mx, g + 8, z1 + 1, mx, g + 8, z2 - 1, "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, mx, g + 3, (z1 + z2) // 2, mx, g + 7, (z1 + z2) // 2, S("minecraft:chain", axis="y"))
    put(c, mx, g + 2, (z1 + z2) // 2, S("minecraft:iron_trapdoor", facing="north", half="top", open=True, powered=False, waterlogged=False))


def _turbine_hall(c, x1, z1, x2, z2, g, rng, h=17, lines=2, axis="x", door_at=None, loot_tables=()):
    """Casa de máquinas: conjuntos turbina AP + duas BP + gerador + excitatriz sobre pedestais,
    condensadores sob as BP, tubos cruzados, passarelas laterais e ponte rolante."""
    b = Building(c, x1, z1, x2, z2, g, 1, h, STEEL_SHED.with_(wall=STEEL, accent="immersiveengineering:sheetmetal_colored_blue",
                                                              roof="immersiveengineering:sheetmetal_colored_gray"),
                 rng, bay=5)
    b.shell()
    long_sides = ("north", "south") if axis == "x" else ("east", "west")
    _high_windows(b, g + h - 6, 3, long_sides)
    _high_windows(b, g + 3, 2, long_sides, every=3)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    A1, A2 = (ix1, ix2) if axis == "x" else (iz1, iz2)
    V1, V2 = (iz1, iz2) if axis == "x" else (ix1, ix2)

    def P(a, v):
        return (a, v) if axis == "x" else (v, a)

    def F(a, y, v, st):
        x, z = P(a, v)
        put(c, x, y, z, st)

    def FL(a1, y1, v1, a2, y2, v2, st):
        xa, za = P(a1, v1)
        xb, zb = P(a2, v2)
        fill(c, xa, y1, za, xb, y2, zb, st)

    width = V2 - V1 + 1
    cvs = [V1 + width // 4 + 1, V2 - width // 4 - 1] if lines == 2 else [(V1 + V2) // 2]
    L = A2 - A1 + 1
    a0 = A1 + 3
    seg = [("hp", 6, 2, IRON_SHEET), ("lp", 8, 3, "immersiveengineering:sheetmetal_colored_light_gray"),
           ("lp", 8, 3, "immersiveengineering:sheetmetal_colored_light_gray"),
           ("gen", 8, 2, "immersiveengineering:sheetmetal_colored_green"), ("ex", 3, 1, IND)]
    total = sum(s[1] + 1 for s in seg)
    a0 = A1 + max(3, (L - total) // 2)
    cy = g + 6
    for li, cv in enumerate(cvs):
        gen_color = "immersiveengineering:sheetmetal_colored_green" if li == 0 else "immersiveengineering:sheetmetal_colored_blue"
        FL(a0 - 1, g + 1, cv - 2, a0 + total - 1, g + 3, cv + 2, CONC)
        a = a0
        tops = []
        for kind, ln, rr, blk in seg:
            blk = gen_color if kind == "gen" else blk
            if kind == "lp":
                # condensador sob a BP (caixa larga) com bocais nas laterais
                FL(a, g + 1, cv - 3, a + ln - 1, g + 3, cv + 3, IRON_SHEET)
                for dv in (-4, 4):
                    F(a + 2, g + 2, cv + dv, LPIPE)
                    F(a + ln - 3, g + 2, cv + dv, LPIPE)
            _hcyl(c, axis, a, a + ln - 1, cy, cv, rr, blk, cap=IND if kind != "ex" else None) if axis == "x" else \
                _hcyl(c, "z", a, a + ln - 1, cy, cv, rr, blk, cap=IND if kind != "ex" else None)
            if kind == "lp":
                FL(a + 1, cy + rr, cv - 1, a + ln - 2, cy + rr, cv + 1, "immersiveengineering:sheetmetal_colored_yellow")
            tops.append((a + ln // 2, cy + rr))
            a += ln
            F(a, cy, cv, S("create:shaft", axis=axis))
            F(a, g + 4, cv, IND)
            F(a, g + 5, cv, IND)
            a += 1
        # tubos cruzados AP -> BP por cima
        ya = cy + 5
        FL(tops[0][0], ya, cv, tops[2][0], ya, cv, LPIPE)
        for ta, ty in tops[:3]:
            FL(ta, ty + 1, cv, ta, ya, cv, LPIPE)
        # passarelas laterais na altura do pedestal
        for dv in (-4, 4):
            vv = cv + dv
            if V1 <= vv <= V2:
                xa, za = P(a0 - 1, vv)
                xb, zb = P(a - 2, vv)
                _catwalk(c, xa, za, xb, zb, g + 3)
        # escada de passarela na ponta
        for dv in (-4, 4):
            vv = cv + dv
            if V1 <= vv <= V2:
                sx_, sz_ = P(a0 - 4, vv)
                _cat_stairs(c, sx_, sz_, g + 1, g + 2, "east" if axis == "x" else "south")
    # ponte rolante sobre trilhos nas paredes longas
    ry = g + h - 4
    for v in (V1, V2):
        FL(A1, ry, v, A2, ry, v, IND)
    ba = A1 + int(L * 0.62)
    FL(ba, ry + 1, V1, ba + 1, ry + 1, V2, "immersiveengineering:sheetmetal_colored_yellow")
    mv = (V1 + V2) // 2
    FL(ba - 1, ry + 2, mv - 1, ba + 2, ry + 2, mv + 1, "immersiveengineering:sheetmetal_colored_yellow")
    FL(ba, cy + 6, mv, ba, ry, mv, S("minecraft:chain", axis="y"))
    # rotor de reserva pendurado (manutenção interrompida)
    _hcyl(c, axis, ba - 3, ba + 3, cy + 5, mv, 1, IND, cap="minecraft:iron_block") if axis == "x" else \
        _hcyl(c, "z", ba - 3, ba + 3, cy + 5, mv, 1, IND, cap="minecraft:iron_block")
    # iluminação alta
    _lights_grid(c, ix1, iz1, ix2, iz2, g + h - 1, HALL_LIGHT, 6, rng, HALL_LIGHT_OFF, 0.5)
    for k, (a, v) in enumerate([(A1 + 4, mv), (A2 - 4, mv)]):
        x, z = P(a, v)
        put(c, x, g + 1, z, S("factory_blocks:metalbox"))
    # oficina de manutenção na ponta
    wa = A2 - 2
    for k, v in enumerate(range(V1, V1 + 6)):
        x, z = P(wa, v)
        put(c, x, g + 1, z, ["factory_blocks:metalbox", S("minecraft:anvil", facing="north"), "minecraft:smithing_table",
                             S("minecraft:grindstone", face="floor", facing="north"), S("minecraft:barrel", facing="up", open=False),
                             "factory_blocks:metalbox"][k])
    for i, t in enumerate(loot_tables):
        x, z = P(wa - 1 - i * 2, V1)
        loot(c, x, g + 1, z, t, facing="south" if axis == "x" else "east")
    # portão de cargas e portas de pessoal
    if door_at is not None:
        side, at = door_at
        cells = [cell for cell in b.side_cells(side) if at - 2 <= (cell[0] if side in ("north", "south") else cell[1]) <= at + 2]
        _roller_door(c, cells, g + 1, g + 7, open_rows=4)
        ox, oz = VEC[side]
        for x, z in cells:
            put(c, x + ox, g + 1, z + oz, AIR)
            put(c, x + ox, g + 2, z + oz, AIR)
            put(c, x + ox, g, z + oz, CONC)
    b.flat_roof(details=True)
    # lanternim (monitor) no eixo do telhado
    t = b.top
    xa, za = P(A1 + 2, mv - 2)
    xb, zb = P(A2 - 2, mv + 2)
    walls(c, min(xa, xb), t + 1, min(za, zb), max(xa, xb), t + 2, max(za, zb), "minecraft:glass")
    fill(c, min(xa, xb), t + 3, min(za, zb), max(xa, xb), t + 3, max(za, zb), IRON_SHEET)
    fill(c, min(xa, xb) + 1, t, min(za, zb) + 1, max(xa, xb) - 1, t, max(za, zb) - 1, AIR)
    return b


def _control_building(c, x1, z1, x2, z2, g, rng, loot_ctrl, loot_ground=None, door_side="south"):
    """Prédio de controle: térreo de apoio (vestiário, depósito, oficina) e sala de controle no
    primeiro andar — painel sinótico com alarmes vermelhos, consoles, botão de SCRAM acionado."""
    st = PLANT_CONCRETE.with_(wall="minecraft:light_gray_concrete", accent=CONC_T, door="mcwdoors:metal_windowed_door")
    b = Building(c, x1, z1, x2, z2, g, 2, 5, st, rng)
    b.shell()
    b.windows(pattern="pairs", floors=[0])
    mid = (b.wx1 + b.wx2) // 2
    b.entrance(door_side, mid + 3, 2)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    core = b.stair_core(ix1, iz1, "x")
    plan_corridor(c, ix1, iz1, ix2, iz2, g + 1, 4, "x", 2, 5, st.interior, "mcwdoors:metal_door", rng,
                  ["locker", "storage", "workshop", "bathroom"], skip=core, light=HALL_LIGHT, wood="spruce",
                  loot_rooms=[loot_ground] if loot_ground else None)
    y1 = b.fy(1) + 1
    # vestíbulo + sala de controle
    pz = iz1 + 2
    _partition(c, ix1, y1, pz, ix2, y1 + 3, pz, "minecraft:light_gray_concrete",
               doors=[(ix1 + 9, pz, "south")], door_block="mcwdoors:metal_reinforced_door")
    put(c, ix1 + 9, y1 + 2, pz - 0, "minecraft:light_gray_concrete")
    for x in range(ix1 + 10, ix2, 2):
        put(c, x, y1 + 1, pz, "minecraft:light_blue_stained_glass")
    rz1, rz2 = pz + 1, iz2
    _mimic_wall(c, [(ix2, z) for z in range(rz1, rz2 + 1)], y1, 3, "west", rng)
    _mimic_wall(c, [(x, rz2) for x in range(ix2 - 5, ix2)], y1, 3, "north", rng, 0.35)
    mzc = (rz1 + rz2) // 2
    _console(c, ix2 - 3, rz1 + 1, ix2 - 3, rz2 - 1, y1, "east", rng, scram=(ix2 - 3, mzc))
    _console(c, ix2 - 6, rz1 + 1, ix2 - 4, rz1 + 1, y1, "north", rng)
    _console(c, ix2 - 6, rz2 - 1, ix2 - 4, rz2 - 1, y1, "south", rng)
    _chairs_scattered(c, [(ix2 - 4, z) for z in range(rz1 + 2, rz2 - 1, 2)], y1, rng)
    # mesa do supervisor de turno e livro de ocorrências
    sxd = ix1 + 3
    for z in range(mzc - 1, mzc + 2):
        put(c, sxd, y1, z, S("mcwfurnitures:spruce_modern_desk", facing="east", connection="single"))
    put(c, sxd, y1 + 1, mzc, S("refurbished_furniture:computer", facing="east", powered=False))
    put(c, sxd, y1 + 1, mzc - 1, S("create:clipboard", face="floor", facing="east", waterlogged=False, written=True))
    put(c, sxd - 1, y1, mzc, S("refurbished_furniture:spruce_chair", facing="east", tucked=False))
    put(c, sxd, y1, rz2, S("minecraft:lectern", facing="east", has_book=False, powered=False))
    loot(c, ix1, y1, mzc + 2, loot_ctrl, facing="east")
    for x in range(ix1, ix1 + 3):
        put(c, x, y1, rz1, S("mcwfurnitures:spruce_double_drawer", facing="south", connection="single"))
    _papers(c, ix1, rz1, ix2, rz2, y1, rng, 0.1)
    # iluminação de emergência: lâmpadas vermelhas no forro, luz normal apagada
    for x in range(ix1 + 1, ix2, 3):
        for z in range(rz1 + 1, rz2, 3):
            put(c, x, b.top, z, RED_LAMP)
    for x in range(ix1 + 2, ix2, 4):
        put(c, x, y1 + 3, iz1, HALL_LIGHT_OFF)
    b.flat_roof(details=True)
    return b


def _admin_building(c, x1, z1, x2, z2, g, rng, side, tables):
    """Administração e segurança: recepção com raio X, vestiários, refeitório no térreo;
    escritórios, arquivo e ambulatório no primeiro andar."""
    st = PLANT_OFFICE
    b = Building(c, x1, z1, x2, z2, g, 2, 4, st, rng)
    b.shell()
    b.windows(pattern="ribbon" if False else "bay")
    mid = (b.wx1 + b.wx2) // 2
    b.entrance(side, mid, 2)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    core = b.stair_core(ix1, iz1 if side == "south" else iz2 - 1, "x")
    plan_corridor(c, ix1, iz1, ix2, iz2, g + 1, 3, "x", 2, 5, st.interior, st.door, rng,
                  ["lobby", "locker", "cafe", "bathroom", "locker"], skip=core, light=st.light, wood="spruce",
                  loot_rooms=[tables[1]])
    plan_corridor(c, ix1, iz1, ix2, iz2, b.fy(1) + 1, 3, "x", 2, 5, st.interior, st.door, rng,
                  ["office", "archive", "clinic", "office", "storage"], skip=core, light=st.light, wood="spruce",
                  loot_rooms=[tables[0], tables[1]])
    b.flat_roof(details=True)
    return b


def _checkpoint(c, x, z, g, rng, road_side="west"):
    """Guarita de controle de acesso com cancela erguida e catracas."""
    b = Building(c, x, z, x + 6, z + 6, g, 1, 4, PLANT_OFFICE.with_(wall="minecraft:white_concrete"), rng, relief=False)
    b.shell()
    for sd in H4:
        cells, _ = b.bays(sd)
        for (cx, cz) in b.side_cells(sd)[1:-1]:
            window_column(c, cx, g + 2, cz, 1, b.style, "x" if sd in ("north", "south") else "z")
    mz = z + 3
    b.entrance(road_side, mz, 1, canopy=False)
    put(c, x + 3, g + 1, z + 1, S("mcwfurnitures:spruce_modern_desk", facing="north", connection="single"))
    put(c, x + 3, g + 2, z + 1, S("refurbished_furniture:computer", facing="south", powered=False))
    put(c, x + 4, g + 1, z + 1, S("mcwfurnitures:spruce_modern_desk", facing="north", connection="single"))
    put(c, x + 4, g + 2, z + 1, S("refurbished_furniture:television", facing="south", powered=False))
    put(c, x + 3, g + 1, z + 2, S("refurbished_furniture:spruce_chair", facing="west", tucked=False))
    put(c, x + 5, g + 1, z + 5, S("refurbished_furniture:spruce_storage_cabinet", facing="west", hinge="left", open=True))
    put(c, x + 3, g + 3, z + 3, CEILING_LIGHT_OFF)
    b.flat_roof(parapet=False, details=False)
    fill(c, x - 1, g + 4, z - 1, x + 7, g + 4, z + 7, slab("minecraft:smooth_stone_slab"))
    return b


CEILING_LIGHT_OFF = S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False)


def _diesel_building(c, x1, z1, x2, z2, g, rng, side, loot_table=None):
    """Prédio dos geradores diesel de emergência: dois grupos motor-gerador, radiadores,
    chaminés no telhado; um deles com a tampa aberta (falha na partida)."""
    b = Building(c, x1, z1, x2, z2, g, 1, 7, BRICK_WORKS, rng)
    b.shell()
    _high_windows(b, g + 4, 2, H4, every=2)
    mid = (b.wx1 + b.wx2) // 2
    b.entrance(side, mid, 2)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    zs = [iz1 + 1, iz2 - 3] if iz2 - iz1 >= 9 else [iz1 + 1]
    for k, z in enumerate(zs):
        fill(c, ix1 + 1, g + 1, z, ix1 + 7, g + 1, z + 2, CONC_R)
        fill(c, ix1 + 1, g + 2, z, ix1 + 6, g + 3, z + 2, IND)
        fill(c, ix1 + 2, g + 4, z, ix1 + 5, g + 4, z + 2, "factory_blocks:large_plating")
        if k == 1:
            fill(c, ix1 + 3, g + 4, z, ix1 + 4, g + 4, z + 2, AIR)
            put(c, ix1 + 3, g + 4, z + 1, "factory_blocks:gears")
        fill(c, ix1 + 7, g + 2, z, ix1 + 9, g + 4, z + 2, "immersiveengineering:sheetmetal_colored_orange")
        fill(c, ix1, g + 2, z, ix1, g + 4, z + 2, S("factory_blocks:fan", facing="west", on=False))
        fill(c, ix1 + 4, g + 5, z + 1, ix1 + 4, b.top + 4, z + 1, LPIPE)
        put(c, ix1 + 4, b.top + 5, z + 1, S("tfmg:metal_smokestack", top=False))
        put(c, ix1 + 4, b.top + 6, z + 1, S("tfmg:metal_smokestack", top=True))
        put(c, ix1 + 10, g + 1, z + 1, "factory_blocks:metalbox")
        put(c, ix1 + 10, g + 2, z + 1, "factory_blocks:wireframe")
    # tanque diário e painel
    fill(c, ix2 - 2, g + 1, iz1, ix2, g + 3, iz1 + 1, "immersiveengineering:sheetmetal_colored_red")
    for z in range(iz1 + 3, iz2):
        put(c, ix2, g + 1, z, "factory_blocks:metalbox" if z % 2 else "factory_blocks:pgcircuit")
        put(c, ix2, g + 2, z, "factory_blocks:circuit")
    if loot_table:
        loot(c, ix2 - 1, g + 1, iz2, loot_table, facing="north")
    _lights_grid(c, ix1, iz1, ix2, iz2, g + 6, HALL_LIGHT, 4, rng, HALL_LIGHT_OFF, 0.6)
    b.flat_roof(details=False)
    return b


def _tank_farm(c, x1, z1, x2, z2, g, rng, tanks, label="fire"):
    """Parque de tanques com dique de contenção (mureta), escadas helicoidais simplificadas."""
    ring(c, x1, g + 1, z1, x2, z2, S("minecraft:andesite_wall"))
    _pave(c, x1 + 1, z1 + 1, x2 - 1, z2 - 1, g, CONC, rng, 0.12, ("minecraft:gravel", "minecraft:moss_block"))
    for tx, tz, r, h, col in tanks:
        _vcyl(c, tx, tz, g + 1, g + h, r, col, inner=AIR, band="minecraft:light_gray_concrete", band_every=5, band_off=2)
        for ddx, ddz in _circle(r):
            put(c, tx + ddx, g + h + 1, tz + ddz, slab("minecraft:smooth_stone_slab"))
        lx = tx + r + 1
        for y in range(g + 1, g + h + 1):
            put(c, lx, y, tz, S("minecraft:ladder", facing="east", waterlogged=False))
        put(c, lx - 1, g + h + 2, tz, S("minecraft:iron_bars"))
        _decal(c, tx, g + 3, tz + r + 1, "south", label)


# =============================================================================
# 1. USINA NUCLEAR — variação A (carro-chefe)
# =============================================================================

def build_nuclear_plant_a() -> StructureCanvas:
    """Usina PWR de uma unidade, 124 x 108 (Era VI, só cenografia).

    História: a unidade voltava de uma recarga quando a linha de vapor do gerador B rompeu junto
    à penetração leste da contenção. O operador acionou o SCRAM (botão ainda afundado na mesa),
    as luzes de emergência vermelhas ficaram acesas e a equipe evacuou pelas tendas de
    descontaminação até os ônibus. A ruptura foi vedada às pressas com grade, tábuas e lona e
    cercada por barricadas; a torre 2 perdeu parte da casca. O melhor material ficou no anel da
    ponte polar, dentro da contenção."""
    rng = random.Random(120201)
    g = 2
    c = StructureCanvas(124, 60, 108)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.05), ("minecraft:gravel", 0.02), ("minecraft:podzol", 0.02)])
    # canal de tomada d'água (oeste)
    fill(c, 1, 0, 0, 6, 0, 107, "minecraft:gravel")
    fill(c, 1, 1, 0, 6, g, 107, WATER)
    for x in (0, 7):
        fill(c, x, 0, 0, x, g, 107, CONC)
    fill(c, 7, g + 1, 0, 7, g + 1, 107, S("minecraft:andesite_wall"))
    # vias e pátios
    _road(c, 12, 89, 16, 107, g, "z", rng)
    _road(c, 9, 84, 120, 88, g, "x", rng)
    _road(c, 12, 56, 16, 83, g, "z", rng)
    _road(c, 92, 65, 96, 83, g, "z", rng)
    _pave(c, 38, 66, 70, 83, g, CONC, rng, 0.08)
    _pave(c, 22, 38, 40, 64, g, CONC, rng, 0.06)
    _pave(c, 70, 33, 120, 39, g, "minecraft:gravel", rng, 0.1, ("minecraft:coarse_dirt",))
    # torres de resfriamento
    _cooling_tower(c, 26, 20, g + 1, 46, 14, 8, 10, rng)
    _cooling_tower(c, 58, 18, g + 1, 40, 12, 7, 9, rng, collapse=(-2.0, 0.8, 14))
    # tomada d'água e casa de bombas
    _intake(c, 1, 6, 38, 56, g, rng)
    ph, pz = _pump_house(c, 8, 40, 22, 54, g, rng, 6, loot_table="p12_nuclear_scenic")
    fill(c, 20, g + 7, 38, 20, g + 7, pz, LPIPE)
    # rack de tubos até a casa de máquinas, com derivações para as torres
    _pipe_rack(c, "x", 20, 78, 35, g, g + 6, width=3, pipes=[LPIPE, "pipe", LPIPE])
    for tx, tz in ((26, 20), (58, 18)):
        put(c, tx, g + 8, 35, LPIPE)
        fill(c, tx, g + 8, tz, tx, g + 8, 34, LPIPE)
    _ladder(c, 79, 38, g + 1, g + 6, "east") if False else None
    for y in range(g + 1, g + 7):
        put(c, 79, y, 38, S("minecraft:ladder", facing="east", waterlogged=False))
    put(c, 78, g + 1, 38, CONC) if False else None
    # contenção + prédio do combustível
    cx, cz = 54, 52
    _containment(c, cx, cz, g, 13, 24, rng, deck=8, breach=0.45, core_loot="p12_nuclear_core")
    _fuel_building(c, 24, 42, 39, 62, g, rng, loot_table="p12_nuclear_scenic")
    _hcyl(c, "x", 38, 43, g + 3, 52, 1, CONC)
    # casa de máquinas, linhas de vapor (linha B rompida) e transformadores principais
    th = _turbine_hall(c, 74, 40, 118, 64, g, rng, h=17, lines=2, axis="x", door_at=("south", 94),
                       loot_tables=["p12_nuclear_workshop"])
    for z, broken in ((48, False), (56, True)):
        for x in range(64, 83):
            if broken and 66 <= x <= 68:
                continue
            for ddy, ddz in _circle(1):
                put(c, x, g + 12 + ddy, z + ddz, IRON_SHEET if x < 75 else LPIPE)
        fill(c, 82, g + 9, z, 82, g + 10, z, LPIPE)
    for z in (46, 50, 54, 58):
        fill(c, 70, g + 1, z, 70, g + 10, z, _girder())
    fill(c, 70, g + 10, 46, 70, g + 10, 58, _girder(False, "z"))
    for k, x in enumerate((90, 98, 106)):
        _transformer(c, x, 34, g, "x", "gray")
        fill(c, x + 2, g + 6, 36, x + 2, g + 6, 41, IRON_SHEET)
        if k:
            fill(c, x - 3, g + 1, 33, x - 3, g + 5, 37, CONC)
    # subestação
    _pave(c, 77, 4, 120, 30, g, "minecraft:gravel", rng, 0.12, ("minecraft:coarse_dirt", "minecraft:andesite"))
    for bx in (84, 98, 112):
        for zg in (11, 24):
            for x in (bx - 3, bx + 3):
                fill(c, x, g + 1, zg, x, g + 9, zg, _girder())
            fill(c, bx - 3, g + 10, zg, bx + 3, g + 10, zg, _girder(False, "x"))
            for x in (bx - 2, bx, bx + 2):
                put(c, x, g + 9, zg, S("minecraft:end_rod", facing="down"))
        for x in (bx - 2, bx, bx + 2):
            fill(c, x, g + 9, 12, x, g + 9, 23, S("minecraft:chain", axis="z"))
            fill(c, x, g + 1, 17, x, g + 2, 17, IND)
            put(c, x, g + 3, 17, S("minecraft:end_rod", facing="up"))
            put(c, x, g + 4, 17, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        _pylon(c, bx, 7, g, h=24, arm=5)
    _perimeter(c, 76, 3, 121, 31, g, gaps={(x, 31) for x in range(95, 99)})
    for x in range(80, 120, 9):
        _decal(c, x, g + 2, 32, "south", "electrical") if is_air(c, x, g + 2, 32) else None
    # prédio de controle, diesel de emergência, tanques de diesel
    _control_building(c, 72, 67, 90, 82, g, rng, "p12_nuclear_control", loot_ground="p12_nuclear_hazmat")
    _diesel_building(c, 98, 67, 118, 81, g, rng, "south", loot_table="p12_nuclear_workshop")
    _tank_farm(c, 100, 91, 118, 103, g, rng, [(105, 97, 4, 8, "minecraft:white_concrete"),
                                             (114, 97, 3, 7, "minecraft:white_concrete")], "fire")
    for x in range(108, 111):
        put(c, x, g + 6, 89, LPIPE)
    fill(c, 109, g + 6, 82, 109, g + 6, 90, LPIPE)
    for z in (83, 89):
        fill(c, 109, g + 1, z, 109, g + 5, z, _girder())
    # administração, guarita e estacionamento
    _admin_building(c, 28, 92, 50, 103, g, rng, "north", ["p12_nuclear_admin", "p12_nuclear_hazmat"])
    _checkpoint(c, 18, 94, g, rng, "west")
    for x in (11, 17):
        fill(c, x, g + 1, 99, x, g + 5, 99, S("minecraft:red_concrete") if x == 17 else S(FENCE))
    for k, z in enumerate(range(90, 98, 3)):
        put(c, 13 if k % 2 else 15, g + 1, z, S("minecraft:andesite_wall"))
        put(c, 14 if k % 2 else 16, g + 1, z, S("minecraft:andesite_wall"))
    put(c, 17, g + 6, 99, S("tfmg:traffic_light", facing="south"))
    _parking(c, 54, 92, 84, 103, g, rng, "x", cars=9)
    _bus(c, 62, g, 86, "west", "yellow", rng)
    _bus(c, 78, g, 86, "west", "yellow", rng)
    truck(c, 30, g, 86, "west", "green", rng, cargo="createdeco:green_shipping_container")
    # descontaminação: tendas, barris de rejeito, holofotes, ambulância
    for tx in (40, 46, 58):
        _decon_tent(c, tx, 72, g, rng, "z", "yellow" if tx != 46 else "white")
    _pave(c, 53, 70, 55, 83, g, "minecraft:polished_andesite")
    for x in range(64, 68):
        for z in range(73, 79):
            if (x + z) % 3:
                put(c, x, g + 1, z, S(rng.choice(["alexscaves:metal_barrel", "alexscaves:rusty_barrel"]), facing="up", open=False))
    loot(c, 64, g + 1, 72, "p12_nuclear_hazmat", barrel=True)
    for x, z in ((38, 70), (68, 70), (38, 81), (68, 81)):
        _floodmast(c, x, z, g, 6, "south" if z < 75 else "north")
    for _ in range(14):
        _hazmat_pile(c, rng.randint(40, 66), g + 1, rng.randint(70, 82), rng)
    car(c, 36, g, 79, "north", "white", rng)
    put(c, 36, g + 3, 79, RED_LAMP)
    # cerca perimetral e sinalização de radiação
    gaps = {(x, 105) for x in range(12, 17)}
    _perimeter(c, 9, 2, 121, 105, g, gaps=gaps)
    _gate(c, 11, 104, g, "west")
    for z in range(10, 100, 12):
        _decal(c, 10, g + 2, z, "east", "radioactive") if get(c, 9, g + 2, z) == FENCE else None
    for x in range(20, 120, 14):
        if get(c, x, g + 2, 105) == FENCE:
            _decal(c, x, g + 2, 104, "north", "radioactive")
    # postes e vegetação retomando o terreno
    for x in range(20, 118, 12):
        street_lamp(c, x, g, 89, lit=False)
    for z in range(60, 82, 10):
        street_lamp(c, 17, g, z, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.3, trees=14, kinds=("birch", "oak", "spruce"))
    weather(c, rng, 0.42, roof_holes=False, glass_loss=0.3)
    weather(c, random.Random(77), 0.35, box=(74, g + 10, 40, 118, g + 20, 64), vegetation=False, cobwebs=False, glass_loss=0.1)
    return _done(c)

# --- construtores antigos (substituídos aos poucos) ---
from .common import clear_above, cooling_tower, cylinder, dome_shell, foundation, framed_shell, ladder_column, place_safe_loot, ribbon_windows  # noqa: E402,F401

def _blow_dome(c, cx, cz, top, r, rh, rng, g):
    """Explosão de hidrogênio: arranca a cúpula e o topo do fuste, deixa bordas serrilhadas,
    fuligem e destroços espalhados."""
    lim = r + 1
    for dx in range(-lim, lim + 1):
        for dz in range(-lim, lim + 1):
            d = math.sqrt(dx * dx + dz * dz)
            if d > r + 0.8:
                continue
            ang = math.atan2(dz, dx)
            cut = top - 2 - int(3 * (1 + math.sin(ang * 3)) + rng.random() * 3)
            for y in range(cut, top + rh + 2):
                if get(c, cx + dx, y, cz + dz) not in (AIR, CATWALK, RAIL_BLK):
                    put(c, cx + dx, y, cz + dz, AIR)
            if get(c, cx + dx, cut - 1, cz + dz) in (CONC, CONC_T) and rng.random() < 0.5:
                put(c, cx + dx, cut - 1, cz + dz, rng.choice(["minecraft:blackstone", "immersiveengineering:concrete_brick_cracked",
                                                              "minecraft:cobbled_deepslate"]))
    for _ in range(160):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(r + 1, r + 16)
        x, z = int(round(cx + math.cos(a) * d)), int(round(cz + math.sin(a) * d))
        for y in range(c.sy - 2, 0, -1):
            if not is_air(c, x, y, z):
                if is_air(c, x, y + 1, z) and (x, y + 1, z) not in protected(c) and full_ok(c, x, y, z):
                    put(c, x, y + 1, z, rng.choice([CONC, slab("minecraft:andesite_slab"), "minecraft:gravel",
                                                     "immersiveengineering:concrete_brick_cracked", slab("minecraft:blackstone_slab"),
                                                     "minecraft:white_concrete"]))
                break


def full_ok(c, x, y, z):
    n = get(c, x, y, z)
    return n.endswith(("concrete", "_block", "grass_block", "dirt", "gravel", "asphalt", "andesite", "_tile", "sheetmetal_steel",
                       "colored_gray", "_reinforced"))


def _sarcophagus(c, cx, cz, g, r, h, rng, coverage=0.62):
    """Cofre de confinamento em obra: pórticos de andaime de aço em volta da unidade destruída."""
    R = r + 3
    for k in range(48):
        a = k * 2 * math.pi / 48
        if (k / 48.0) > coverage:
            continue
        x, z = int(round(cx + math.cos(a) * R)), int(round(cz + math.sin(a) * R))
        hh = h if k % 4 == 0 else h - 6
        for y in range(g + 1, g + hh):
            if is_air(c, x, y, z):
                put(c, x, y, z, "immersiveengineering:steel_scaffolding_standard" if k % 4 == 0 else S(FENCE))
        for y in range(g + 6, g + hh, 6):
            for kk in range(4):
                aa = a + kk * 2 * math.pi / 48 / 4
                xx, zz = int(round(cx + math.cos(aa) * R)), int(round(cz + math.sin(aa) * R))
                if is_air(c, xx, y, zz):
                    put(c, xx, y, zz, slab("immersiveengineering:slab_steel_scaffolding_standard", "top"))


def _tower_crane(c, x, z, g, h, jib, axis="x", sign=1, rng=None):
    """Grua de torre: mastro treliçado 2x2, lança com carro, contralança com contrapeso e cabine."""
    for y in range(g + 1, g + h):
        for dx in (0, 1):
            for dz in (0, 1):
                put(c, x + dx, y, z + dz, "immersiveengineering:steel_scaffolding_standard" if y % 6 else
                    "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, x, g + h, z, x + 1, g + h + 1, z + 1, "immersiveengineering:sheetmetal_colored_yellow")
    put(c, x + (2 if sign > 0 else -1), g + h, z, "minecraft:glass")
    for k in range(-8, jib + 1):
        kk = k * sign
        px, pz = (x + kk, z) if axis == "x" else (x, z + kk)
        put(c, px, g + h + 2, pz, _girder(False, axis))
        if axis == "x":
            put(c, px, g + h + 2, pz + 1, _girder(False, axis))
        else:
            put(c, px + 1, g + h + 2, pz, _girder(False, axis))
    fill(c, x, g + h + 3, z, x + 1, g + h + 5, z + 1, _girder())
    cwx, cwz = (x - 7 * sign, z) if axis == "x" else (x, z - 7 * sign)
    fill(c, cwx, g + h, cwz, cwx + (1 if axis == "x" else 1), g + h + 1, cwz + 1, CONC)
    tx, tz = (x + int(jib * 0.7) * sign, z) if axis == "x" else (x, z + int(jib * 0.7) * sign)
    put(c, tx, g + h + 1, tz, IND)
    hook_y = None
    for y in range(g + h, g + 6, -1):
        if not is_air(c, tx, y - 1, tz):
            hook_y = y
            break
        put(c, tx, y, tz, S("minecraft:chain", axis="y"))
    return tx, tz


def _cask_yard(c, x1, z1, x2, z2, g, rng):
    """Armazenamento a seco: fileiras de cascos de concreto com tampa de aço, cerca dupla."""
    _pave(c, x1, z1, x2, z2, g, CONC_R, rng, 0.05, ("minecraft:gravel",))
    for x in range(x1 + 2, x2 - 1, 4):
        for z in range(z1 + 2, z2 - 1, 4):
            _vcyl(c, x, z, g + 1, g + 5, 1, CONC, inner=None)
            put(c, x, g + 6, z, IND)
            put(c, x, g + 3, z + 2, "minecraft:air") if False else None
    _perimeter(c, x1 - 1, z1 - 1, x2 + 1, z2 + 1, g, gaps={((x1 + x2) // 2, z2 + 1), ((x1 + x2) // 2 + 1, z2 + 1)})
    _gate(c, (x1 + x2) // 2, z2 + 1, g, "south")
    for x in range(x1 + 1, x2, 6):
        _decal(c, x, g + 2, z2 + 2, "south", "radioactive")


def build_nuclear_plant_b() -> StructureCanvas:
    """Usina de duas unidades à beira-rio, 128 x 104 (Era VI, só cenografia).

    História: na unidade 2 o hidrogênio acumulado explodiu após a perda de refrigeração e
    arrancou a cúpula; a unidade 1 recebeu SCRAM e foi abandonada intacta. Começaram a erguer
    um cofre de andaimes em volta da unidade 2 (grua parada com a carga no gancho), montaram
    tendas de descontaminação entre a contenção e a subestação e evacuaram em comboio pelo
    portão sul. Os cascos de combustível usado ficaram no pátio a seco; a caixa da recarga
    continua no anel da ponte polar da unidade 1."""
    rng = random.Random(120211)
    g = 2
    c = StructureCanvas(128, 62, 104)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.05), ("minecraft:podzol", 0.03), ("minecraft:gravel", 0.02)])
    # rio ao norte e muro de margem
    fill(c, 0, 0, 0, 127, 0, 6, "minecraft:gravel")
    fill(c, 0, 1, 0, 127, g, 6, WATER)
    fill(c, 0, 0, 7, 127, g, 7, CONC)
    fill(c, 0, g + 1, 7, 127, g + 1, 7, S("minecraft:andesite_wall"))
    # vias
    _road(c, 3, 80, 125, 84, g, "x", rng)
    _road(c, 22, 85, 26, 103, g, "z", rng)
    _road(c, 30, 52, 34, 79, g, "z", rng, center=False)
    _pave(c, 20, 25, 92, 54, g, CONC, rng, 0.07)
    # unidades, prédio do combustível
    u1, u2 = (34, 38), (78, 38)
    _containment(c, u1[0], u1[1], g, 11, 22, rng, deck=8, core_loot="p12_nuclear_core")
    _containment(c, u2[0], u2[1], g, 11, 22, rng, deck=8, breach=None)
    _blow_dome(c, u2[0], u2[1], g + 22, 11, 7, rng, g)
    _fuel_building(c, 47, 28, 64, 50, g, rng, loot_table="p12_nuclear_scenic")
    for xa, xb in ((44, 48), (63, 68)):
        _hcyl(c, "x", xa, xb, g + 3, 40, 1, CONC)
    # casa de bombas no rio, rack para a torre e a casa de máquinas
    _intake(c, 50, 60, 1, 6, g, rng) if False else None
    for x in range(48, 64, 3):
        fill(c, x, 1, 4, x, g + 1, 4, S("minecraft:iron_bars", waterlogged=True))
    ph, pz = _pump_house(c, 48, 9, 62, 20, g, rng, 6, loot_table="p12_nuclear_scenic")
    _pipe_rack(c, "x", 30, 100, 22, g, g + 6, width=3, pipes=[LPIPE, "pipe", LPIPE])
    fill(c, 61, g + 7, pz, 61, g + 7, 24, LPIPE)
    # torre única, grande
    _cooling_tower(c, 109, 36, g + 1, 50, 14, 8, 10, rng)
    fill(c, 100, g + 8, 25, 100, g + 8, 36, LPIPE)
    put(c, 100, g + 8, 24, LPIPE)
    fill(c, 101, g + 8, 36, 109, g + 8, 36, LPIPE)
    # casa de máquinas comum às duas unidades
    _turbine_hall(c, 20, 56, 72, 78, g, rng, h=16, lines=2, axis="x", door_at=("south", 46),
                  loot_tables=["p12_nuclear_workshop"])
    for (ux, uz), lz in ((u1, 62), (u2, 70)):
        for z in range(uz + 9, 58):
            for ddy, ddx in _circle(1):
                put(c, ux + ddx, g + 12 + ddy, z, IRON_SHEET)
        fill(c, ux, g + 13, 58, ux, g + 13, lz, LPIPE) if ux < 72 else None
    for z in range(50, 58):
        for ddy, ddx in _circle(1):
            put(c, 78 + ddx, g + 12 + ddy, z, IRON_SHEET) if z < 52 else None
    for x in (32, 36, 76, 80):
        fill(c, x, g + 1, 53, x, g + 10, 53, _girder())
    for x in range(72, 79):
        for ddy, ddz in _circle(1):
            put(c, x, g + 12 + ddy, 52 + ddz, IRON_SHEET)
    # transformadores e subestação ao sul da torre
    for k, z in enumerate((58, 64, 70)):
        _transformer(c, 76, z, g, "z", "gray")
        fill(c, 74, g + 6, z + 2, 76, g + 6, z + 2, IRON_SHEET)
    _pave(c, 90, 54, 124, 77, g, "minecraft:gravel", rng, 0.12, ("minecraft:coarse_dirt",))
    for bz in (58, 66, 74):
        for xg in (94, 108):
            for z in (bz - 3, bz + 3):
                fill(c, xg, g + 1, z, xg, g + 9, z, _girder())
            fill(c, xg, g + 10, bz - 3, xg, g + 10, bz + 3, _girder(False, "z"))
        for z in (bz - 2, bz, bz + 2):
            fill(c, 95, g + 9, z, 107, g + 9, z, S("minecraft:chain", axis="x"))
            fill(c, 101, g + 1, z, 101, g + 2, z, IND)
            put(c, 101, g + 3, z, S("minecraft:end_rod", facing="up"))
        _pylon(c, 120, bz, g, h=24, arm=5, axis="z")
    _perimeter(c, 89, 53, 125, 78, g, gaps={(89, z) for z in range(64, 68)})
    # diesel, cascos, controle, administração
    _diesel_building(c, 3, 44, 19, 60, g, rng, "east", loot_table="p12_nuclear_workshop")
    _cask_yard(c, 4, 11, 20, 36, g, rng)
    _control_building(c, 38, 86, 58, 100, g, rng, "p12_nuclear_control", loot_ground="p12_nuclear_hazmat", door_side="north")
    _admin_building(c, 62, 87, 86, 100, g, rng, "north", ["p12_nuclear_admin", "p12_nuclear_hazmat"])
    _checkpoint(c, 28, 92, g, rng, "west")
    _parking(c, 90, 88, 122, 100, g, rng, "x", cars=10)
    # comboio de evacuação parado na saída
    truck(c, 24, g, 95, "south", "green", rng, cargo="createdeco:green_shipping_container")
    _bus(c, 60, g, 82, "west", "white", rng)
    _bus(c, 100, g, 82, "west", "yellow", rng)
    truck(c, 84, g, 82, "west", "green", rng, cargo="createdeco:green_shipping_container")
    # cofre em obra, grua e descontaminação
    _sarcophagus(c, u2[0], u2[1], g, 11, 30, rng)
    _tower_crane(c, 64, 52, g, 34, 22, "x", 1, rng)
    for tx in (74, 82):
        _decon_tent(c, tx, 49, g, rng, "x", "yellow")
    loot(c, 88, g + 1, 52, "p12_nuclear_hazmat", barrel=True)
    for z in range(48, 55, 2):
        put(c, 89, g + 1, z, S("alexscaves:rusty_barrel", facing="up", open=False))
    for x, z in ((72, 47), (90, 47), (72, 55), (90, 55)):
        _floodmast(c, x, z, g, 6, "east" if x < 80 else "west")
    _barricade(c, [(x, 25) for x in range(66, 92)] + [(92, z) for z in range(25, 46)], g, rng)
    for x in range(68, 92, 6):
        _decal(c, x, g + 2, 24, "north", "radioactive")
    for _ in range(18):
        _hazmat_pile(c, rng.randint(70, 92), g + 1, rng.randint(46, 56), rng)
    # cerca perimetral
    gaps = {(x, 102) for x in range(22, 27)} | {(x, 8) for x in range(48, 63)}
    _perimeter(c, 1, 8, 126, 102, g, gaps=gaps)
    for x in range(10, 125, 14):
        if get(c, x, g + 2, 102) == FENCE:
            _decal(c, x, g + 2, 101, "north", "radioactive")
    for x in range(8, 124, 12):
        street_lamp(c, x, g, 85, lit=False)
    _green(c, 0, 8, c.sx - 1, c.sz - 1, g, rng, 0.32, trees=16, kinds=("birch", "oak", "dark_oak"))
    weather(c, rng, 0.45, roof_holes=False, glass_loss=0.35)
    weather(c, random.Random(78), 0.35, box=(20, g + 10, 56, 72, g + 20, 78), vegetation=False, cobwebs=False, glass_loss=0.1)
    return _done(c)


# =============================================================================
# 2. REFINARIA PETROQUÍMICA — componentes
# =============================================================================

def _column(c, x, z, g, r, h, rng, body="immersiveengineering:sheetmetal_colored_white", band=IRON_SHEET, plat_every=7,
            ladder_side="east", loot_table=None, pipe_to=None):
    """Coluna de destilação: saia de concreto, costado com anéis, plataformas circulares com
    guarda-corpo a cada `plat_every` camadas, escada de mão com acesso, tampo e respiro."""
    _vcyl(c, x, z, g + 1, g + 3, r, CONC, inner=AIR)
    _vcyl(c, x, z, g + 4, g + h, r, body, inner=AIR, band=band, band_every=6, band_off=2)
    _dome(c, x, z, g + h, r, max(1, r - 1), body, thick=1.5, clear=False)
    fill(c, x, g + h + r, z, x, g + h + r + 2, z, LPIPE)
    put(c, x, g + h + r + 3, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    lx, lz = x + VEC[ladder_side][0] * (r + 1), z + VEC[ladder_side][1] * (r + 1)
    top_plat = None
    plats = list(range(g + plat_every, g + h - 1, plat_every))
    for py in plats:
        cells = []
        for ddx, ddz in _circle(r + 1.6):
            d = math.sqrt(ddx * ddx + ddz * ddz)
            if r + 0.5 < d <= r + 1.6 and (x + ddx, z + ddz) != (lx, lz):
                cells.append((x + ddx, z + ddz))
        for px, pz in cells:
            put(c, px, py, pz, S(CATWALK))
        _rails_around(c, cells, py)
        top_plat = (py, cells)
    for y in range(g + 1, (plats[-1] if plats else g + 4) + 2):
        put(c, lx, y, lz, S("minecraft:ladder", facing=ladder_side, waterlogged=False))
        protect(c, (lx, y, lz))
    for py in plats:
        for k in (1, 2):
            if get(c, lx, py + k, lz) == RAIL_BLK:
                put(c, lx, py + k, lz, S("minecraft:ladder", facing=ladder_side, waterlogged=False))
    if loot_table and top_plat:
        py, cells = top_plat
        opp = (x - VEC[ladder_side][0] * (r + 1), z - VEC[ladder_side][1] * (r + 1))
        best = min(cells, key=lambda p: abs(p[0] - opp[0]) + abs(p[1] - opp[1]))
        loot(c, best[0], py + 1, best[1], loot_table, facing=ladder_side)
    if pipe_to:
        # bocais laterais descendo até o rack
        ty, tz_ = pipe_to
        sd = 1 if tz_ > z else -1
        for k, yy in enumerate((g + h - 4, g + h // 2)):
            px = x + (k * 2 - 1)
            fill(c, px, yy, z + sd * r, px, yy, z + sd * (r + 1), LPIPE)
            zz = z + sd * (r + 1)
            fill(c, px, ty, zz, px, yy, zz, LPIPE)
            fill(c, px, ty, min(zz, tz_), px, ty, max(zz, tz_), LPIPE)


def _heater(c, x1, z1, x2, z2, g, h, rng, stack_h=28):
    """Forno de processo: radiante de tijolo, zona de convecção em chapa, queimadores apagados, chaminé."""
    walls(c, x1, g + 1, z1, x2, g + h, z2, "minecraft:bricks")
    fill(c, x1 + 1, g + 1, z1 + 1, x2 - 1, g + h - 1, z2 - 1, AIR)
    fill(c, x1, g + h + 1, z1 + 1, x2, g + h + 4, z2 - 1, IRON_SHEET)
    for x in range(x1 + 1, x2, 2):
        for z in (z1, z2):
            put(c, x, g + 2, z, S("minecraft:iron_trapdoor", facing="north" if z == z1 else "south", half="bottom", open=True,
                                  powered=False, waterlogged=False))
        put(c, x, g + 1, (z1 + z2) // 2, S("minecraft:campfire", facing="north", lit=False))
    for z in range(z1 + 2, z2 - 1, 3):
        fill(c, x1 + 1, g + 2, z, x2 - 1, g + 2, z, LPIPE)
    mx, mz = (x1 + x2) // 2, (z1 + z2) // 2
    for y in range(g + h + 5, g + stack_h):
        put(c, mx, y, mz, S("tfmg:concrete_smokestack", top=False))
    put(c, mx, g + stack_h, mz, S("tfmg:concrete_smokestack", top=True))
    put(c, mx, g + stack_h - 6, mz + 1, RED_LAMP)
    for x in range(x1, x2 + 1, 3):
        _decal(c, x, g + 3, z2 + 1, "south", "fire") if is_air(c, x, g + 3, z2 + 1) else None


def _flare(c, x, z, g, h, rng):
    """Tocha (flare): tambor de selagem, riser treliçado com estais, ponta apagada e fuligem."""
    fill(c, x - 2, g, z - 2, x + 2, g, z + 2, CONC_R)
    _hcyl(c, "x", x - 6, x - 2, g + 2, z, 1, IRON_SHEET, cap=IND)
    fill(c, x, g + 1, z, x, g + h, z, LPIPE)
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        fill(c, x + dx, g + 1, z + dz, x + dx, g + h - 6, z + dz, S(FENCE))
        for y in range(g + 4, g + h - 6, 5):
            put(c, x + dx * 0, y, z + dz, S(FENCE))
            put(c, x + dx, y, z, S(FENCE))
    put(c, x, g + h + 1, z, S("tfmg:metal_smokestack", top=True))
    put(c, x, g + h + 2, z, S("minecraft:campfire", facing="north", lit=False))
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        put(c, x + dx, g + h, z + dz, "minecraft:black_concrete")
    for y in (g + h // 2, g + h - 6):
        put(c, x + 1, y, z, RED_LAMP)
    for y in range(g + 1, g + h - 5):
        put(c, x, y, z - 2, S("minecraft:ladder", facing="north", waterlogged=False)) if False else None
    _decal(c, x - 3, g + 1, z, "west", "fire")


def _oil_tank(c, x, z, g, r, h, rng, color="minecraft:white_concrete", burned=False, label="fire", ladder="south"):
    """Tanque de teto flutuante com escada externa; burned=True deixa o costado retorcido e fuligem."""
    if burned:
        for y in range(g + 1, g + h + 1):
            for ddx, ddz in _circle(r):
                d2 = ddx * ddx + ddz * ddz
                if d2 <= (r - 1) * (r - 1) + (r - 1) * 0.4:
                    put(c, x + ddx, y, z + ddz, AIR)
                    continue
                ang = math.atan2(ddz, ddx)
                top = g + h - int(4 + 3 * math.sin(ang * 2 + 1)) - rng.randint(0, 2)
                if y <= top:
                    put(c, x + ddx, y, z + ddz, "minecraft:black_concrete" if rng.random() < 0.45 else
                        rng.choice(["minecraft:gray_concrete", "factory_blocks:rust", "minecraft:blackstone"]))
        for ddx, ddz in _circle(r - 1):
            put(c, x + ddx, g, z + ddz, rng.choice(["minecraft:blackstone", "minecraft:coal_block", "minecraft:black_concrete"]))
            if rng.random() < 0.2:
                put(c, x + ddx, g + 1, z + ddz, slab("minecraft:blackstone_slab"))
        return
    _vcyl(c, x, z, g + 1, g + h, r, color, inner=AIR, band="minecraft:light_gray_concrete", band_every=4, band_off=3)
    for ddx, ddz in _circle(r - 1):
        put(c, x + ddx, g + h - 2, z + ddz, slab("immersiveengineering:slab_sheetmetal_iron", "bottom"))
    lx, lz = x + VEC[ladder][0] * (r + 1), z + VEC[ladder][1] * (r + 1)
    for y in range(g + 1, g + h + 1):
        put(c, lx, y, lz, S("minecraft:ladder", facing=ladder, waterlogged=False))
    _decal(c, x + VEC[CW[ladder]][0] * 2 + VEC[ladder][0] * (r + 1), g + 3, z + VEC[CW[ladder]][1] * 2 + VEC[ladder][1] * (r + 1),
           ladder, label)


def _bund(c, x1, z1, x2, z2, g, rng, gaps=()):
    """Dique de contenção: mureta de concreto, piso de cascalho e rampas de acesso."""
    _pave(c, x1, z1, x2, z2, g, "minecraft:gravel", rng, 0.15, ("minecraft:coarse_dirt", "minecraft:moss_block"))
    gaps = set(gaps)
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            if (x, z) not in gaps:
                put(c, x, g + 1, z, slab("immersiveengineering:slab_concrete", "bottom") if False else CONC)
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            if (x, z) not in gaps:
                put(c, x, g + 1, z, CONC)
    for x, z in gaps:
        put(c, x, g + 1, z, slab("immersiveengineering:slab_concrete", "bottom"))


def _tanker_truck(c, x, g, z, facing, color="white", rng=None):
    """Caminhão-tanque: cabine, tanque cilíndrico (r=1) e rodas."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    for L in range(-6, 3):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            wheel = L in (-5, -2, 1) and W != 0
            put(c, px, g + 1, pz, "minecraft:black_concrete" if wheel else "minecraft:gray_concrete")
            if L >= 1:
                put(c, px, g + 2, pz, "minecraft:tinted_glass" if L == 2 and W == 0 else f"minecraft:{color}_concrete")
                put(c, px, g + 3, pz, f"minecraft:{color}_concrete")
    axis = "x" if facing in ("east", "west") else "z"
    a1 = (x if axis == "x" else z) - 6 * (fdx + fdz)
    a2 = (x if axis == "x" else z) - 1 * (fdx + fdz)
    _hcyl(c, axis, a1, a2, g + 3, z if axis == "x" else x, 1, "immersiveengineering:sheetmetal_colored_light_gray",
          cap="minecraft:gray_concrete")


def _truck_rack(c, x1, z1, x2, z2, g, rng, lanes, axis="x", trucks=2):
    """Plataforma de carregamento rodoviário: cobertura sobre pilares, passarela central com
    braços de carga e caminhões-tanque nas baias."""
    fill(c, x1, g, z1, x2, g, z2, CONC)
    for x in range(x1, x2 + 1, 6):
        for z in (z1, z2):
            fill(c, x, g + 1, z, x, g + 7, z, _girder())
    fill(c, x1, g + 8, z1, x2, g + 8, z2, "immersiveengineering:sheetmetal_colored_light_gray")
    for z in range(z1, z2 + 1):
        put(c, x1, g + 8, z, "immersiveengineering:sheetmetal_colored_yellow")
        put(c, x2, g + 8, z, "immersiveengineering:sheetmetal_colored_yellow")
    placed = 0
    for i, lz in enumerate(lanes):
        _pave(c, x1, lz - 1, x2, lz + 1, g, ASPHALT, rng, 0.05)
        # ilha de carregamento ao lado da faixa
        iz = lz + 3
        if iz < z2:
            fill(c, x1 + 3, g + 1, iz, x2 - 3, g + 1, iz, CONC_R)
            for x in range(x1 + 6, x2 - 3, 6):
                fill(c, x, g + 2, iz, x, g + 6, iz, _fpipe("y"))
                fill(c, x, g + 6, iz - 1, x, g + 6, iz - 2, _fpipe("z"))
                put(c, x, g + 5, iz - 2, LPIPE)
                put(c, x, g + 2, iz - 1, S("create:red_valve_handle", facing="north", waterlogged=False)) if is_air(c, x, g + 2, iz - 1) else None
        if placed < trucks:
            _tanker_truck(c, (x1 + x2) // 2 + 3, g, lz, "east", rng.choice(["white", "orange", "red"]), rng)
            placed += 1
    _lights_grid(c, x1 + 1, z1 + 1, x2 - 1, z2 - 1, g + 7, HALL_LIGHT_OFF, 6)


def _sphere(c, x, z, g, r, rng, color="minecraft:white_concrete", ruptured=False):
    """Esfera de GLP (Horton) sobre pernas tubulares, escada inclinada até o topo."""
    cy = g + r + 5
    legs = 8
    for k in range(legs):
        a = k * 2 * math.pi / legs
        lx, lz = int(round(x + math.cos(a) * (r - 0.5))), int(round(z + math.sin(a) * (r - 0.5)))
        fill(c, lx, g + 1, lz, lx, cy, lz, S("immersiveengineering:steel_scaffolding_standard"))
    lim = r + 1
    for dx in range(-lim, lim + 1):
        for dy in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if r - 0.9 < d <= r + 0.4:
                    if ruptured:
                        ang = math.atan2(dz, dx)
                        if abs(ang - 0.6) < 0.9 and dy > -r * 0.3 + rng.random() * 2:
                            continue
                    st = color if abs(dy) != r // 2 else "minecraft:light_gray_concrete"
                    if ruptured and rng.random() < 0.35:
                        st = rng.choice(["minecraft:black_concrete", "minecraft:gray_concrete", "factory_blocks:rust"])
                    put(c, x + dx, cy + dy, z + dz, st)
    put(c, x, cy + r + 1, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    _decal(c, x, g + 2, z + r + 1, "south", "fire") if is_air(c, x, g + 2, z + r + 1) else None
    return cy


def _process_frame(c, x1, z1, x2, z2, g, levels, rng, fh=6):
    """Estrutura de processo: pórticos de aço, pisos de grade em níveis, escadas de passarela."""
    for x in range(x1, x2 + 1, 4):
        for z in range(z1, z2 + 1, 4):
            if x2 - 4 <= x <= x2 - 3 and z1 + 1 <= z <= z1 + fh:
                continue
            fill(c, x, g + 1, z, x, g + fh * levels, z, "immersiveengineering:steel_scaffolding_standard")
    tops = []
    for lv in range(1, levels + 1):
        y = g + fh * lv
        cells = [(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1)
                 if is_air(c, x, y, z) and not (x2 - 4 <= x <= x2 - 3 and z1 + 1 <= z <= z1 + fh)]
        for x, z in cells:
            put(c, x, y, z, S(CATWALK))
        _rails_around(c, cells, y)
        tops.append(y)
    # escadas de passarela entre níveis, sempre no mesmo canto (lance reto)
    for lv in range(levels):
        y0 = g + 1 + fh * lv
        sx = x2 - 4 + (lv % 2)
        sz0 = z1 + 1 if lv % 2 == 0 else z1 + fh
        f = "south" if lv % 2 == 0 else "north"
        _cat_stairs(c, sx, sz0, y0, y0 + fh - 1, f)
    return tops


EXTRA_LOOT.update({
    "p12_refinery_core": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("tfmg:steel_ingot", 18, 3, 8), ("tfmg:plastic_sheet", 14, 2, 6), ("tfmg:steel_mechanism", 6, 1, 2),
                   ("immersiveengineering:plate_steel", 14, 2, 6), ("tfmg:diesel_bucket", 8, 1, 1),
                   ("tfmg:gasoline_bucket", 6, 1, 1), ("create:precision_mechanism", 5, 1, 1), ("tfmg:screw", 14, 4, 12)]),
        _bonus([("ascension:ancient_telemetry_chip", 30), (None, 70)])]},
    "p12_refinery_lab": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:glass_bottle", 18, 2, 6), ("tfmg:sulfur_dust", 16, 3, 8), ("mekanism:dust_sulfur", 12, 2, 6),
                   ("minecraft:paper", 16, 3, 8), ("minecraft:book", 10, 1, 2), ("tfmg:plastic_sheet", 10, 1, 4),
                   ("immersiveengineering:dust_saltpeter", 10, 2, 6), ("minecraft:redstone", 12, 4, 10)])]},
    "p12_refinery_control": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("immersiveengineering:component_electronic", 14, 1, 3), ("immersiveengineering:electron_tube", 14, 2, 4),
                   ("tfmg:circuit_board", 10, 1, 2), ("tfmg:resistor", 12, 2, 5), ("tfmg:capacitor", 10, 1, 4),
                   ("minecraft:paper", 16, 3, 9), ("minecraft:redstone", 14, 4, 12), ("tfmg:copper_wire", 12, 3, 8)])]},
})


def _rack_access(c, x, z, y_plate, facing, g):
    """Escada de passarela do chão até a passarela de um rack (plataforma em y_plate)."""
    ex, ez = _cat_stairs(c, x, z, g + 1, y_plate, facing)
    put(c, ex, y_plate, ez, S(CATWALK))
    return ex, ez


def _lab_building(c, x1, z1, x2, z2, g, rng, floors, side, tables, kinds=("lab", "lab", "office", "storage", "bathroom")):
    st = LAB_CLEAN.with_(furniture_wood="birch")
    b = Building(c, x1, z1, x2, z2, g, floors, 4, st, rng)
    b.shell()
    b.windows(pattern="ribbon")
    mid = (b.wx1 + b.wx2) // 2
    b.entrance(side, mid, 2)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    core = b.stair_core(ix2 - 5, iz1 if side == "south" else iz2 - 1, "x") if floors > 1 else set()
    for i in range(floors):
        plan_corridor(c, ix1, iz1, ix2, iz2, b.fy(i) + 1, 3, "x", 2, 5, st.interior, st.door, rng,
                      list(kinds) if i == 0 else ["lab", "office", "archive", "lab"], skip=core, light=st.light,
                      wood="birch", loot_rooms=[tables[i % len(tables)]])
    _ensure_loot(c, ix1, b.g + 1, iz1, ix2, b.top - 1, iz2, tables[0])
    b.flat_roof(details=True)
    return b


def _ensure_loot(c, x1, y1, z1, x2, y2, z2, table):
    """Garante um baú na caixa: se o planejador de salas não achou vaga, usa um canto livre."""
    for (x, y, z), v in c.blocks.items():
        if x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2 and v[2] and "LootTable" in v[2]:
            return
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            if is_air(c, x, y1, z) and is_air(c, x, y1 + 1, z) and not is_air(c, x, y1 - 1, z) and (x, y1, z) not in protected(c):
                loot(c, x, y1, z, table, facing="south" if z == z1 else "north")
                return


def build_oil_refinery_a() -> StructureCanvas:
    """Refinaria de petróleo cru, 100 x 86.

    História: um raio acendeu o tanque 2; a brigada tentou conter o fogo com espuma (manchas
    brancas no dique, mangueiras estendidas, caminhão de bombeiros largado), o tanque colapsou e
    a unidade foi evacuada com a destilação ainda pressurizada. O melhor material ficou na
    plataforma do topo da coluna atmosférica."""
    rng = random.Random(120202)
    g = 2
    c = StructureCanvas(100, 52, 86)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.22), ("minecraft:gravel", 0.12)])
    _road(c, 2, 72, 97, 76, g, "x", rng)
    _road(c, 46, 77, 50, 85, g, "z", rng)
    _road(c, 2, 40, 97, 42, g, "x", rng, center=False)
    _road(c, 52, 4, 56, 39, g, "z", rng, center=False)
    _road(c, 92, 43, 96, 71, g, "z", rng, center=False)
    # unidade de destilação
    _pave(c, 6, 4, 50, 32, g, CONC, rng, 0.06)
    _column(c, 16, 16, g, 3, 34, rng, loot_table="p12_refinery_core", ladder_side="west", pipe_to=(g + 7, 34))
    _column(c, 27, 11, g, 2, 24, rng, ladder_side="east", pipe_to=(g + 7, 34))
    _column(c, 27, 22, g, 2, 20, rng, ladder_side="east", pipe_to=(g + 7, 34))
    _heater(c, 36, 8, 48, 18, g, 8, rng, stack_h=30)
    fill(c, 20, g + 12, 16, 35, g + 12, 16, LPIPE)
    fill(c, 30, g + 9, 11, 35, g + 9, 11, LPIPE)
    tops = _process_frame(c, 32, 21, 46, 31, g, 3, rng, fh=5)
    _vcyl(c, 39, 26, g + 1, g + 14, 1, "immersiveengineering:sheetmetal_colored_white", inner=None)
    loot(c, 33, tops[0] + 1, 22, "p12_oil_refinery", facing="south")
    for x in range(34, 46, 3):
        put(c, x, tops[1] + 1, 30, S("factory_blocks:fan", facing="north", on=False))
    # rack principal
    _pipe_rack(c, "x", 4, 96, 34, g, g + 6, width=4, pipes=[LPIPE, "pipe", LPIPE, "pipe"])
    _rack_access(c, 60, 39, g + 6, "east", g)
    _rack_access(c, 10, 39, g + 6, "east", g)
    # parque de tanques com dique
    _bund(c, 4, 44, 42, 68, g, rng, gaps=[(x, 68) for x in range(22, 25)])
    _oil_tank(c, 13, 51, g, 6, 9, rng)
    _oil_tank(c, 32, 51, g, 6, 9, rng, burned=True)
    _oil_tank(c, 13, 62, g, 4, 7, rng, color="minecraft:light_gray_concrete")
    _oil_tank(c, 31, 62, g, 4, 7, rng, color="minecraft:light_gray_concrete")
    for x in range(5, 42):
        for z in range(45, 68):
            if rng.random() < 0.18 and is_air(c, x, g + 1, z) and math.hypot(x - 32, z - 51) < 11:
                put(c, x, g + 1, z, "minecraft:white_carpet")
    for x in range(24, 30):
        put(c, x, g + 1, 70, "minecraft:gray_carpet")
    for z in range(58, 70):
        put(c, 24, g + 1, z, "minecraft:gray_carpet") if is_air(c, 24, g + 1, z) else None
    truck(c, 34, g, 70, "west", "red", rng, cargo="createdeco:red_shipping_container")
    # carregamento rodoviário e tocha
    _truck_rack(c, 58, 6, 86, 30, g, rng, lanes=[12, 22], trucks=2)
    fill(c, 58, g + 7, 33, 86, g + 7, 33, LPIPE) if False else None
    _flare(c, 93, 14, g, 40, rng)
    # controle, laboratório, estacionamento
    _control_building(c, 48, 44, 66, 58, g, rng, "p12_refinery_control", loot_ground="p12_oil_refinery")
    _lab_building(c, 70, 44, 88, 58, g, rng, 1, "south", ["p12_refinery_lab"])
    _parking(c, 52, 61, 88, 70, g, rng, "x", cars=7)
    # cerca, postes, vegetação
    _perimeter(c, 1, 1, 98, 84, g, gaps={(x, 84) for x in range(46, 51)})
    for x in range(8, 96, 12):
        street_lamp(c, x, g, 77, lit=False)
    for x in range(6, 96, 15):
        _decal(c, x, g + 2, 2, "south", "fire") if get(c, x, g + 2, 1) == FENCE else None
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.28, trees=8, kinds=("birch", "oak"))
    weather(c, rng, 0.45, roof_holes=True, glass_loss=0.35)
    return _done(c)


def _locomotive(c, x, g, z, facing="east", color="orange"):
    """Locomotiva diesel de manobra, 3 x 11, cabine elevada numa ponta."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    for L in range(-5, 6):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            put(c, px, g + 2, pz, IND if L in (-5, 5) else "minecraft:black_concrete")
            if L in (-4, -1, 2):
                put(c, px, g + 1, pz, "minecraft:black_concrete" if W else AIR)
            body = f"minecraft:{color}_concrete"
            if L >= 2:
                put(c, px, g + 3, pz, body)
                put(c, px, g + 4, pz, "minecraft:tinted_glass" if W == 0 or L == 3 else body)
                put(c, px, g + 5, pz, body)
            elif W == 0 or L > -5:
                put(c, px, g + 3, pz, body if W else "factory_blocks:vent")
                put(c, px, g + 4, pz, slab("minecraft:smooth_stone_slab") if W else "factory_blocks:exhaust")


def _rail_gantry(c, x1, x2, z_tracks, g, rng, cars, h=8):
    """Plataforma de carregamento ferroviário: pórtico coberto entre duas linhas, passarela
    elevada, braços de carga baixados nos vagões-tanque."""
    za, zb = z_tracks
    zm = (za + zb) // 2
    for x in range(x1, x2 + 1, 5):
        fill(c, x, g + 1, zm, x, g + h, zm, _girder())
        fill(c, x, g + h, za - 1, x, g + h, zb + 1, _girder(False, "z"))
    fill(c, x1, g + h + 1, za - 1, x2, g + h + 1, zb + 1, "immersiveengineering:sheetmetal_colored_gray")
    plat = [(x, z) for x in range(x1, x2 + 1) for z in range(zm - 1, zm + 2) if not (x - x1) % 5 == 0 or z != zm]
    for x, z in plat:
        if is_air(c, x, g + 5, z):
            put(c, x, g + 5, z, S(CATWALK))
    _rails_around(c, plat, g + 5)
    _cat_stairs(c, x1 - 6, zm, g + 1, g + 5, "east")
    for x in range(x1 - 1, x1):
        put(c, x, g + 5, zm, S(CATWALK))
    for i, (cx_, tz) in enumerate(cars):
        _tank_car(c, cx_, g, tz, "x", 9, rng.choice(["black", "gray", "white"]))
        if x1 <= cx_ + 4 <= x2:
            ax = cx_ + 4
            side = -1 if tz < zm else 1
            fill(c, ax, g + 6, zm + side * 2, ax, g + 6, tz - side * 0, _fpipe("z")) if False else None
            put(c, ax, g + 7, zm + side * 2, _fpipe("z"))
            put(c, ax, g + 7, tz, LPIPE)
            put(c, ax, g + 7, zm + side * 1, _fpipe("z"))
    _lights_grid(c, x1, za - 1, x2, zb + 1, g + h, HALL_LIGHT_OFF, 5)


def build_oil_refinery_b() -> StructureCanvas:
    """Terminal ferroviário e destilação a vácuo, 96 x 84.

    História: o carregamento foi interrompido com os braços ainda baixados nos vagões; um vagão
    vazou e a mancha escura escorreu pela brita até a valeta. A locomotiva de manobra ficou na
    linha. A melhor caixa ficou no teto do maior tanque, acessível só pela escada externa."""
    rng = random.Random(120212)
    g = 2
    c = StructureCanvas(96, 50, 84)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.2), ("minecraft:gravel", 0.1), ("minecraft:podzol", 0.03)])
    # linhas férreas atravessando o terreno
    _pave(c, 0, 56, 95, 68, g, "minecraft:gravel", rng, 0.1, ("minecraft:coarse_dirt", "minecraft:andesite"))
    for tz in (59, 65):
        _rails(c, 0, tz, 95, tz, g + 1, "x")
    _rail_gantry(c, 22, 72, (59, 65), g, rng, cars=[(16, 59), (27, 59), (38, 59), (52, 65), (63, 65), (74, 65)])
    _locomotive(c, 86, g, 59, "east", "orange")
    for x in range(30, 46):
        for z in range(60, 68):
            if rng.random() < 0.35 and is_air(c, x, g + 1, z) and abs(z - 62) + abs(x - 38) * 0.4 < 6:
                put(c, x, g + 1, z, "minecraft:black_carpet")
    # parque de tanques (2 fileiras) com dique
    _bund(c, 3, 4, 58, 40, g, rng, gaps=[(x, 40) for x in range(28, 31)])
    tanks = [(12, 13, 6, 10), (30, 13, 6, 12), (48, 13, 6, 10), (12, 31, 5, 8), (30, 31, 5, 8), (48, 31, 5, 8)]
    for i, (tx, tz, r, h) in enumerate(tanks):
        _oil_tank(c, tx, tz, g, r, h, rng, color="minecraft:white_concrete" if i < 3 else "minecraft:light_gray_concrete",
                  ladder="east" if i < 3 else "south")
    # teto do tanque principal: caixa ao lado do topo da escada
    loot(c, 37, g + 13, 13, "p12_refinery_core", facing="west") if False else None
    for ddx, ddz in _circle(5):
        put(c, 30 + ddx, g + 12, 13 + ddz, IRON_SHEET)
    loot(c, 33, g + 13, 13, "p12_refinery_core", facing="west")
    # destilação a vácuo + forno + tocha
    _pave(c, 62, 4, 92, 40, g, CONC, rng, 0.06)
    _column(c, 70, 14, g, 3, 28, rng, ladder_side="south", pipe_to=(g + 7, 44))
    _column(c, 80, 12, g, 2, 20, rng, ladder_side="east", pipe_to=(g + 7, 44))
    _heater(c, 74, 22, 88, 32, g, 7, rng, stack_h=26)
    _flare(c, 89, 46, g, 36, rng) if False else None
    _flare(c, 66, 34, g, 36, rng)
    # rack
    _pipe_rack(c, "x", 4, 92, 44, g, g + 6, width=3, pipes=[LPIPE, "pipe", LPIPE])
    _rack_access(c, 8, 48, g + 6, "east", g)
    for x in range(30, 72, 10):
        fill(c, x, g + 7, 47, x, g + 7, 56, _fpipe("z"))
    # escritório do terminal, laboratório e balança
    _control_building(c, 4, 70, 22, 82, g, rng, "p12_refinery_control", loot_ground="p12_oil_refinery", door_side="north")
    _lab_building(c, 26, 71, 42, 82, g, rng, 1, "north", ["p12_refinery_lab"], kinds=("lab", "office", "storage"))
    _road(c, 44, 70, 95, 74, g, "x", rng)
    fill(c, 58, g, 75, 68, g, 79, IND)
    ring(c, 58, g, 75, 68, 79, "factory_blocks:hazard")
    _tanker_truck(c, 64, g, 77, "east", "white", rng)
    _tanker_truck(c, 82, g, 72, "west", "orange", rng)
    _parking(c, 46, 76, 56, 82, g, rng, "z", cars=2)
    _perimeter(c, 1, 2, 94, 83, g, gaps={(95, z) for z in range(70, 75)} | {(x, y) for x in (1, 94) for y in range(56, 69)})
    for x in range(10, 94, 14):
        street_lamp(c, x, g, 69, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.3, trees=7, kinds=("birch", "spruce"))
    weather(c, rng, 0.45, roof_holes=True, glass_loss=0.3)
    return _done(c)


def build_oil_refinery_c() -> StructureCanvas:
    """Craqueamento catalítico e esferas de GLP, 92 x 88.

    História: a esfera 2 rompeu (BLEVE) durante a parada; os fragmentos riscaram o pátio,
    a fuligem cobriu a vizinha e os vidros do laboratório estouraram. A estrutura do
    craqueador ficou de pé: no último nível ainda está a caixa da equipe de inspeção."""
    rng = random.Random(120222)
    g = 2
    c = StructureCanvas(92, 54, 88)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.2), ("minecraft:gravel", 0.12)])
    # esferas
    _pave(c, 3, 3, 62, 30, g, CONC, rng, 0.06)
    for i, x in enumerate((13, 33, 53)):
        _sphere(c, x, 15, g, 7, rng, ruptured=(i == 1))
    for _ in range(90):
        a = rng.uniform(-0.4, 1.7)
        d = rng.uniform(9, 30)
        x, z = int(round(33 + math.cos(a) * d)), int(round(15 + math.sin(a) * d))
        if is_air(c, x, g + 1, z) and 0 <= x < c.sx and 0 <= z < c.sz:
            put(c, x, g + 1, z, rng.choice(["minecraft:white_concrete", slab("minecraft:smooth_stone_slab"),
                                             "minecraft:black_carpet", "minecraft:black_carpet"]))
        if 0 <= x < c.sx and 0 <= z < c.sz and get(c, x, g, z) in ("minecraft:grass_block", CONC):
            put(c, x, g, z, "minecraft:coarse_dirt" if rng.random() < 0.5 else "minecraft:blackstone")
    # craqueador (FCC): estrutura em 4 níveis, reator e regenerador
    _pave(c, 64, 3, 89, 32, g, CONC, rng, 0.05)
    tops = _process_frame(c, 66, 6, 80, 28, g, 4, rng, fh=5)
    _vcyl(c, 73, 12, g + 1, g + 28, 2, "immersiveengineering:sheetmetal_colored_white", inner=None, band=IRON_SHEET, band_every=5)
    _vcyl(c, 73, 22, g + 1, g + 18, 3, IRON_SHEET, inner=None, band="immersiveengineering:sheetmetal_colored_white", band_every=5)
    fill(c, 73, g + 19, 15, 73, g + 19, 19, LPIPE)
    fill(c, 73, g + 19, 19, 73, g + 21, 19, LPIPE)
    loot(c, 67, tops[-1] + 1, 27, "p12_refinery_core", facing="north")
    loot(c, 79, tops[0] + 1, 7, "p12_oil_refinery", facing="south")
    _column(c, 85, 10, g, 2, 30, rng, ladder_side="west", pipe_to=(g + 7, 36))
    _flare(c, 86, 46, g, 42, rng)
    # rack
    _pipe_rack(c, "x", 4, 88, 34, g, g + 6, width=3, pipes=[LPIPE, "pipe", LPIPE])
    _rack_access(c, 40, 38, g + 6, "east", g)
    # tanques pequenos
    _bund(c, 3, 40, 34, 54, g, rng, gaps=[(x, 54) for x in range(17, 20)])
    _oil_tank(c, 11, 47, g, 5, 8, rng)
    _oil_tank(c, 26, 47, g, 5, 8, rng, color="minecraft:light_gray_concrete")
    # laboratório grande, controle, baia de caminhões de GLP
    _lab_building(c, 4, 58, 32, 74, g, rng, 2, "south", ["p12_refinery_lab", "p12_oil_refinery"])
    _control_building(c, 38, 58, 56, 72, g, rng, "p12_refinery_control", loot_ground="p12_oil_refinery")
    _truck_rack(c, 60, 52, 82, 70, g, rng, lanes=[56, 64], trucks=2)
    _road(c, 2, 77, 89, 81, g, "x", rng)
    _road(c, 84, 38, 88, 76, g, "z", rng, center=False)
    _road(c, 36, 38, 40, 57, g, "z", rng, center=False)
    _parking(c, 36, 74, 56, 76, g, rng, "x", cars=0) if False else None
    _perimeter(c, 1, 1, 90, 86, g, gaps={(x, 86) for x in range(60, 65)})
    _road(c, 60, 82, 64, 87, g, "z", rng)
    for x in range(8, 90, 12):
        street_lamp(c, x, g, 82, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.28, trees=6, kinds=("birch", "oak"))
    weather(c, rng, 0.45, roof_holes=True, glass_loss=0.3)
    weather(c, random.Random(5), 0.3, box=(4, g, 58, 32, g + 12, 74), vegetation=False, cobwebs=False, glass_loss=0.7,
            roof_holes=False)
    return _done(c)


# =============================================================================
# 3. FÁBRICA DE AUTOMÓVEIS — componentes
# =============================================================================

EXTRA_LOOT.update({
    "p12_auto_office": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:paper", 20, 4, 12), ("minecraft:book", 12, 1, 3), ("minecraft:emerald", 8, 1, 3),
                   ("minecraft:map", 8, 1, 1), ("create:clipboard", 10, 1, 2), ("minecraft:cookie", 12, 3, 8),
                   ("minecraft:gold_ingot", 6, 1, 3)])]},
    "p12_auto_core": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("create:precision_mechanism", 8, 1, 2), ("create:brass_ingot", 16, 4, 10), ("create:electron_tube", 12, 2, 5),
                   ("create:sturdy_sheet", 10, 2, 4), ("tfmg:steel_mechanism", 6, 1, 2), ("tfmg:screw", 14, 6, 16),
                   ("immersiveengineering:component_steel", 12, 1, 3), ("create:wrench", 4, 1, 1)]),
        _bonus([("ascension:ancient_telemetry_chip", 25), (None, 75)])]},
})


def _car_stage(c, x, g, z, facing, stage, color, rng):
    """Carroceria numa estação da linha: 0 chassi, 1 carroceria crua, 2 pintada sem rodas/vidros, 3 pronta."""
    if stage >= 3:
        car(c, x, g, z, facing, color, rng, wrecked=False)
        return
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    body = "minecraft:light_gray_concrete" if stage == 1 else f"minecraft:{color}_concrete"
    for L in range(-2, 3):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            if stage == 0:
                put(c, px, g + 1, pz, "minecraft:iron_bars" if W == 0 or abs(L) == 2 else slab("minecraft:smooth_stone_slab"))
                if abs(L) == 2 and W != 0:
                    put(c, px, g + 1, pz, IND)
                continue
            wheel = abs(L) == 2 and W != 0
            put(c, px, g + 1, pz, AIR if wheel else body)
            if -1 <= L <= 1:
                put(c, px, g + 2, pz, body if (W != 0 and L == 0) else AIR)
            for LL in (-1, 0, 1):
                put(c, x + fdx * LL + rdx * W, g + 3, z + fdz * LL + rdz * W, body if stage == 2 else
                    ("minecraft:iron_bars" if W else body))
    if stage == 0:
        put(c, x, g + 2, z, "factory_blocks:gears")


def _robot(c, x, g, z, facing, color="orange"):
    """Robô de solda cenográfico: base, coluna, cotovelo e pinça apontando para a linha."""
    dx, dz = VEC[facing]
    put(c, x, g + 1, z, "factory_blocks:metalbox")
    put(c, x, g + 2, z, IND)
    put(c, x, g + 3, z, f"immersiveengineering:sheetmetal_colored_{color}")
    put(c, x + dx, g + 4, z + dz, f"immersiveengineering:sheetmetal_colored_{color}")
    put(c, x + 2 * dx, g + 4, z + 2 * dz, S("minecraft:lightning_rod", facing="down", powered=False, waterlogged=False))
    ring_ = [(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
    for px, pz in ring_:
        if (px, pz) != (x + dx, z + dz) and is_air(c, px, g + 1, pz) and get(c, px, g, pz) != "factory_blocks:hazard":
            put(c, px, g, pz, "factory_blocks:hazard")


def _press(c, x, z, g, h=9, axis="x"):
    """Prensa de estampagem cenográfica: colunas, coroa, martelo, mesa e matriz."""
    L, W = (5, 4) if axis == "x" else (4, 5)
    fill(c, x, g, z, x + L - 1, g, z + W - 1, CONC_R)
    for px, pz in ((x, z), (x + L - 1, z), (x, z + W - 1), (x + L - 1, z + W - 1)):
        fill(c, px, g + 1, pz, px, g + h - 2, pz, IND)
    fill(c, x, g + h - 1, z, x + L - 1, g + h, z + W - 1, "immersiveengineering:sheetmetal_colored_blue")
    fill(c, x + 1, g + 1, z + 1, x + L - 2, g + 1, z + W - 2, "factory_blocks:large_plating")
    fill(c, x + 1, g + 4, z + 1, x + L - 2, g + 5, z + W - 2, "tfmg:heavy_machinery_casing")
    fill(c, x + 1, g + 6, z + 1, x + L - 2, g + h - 2, z + W - 2, "factory_blocks:gears")
    put(c, x + 1, g + h + 1, z + 1, S("factory_blocks:fan", facing="north", on=False))
    put(c, x + L - 2, g + h + 1, z + W - 2, "factory_blocks:exhaust")
    _decal(c, x - 1, g + 2, z + 1, "west", "warning") if is_air(c, x - 1, g + 2, z + 1) else None


def _coil(c, x, g, z, axis="z"):
    _hcyl(c, axis, z if axis == "z" else x, (z if axis == "z" else x) + 1, g + 2, x if axis == "z" else z, 1, IND,
          cap="minecraft:iron_block")


def _sawtooth(c, b: Building, pitch=6, block="minecraft:polished_deepslate_stairs"):
    """Troca o forro plano por telhado em dente de serra (vidro vertical voltado ao norte)."""
    t = b.top
    for z in range(b.wz1 + 1, b.wz2):
        k = (z - b.wz1 - 1) % pitch
        lvl = t + k // 2
        for x in range(b.wx1 + 1, b.wx2):
            put(c, x, t, z, AIR)
            put(c, x, lvl, z, stair(block, "south") if k < pitch - 1 else S("minecraft:smooth_stone_slab", type="double", waterlogged=False))
            if k == 0 and z > b.wz1 + 1:
                for y in range(t + 1, t + (pitch - 1) // 2 + 2):
                    put(c, x, y, z - 1 if False else z, AIR) if False else None
        if k == 0 and z > b.wz1 + 1:
            for x in range(b.wx1 + 1, b.wx2):
                for y in range(t, t + (pitch - 1) // 2 + 1):
                    put(c, x, y, z, "minecraft:glass" if x % 4 else STEEL)
                put(c, x, t + (pitch - 1) // 2 + 1, z, stair(block, "south"))
    # empenas
    for z in range(b.wz1, b.wz2 + 1):
        k = (z - b.wz1 - 1) % pitch
        for x in (b.wx1, b.wx2):
            fill(c, x, t, z, x, t + max(0, k // 2), z, b.style.wall)


def _container_stack(c, x, g, z, axis, color, levels=2, L=6):
    for lv in range(levels):
        for k in range(L):
            for w in range(2):
                px, pz = (x + k, z + w) if axis == "x" else (x + w, z + k)
                for dy in range(2):
                    put(c, px, g + 1 + lv * 2 + dy, pz, S(f"createdeco:{color}_shipping_container", axis=axis, large=False))


def _pallet_racks(c, x1, z1, x2, z2, g, rng, levels=3, axis="x"):
    """Porta-paletes de aço com caixas, barris e bobinas."""
    for z in range(z1, z2 + 1, 4):
        for x in range(x1, x2 + 1):
            for lv in range(levels):
                y = g + 1 + lv * 3
                if (x - x1) % 4 == 0:
                    fill(c, x, y, z, x, y + 2, z, S("immersiveengineering:steel_scaffolding_standard"))
                    fill(c, x, y, z + 1, x, y + 2, z + 1, S("immersiveengineering:steel_scaffolding_standard"))
                else:
                    if lv > 0:
                        put(c, x, y - 1, z, slab("immersiveengineering:slab_steel_scaffolding_grate_top", "top"))
                        put(c, x, y - 1, z + 1, slab("immersiveengineering:slab_steel_scaffolding_grate_top", "top"))
                    if rng.random() < 0.7:
                        crate_stack(c, x, y, z, rng, 1)
                    if rng.random() < 0.6:
                        crate_stack(c, x, y, z + 1, rng, 2)


def _test_track(c, x1, z1, x2, z2, g, rng, w=4):
    """Pista de testes oval: asfalto, zebras vermelho/branco, gramado interno."""
    R = (z2 - z1) // 2
    cz = (z1 + z2) / 2
    ca, cb = x1 + R, x2 - R
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if ca <= x <= cb:
                d = abs(z - cz)
            else:
                ex = ca if x < ca else cb
                d = math.hypot(x - ex, z - cz)
            if R - w <= d <= R:
                edge = d > R - 0.8 or d < R - w + 0.8
                put(c, x, g, z, ("minecraft:red_concrete" if (x + z) % 2 else "minecraft:white_concrete") if edge else ASPHALT)
            elif d < R - w and rng.random() < 0.02:
                put(c, x, g, z, "minecraft:coarse_dirt")
    return ca, cb, cz, R


def build_automotive_factory_a() -> StructureCanvas:
    """Montadora de automóveis, 104 x 86.

    História: a montadora fechou num único dia (falência): a linha parou com um carro em cada
    estação, faixas de greve ficaram na fachada, o portão foi acorrentado e os carros prontos
    continuam na pista de testes. A caixa de peças finas ficou no mezanino da cabine de pintura."""
    rng = random.Random(120203)
    g = 2
    c = StructureCanvas(104, 40, 86)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.06), ("minecraft:podzol", 0.02)])
    _pave(c, 2, 2, 101, 46, g, CONC, rng, 0.05)
    # galpão principal (prensas, carroceria, pintura, montagem final)
    st = STEEL_SHED.with_(roof="minecraft:polished_deepslate")
    b = Building(c, 4, 4, 74, 44, g, 1, 12, st, rng, bay=6)
    b.shell()
    _high_windows(b, g + 7, 3, ("south", "east", "west"), every=1)
    _sawtooth(c, b, 6)
    b.entrance("south", 14, 2)
    b.entrance("south", 62, 2)
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    # prensas e bobinas
    for k, px in enumerate((7, 14)):
        _press(c, px, 10, g, 9)
        _press(c, px, 28, g, 9) if k == 0 else None
    for z in range(32, 41, 3):
        _coil(c, 15, g, z, "x")
        _coil(c, 18, g, z, "x")
    _partition(c, 22, g + 1, iz1, 22, g + 4, iz2 - 6, "minecraft:light_gray_concrete")
    # linha: trilho no chão, transportador aéreo, estações
    lz = 24
    fill(c, 23, g, lz - 1, ix2, g, lz + 1, "minecraft:black_concrete")
    for x in range(23, ix2 + 1):
        for zz in (lz - 2, lz + 2):
            put(c, x, g, zz, "factory_blocks:hazard" if x % 2 else "minecraft:yellow_concrete")
    fill(c, 23, g + 8, lz, ix2, g + 8, lz, IND)
    for x in range(26, 40, 6):
        fill(c, x, g + 4, lz, x, g + 7, lz, S("minecraft:chain", axis="y"))
    stations = [(26, 0), (33, 1), (39, 1), (58, 2), (64, 2), (70, 3)]
    colors = ["red", "blue", "white", "black", "green", "yellow"]
    for i, (sx_, stg) in enumerate(stations):
        _car_stage(c, sx_, g, lz, "east", stg, colors[i], rng)
    for x in (28, 36):
        _robot(c, x, g, lz - 4, "south")
        _robot(c, x + 2, g, lz + 4, "north")
    # cabine de pintura com mezanino técnico
    walls(c, 43, g + 1, 18, 54, g + 6, 30, "minecraft:white_concrete")
    for x in range(44, 54, 2):
        put(c, x, g + 3, 18, "minecraft:white_stained_glass")
        put(c, x, g + 3, 30, "minecraft:white_stained_glass")
    for z in (lz - 1, lz, lz + 1):
        for y in range(g + 1, g + 4):
            put(c, 43, y, z, AIR)
            put(c, 54, y, z, AIR)
    fill(c, 44, g + 6, 19, 53, g + 6, 29, "factory_blocks:grate")
    _car_stage(c, 48, g, lz, "east", 2, "red", rng)
    for x in (45, 51):
        put(c, x, g + 5, 20, S("factory_blocks:fan", facing="south", on=False))
        put(c, x, g + 5, 28, S("factory_blocks:fan", facing="north", on=False))
    for x in range(44, 54):
        for z in range(19, 30):
            if rng.random() < 0.08 and is_air(c, x, g + 1, z):
                put(c, x, g + 1, z, rng.choice(["minecraft:red_carpet", "minecraft:blue_carpet"]))
    _catwalk(c, 43, 31, 54, 32, g + 6)
    _cat_stairs(c, 56, 32, g + 1, g + 6, "west") if False else None
    _stair_run(c, 60, 31, g + 1, g + 6, "west", "minecraft:polished_andesite_stairs", 2, support=STEEL)
    put(c, 55, g + 6, 31, S(CATWALK))
    put(c, 55, g + 6, 32, S(CATWALK))
    loot(c, 44, g + 7, 32, "p12_auto_core", facing="south")
    # montagem final: bancadas, carrinhos de peças, rodas empilhadas
    for x in range(57, ix2, 4):
        for zz in (lz - 5, lz + 5):
            put(c, x, g + 1, zz, S("refurbished_furniture:workbench", facing="south" if zz < lz else "north", powered=False))
            put(c, x + 1, g + 1, zz, "minecraft:black_concrete" if x % 8 else S("minecraft:barrel", facing="up", open=False))
    loot(c, 66, g + 1, lz + 6, "p12_auto_factory", facing="north")
    _lights_grid(c, ix1, iz1, ix2, iz2, g + 11, HALL_LIGHT, 6, rng, HALL_LIGHT_OFF, 0.6)
    for x in (10, 30, 50, 66):
        put(c, x, g + 9, b.z2, S("minecraft:red_wall_banner", facing="south"))
        put(c, x, g + 8, b.z2, S("minecraft:white_wall_banner", facing="south"))
    # armazém com contêineres e docas
    wb = Building(c, 78, 4, 100, 44, g, 1, 9, STEEL_SHED.with_(accent="immersiveengineering:sheetmetal_colored_orange"), rng)
    wb.shell()
    _high_windows(wb, g + 6, 2, ("east", "west", "north"), every=2)
    wb.entrance("south", 89, 2)
    _roller_door(c, [(78 + 1, z) for z in range(20, 26)], g + 1, g + 6, open_rows=4)
    for z in range(20, 26):
        put(c, 78, g + 1, z, AIR)
        put(c, 78, g + 2, z, AIR)
    _container_stack(c, 82, g, 8, "x", "blue", 2)
    _container_stack(c, 82, g, 12, "x", "red", 1)
    _container_stack(c, 90, g, 8, "x", "green", 2)
    _pallet_racks(c, 81, 30, 98, 38, g, rng, 2)
    loot(c, 97, g + 1, 22, "p12_auto_factory", facing="west")
    _lights_grid(c, 80, 6, 98, 42, g + 8, HALL_LIGHT_OFF, 6)
    wb.flat_roof(details=True)
    truck(c, 74 - 0, g, 64, "east", "white", rng) if False else None
    # escritórios e refeitório
    ob = Building(c, 4, 50, 30, 64, g, 2, 4, PLANT_OFFICE, rng)
    ob.shell()
    ob.windows(pattern="ribbon")
    ob.entrance("north", 17, 2)
    core = ob.stair_core(ob.wx2 - 7, ob.wz2 - 2, "x")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, g + 1, 3, "x", 2, 5, PLANT_OFFICE.interior, PLANT_OFFICE.door,
                  rng, ["lobby", "cafe", "locker", "bathroom"], skip=core, light=PLANT_OFFICE.light, wood="spruce")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, ob.fy(1) + 1, 3, "x", 2, 5, PLANT_OFFICE.interior,
                  PLANT_OFFICE.door, rng, ["office", "office", "archive", "office"], skip=core, light=PLANT_OFFICE.light,
                  wood="spruce", loot_rooms=["p12_auto_office"])
    _ensure_loot(c, ob.wx1 + 1, ob.fy(1) + 1, ob.wz1 + 1, ob.wx2 - 1, ob.fy(1) + 2, ob.wz2 - 1, "p12_auto_office")
    ob.flat_roof()
    # pista de testes com carros prontos
    _pave(c, 34, 48, 101, 83, g, "minecraft:grass_block")
    ca, cb, czz, R = _test_track(c, 36, 50, 100, 82, g, rng)
    for k, x in enumerate(range(int(ca) + 4, int(cb) - 2, 9)):
        car(c, x, g, int(czz - R + 2), "east", colors[k % 6], rng, wrecked=k % 2 == 1)
    for k, x in enumerate(range(int(ca) + 2, int(cb), 6)):
        car(c, x, g, int(czz) - 2 + (k % 2) * 4, "north", colors[(k + 2) % 6], rng, wrecked=True)
    for x in range(int(ca), int(cb), 3):
        put(c, x, g + 1, int(czz + R + 2), S("minecraft:spruce_fence")) if 0 <= int(czz + R + 2) < c.sz else None
    # estacionamento, portaria
    _parking(c, 4, 68, 30, 82, g, rng, "x", cars=6)
    _road(c, 31, 46, 35, 85, g, "z", rng)
    _perimeter(c, 1, 1, 102, 84, g, gaps={(x, 84) for x in range(31, 36)})
    for x in range(31, 36):
        put(c, x, g + 1, 84, S("minecraft:chain", axis="x"))
    put(c, 30, g + 1, 84, S(GATE, facing="south", in_wall=False, open=False))
    for x in range(8, 100, 12):
        street_lamp(c, x, g, 47, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.35, trees=10, kinds=("birch", "oak"))
    weather(c, rng, 0.45, roof_holes=True, glass_loss=0.4)
    return _done(c)


def _parking_deck(c, x1, z1, x2, z2, g, rng, levels=2, fh=4, colors=("red", "blue", "white", "gray", "black", "green")):
    """Edifício-garagem aberto: lajes de concreto sobre pilares, rampa reta, carros novos estacionados."""
    for lv in range(1, levels + 1):
        y = g + lv * fh
        fill(c, x1, y, z1, x2, y, z2, CONC)
        for x in range(x1, x2 + 1):
            for z in (z1, z2):
                put(c, x, y + 1, z, S("minecraft:andesite_wall"))
        for z in range(z1, z2 + 1):
            for x in (x1, x2):
                put(c, x, y + 1, z, S("minecraft:andesite_wall"))
    for x in range(x1, x2 + 1, 6):
        for z in range(z1, z2 + 1, 6):
            fill(c, x, g + 1, z, x, g + levels * fh - 1, z, "immersiveengineering:concrete_pillar")
    # rampa ao longo de z na borda oeste (2 de largura) entre cada nível
    rx = x1 + 1
    for lv in range(levels):
        y0 = g + lv * fh
        zs = z1 + 2
        for k in range(fh):
            for w in (0, 1):
                fill(c, rx + w, y0 + 1 + k, zs + k * 2, rx + w, y0 + 1 + k, zs + k * 2 + 1, slab("minecraft:smooth_stone_slab", "top")
                     if False else S("minecraft:smooth_stone_slab", type="double", waterlogged=False))
                put(c, rx + w, y0 + 1 + k, zs + k * 2, stair("minecraft:smooth_stone_stairs" if False else "minecraft:polished_andesite_stairs", "south"))
                for yy in range(y0 + 2 + k, y0 + 5 + k):
                    put(c, rx + w, yy, zs + k * 2, AIR)
                    put(c, rx + w, yy, zs + k * 2 + 1, AIR)
                protect(c, (rx + w, y0 + 1 + k, zs + k * 2))
        for z in range(zs, zs + fh * 2):
            for w in (0, 1):
                if get(c, rx + w, y0 + fh, z) == CONC:
                    put(c, rx + w, y0 + fh, z, AIR)
    for lv in range(levels + 1):
        y = g + lv * fh
        for x in range(x1 + 5, x2 - 2, 4):
            for zz in (z1 + 3, z2 - 3):
                if rng.random() < 0.75:
                    car(c, x, y, zz, "north" if zz < (z1 + z2) // 2 else "south", rng.choice(colors), rng, wrecked=lv == 0)


def build_automotive_factory_b() -> StructureCanvas:
    """Fábrica de caminhões e ônibus com expedição ferroviária, 96 x 92.

    História: um temporal derrubou parte do telhado do armazém; a água empoçou entre as
    gaiolas de peças e o mato tomou o pátio. A linha de caminhões ficou com cabines penduradas
    e os carros novos presos no edifício-garagem, à espera de vagões que não vieram. A melhor
    caixa está no último piso da garagem."""
    rng = random.Random(120213)
    g = 2
    c = StructureCanvas(96, 36, 92)
    _ground(c, g, rng=rng, mix=[("minecraft:coarse_dirt", 0.08), ("minecraft:podzol", 0.03), ("minecraft:moss_block", 0.03)])
    _pave(c, 2, 2, 48, 88, g, CONC, rng, 0.06)
    # galpão longo ao longo de z, telhado em arco baixo
    st = BRICK_WORKS.with_(roof="immersiveengineering:sheetmetal_colored_gray")
    b = Building(c, 4, 4, 44, 86, g, 1, 11, st, rng, bay=5)
    b.shell()
    _high_windows(b, g + 6, 3, ("east", "west"))
    b.entrance("east", 20, 2)
    b.entrance("east", 70, 2)
    b.entrance("south", 24, 2)
    t = b.top
    for x in range(b.wx1, b.wx2 + 1):
        dx = abs(x - (b.wx1 + b.wx2) / 2)
        rise = int(4 - (dx / ((b.wx2 - b.wx1) / 2)) ** 2 * 4)
        for z in range(b.wz1, b.wz2 + 1):
            for y in range(t, t + rise):
                put(c, x, y, z, AIR)
            put(c, x, t + rise, z, "immersiveengineering:sheetmetal_colored_gray" if (z % 7) else "minecraft:glass")
        for z in (b.wz1, b.wz2):
            fill(c, x, t, z, x, t + rise, z, "minecraft:bricks")
    ix1, iz1, ix2, iz2 = b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1
    lx = 24
    # prensas (norte), carroceria, pintura, montagem de caminhões (sul)
    for px in (8, 33):
        _press(c, px, 8, g, 9, "z")
    for x in range(14, 30, 3):
        _coil(c, x, g, 10, "z")
    fill(c, lx - 1, g, 18, lx + 1, g, iz2, "minecraft:black_concrete")
    for z in range(18, iz2 + 1):
        put(c, lx - 2, g, z, "factory_blocks:hazard" if z % 2 else "minecraft:yellow_concrete")
        put(c, lx + 2, g, z, "factory_blocks:hazard" if z % 2 else "minecraft:yellow_concrete")
    fill(c, lx, g + 8, 18, lx, g + 8, iz2, IND)
    for z in (22, 30):
        _robot(c, lx - 4, g, z, "east")
        _robot(c, lx + 4, g, z + 2, "west")
    _car_stage(c, lx, g, 24, "south", 0, "gray", rng)
    _car_stage(c, lx, g, 32, "south", 1, "gray", rng)
    walls(c, 16, g + 1, 38, 32, g + 6, 48, "minecraft:white_concrete")
    for z in (38, 48):
        for x in (lx - 1, lx, lx + 1):
            fill(c, x, g + 1, z, x, g + 3, z, AIR)
    _bus(c, lx, g, 43, "south", "white", rng)
    for z in range(54, 84, 10):
        _bus(c, lx, g, z, "south", rng.choice(["yellow", "red", "blue"]), rng) if z < 64 else \
            truck(c, lx, g, z, "south", rng.choice(["red", "blue", "orange"]), rng, cargo="createdeco:gray_shipping_container")
    for z in range(54, 84, 5):
        fill(c, lx + 6, g + 1, z, lx + 6, g + 1, z + 1, S("refurbished_furniture:workbench", facing="west", powered=False))
        put(c, lx - 6, g + 1, z, S("minecraft:barrel", facing="up", open=False))
    fill(c, lx, g + 6, 66, lx, g + 7, 66, S("minecraft:chain", axis="y"))
    fill(c, lx - 1, g + 4, 65, lx + 1, g + 5, 67, "minecraft:red_concrete")
    loot(c, ix1, g + 1, 60, "p12_auto_factory", facing="east")
    _lights_grid(c, ix1, iz1, ix2, iz2, g + 10, HALL_LIGHT, 6, rng, HALL_LIGHT_OFF, 0.6)
    # armazém com teto desabado e alagado
    wb = Building(c, 50, 4, 92, 30, g, 1, 9, STEEL_SHED, rng)
    wb.shell()
    _high_windows(wb, g + 6, 2, ("north", "east"), every=2)
    wb.entrance("west", 17, 2)
    wb.entrance("south", 70, 2)
    _container_stack(c, 54, g, 8, "x", "orange", 2)
    _container_stack(c, 64, g, 8, "x", "white", 1)
    _pallet_racks(c, 54, 16, 88, 26, g, rng, 2)
    wb.flat_roof(details=False)
    for x in range(72, 92):
        for z in range(5, 30):
            if math.hypot(x - 82, z - 16) < 8 + rng.random() * 2:
                put(c, x, wb.top, z, AIR)
                if is_air(c, x, g + 1, z) and rng.random() < 0.5:
                    put(c, x, g + 1, z, rng.choice([slab("immersiveengineering:slab_sheetmetal_colored_light_gray"),
                                                     "minecraft:moss_carpet", slab("minecraft:cobblestone_slab")]))
                if get(c, x, g, z) == CONC and rng.random() < 0.4:
                    put(c, x, g, z, WATER)
    loot(c, 89, g + 1, 6, "p12_auto_factory", facing="west")
    # expedição ferroviária com vagões porta-carros
    _pave(c, 48, 32, 95, 38, g, "minecraft:gravel", rng, 0.1)
    _rails(c, 48, 35, 95, 35, g + 1, "x")
    for k, x0 in enumerate((52, 64, 76)):
        fill(c, x0, g + 2, 34, x0 + 9, g + 2, 36, IND)
        fill(c, x0, g + 3, 34, x0, g + 6, 34, S(FENCE))
        fill(c, x0 + 9, g + 3, 36, x0 + 9, g + 6, 36, S(FENCE))
        fill(c, x0, g + 5, 34, x0 + 9, g + 5, 36, slab("minecraft:smooth_stone_slab", "top"))
        if k < 2:
            car(c, x0 + 3, g + 1, 35, "east", rng.choice(["red", "white"]), rng, wrecked=False)
    # edifício-garagem com carros novos
    _parking_deck(c, 52, 42, 92, 68, g, rng, levels=2)
    loot(c, 90, g + 9, 44, "p12_auto_core", facing="south")
    # escritórios
    ob = Building(c, 52, 72, 80, 88, g, 2, 4, PLANT_OFFICE.with_(wall="minecraft:light_gray_concrete"), rng)
    ob.shell()
    ob.windows(pattern="bay")
    ob.entrance("west", 80, 2)
    core = ob.stair_core(ob.wx1 + 1, ob.wz1 + 1, "x")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, g + 1, 3, "x", 2, 5, "minecraft:white_concrete",
                  PLANT_OFFICE.door, rng, ["lobby", "cafe", "locker", "bathroom"], skip=core, light=PLANT_OFFICE.light)
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, ob.fy(1) + 1, 3, "x", 2, 5, "minecraft:white_concrete",
                  PLANT_OFFICE.door, rng, ["office", "archive", "office", "office"], skip=core, light=PLANT_OFFICE.light,
                  loot_rooms=["p12_auto_office"])
    _ensure_loot(c, ob.wx1 + 1, ob.fy(1) + 1, ob.wz1 + 1, ob.wx2 - 1, ob.fy(1) + 2, ob.wz2 - 1, "p12_auto_office")
    ob.flat_roof()
    _road(c, 46, 40, 50, 91, g, "z", rng)
    _road(c, 82, 70, 94, 74, g, "x", rng, center=False)
    _perimeter(c, 1, 1, 94, 90, g, gaps={(x, 90) for x in range(46, 51)} | {(x, y) for x in (1, 94) for y in range(33, 38)})
    for z in range(10, 90, 12):
        street_lamp(c, 51, g, z, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.42, trees=12, kinds=("birch", "oak", "spruce"))
    weather(c, rng, 0.55, roof_holes=True, glass_loss=0.45)
    return _done(c)


# =============================================================================
# 4. MINA PROFUNDA — componentes
# =============================================================================
# A mina vai enterrada com terrain_adaptation "none": o modelo traz o próprio envelope de
# rocha (toda célula abaixo do chão é escrita) e as galerias são escavadas nele. Um "beard"
# ancorado na base da caixa, 30+ blocos abaixo da superfície, escavaria um anel de vazio em
# volta do nível mais fundo; "bury" enterraria o castelete.

DEEPSLATE = S("minecraft:deepslate", axis="y")
POST_T = S("minecraft:stripped_spruce_log", axis="y")
ROCK_NAMES = {"minecraft:stone", "minecraft:deepslate", "minecraft:tuff", "minecraft:andesite", "minecraft:granite",
              "minecraft:diorite", "minecraft:calcite", "minecraft:smooth_basalt"}
ORES_UPPER = ["minecraft:coal_ore", "minecraft:coal_ore", "minecraft:iron_ore", "minecraft:copper_ore"]
ORES_MID = ["create:zinc_ore", "create:zinc_ore", "immersiveengineering:ore_lead", "immersiveengineering:ore_silver",
            "immersiveengineering:ore_nickel", "minecraft:iron_ore"]
ORES_DEEP = ["minecraft:deepslate_gold_ore", "minecraft:deepslate_redstone_ore", "minecraft:deepslate_lapis_ore",
             "minecraft:deepslate_iron_ore", "minecraft:deepslate_copper_ore", "create:deepslate_zinc_ore"]
DEBRIS = ["minecraft:cobblestone", "minecraft:stone", "minecraft:andesite", "minecraft:cobblestone", "minecraft:tuff",
          "minecraft:cobbled_deepslate"]


def _rock(c, g, rng, deep=12, soil=3, top="minecraft:grass_block", blobs=45):
    """Envelope de rocha 0..g-1: ardósia abaixo de `deep`, faixa de tufo, pedra, solo e bolsões.
    Sem bolsões de cascalho: um teto de cascalho desabaria quando o jogador minerasse por perto."""
    fill(c, 0, 0, 0, c.sx - 1, deep - 1, c.sz - 1, DEEPSLATE)
    fill(c, 0, deep + 2, 0, c.sx - 1, g - soil - 1, c.sz - 1, "minecraft:stone")
    for y, p in ((deep, 0.7), (deep + 1, 0.35)):
        for x in range(c.sx):
            for z in range(c.sz):
                put(c, x, y, z, DEEPSLATE if rng.random() < p else "minecraft:tuff")
    fill(c, 0, g - soil, 0, c.sx - 1, g - 1, c.sz - 1, "minecraft:dirt")
    fill(c, 0, g, 0, c.sx - 1, g, c.sz - 1, top)
    for _ in range(blobs):
        cx, cz, cy = rng.randrange(c.sx), rng.randrange(c.sz), rng.randint(1, g - soil - 2)
        r = rng.uniform(1.5, 3.6)
        blk = rng.choice(["minecraft:tuff", "minecraft:smooth_basalt", "minecraft:calcite"] if cy < deep else
                         ["minecraft:andesite", "minecraft:granite", "minecraft:diorite", "minecraft:tuff"])
        lim = int(r) + 1
        for dx in range(-lim, lim + 1):
            for dy in range(-lim, lim + 1):
                for dz in range(-lim, lim + 1):
                    if dx * dx + dy * dy * 1.8 + dz * dz <= r * r and 0 < cy + dy < g - soil:
                        put(c, cx + dx, cy + dy, cz + dz, blk)


def _drift(c, x1, z1, x2, z2, fy, rng, h=4, sets="timber", step=3, rails=True, lamp=9, floor=True, broken=0.07):
    """Galeria: piso em fy (anda-se em fy+1), vão fy+1..fy+h. Quadros a cada `step` no eixo longo:
    montantes nas bordas e chapéu no teto (fy+h), deixando 3 livres; trilho no eixo e lampião
    pendurado no chapéu. broken = fração de quadros com um montante caído."""
    x1, x2 = sorted((x1, x2))
    z1, z2 = sorted((z1, z2))
    axis = "x" if x2 - x1 >= z2 - z1 else "z"
    fill(c, x1, fy + 1, z1, x2, fy + h, z2, AIR)
    if floor:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                r = rng.random()
                if r < 0.3:
                    put(c, x, fy, z, "minecraft:gravel")
                elif r < 0.45:
                    put(c, x, fy, z, "minecraft:coarse_dirt")
    a1, a2, v1, v2 = (x1, x2, z1, z2) if axis == "x" else (z1, z2, x1, x2)
    xz = (lambda a, v: (a, v)) if axis == "x" else (lambda a, v: (v, a))  # noqa: E731
    short = "z" if axis == "x" else "x"
    vm = (v1 + v2) // 2
    if sets and v2 - v1 >= 2:
        for i, a in enumerate(range(a1 + 1, a2, step)):
            bad = rng.random() < broken
            for v in (v1, v2):
                x, z = xz(a, v)
                if bad and v == v2:
                    put(c, x, fy + 1, z, S("minecraft:spruce_log", axis=axis) if sets == "timber" else _girder(False, axis))
                    continue
                fill(c, x, fy + 1, z, x, fy + h - 1, z, POST_T if sets == "timber" else _girder())
            for v in range(v1, v2 + 1):
                x, z = xz(a, v)
                if bad and v > vm:
                    continue
                put(c, x, fy + h, z, S("minecraft:spruce_log", axis=short) if sets == "timber" else _girder(False, short))
            if lamp and i % max(1, lamp // step) == 0 and not bad:
                x, z = xz(a, vm)
                put(c, x, fy + h - 1, z, lantern(hanging=True))
    if rails:
        for a in range(a1, a2 + 1):
            x, z = xz(a, vm)
            if is_air(c, x, fy + 1, z):
                put(c, x, fy + 1, z, S("minecraft:rail", shape="east_west" if axis == "x" else "north_south", waterlogged=False))
    for a in range(a1, a2 + 1):
        x, z = xz(a, vm)
        protect(c, (x, fy + 1, z), (x, fy + 2, z))
    return axis


def _chamber(c, x1, z1, x2, z2, fy, h, rng, floor=CONC, light=HALL_LIGHT, step=5, p_off=0.5):
    """Câmara escavada com piso de concreto e luminárias no teto."""
    fill(c, x1, fy + 1, z1, x2, fy + h, z2, AIR)
    if floor:
        fill(c, x1, fy, z1, x2, fy, z2, floor)
    if light:
        _lights_grid(c, x1, z1, x2, z2, fy + h, light, step, rng, HALL_LIGHT_OFF, p_off)


def _ore_faces(c, x1, y1, z1, x2, y2, z2, rng, ores, p=0.05, cap=40, force=()):
    """Afloramentos de minério nas faces de rocha expostas da caixa (recompensa modesta)."""
    cells = []
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                if get(c, x, y, z) in ROCK_NAMES and any(is_air(c, x + dx, y + dy, z + dz) for dx, dy, dz in
                                                         ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    cells.append((x, y, z))
    rng.shuffle(cells)
    n = min(cap, int(len(cells) * p))
    for i, (x, y, z) in enumerate(cells[:n + len(force)]):
        put(c, x, y, z, force[i] if i < len(force) else rng.choice(ores))
    return n


def _ore_cart(c, x, y, z, axis, load=None):
    """Vagonete de minério parado no trilho: caçamba (funil) e engate de corrente."""
    put(c, x, y, z, S("minecraft:hopper", facing="down", enabled=False))
    dx, dz = (1, 0) if axis == "x" else (0, 1)
    if is_air(c, x + dx, y, z + dz) or get(c, x + dx, y, z + dz) == "minecraft:rail":
        put(c, x + dx, y, z + dz, S("minecraft:chain", axis=axis))
    if load:
        put(c, x, y + 1, z, load)


def _collapse(c, x1, z1, x2, z2, fy, h, rng, skull_at=None):
    """Desabamento: cunha de entulho que fecha a galeria até o teto, chaminé de queda aberta acima,
    madeiramento partido e um crânio na base do monte."""
    x1, x2 = sorted((x1, x2))
    z1, z2 = sorted((z1, z2))
    axis = "x" if x2 - x1 >= z2 - z1 else "z"
    a1, a2, v1, v2 = (x1, x2, z1, z2) if axis == "x" else (z1, z2, x1, x2)
    xz = (lambda a, v: (a, v)) if axis == "x" else (lambda a, v: (v, a))  # noqa: E731
    mid, half = (a1 + a2) / 2, (a2 - a1) / 2 + 1
    am = int(round(mid))
    for a in range(am - 1, am + 2):
        for v in range(v1, v2 + 1):
            x, z = xz(a, v)
            fill(c, x, fy + h + 1, z, x, fy + h + 3, z, AIR)
    for a in range(a1, a2 + 1):
        t = min(1.0, (1 - abs(a - mid) / half) * 1.7)
        top = fy + int(round((h + (2 if abs(a - am) <= 1 else 0)) * t))
        for v in range(v1, v2 + 1):
            x, z = xz(a, v)
            for y in range(fy + 1, top + 1):
                r = rng.random()
                st = S("minecraft:spruce_log", axis=rng.choice(["x", "z"])) if r < 0.08 else rng.choice(DEBRIS)
                put(c, x, y, z, st)
            if top < fy + 1 and rng.random() < 0.5:
                put(c, x, fy + 1, z, rng.choice([slab("minecraft:cobblestone_slab"), slab("minecraft:stone_slab")]))
    if skull_at:
        put(c, skull_at[0], skull_at[1], skull_at[2], "minecraft:skeleton_skull")


def _crib(c, x, z, y1, y2):
    """Fogueira de madeira (pilha cruzada de toras 2x2) sustentando o teto da câmara."""
    for y in range(y1, y2 + 1):
        ax = "x" if (y - y1) % 2 == 0 else "z"
        for dx in (0, 1):
            for dz in (0, 1):
                put(c, x + dx, y, z + dz, S("minecraft:spruce_log", axis=ax))


def _shaft(c, x1, z1, x2, z2, y_bot, g, lining=CONC, every=4, sump=None):
    """Poço vertical com revestimento de concreto, travessas (buntons) a cada `every` e escada de
    manutenção no compartimento leste; sump = topo da água no fundo do poço."""
    for y in range(y_bot, g + 1):
        for x in range(x1 - 1, x2 + 2):
            for z in range(z1 - 1, z2 + 2):
                if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                    put(c, x, y, z, lining if y < g else CONC_R)
    fill(c, x1, y_bot, z1, x2, g, z2, AIR)
    for y in range(y_bot + 2, g, every):
        for z in range(z1, z2 + 1):
            put(c, x2 - 1, y, z, _girder(False, "z"))
    for y in range(y_bot, g + 1):
        put(c, x2, y, z1 + 1, S("minecraft:ladder", facing="west", waterlogged=sump is not None and y <= sump))
        protect(c, (x2, y, z1 + 1))
    if sump is not None:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(y_bot, sump + 1):
                    if is_air(c, x, y, z):
                        put(c, x, y, z, WATER)


def _station(c, x1, z1, x2, z2, fy, h, rng, face_x, face_z1, face_z2):
    """Estação de poço: câmara com piso de concreto, cancela na boca do poço (portões fechados),
    sino de sinalização no teto e blocos zebrados nos cantos da boca."""
    _chamber(c, x1, z1, x2, z2, fy, h, rng)
    gates = {face_z1 + 1, face_z2 - 1}
    for z in range(face_z1 - 1, face_z2 + 2):
        if z in gates:
            put(c, face_x, fy + 1, z, S(GATE, facing="east", in_wall=False, open=False))
            put(c, face_x, fy + 2, z, AIR)
        else:
            fill(c, face_x, fy + 1, z, face_x, fy + 2, z, S(FENCE))
    for z in (face_z1 - 2, face_z2 + 2):
        if z1 <= z <= z2:
            put(c, face_x, fy + 1, z, "factory_blocks:hazard")
    put(c, face_x - 1, fy + h, face_z1 - 1, S("minecraft:bell", attachment="ceiling", facing="east"))
    for z in range(z1 + 1, z2):
        if get(c, x1 - 1, fy + 3, z) in ROCK_NAMES and is_air(c, x1, fy + 3, z):
            _placard(c, x1, fy + 3, z, "east", "yellow")
            break


def _cage(c, x1, z1, x2, z2, fy, rope_top):
    """Gaiola do elevador parada no nível: piso de chapa, grades nos lados, aberta para oeste,
    teto de aço e os dois cabos subindo até as polias."""
    fill(c, x1, fy, z1, x2, fy, z2, IND)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if z in (z1, z2) or x == x2:
                fill(c, x, fy + 1, z, x, fy + 3, z, S("minecraft:iron_bars"))
    fill(c, x1, fy + 4, z1, x2, fy + 4, z2, STEEL)
    rx = (x1 + x2) // 2
    for z in (z1 + 1, z2 - 1):
        for y in range(fy + 5, rope_top + 1):
            if is_air(c, rx, y, z):
                put(c, rx, y, z, S("minecraft:chain", axis="y"))


def _strut(c, x0, y0, xa, ya, z, block=IND):
    """Perna inclinada no plano x-y (sem buracos diagonais)."""
    n = max(abs(xa - x0), abs(ya - y0), 1)
    px, py = x0, y0
    for i in range(n + 1):
        x = round(x0 + (xa - x0) * i / n)
        y = round(y0 + (ya - y0) * i / n)
        put(c, x, y, z, block)
        if x != px and y != py:
            put(c, px, y, z, block)
        px, py = x, y


def _rope(c, x0, y0, xa, ya, z):
    """Cabo de aço inclinado: correntes alternando eixo x/y ao longo da reta."""
    n = max(abs(xa - x0), abs(ya - y0), 1)
    px, py = x0, y0
    for i in range(n + 1):
        x = round(x0 + (xa - x0) * i / n)
        y = round(y0 + (ya - y0) * i / n)
        if x != px and y != py:
            put(c, px, y, z, S("minecraft:chain", axis="y"))
        put(c, x, y, z, S("minecraft:chain", axis="x" if x != px else "y"))
        px, py = x, y


def _sheave(c, cx, cy, z, r=3):
    """Polia vertical (plano x-y): aro de ferro, cubo e quatro raios."""
    for k in range(48):
        a = k * math.pi * 2 / 48
        put(c, cx + round(r * math.cos(a)), cy + round(r * math.sin(a)), z, IND)
    put(c, cx, cy, z, STEEL)
    for d in range(1, r):
        for sx, sy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            put(c, cx + sx, cy + sy, z, S("minecraft:chain", axis="x" if sy == 0 else "y"))


def _headframe(c, x1, z1, x2, z2, g, h, lean=10, r=3):
    """Castelete de aço em A sobre o poço: quatro montantes de viga, contraventamento a cada 6,
    plataforma das polias com guarda-corpo, duas polias e as pernas inclinadas para leste.
    Retorna (cx, cy) do centro das polias."""
    lx1, lz1, lx2, lz2 = x1 - 1, z1 - 1, x2 + 1, z2 + 1
    top = g + h
    for x in (lx1, lx2):
        for z in (lz1, lz2):
            fill(c, x, g + 1, z, x, top - 1, z, _girder())
    for y in range(g + 6, top, 6):
        for x in range(lx1 + 1, lx2):
            put(c, x, y, lz1, _girder(False, "x"))
            put(c, x, y, lz2, _girder(False, "x"))
        for z in range(lz1 + 1, lz2):
            put(c, lx1, y, z, _girder(False, "z"))
            put(c, lx2, y, z, _girder(False, "z"))
    ring_cells = [(x, z) for x in range(lx1 - 1, lx2 + 3) for z in range(lz1 - 1, lz2 + 2)
                  if x in (lx1 - 1, lx2 + 2) or z in (lz1 - 1, lz2 + 1)]
    for x in range(lx1, lx2 + 1):
        for z in range(lz1, lz2 + 1):
            put(c, x, top, z, _girder(False, "z") if x in (lx1, lx2) else S(CATWALK))
    for x, z in ring_cells:
        put(c, x, top, z, S(CATWALK))
    _rails_around(c, ring_cells + [(x, z) for x in range(lx1, lx2 + 1) for z in range(lz1, lz2 + 1)], top)
    for z in (lz1, lz2):
        _strut(c, lx2, top - 1, lx2 + lean, g + 1, z)
        put(c, lx2 + lean, g, z, CONC_R)
    cx, cy = (x1 + 1) + r, top + 1 + r
    for z in (z1 + 1, z2 - 1):
        _sheave(c, cx, cy, z, r)
        put(c, cx, top + 1, z, IND)
    put(c, (lx1 + lx2) // 2, top + 2 * r + 3, (lz1 + lz2) // 2, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    return cx, cy


def _hoist_house(c, x1, z1, x2, z2, g, rng, rope_from, rope_z, loot_table, door_dx=3):
    """Casa do guincho de tijolo: tambor sobre base de concreto, motor, mesa do maquinista com
    indicador de profundidade e o cabo entrando pela empena oeste."""
    b = Building(c, x1, z1, x2, z2, g, 1, 16, BRICK_WORKS, rng, bay=4)
    b.shell()
    _high_windows(b, g + 9, 4, ("north", "south", "east"), every=2)
    b.entrance("south", b.wx1 + door_dx, 2)
    dx = b.wx2 - 5
    fill(c, dx - 3, g + 1, b.wz1 + 3, dx + 3, g + 2, b.wz2 - 3, CONC_R)
    _hcyl(c, "z", b.wz1 + 4, b.wz2 - 4, g + 6, dx, 3, "minecraft:stripped_spruce_wood", cap=IND)
    for z in (b.wz1 + 4, b.wz2 - 4):
        put(c, dx, g + 6, z - (1 if z == b.wz1 + 4 else -1), STEEL)
        fill(c, dx + 4, g + 1, z, dx + 4, g + 4, z, IND)
    fill(c, dx - 2, g + 1, b.wz2 - 2, dx + 2, g + 5, b.wz2 - 1, STEEL)
    put(c, dx, g + 6, b.wz2 - 3, IND)
    fill(c, dx - 2, g + 6, b.wz2 - 2, dx + 2, g + 6, b.wz2 - 1, LPIPE)
    cx = b.wx1 + 2
    _console(c, cx, b.wz1 + 5, cx, b.wz2 - 5, g + 1, "east", rng)
    for z in range(b.wz1 + 5, b.wz2 - 4, 2):
        put(c, cx - 1, g + 1, z, S("refurbished_furniture:spruce_chair", facing="east", tucked=False)) if is_air(c, cx - 1, g + 1, z) else None
    _mimic_wall(c, [(x, b.wz1 + 1) for x in range(cx, cx + 3)], g + 1, 3, "south", rng, 0.2)
    loot(c, cx - 1, g + 1, b.wz2 - 1, loot_table, facing="north")
    fill(c, b.wx1 + 1, g + 13, b.wz1 + 2, b.wx2 - 1, g + 13, b.wz1 + 2, _girder(False, "x"))
    fill(c, dx, g + 10, b.wz1 + 2, dx, g + 12, b.wz1 + 2, S("minecraft:chain", axis="y"))
    _lights_grid(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, g + 15, HALL_LIGHT_OFF, 5)
    b.flat_roof(details=False)
    for z in rope_z:
        _rope(c, rope_from[0], rope_from[1], dx - 1, g + 9, z)
    return b


def _hopper_wagon(c, x, g, z, axis="x", load="minecraft:raw_iron_block", L=5):
    """Vagão-tremonha de minério sobre o trilho (a linha fica por baixo, no chão)."""
    for k in range(L):
        px, pz = (x + k, z) if axis == "x" else (x, z + k)
        put(c, px, g + 2, pz, "minecraft:black_concrete" if k in (0, L - 1) else "minecraft:gray_concrete")
        put(c, px, g + 3, pz, "minecraft:black_concrete" if k in (0, L - 1) else load)
        if k in (1, L - 2):
            put(c, px, g + 1, pz, IND)


def _ore_bin(c, x1, z1, x2, z2, g, rng, h=12, load="minecraft:raw_iron_block"):
    """Silo de minério de concreto sobre pilares, com bica de descarga sobre a linha."""
    for x in (x1, x2):
        for z in (z1, z2):
            fill(c, x, g + 1, z, x, g + 4, z, "immersiveengineering:concrete_pillar")
    fill(c, x1, g + 5, z1, x2, g + h, z2, CONC)
    fill(c, x1 + 1, g + 6, z1 + 1, x2 - 1, g + h, z2 - 1, load)
    fill(c, x1 + 1, g + h, z1 + 1, x2 - 1, g + h, z2 - 1, "minecraft:gravel")
    mx, mz = (x1 + x2) // 2, (z1 + z2) // 2
    put(c, mx, g + 4, mz, S("minecraft:hopper", facing="down", enabled=False))
    for x in range(x1, x2 + 1, 2):
        put(c, x, g + h - 2, z1 - 1, "factory_blocks:hazard") if is_air(c, x, g + h - 2, z1 - 1) else None
    ring(c, x1, g + h + 1, z1, x2, z2, S("minecraft:andesite_wall"))


def _gallery(c, x1, x2, z, y, rng):
    """Galeria de correia transportadora fechada (3 de largura) com cavaletes de apoio."""
    fill(c, x1, y, z - 1, x2, y, z + 1, IND)
    for x in range(x1, x2 + 1):
        for zz in (z - 1, z + 1):
            put(c, x, y + 1, zz, IRON_SHEET if x % 3 else "minecraft:light_blue_stained_glass")
            put(c, x, y + 2, zz, IRON_SHEET)
        put(c, x, y + 1, z, "minecraft:black_carpet")
        if rng.random() < 0.3:
            put(c, x, y + 1, z, "minecraft:raw_iron_block" if rng.random() < 0.5 else "minecraft:black_carpet")
    fill(c, x1, y + 3, z - 1, x2, y + 3, z + 1, "immersiveengineering:sheetmetal_colored_light_gray")
    for x in range(x1 + 2, x2, 5):
        for zz in (z - 1, z + 1):
            yy = y - 1
            while yy > 0 and is_air(c, x, yy, zz):
                put(c, x, yy, zz, _girder())
                yy -= 1


def _spoil_heap(c, cx, cz, g, r, h, rng, blocks=("minecraft:gravel", "minecraft:cobblestone", "minecraft:tuff",
                                                  "minecraft:andesite", "minecraft:coarse_dirt")):
    """Bota-fora de estéril: cone de cascalho, pedregulho e tufo."""
    for dx, dz in _circle(r):
        d = math.sqrt(dx * dx + dz * dz)
        top = int(round(h * (1 - d / (r + 0.5)) + rng.random() * 0.8))
        for y in range(g + 1, g + 1 + max(0, top)):
            put(c, cx + dx, y, cz + dz, rng.choice(blocks))


EXTRA_LOOT.update({
    # --- Mina profunda (Era II–III: ferro, zinco, chumbo, prata; o melhor fica no veio rico do nível 3)
    "p12_mine_core": {"type": "minecraft:chest", "pools": [
        _lp(4, 7, [("minecraft:raw_iron", 16, 6, 14), ("minecraft:raw_gold", 10, 3, 8), ("create:raw_zinc", 14, 4, 10),
                   ("immersiveengineering:raw_silver", 10, 2, 6), ("immersiveengineering:raw_nickel", 8, 2, 6),
                   ("immersiveengineering:raw_lead", 12, 3, 8), ("minecraft:lapis_lazuli", 8, 4, 10),
                   ("minecraft:redstone", 10, 6, 14), ("minecraft:diamond", 4, 1, 2), ("minecraft:emerald", 3, 1, 2)]),
        _bonus([("immersiveengineering:drillhead_steel", 15), ("ascension:ancient_telemetry_chip", 25),
                ("minecraft:diamond_pickaxe", 5), (None, 55)])]},
    "p12_mine_workshop": {"type": "minecraft:chest", "pools": [
        _lp(3, 6, [("minecraft:rail", 16, 4, 12), ("minecraft:powered_rail", 6, 1, 4),
                   ("immersiveengineering:stick_treated", 14, 4, 10), ("immersiveengineering:treated_wood_horizontal", 12, 4, 10),
                   ("minecraft:iron_pickaxe", 6, 1, 1), ("minecraft:iron_shovel", 6, 1, 1),
                   ("immersiveengineering:plate_iron", 12, 2, 6), ("create:andesite_alloy", 12, 3, 8),
                   ("minecraft:gunpowder", 8, 2, 5), ("minecraft:torch", 14, 6, 16)]),
        _bonus([("immersiveengineering:drillhead_iron", 12), ("immersiveengineering:hammer", 10), (None, 78)])]},
    "p12_mine_office": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("minecraft:paper", 20, 4, 12), ("minecraft:map", 8, 1, 1), ("minecraft:compass", 6, 1, 1),
                   ("minecraft:book", 10, 1, 3), ("minecraft:bread", 14, 2, 5), ("minecraft:cooked_porkchop", 10, 1, 4),
                   ("minecraft:lantern", 8, 1, 2), ("immersiveengineering:survey_tools", 6, 1, 1),
                   ("minecraft:emerald", 4, 1, 3)]),
        _bonus([("create:goggles", 15), (None, 85)])]},
})


def _decline(c, x, z_top, levels, g, rng, block="minecraft:cobblestone_stairs", width=3, land=4):
    """Rampa principal em lances retos para o sul: do chão (g) a cada nível de `levels` (pisos),
    com patamar de `land` células em cada nível e lampiões no teto. Retorna {piso: (z1, z2)} dos patamares."""
    out = {}
    top, z = g, z_top
    for fy in levels:
        n = top - fy
        z_bot = z + n - 1
        _stair_run(c, x, z_bot, fy + 1, top, "north", block, width)
        for k in range(2, n, 4):
            zz = z_bot - k + 1
            yy = fy + k + 3
            if is_air(c, x + width // 2, yy, zz) and not is_air(c, x + width // 2, yy + 1, zz):
                put(c, x + width // 2, yy, zz, lantern(hanging=True))
        _chamber(c, x, z_bot + 1, x + width - 1, z_bot + land, fy, 4, rng, floor="minecraft:polished_andesite", light=None)
        put(c, x + width // 2, fy + 3, z_bot + 2, lantern(hanging=True))
        out[fy] = (z_bot + 1, z_bot + land)
        top, z = fy, z_bot + land + 1
    return out


def build_deep_mining_shaft_a() -> StructureCanvas:
    """Mina de ferro e zinco "Poço 3", 76 x 64, três níveis (piso 25 / 16 / 7) sob o chão em y = 34.

    História: o nível 2 desabou num turno de domingo; a equipe de resgate abriu uma galeria
    à mão contornando o entulho e encontrou o veio de zinco do outro lado. Depois veio a água:
    as bombas do nível 3 pararam, o poço encheu até a estação e a mina foi fechada com a gaiola
    parada no nível 2. A rampa principal ainda desce seca até o fundo; o veio rico do nível 3
    fica do outro lado da galeria alagada."""
    rng = random.Random(120204)
    g = 34
    c = StructureCanvas(76, g + 40, 64)
    _rock(c, g, rng, deep=12)
    for x in range(c.sx):
        for z in range(c.sz):
            r = rng.random()
            if r < 0.12:
                put(c, x, g, z, "minecraft:coarse_dirt")
            elif r < 0.15:
                put(c, x, g, z, "minecraft:gravel")
    L1, L2, L3 = 25, 16, 7
    SX1, SZ1, SX2, SZ2 = 36, 27, 40, 30
    _shaft(c, SX1, SZ1, SX2, SZ2, 1, g, sump=6)
    for y in range(2, g):
        put(c, SX2 - 1, y, SZ1, LPIPE)
    # rampa principal (escadas de verdade, três lances) com emboque no pátio
    DX = 6
    lands = _decline(c, DX, 12, (L1, L2, L3), g, rng)
    for x in (DX - 1, DX + 3):
        for z in range(10, 18):
            for y in range(g - 4, g + 1):
                if not is_air(c, x, y, z):
                    put(c, x, y, z, CONC)
            put(c, x, g + 1, z, S(FENCE)) if z > 10 else None
    fill(c, DX - 1, g, 17, DX + 3, g, 17, CONC_R)
    fill(c, DX - 1, g + 1, 17, DX + 3, g + 2, 17, CONC)
    fill(c, DX - 1, g + 5, 9, DX + 3, g + 5, 16, "immersiveengineering:sheetmetal_colored_light_gray")
    for x, z in ((DX - 1, 9), (DX + 3, 9)):
        fill(c, x, g + 1, z, x, g + 4, z, _girder())
    _decal(c, DX + 1, g + 2, 16, "north", "warning")
    # ---------------- nível 1: galerias antigas de madeira (carvão, ferro, cobre)
    _drift(c, DX + 3, 21, 27, 23, L1, rng)
    _station(c, 28, 21, 35, 33, L1, 4, rng, 35, SZ1, SZ2)
    _drift(c, 36, 21, 44, 23, L1, rng)
    _drift(c, 45, 21, 73, 23, L1, rng)
    _drift(c, 52, 5, 54, 46, L1, rng)
    _drift(c, 64, 6, 66, 46, L1, rng, broken=0.15)
    for x in range(28, 35):
        put(c, x, L1 + 1, 22, S("minecraft:rail", shape="east_west", waterlogged=False))
    _ore_cart(c, 30, L1 + 1, 22, "x", "minecraft:raw_iron_block")
    _ore_cart(c, 32, L1 + 1, 22, "x")
    # vagonetes só em fundos de galeria e câmaras: no meio de uma galeria de 3 com quadros a cada 3
    # eles fechariam a passagem
    _ore_cart(c, 73, L1 + 1, 22, "z", "minecraft:coal_block")
    _ore_cart(c, 53, L1 + 1, 46, "x", "minecraft:raw_copper_block")
    # refeitório de fundo de mina
    _chamber(c, 44, 8, 50, 14, L1, 4, rng, floor="minecraft:spruce_planks", light=None)
    fill(c, 51, L1 + 1, 10, 51, L1 + 3, 11, AIR)
    for z in (8, 14):
        for x in range(44, 51, 3):
            fill(c, x, L1 + 1, z, x, L1 + 3, z, POST_T)
    _room(c, 44, 9, 50, 13, L1 + 1, 3, "cafe", rng, doors=[(51, 10), (51, 11)])
    for x, z in ((46, 11), (49, 9)):
        put(c, x, L1 + 4, z, lantern(hanging=True))
    put(c, 50, L1 + 1, 13, S("supplementaries:notice_board", facing="west", has_book=False))
    loot(c, 44, L1 + 1, 13, "p12_deep_mine", facing="east")
    # câmara lavrada ao norte, fogueiras de madeira e chaminé de ventilação até a casa do exaustor
    _chamber(c, 58, 2, 67, 11, L1, 6, rng, floor=None, light=None)
    for x, z in ((59, 3), (62, 8), (59, 9)):
        _crib(c, x, z, L1 + 1, L1 + 6)
    fill(c, 68, L1 + 1, 7, 69, g - 1, 8, AIR)
    _ladder(c, 69, 8, L1 + 1, g, "west")
    _ore_faces(c, 44, L1, 2, 75, L1 + 7, 47, rng, ORES_UPPER, 0.04, 45)
    # ---------------- nível 2: quadros de aço, paiol, oficina, desabamento e galeria de resgate
    _drift(c, DX + 3, 34, 27, 36, L2, rng, sets="steel")
    _station(c, 28, 25, 35, 37, L2, 4, rng, 35, SZ1, SZ2)
    _chamber(c, 11, 26, 18, 31, L2, 3, rng, light=HALL_LIGHT_OFF)
    fill(c, 14, L2 + 1, 32, 15, L2 + 2, 33, AIR)
    door(c, 14, L2 + 1, 32, "mcwdoors:metal_reinforced_door", "south")
    door(c, 15, L2 + 1, 32, "mcwdoors:metal_reinforced_door", "south", hinge="right")
    protect(c, (14, L2 + 1, 33), (15, L2 + 1, 33))
    _decal(c, 13, L2 + 2, 34, "south", "fire")
    _decal(c, 16, L2 + 2, 34, "south", "no_entry")
    for x in range(11, 19):
        for z in (26, 27):
            put(c, x, L2 + 1, z, S("alexscaves:metal_barrel", facing="up", open=False) if (x + z) % 3 else
                "minecraft:red_concrete")
        if x % 2:
            put(c, x, L2 + 2, 26, S("alexscaves:rusty_barrel", facing="up", open=False))
    loot(c, 18, L2 + 1, 30, "p12_mine_workshop", barrel=True)
    _chamber(c, 12, 40, 26, 50, L2, 5, rng)
    fill(c, 18, L2 + 1, 37, 20, L2 + 3, 39, AIR)
    _room(c, 12, 40, 26, 50, L2 + 1, 4, "workshop", rng, doors=[(18, 39), (19, 39), (20, 39)])
    # jumbo de perfuração cenográfico
    fill(c, 14, L2 + 1, 46, 17, L2 + 2, 48, "minecraft:yellow_concrete")
    fill(c, 14, L2 + 1, 46, 14, L2 + 1, 48, "minecraft:black_concrete")
    fill(c, 17, L2 + 1, 46, 17, L2 + 1, 48, "minecraft:black_concrete")
    put(c, 15, L2 + 3, 47, "minecraft:tinted_glass")
    fill(c, 18, L2 + 2, 47, 22, L2 + 2, 47, _girder(False, "x"))
    put(c, 23, L2 + 2, 47, S("minecraft:lightning_rod", facing="east", powered=False, waterlogged=False))
    loot(c, 25, L2 + 1, 49, "p12_mine_workshop", facing="west")
    _drift(c, 36, 33, 44, 35, L2, rng, sets="steel")
    _drift(c, 45, 33, 73, 35, L2, rng, sets="steel")
    _collapse(c, 56, 33, 61, 35, L2, 4, rng, skull_at=(55, L2 + 1, 34))
    for a, b, cc, d in ((52, 28, 53, 32), (52, 28, 64, 29), (63, 28, 64, 32)):
        fill(c, a, L2 + 1, b, cc, L2 + 3, d, AIR)
    for x, z in ((52, 30), (58, 28), (64, 31)):
        put(c, x, L2 + 1, z, lantern())
    _barricade(c, [(54, 33), (54, 35)], L2, rng)
    _chamber(c, 62, 36, 73, 46, L2, 5, rng, floor=None, light=None)
    for x, z in ((65, 39), (70, 43), (66, 44)):
        _crib(c, x, z, L2 + 1, L2 + 5)
    _ore_faces(c, 44, L2, 26, 75, L2 + 7, 48, rng, ORES_MID, 0.05, 45)
    # ---------------- nível 3: estação das bombas, poço alagado, galeria inundada e veio rico
    _drift(c, DX + 3, 47, 31, 49, L3, rng, sets="steel")
    _drift(c, 30, 33, 32, 46, L3, rng, sets="steel")
    _station(c, 26, 25, 35, 34, L3, 5, rng, 35, SZ1, SZ2)
    for x in (27, 29, 31):
        put(c, x, L3 + 1, 26, STEEL)
        put(c, x, L3 + 2, 26, "factory_blocks:large_plating")
        fill(c, x, L3 + 3, 26, x, L3 + 4, 26, LPIPE)
    fill(c, 27, L3 + 5, 26, 35, L3 + 5, 26, LPIPE)
    fill(c, 35, L3 + 5, 27, SX2 - 1, L3 + 5, 27, LPIPE)
    _console(c, 33, 33, 34, 33, L3 + 1, "north", rng)
    _drift(c, 36, 32, 44, 34, L3, rng, sets="steel", lamp=0)
    for z in range(32, 35):
        put(c, 44, L3 + 1, z, slab("minecraft:polished_deepslate_slab"))
    _drift(c, 45, 32, 62, 34, L3 - 2, rng, h=6, sets="steel", rails=False, floor=False, lamp=0)
    for x in range(45, 63):
        for z in range(32, 35):
            for y in range(L3 - 1, L3 + 2):
                if is_air(c, x, y, z):
                    put(c, x, y, z, WATER)
    _chamber(c, 63, 22, 73, 44, L3 + 1, 6, rng, floor=None, light=None)
    for x, z in ((66, 26), (70, 31), (66, 37), (70, 41)):
        _crib(c, x, z, L3 + 2, L3 + 7)
    _ore_faces(c, 62, L3 + 1, 21, 74, L3 + 8, 45, rng, ORES_DEEP, 0.08, 70,
               force=("minecraft:deepslate_diamond_ore", "minecraft:deepslate_diamond_ore"))
    _ore_cart(c, 68, L3 + 2, 43, "x", "minecraft:raw_gold_block")
    loot(c, 72, L3 + 2, 43, "p12_mine_core", facing="west")
    put(c, 72, L3 + 2, 42, lantern())
    # ---------------- superfície: castelete, casa do guincho, silo, correia, lampisteria, exaustor
    _pave(c, 26, 18, 52, 38, g, CONC, rng, 0.08)
    cx, cy = _headframe(c, SX1, SZ1, SX2, SZ2, g, 18, lean=10)
    _cage(c, 36, SZ1, 38, SZ2, L2, cy - 1)
    for z in (SZ1 + 1, SZ2 - 1):
        put(c, 37, g + 18, z, S("minecraft:chain", axis="y"))
    _fence_line(c, 34, 25, 42, 25, g)
    _fence_line(c, 34, 32, 42, 32, g)
    _fence_line(c, 34, 26, 34, 31, g, skip={(34, 28), (34, 29)})
    _fence_line(c, 42, 26, 42, 31, g)
    put(c, 34, g + 1, 28, S(GATE, facing="east", in_wall=False, open=True))
    _hoist_house(c, 54, 21, 70, 36, g, rng, (cx + 3, cy), (SZ1 + 1, SZ2 - 1), "p12_deep_mine", door_dx=3)
    _ore_bin(c, 14, 22, 20, 28, g, rng, 12)
    _gallery(c, 21, 34, 25, g + 10, rng)
    _rails(c, 10, 25, 33, 25, g + 1, "x")
    put(c, 34, g + 1, 25, IND)
    _hopper_wagon(c, 15, g, 25, "x", "minecraft:raw_iron_block")
    _hopper_wagon(c, 24, g, 25, "x", "minecraft:gravel")
    # lampisteria, vestiário e escritório
    ob = Building(c, 10, 44, 34, 60, g, 2, 4, BRICK_WORKS, rng)
    ob.shell()
    ob.windows(pattern="pairs")
    ob.entrance("north", 22, 2)
    core = ob.stair_core(ob.wx2 - 7, ob.wz2 - 2, "x")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, g + 1, 3, "x", 2, 5, BRICK_WORKS.interior, BRICK_WORKS.door,
                  rng, ["locker", "bathroom", "storage", "clinic", "locker"], skip=core, light=lantern(hanging=True), wood="spruce")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, ob.fy(1) + 1, 3, "x", 2, 5, BRICK_WORKS.interior,
                  BRICK_WORKS.door, rng, ["office", "archive", "office", "cafe"], skip=core, light=lantern(hanging=True),
                  wood="spruce", loot_rooms=["p12_mine_office"])
    _ensure_loot(c, ob.wx1 + 1, ob.fy(1) + 1, ob.wz1 + 1, ob.wx2 - 1, ob.fy(1) + 2, ob.wz2 - 1, "p12_mine_office")
    ob.flat_roof()
    # casa do exaustor sobre a chaminé de ventilação
    fb = Building(c, 63, 2, 73, 12, g, 1, 6, PLANT_CONCRETE, rng)
    fb.shell()
    fb.entrance("west", 6, 2)
    put(c, 69, g, 8, S("minecraft:ladder", facing="west", waterlogged=False))
    put(c, 69, g + 1, 7, S(FENCE))
    put(c, 70, g + 1, 8, S(FENCE))
    fill(c, 66, g + 1, 12, 70, g + 5, 15, STEEL)
    fill(c, 67, g + 2, 11, 69, g + 4, 14, AIR)
    fill(c, 67, g + 2, 15, 69, g + 4, 15, S("factory_blocks:fan", facing="south", on=False))
    fb.flat_roof(details=True)
    _spoil_heap(c, 50, 10, g, 7, 6, rng)
    # garagem de veículos de mina e estacionamento
    gb = Building(c, 56, 44, 72, 58, g, 1, 7, STEEL_SHED, rng)
    gb.shell()
    _high_windows(gb, g + 4, 2, ("north", "south", "east"), every=2)
    _roller_door(c, [(gb.wx1, z) for z in range(48, 53)], g + 1, g + 6, open_rows=4)
    truck(c, 64, g, 50, "west", "yellow", rng)
    for z in range(46, 57, 3):
        put(c, gb.wx2 - 1, g + 1, z, S("refurbished_furniture:workbench", facing="west", powered=False))
    loot(c, gb.wx2 - 1, g + 1, 57, "p12_mine_workshop", barrel=True)
    gb.flat_roof(details=False)
    _parking(c, 38, 46, 52, 58, g, rng, "x", cars=4)
    _road(c, 27, 0, 31, 17, g, "z", rng)
    _road(c, 8, 39, 73, 42, g, "x", rng)
    _pave(c, 6, 9, 26, 12, g, "minecraft:gravel")
    _perimeter(c, 1, 1, 74, 62, g, gaps={(x, 1) for x in range(27, 32)})
    _gate(c, 26, 1, g, "north")
    _gate(c, 32, 1, g, "north")
    for x, z, f in ((30, 37, "north"), (47, 19, "south"), (13, 38, "north")):
        _floodmast(c, x, z, g, 8, f)
    for x in range(12, 72, 14):
        street_lamp(c, x, g, 43, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.3, trees=10, kinds=("spruce", "birch", "spruce"))
    weather(c, rng, 0.5, box=(0, g, 0, c.sx - 1, c.sy - 1, c.sz - 1), roof_holes=True, glass_loss=0.4)
    weather(c, rng, 0.6, box=(0, 0, 0, c.sx - 1, g - 1, c.sz - 1), roof_holes=False, vegetation=False)
    return _done(c)


def _pit_rect(x, z, k, X1, Z1, X2, Z2, rc=6):
    """Retângulo de cava da bancada k (recuo 4k) com cantos arredondados."""
    a1, b1, a2, b2 = X1 + 4 * k, Z1 + 4 * k, X2 - 4 * k, Z2 - 4 * k
    if not (a1 <= x <= a2 and b1 <= z <= b2):
        return False
    dx = max(0, a1 + rc - x, x - (a2 - rc))
    dz = max(0, b1 + rc - z, z - (b2 - rc))
    return dx * dx + dz * dz <= rc * rc


def _drill_rig(c, x, y, z, rng, axis="x"):
    """Perfuratriz/jumbo cenográfico: chassi amarelo com rodas, cabine e lança com broca."""
    L, W = (4, 3) if axis == "x" else (3, 4)
    fill(c, x, y, z, x + L - 1, y + 1, z + W - 1, "minecraft:yellow_concrete")
    for px, pz in ((x, z), (x + L - 1, z), (x, z + W - 1), (x + L - 1, z + W - 1)):
        put(c, px, y, pz, "minecraft:black_concrete")
    put(c, x + 1, y + 2, z + 1, "minecraft:tinted_glass")
    if axis == "x":
        fill(c, x + L, y + 1, z + 1, x + L + 4, y + 1, z + 1, _girder(False, "x"))
        put(c, x + L + 5, y + 1, z + 1, S("minecraft:lightning_rod", facing="east", powered=False, waterlogged=False))
    else:
        fill(c, x + 1, y + 1, z + W, x + 1, y + 1, z + W + 4, _girder(False, "z"))
        put(c, x + 1, y + 1, z + W + 5, S("minecraft:lightning_rod", facing="south", powered=False, waterlogged=False))


def _jaw_crusher(c, x, y, z):
    """Britador de mandíbulas cenográfico (7x5): base de concreto, carcaça de aço, volante,
    tremonha de alimentação e calha de descarga."""
    fill(c, x, y, z, x + 6, y, z + 4, CONC_R)
    fill(c, x + 1, y + 1, z + 1, x + 5, y + 4, z + 3, STEEL)
    fill(c, x + 2, y + 2, z + 1, x + 4, y + 4, z + 3, IND)
    fill(c, x + 2, y + 5, z, x + 4, y + 6, z + 4, "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, x + 3, y + 6, z + 1, x + 3, y + 6, z + 3, "minecraft:raw_copper_block")
    for k in range(48):
        a = k * math.pi * 2 / 48
        put(c, x + 3 + round(2 * math.cos(a)), y + 3 + round(2 * math.sin(a)), z - 1, IND)
    put(c, x + 3, y + 3, z - 1, STEEL)
    put(c, x + 3, y + 1, z + 4, S("minecraft:hopper", facing="down", enabled=False))


def build_deep_mining_shaft_b() -> StructureCanvas:
    """Mina de cobre "Serra Velha", 80 x 72: cava em bancadas, torre de extração de concreto
    (guincho Koepe no alto), britador subterrâneo e plano inclinado da correia.

    História: a cava foi aprofundada até encontrar a água; abriram então a galeria do britador
    e um nível inferior. Um desmoronamento no travessão isolou a estação do poço (só se chega
    a ela pela escada de manutenção do poço) e um talude da bancada 2 escorregou sobre a pista.
    O fundo da cava virou lago; o trecho baixo do nível inferior está alagado e o realce de
    minério rico ficou além dele."""
    rng = random.Random(120214)
    g = 34
    c = StructureCanvas(80, g + 36, 72)
    _rock(c, g, rng, deep=12)
    for x in range(c.sx):
        for z in range(c.sz):
            r = rng.random()
            if r < 0.1:
                put(c, x, g, z, "minecraft:coarse_dirt")
            elif r < 0.13:
                put(c, x, g, z, "minecraft:gravel")
    # ---------------- cava em bancadas: pisos 30 / 26 / 22 e fundo em 18
    X1, Z1, X2, Z2 = 4, 6, 46, 58
    F = [g - 4 * (k + 1) for k in range(4)]
    for k in range(4):
        for x in range(X1, X2 + 1):
            for z in range(Z1, Z2 + 1):
                if _pit_rect(x, z, k, X1, Z1, X2, Z2, 7 - k):
                    fill(c, x, F[k] + 1, z, x, g, z, AIR)
                    r = rng.random()
                    put(c, x, F[k], z, "minecraft:gravel" if r < 0.35 else "minecraft:coarse_dirt" if r < 0.5 else "minecraft:stone")
    # rampas de bancada (escadas de verdade, 3 de largura, com enchimento por baixo)
    ramps = [(-1, "north", 30), (0, "south", 22), (1, "south", 18), (2, "north", 26)]
    for k, side, x in ramps:
        top = g if k < 0 else F[k]
        if side == "north":
            _stair_run(c, x, Z1 + 4 * (k + 1) + 3, F[k + 1] + 1, top, "north", "minecraft:cobblestone_stairs", 3,
                       support="minecraft:stone")
        else:
            _stair_run(c, x + 2, Z2 - 4 * (k + 1) - 3, F[k + 1] + 1, top, "south", "minecraft:cobblestone_stairs", 3,
                       support="minecraft:stone")
    # leira de segurança na borda (aberta na rampa de acesso)
    for x in range(X1 - 1, X2 + 2):
        for z in range(Z1 - 1, Z2 + 2):
            if not _pit_rect(x, z, 0, X1, Z1, X2, Z2, 7) and any(_pit_rect(x + dx, z + dz, 0, X1, Z1, X2, Z2, 7)
                                                                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if not (30 <= x <= 32 and z < Z1 + 2):
                    put(c, x, g + 1, z, rng.choice(["minecraft:coarse_dirt", "minecraft:cobblestone", "minecraft:gravel"]))
    # lago no fundo da cava, bomba flutuante e tubulação subindo o talude
    for x in range(18, 33):
        for z in range(36, 45):
            if _pit_rect(x, z, 3, X1, Z1, X2, Z2, 4):
                fill(c, x, F[3] - 2, z, x, F[3], z, WATER)
                put(c, x, F[3] + 1, z, AIR)
    fill(c, 24, F[3], 39, 26, F[3], 41, IND)
    put(c, 25, F[3] + 1, 40, STEEL)
    fill(c, 25, F[3] + 1, 42, 25, F[3] + 1, 46, LPIPE)
    # talude escorregado sobre a bancada 2 (lado leste)
    for z in range(24, 43):
        for x in range(35, 43):
            base = next(y for y in range(g, 0, -1) if not is_air(c, x, y, z))
            h = int(5.5 - abs(z - 33) / 2.2 - (42 - x) * 0.45)
            for y in range(base + 1, base + 1 + max(0, h)):
                put(c, x, y, z, rng.choice(DEBRIS + ["minecraft:gravel", "minecraft:coarse_dirt"]))
    _ore_faces(c, X1, F[3], Z1, X2, g, Z2, rng, ORES_UPPER, 0.015, 40)
    truck(c, 22, F[3], 24, "east", "yellow", rng)
    _drill_rig(c, 28, F[3] + 1, 30, rng, "x")
    for x, z in ((18, 20), (19, 20), (31, 22)):
        put(c, x, F[3] + 1, z, S("alexscaves:rusty_barrel", facing="up", open=False))
    # ---------------- nível 1 (piso 18): emboque no fundo da cava, câmara do britador, estação
    L1, L2 = F[3], F[3] - 10
    _drift(c, 35, 28, 45, 30, L1, rng, h=3, sets="steel")
    for z in range(27, 32):
        fill(c, 35, L1 + 1, z, 35, L1 + 4, z, CONC) if z in (27, 31) else put(c, 35, L1 + 4, z, CONC)
    _decal(c, 34, L1 + 3, 27, "west", "warning") if is_air(c, 34, L1 + 3, 27) else None
    _chamber(c, 46, 24, 60, 38, L1, 8, rng, step=6)
    _jaw_crusher(c, 50, L1, 27)
    for x in range(53, 60, 2):
        put(c, x, L1 + 1, 37, S("alexscaves:metal_barrel", facing="up", open=False))
    loot(c, 59, L1 + 1, 25, "p12_mine_workshop", facing="west")
    _console(c, 46, 34, 46, 36, L1 + 1, "east", rng)
    _ore_faces(c, 45, L1, 23, 61, L1 + 9, 39, rng, ["minecraft:copper_ore", "minecraft:copper_ore", "minecraft:coal_ore",
                                                      "create:zinc_ore"], 0.05, 35)
    # plano inclinado da correia: escada de manutenção (2) e correia (1) até a casa de transferência
    _stair_run(c, 51, 39, L1 + 1, g, "south", "minecraft:polished_andesite_stairs", 2)
    for k, z in enumerate(range(39, 39 + g - L1)):
        y = L1 + 1 + k
        put(c, 52, y, z, stair("minecraft:blackstone_stairs", "south"))
        for yy in range(y + 1, y + 4):
            put(c, 52, yy, z, AIR)
        if k % 4 == 2:
            put(c, 51, y + 3, z, lantern(hanging=True))
    _drift(c, 53, 15, 55, 23, L1, rng, sets="steel")
    SX1, SZ1, SX2, SZ2 = 60, 10, 64, 13
    _shaft(c, SX1, SZ1, SX2, SZ2, 1, g, sump=L2 - 1)
    # ---------------- nível 2 (piso 8): rampa sob a cava, trecho alagado, realce rico, estação isolada
    fill(c, 46, L1 + 1, 39, 48, L1 + 4, 42, AIR)
    _stair_run(c, 36, 40, L2 + 1, L1, "east", "minecraft:cobblestone_stairs", 3)
    _chamber(c, 33, 40, 35, 48, L2, 4, rng, floor="minecraft:polished_andesite", light=None)
    put(c, 34, L2 + 3, 44, lantern(hanging=True))
    _drift(c, 36, 46, 48, 48, L2, rng, sets="steel")
    _drift(c, 49, 46, 56, 48, L2 - 2, rng, h=6, sets="steel", rails=False, floor=False, lamp=0)
    for x in range(49, 57):
        for z in range(46, 49):
            for y in range(L2 - 1, L2 + 2):
                if is_air(c, x, y, z):
                    put(c, x, y, z, WATER)
    _drift(c, 57, 46, 63, 48, L2, rng, sets="steel", lamp=0)
    for z in range(46, 49):
        put(c, 48, L2 + 1, z, slab("minecraft:polished_deepslate_slab"))
        put(c, 57, L2 + 1, z, slab("minecraft:polished_deepslate_slab"))
    _chamber(c, 64, 40, 78, 56, L2, 6, rng, floor=None, light=None)
    for x, z in ((67, 43), (72, 47), (67, 52), (75, 53)):
        _crib(c, x, z, L2 + 1, L2 + 6)
    _ore_faces(c, 63, L2, 39, 79, L2 + 7, 57, rng, ORES_DEEP, 0.08, 70,
               force=("minecraft:deepslate_diamond_ore", "minecraft:deepslate_diamond_ore"))
    _ore_cart(c, 70, L2 + 1, 55, "x", "minecraft:raw_copper_block")
    loot(c, 77, L2 + 1, 55, "p12_mine_core", facing="west")
    put(c, 77, L2 + 1, 54, lantern())
    _drift(c, 58, 17, 60, 45, L2, rng, sets="steel", broken=0.12)
    _collapse(c, 58, 26, 60, 31, L2, 4, rng, skull_at=(59, L2 + 1, 33))
    _station(c, 55, 8, 59, 16, L2, 4, rng, SX1 - 1, SZ1, SZ2)
    loot(c, 56, L2 + 1, 9, "p12_mine_workshop", barrel=True)
    _ore_cart(c, 57, L2 + 1, 15, "x", "minecraft:raw_copper_block")
    _station(c, 55, 9, 59, 14, L1, 4, rng, SX1 - 1, SZ1, SZ2)
    # ---------------- superfície: torre de extração de concreto com guincho Koepe no alto
    tw = Building(c, 56, 6, 70, 20, g, 5, 6, PLANT_CONCRETE, rng)
    tw.shell()
    tw.windows(pattern="pairs", floors=[1, 2, 3])
    tw.windows(pattern="ribbon", floors=[4])
    tw.entrance("south", 66, 2)
    tw.stair_core(58, 16, "x")
    fill(c, SX1, g, SZ1, SX2, g, SZ2, AIR)
    put(c, SX2, g, SZ1 + 1, S("minecraft:ladder", facing="west", waterlogged=False))
    for i in range(1, 5):
        fill(c, SX1, tw.fy(i), SZ1, SX2, tw.fy(i), SZ2, AIR)
    for i in range(5):
        y = tw.fy(i) + 1
        for x in range(SX1 - 1, SX2 + 2):
            for z in range(SZ1 - 1, SZ2 + 2):
                if (x in (SX1 - 1, SX2 + 1) or z in (SZ1 - 1, SZ2 + 1)) and (x, z) != (SX2 + 1, SZ1 + 1):
                    put(c, x, y, z, S(FENCE) if (x, z) != (SX1 - 1, SZ1 + 1) else S(GATE, facing="east", in_wall=False, open=False))
    top = tw.fy(4)
    _hcyl(c, "x", SX1 - 1, SX2 + 1, top + 3, (SZ1 + SZ2) // 2, 2, "minecraft:stripped_spruce_wood", cap=IND)
    for x in (SX1 - 2, SX2 + 2):
        fill(c, x, top + 1, (SZ1 + SZ2) // 2, x, top + 2, (SZ1 + SZ2) // 2, IND)
    fill(c, SX2 + 3, top + 1, SZ1, SX2 + 4, top + 4, SZ1 + 2, STEEL)
    put(c, SX2 + 2, top + 3, (SZ1 + SZ2) // 2, IND)
    _cage(c, SX1, SZ1, SX1 + 2, SZ2, L1, top)
    _console(c, 65, 15, 67, 15, top + 1, "north", rng)
    _mimic_wall(c, [(x, tw.wz1 + 1) for x in range(58, 61)], top + 1, 3, "south", rng, 0.25)
    loot(c, 69, top + 1, 18, "p12_deep_mine", facing="west")
    loot(c, 68, g + 1, 18, "p12_deep_mine", facing="west")
    for z in range(8, 15, 3):
        put(c, 68, g + 1, z, S("refurbished_furniture:spruce_storage_cabinet", facing="west", hinge="left", open=False))
    _lights_grid(c, tw.wx1 + 1, tw.wz1 + 1, tw.wx2 - 1, tw.wz2 - 1, tw.fy(1) - 1, HALL_LIGHT_OFF, 5)
    tw.flat_roof(details=True)
    put(c, 63, tw.top + 2, 13, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    # casa de transferência sobre o plano inclinado, galeria até o silo de carregamento
    hb = Building(c, 48, 49, 62, 62, g, 1, 12, STEEL_SHED, rng)
    hb.shell()
    _high_windows(hb, g + 7, 3, ("west", "south"), every=2)
    hb.entrance("south", 56, 2)
    fill(c, 50, g, 51, 52, g, 53, AIR)
    for z in range(51, 54):
        put(c, 49, g + 1, z, S(FENCE))
        put(c, 53, g + 1, z, S(FENCE))
    for x in range(52, 56):
        put(c, x, g + 1, 55, "minecraft:black_carpet")
    fill(c, 56, g + 1, 54, 57, g + 11, 56, STEEL)
    put(c, 58, g + 11, 56, "minecraft:black_carpet")
    _decal(c, 55, g + 2, 54, "north", "warning") if is_air(c, 55, g + 2, 54) else None
    loot(c, 60, g + 1, 52, "p12_mine_workshop", barrel=True)
    hb.flat_roof(details=False)
    _gallery(c, 63, 66, 56, g + 10, rng)
    _ore_bin(c, 67, 53, 73, 59, g, rng, 12, load="minecraft:raw_copper_block")
    _rails(c, 63, 56, 77, 56, g + 1, "x")
    _hopper_wagon(c, 68, g, 56, "x", "minecraft:raw_copper_block")
    _hopper_wagon(c, 63, g, 56, "x", "minecraft:gravel")
    _spoil_heap(c, 72, 45, g, 5, 5, rng, ("minecraft:raw_copper_block", "minecraft:gravel", "minecraft:coarse_dirt",
                                         "minecraft:tuff"))
    # vestiário e escritório, estacionamento, vias
    ob = Building(c, 61, 24, 76, 38, g, 2, 4, PLANT_OFFICE, rng)
    ob.shell()
    ob.windows(pattern="ribbon")
    ob.entrance("north", 70, 2)
    core2 = ob.stair_core(ob.wx1 + 1, ob.wz2 - 2, "x")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, g + 1, 3, "x", 2, 5, PLANT_OFFICE.interior, PLANT_OFFICE.door,
                  rng, ["locker", "bathroom", "clinic", "storage"], skip=core2, light=PLANT_OFFICE.light, wood="spruce")
    plan_corridor(c, ob.wx1 + 1, ob.wz1 + 1, ob.wx2 - 1, ob.wz2 - 1, ob.fy(1) + 1, 3, "x", 2, 5, PLANT_OFFICE.interior,
                  PLANT_OFFICE.door, rng, ["office", "archive", "office", "cafe"], skip=core2, light=PLANT_OFFICE.light,
                  wood="spruce", loot_rooms=["p12_mine_office"])
    _ensure_loot(c, ob.wx1 + 1, ob.fy(1) + 1, ob.wz1 + 1, ob.wx2 - 1, ob.fy(1) + 2, ob.wz2 - 1, "p12_mine_office")
    ob.flat_roof()
    _parking(c, 48, 25, 60, 37, g, rng, "x", cars=5)
    _road(c, 47, 21, 79, 23, g, "x", rng)
    _pave(c, 28, 2, 55, 4, g, "minecraft:gravel", rng, 0.1)
    _pave(c, 47, 2, 55, 20, g, "minecraft:gravel", rng, 0.1)
    _perimeter(c, 1, 1, 78, 70, g, gaps={(78, z) for z in range(21, 24)})
    _gate(c, 78, 20, g, "east")
    _gate(c, 78, 24, g, "east")
    for x, z, f in ((47, 8, "west"), (47, 44, "west"), (60, 40, "north")):
        _floodmast(c, x, z, g, 9, f)
    for x in range(50, 78, 9):
        street_lamp(c, x, g, 20, lit=False)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.32, trees=12, kinds=("spruce", "birch", "oak"))
    weather(c, rng, 0.5, box=(0, g, 0, c.sx - 1, c.sy - 1, c.sz - 1), roof_holes=True, glass_loss=0.4)
    weather(c, rng, 0.6, box=(0, 0, 0, c.sx - 1, g - 1, c.sz - 1), roof_holes=False, vegetation=False)
    weather(c, rng, 0.5, box=(X1 - 1, F[3], Z1 - 1, X2 + 1, g - 1, Z2 + 1), roof_holes=False, cobwebs=False)
    return _done(c)


# =============================================================================
# 5. COMPLEXO HIDRELÉTRICO — componentes
# =============================================================================
# O modelo traz o próprio trecho de vale (esporões rochosos, leito e margens). Os níveis de
# água nas bordas do modelo ficam no nível do rio do mundo (R), então nada transborda pelas
# bordas: na variante A o reservatório foi esvaziado e o rio passa pela descarga de fundo;
# na variante B o reservatório superior fica fechado dentro do morro.

EXTRA_LOOT.update({
    # --- Hidrelétrica (Era III–IV: cobre, eletro, componentes do IE; o melhor fica na ponte rolante)
    "p12_hydro_core": {"type": "minecraft:chest", "pools": [
        _lp(4, 6, [("immersiveengineering:wirecoil_copper", 16, 2, 5), ("immersiveengineering:wirecoil_electrum", 8, 1, 3),
                   ("immersiveengineering:ingot_electrum", 10, 2, 5), ("immersiveengineering:ingot_constantan", 10, 2, 5),
                   ("immersiveengineering:component_steel", 12, 1, 3), ("immersiveengineering:plate_copper", 14, 3, 8),
                   ("create:precision_mechanism", 6, 1, 1), ("immersiveengineering:insulating_glass", 8, 2, 6),
                   ("minecraft:copper_ingot", 16, 6, 16)]),
        _bonus([("ascension:ancient_telemetry_chip", 30), ("immersiveengineering:toolupgrade_drill_waterproof", 10), (None, 60)])]},
    "p12_hydro_control": {"type": "minecraft:chest", "pools": [
        _lp(3, 5, [("immersiveengineering:component_electronic", 14, 1, 3), ("immersiveengineering:electron_tube", 14, 2, 5),
                   ("create:electron_tube", 10, 1, 3), ("minecraft:paper", 18, 4, 12), ("minecraft:redstone", 16, 4, 12),
                   ("minecraft:clock", 6, 1, 1), ("minecraft:compass", 6, 1, 1), ("minecraft:map", 6, 1, 1)]),
        _bonus([("ascension:ancient_telemetry_chip", 15), (None, 85)])]},
})

MUD_MIX = ["minecraft:mud", "minecraft:mud", "minecraft:packed_mud", "minecraft:clay", "minecraft:coarse_dirt",
           "minecraft:gravel"]


def _valley(c, g, R, bed, rng, ridges, channel, falloff=40.0, zc=36):
    """Trecho de vale: base maciça até g, esporões em crista (lista de (x_pico, largura, altura))
    que afinam para as bordas, e canal do rio (x1, x2) com leito em `bed` e água até R."""
    fill(c, 0, 0, 0, c.sx - 1, 0, c.sz - 1, DEEPSLATE)
    fill(c, 0, 1, 0, c.sx - 1, g - 2, c.sz - 1, "minecraft:stone")
    fill(c, 0, g - 1, 0, c.sx - 1, g - 1, c.sz - 1, "minecraft:dirt")
    fill(c, 0, g, 0, c.sx - 1, g, c.sz - 1, "minecraft:grass_block")
    heights = {}
    for x in range(c.sx):
        for z in range(c.sz):
            h = g
            fz = max(0.0, 1 - (abs(z - zc) / falloff) ** 2)
            for px, half, top in ridges:
                d = abs(x - px)
                if d <= half:
                    hh = g + (top - g) * (1 - (d / half) ** 1.6) * (0.25 + 0.75 * fz)
                    h = max(h, int(round(hh + rng.uniform(-0.6, 0.6))))
            heights[(x, z)] = h
            if h > g:
                fill(c, x, g, z, x, h - 2, z, "minecraft:stone")
                put(c, x, h - 1, z, "minecraft:dirt" if h - g > 3 else "minecraft:stone")
                put(c, x, h, z, "minecraft:grass_block" if rng.random() > 0.15 else "minecraft:stone")
    x1, x2 = channel
    for x in range(x1, x2 + 1):
        b = bed + 1 if x in (x1, x2) else bed
        for z in range(c.sz):
            put(c, x, b, z, "minecraft:gravel" if rng.random() < 0.6 else "minecraft:sand")
            fill(c, x, b + 1, z, x, R, z, WATER)
            fill(c, x, R + 1, z, x, g, z, AIR)
            heights[(x, z)] = R
    return heights


def _penstock(c, x, z1, y1, z2, y2, r=1, block=STEEL):
    """Conduto forçado inclinado ao longo de z (de (z1, y1) a (z2, y2)), seção em cruz de raio r."""
    n = max(1, abs(z2 - z1))
    for i in range(n + 1):
        z = z1 + (1 if z2 > z1 else -1) * i
        y = round(y1 + (y2 - y1) * i / n)
        for dy, dx in _circle(r):
            put(c, x + dx, y + dy, z, block)
        if i % 6 == 0:
            fill(c, x - r - 1, y - r - 1, z, x + r + 1, y - r - 1, z, CONC)


def _hydro_unit(c, x, z, g, rng, opened=False):
    """Unidade geradora cenográfica: carcaça do gerador, excitatriz, guarda-corpo e, se aberta,
    o poço da turbina exposto sob o piso."""
    if opened:
        _vcyl(c, x, z, g - 4, g, 2.6, CONC_R, inner=AIR)
        fill(c, x - 1, g - 4, z - 1, x + 1, g - 4, z + 1, IND)
        put(c, x, g - 3, z, STEEL)
        _rails_around(c, [(x + dx, z + dz) for dx, dz in _circle(2.6)], g)
        return
    _vcyl(c, x, z, g + 1, g + 2, 3.0, "immersiveengineering:sheetmetal_colored_blue", inner=IRON_SHEET)
    _vcyl(c, x, z, g + 3, g + 3, 2.0, IRON_SHEET, inner=STEEL)
    fill(c, x, g + 4, z, x, g + 5, z, "immersiveengineering:sheetmetal_colored_yellow")
    put(c, x, g + 6, z, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for dx, dz in ((4, 0), (-4, 0), (0, 4), (0, -4)):
        if rng.random() < 0.7:
            put(c, x + dx, g + 1, z + dz, S("refurbished_furniture:workbench", facing="north", powered=False)
                if dz == 4 else S("alexscaves:metal_barrel", facing="up", open=False))


def _gantry_crane(c, x1, x2, zr1, zr2, y, bridge_x, rng, hook_to=None, cab=None):
    """Ponte rolante: vigas de rolamento ao longo de x (em zr1 e zr2, altura y), ponte em bridge_x
    com carro, corrente e gancho; cab=(x, z) cria a plataforma da cabine (anda-se em y+1)."""
    for z in (zr1, zr2):
        fill(c, x1, y, z, x2, y, z, IND)
    for bx in (bridge_x, bridge_x + 1):
        fill(c, bx, y, zr1, bx, y, zr2, "immersiveengineering:sheetmetal_colored_yellow")
    fill(c, bridge_x - 1, y + 1, (zr1 + zr2) // 2 - 1, bridge_x + 2, y + 1, (zr1 + zr2) // 2 + 1, IND)
    if hook_to:
        hx, hz, hy = hook_to
        fill(c, hx, hy + 1, hz, hx, y - 1, hz, S("minecraft:chain", axis="y"))
    if cab:
        cx, cz = cab
        fill(c, cx - 2, y, cz - 1, cx + 2, y, cz + 1, IND)
        cells = [(x, z) for x in range(cx - 2, cx + 3) for z in range(cz - 1, cz + 2)]
        walk = cells + [(x, zr2) for x in range(x1, x2 + 1)]
        _rails_around(c, walk, y)
        for x, z in walk:
            protect(c, (x, y + 1, z), (x, y + 2, z))


def _stoplog_gantry(c, x, z1, z2, y, drop):
    """Pórtico de comportas ensecadeiras sobre o coroamento, com uma comporta presa no guincho."""
    for z in (z1, z2):
        fill(c, x, y + 1, z, x, y + 6, z, _girder())
        fill(c, x + 3, y + 1, z, x + 3, y + 6, z, _girder())
    fill(c, x, y + 7, z1 - 2, x + 3, y + 7, z2, "immersiveengineering:sheetmetal_colored_yellow")
    put(c, x + 1, y + 8, z1 - 2, IND)
    fill(c, x + 1, drop + 1, z1 - 2, x + 1, y + 6, z1 - 2, S("minecraft:chain", axis="y"))
    fill(c, x, drop - 1, z1 - 2, x + 3, drop, z1 - 2, IRON_SHEET)
    for z in (z1, z2):
        _rails(c, x - 6, z, x + 9, z, y + 1, "x", bed=CONC)


def build_hydroelectric_dam_a() -> StructureCanvas:
    """Barragem de gravidade com vertedouro de comportas e casa de força ao pé, 92 x 76.

    História: rachaduras na galeria de inspeção obrigaram a esvaziar o reservatório; a
    descarga de fundo ficou aberta e o rio voltou a correr por ela. O leito do lago virou
    lamaçal com um barco encalhado e a marca da antiga linha d'água ainda risca os morros.
    A unidade 3 estava desmontada para manutenção: o rotor ficou pendurado na ponte rolante,
    e a caixa de peças finas ficou na plataforma da cabine, lá em cima."""
    rng = random.Random(120205)
    g, R, bed = 11, 10, 5
    c = StructureCanvas(92, 44, 76)
    H = _valley(c, g, R, bed, rng, [(12, 13, 34), (79, 13, 34)], (38, 53))
    CREST = 27
    WL = 25   # antiga linha d'água
    # leito do reservatório esvaziado (montante) e marca da linha d'água nos morros
    for x in range(c.sx):
        for z in range(0, 30):
            h = H[(x, z)]
            if 38 <= x <= 53:
                continue
            if h <= WL:
                put(c, x, h, z, rng.choice(MUD_MIX) if h <= g + 1 else rng.choice(["minecraft:stone", "minecraft:gravel",
                                                                                      "minecraft:mud", "minecraft:tuff"]))
                if rng.random() < 0.06:
                    put(c, x, h + 1, z, "minecraft:dead_bush")
            elif h <= WL + 1:
                put(c, x, h, z, "minecraft:coarse_dirt")
    # ---------------- barragem: face de montante vertical em z = 30, coroamento 30..35, jusante inclinada
    def face_z(y):
        return 35 + int((CREST - 1 - y) * 0.55)
    DX1, DX2 = 4, 87
    for x in range(DX1, DX2 + 1):
        for y in range(1, CREST + 1):
            zf = face_z(y) if y < CREST else 35
            for z in range(30, zf + 1):
                put(c, x, y, z, CONC if y > WL else CONC_L if (x + y) % 5 else "minecraft:mossy_cobblestone")
        for y in range(CREST + 1, 44):
            for z in range(30, 36):
                put(c, x, y, z, AIR)
    # o rio passa pela descarga de fundo aberta
    for x in range(42, 50):
        for z in range(28, face_z(bed) + 2):
            for y in range(bed + 1, R + 1):
                put(c, x, y, z, WATER)
            put(c, x, bed, z, CONC_R)
        for z in range(30, 32):
            put(c, x, R + 1, z, IND)
    # vertedouro: soleira em 22, pilares a cada 4, comportas (uma arrancada), rápido em degraus
    SP1, SP2, SILL = 38, 54, 22
    for x in range(SP1, SP2 + 1):
        pier = (x - SP1) % 4 == 0
        if pier:
            continue
        for z in range(30, 36):
            fill(c, x, SILL + 1, z, x, CREST - 1, z, AIR)
        if x not in (47, 48, 49):
            fill(c, x, SILL + 1, 31, x, CREST - 2, 31, IRON_SHEET if (x + SILL) % 3 else "factory_blocks:vrust")
        for y in range(R + 1, SILL + 1):
            zf = face_z(y)
            if is_air(c, x, y + 1, zf):
                put(c, x, y, zf, stair("immersiveengineering:stairs_concrete", "north"))
    for x in range(SP1, SP2 + 1, 4):
        fill(c, x, CREST - 1, 29, x, CREST + 1, 29, CONC_T)
    fill(c, SP1 + 1, CREST, 30, SP2 - 1, CREST, 35, CONC_R)
    # bacia de dissipação com dentes, abaixo do vertedouro
    for x in range(39, 53):
        for z in range(face_z(bed) + 1, 58):
            fill(c, x, 3, z, x, 3, z, CONC_R)
            fill(c, x, 4, z, x, R, z, WATER)
    for z in (50, 54):
        for x in range(40, 53, 3):
            fill(c, x, 4, z, x, 5, z, CONC_R)
    # coroamento: pista, parapeitos, postes, pórtico de ensecadeiras
    _pave(c, DX1, 30, DX2, 35, CREST, ASPHALT, rng, 0.06)
    for x in range(DX1, DX2 + 1):
        for z in (30, 35):
            put(c, x, CREST + 1, z, S("minecraft:andesite_wall"))
        if x % 3 == 0:
            put(c, x, CREST, 32 + (x % 2), "minecraft:white_concrete")
    for x in range(8, 86, 10):
        street_lamp(c, x, CREST, 34, lit=False)
    _stoplog_gantry(c, 30, 31, 34, CREST, 14)
    # galeria de inspeção dentro da barragem (piso 12), com gotejamento
    GZ = 38
    for x in range(14, 81):
        fill(c, x, g + 1, GZ, x, g + 3, GZ + 1, AIR)
        put(c, x, g, GZ, CONC_T)
        put(c, x, g, GZ + 1, S("minecraft:iron_trapdoor", facing="north", half="top", open=False, powered=False,
                               waterlogged=False) if x % 5 == 0 else CONC_T)
        if x % 7 == 3:
            put(c, x, g + 3, GZ + 1, S("minecraft:pointed_dripstone", thickness="tip", vertical_direction="down", waterlogged=False))
        if x % 9 == 0:
            put(c, x, g + 3, GZ, HALL_LIGHT_OFF if x % 2 else HALL_LIGHT)
    for x in range(20, 80, 7):
        put(c, x, g + 2, GZ - 1, "factory_blocks:gcircuit" if x % 2 else "factory_blocks:pgcircuit")
    loot(c, 62, g + 1, GZ - 1, "p12_hydro_dam", facing="south")
    # ---------------- torre de escadas (pé da barragem ao coroamento), lado oeste
    st = Building(c, 6, 36, 14, 46, g, 5, 4, PLANT_CONCRETE, rng)
    st.shell()
    st.stair_core(8, 39, "z")
    st.windows(("south", "west"), floors=[1, 2, 3, 4], pattern="pairs")
    st.entrance("south", 11, 2)
    fill(c, st.wx2, g + 1, GZ, st.wx2, g + 2, GZ + 1, AIR)
    protect(c, (st.wx2, g + 1, GZ), (st.wx2, g + 1, GZ + 1))
    fill(c, 10, st.fy(4) + 1, st.wz1, 11, st.fy(4) + 2, st.wz1, AIR)
    protect(c, (10, st.fy(4) + 1, st.wz1), (11, st.fy(4) + 1, st.wz1))
    fill(c, 9, CREST, 36, 12, CREST, 36, CONC)
    st.flat_roof(details=False)
    # ---------------- terraço da casa de força (corte no esporão oeste)
    for x in range(6, 38):
        for z in range(47, 76):
            if H[(x, z)] > g:
                fill(c, x, g + 1, z, x, H[(x, z)] + 1, z, AIR)
                put(c, x, g, z, "minecraft:gravel" if rng.random() < 0.3 else "minecraft:grass_block")
    for z in range(47, 76):
        for y in range(g + 1, g + 12):
            if not is_air(c, 5, y, z) or H[(4, z)] > y:
                put(c, 5, y, z, CONC)
    # condutos forçados expostos na face de jusante
    for px in (18, 24, 30):
        _penstock(c, px, 39, 20, 48, 15, 1)
    # casa de força: salão das máquinas com ponte rolante
    ph = Building(c, 10, 47, 37, 66, g, 1, 14, PLANT_CONCRETE, rng, bay=4)
    ph.shell()
    _high_windows(ph, g + 7, 4, ("south", "east"), every=1)
    ph.entrance("south", 32, 2)
    _roller_door(c, [(x, ph.wz2) for x in range(14, 19)], g + 1, g + 6, open_rows=0)
    for px in (18, 24, 30):
        for dy, dx in _circle(1):
            put(c, px + dx, 15 + dy, ph.wz1, STEEL)
    _hydro_unit(c, 18, 56, g, rng)
    _hydro_unit(c, 24, 56, g, rng)
    _hydro_unit(c, 30, 56, g, rng, opened=True)
    _vcyl(c, 30, 56, g + 6, g + 6, 2.0, STEEL, inner=IND)
    _gantry_crane(c, ph.wx1 + 1, ph.wx2 - 1, ph.wz1 + 1, ph.wz2 - 1, g + 11, 29, rng, hook_to=(30, 56, g + 6),
                  cab=(31, ph.wz2 - 2))
    _ladder(c, ph.wx1 + 1, ph.wz2 - 1, g + 1, g + 11, "east")
    loot(c, 32, g + 12, ph.wz2 - 2, "p12_hydro_core", facing="west")
    for z in range(50, 64, 4):
        put(c, ph.wx2 - 1, g + 1, z, S("alexscaves:metal_barrel", facing="up", open=False))
    _lights_grid(c, ph.wx1 + 1, ph.wz1 + 1, ph.wx2 - 1, ph.wz2 - 3, g + 13, HALL_LIGHT, 6, rng, HALL_LIGHT_OFF, 0.6)
    _decal(c, 24, g + 3, ph.wz1 + 1, "south", "electrical")
    ph.flat_roof(details=True)
    # saídas dos tubos de sucção no rio
    for z in (52, 56, 60):
        fill(c, ph.x2 + 1, bed + 1, z - 1, ph.x2 + 1, bed + 3, z + 1, CONC_R)
        fill(c, ph.x2 + 1, bed + 1, z, ph.x2 + 1, bed + 2, z, WATER)
    # anexo de controle (2 pavimentos): sala de comando em cima
    ab = Building(c, 10, 67, 27, 75, g, 2, 4, PLANT_OFFICE, rng)
    ab.shell()
    ab.windows(pattern="ribbon")
    ab.entrance("east", 71, 2)
    core = ab.stair_core(ab.wx1 + 1, ab.wz1 + 1, "x")
    plan_corridor(c, ab.wx1 + 1, ab.wz1 + 1, ab.wx2 - 1, ab.wz2 - 1, g + 1, 3, "x", 2, 4, PLANT_OFFICE.interior, PLANT_OFFICE.door,
                  rng, ["workshop", "locker", "bathroom"], skip=core, light=PLANT_OFFICE.light, wood="spruce", both_sides=False)
    cy1 = ab.fy(1) + 1
    _console(c, ab.wx1 + 8, ab.wz1 + 3, ab.wx2 - 3, ab.wz1 + 3, cy1, "north", rng)
    _mimic_wall(c, [(x, ab.wz1 + 1) for x in range(ab.wx1 + 8, ab.wx2 - 1)], cy1, 3, "south", rng, 0.3)
    _chairs_scattered(c, [(x, ab.wz1 + 4) for x in range(ab.wx1 + 9, ab.wx2 - 3, 3)], cy1, rng)
    loot(c, ab.wx2 - 1, cy1, ab.wz2 - 1, "p12_hydro_control", facing="west")
    _papers(c, ab.wx1 + 4, ab.wz1 + 1, ab.wx2 - 1, ab.wz2 - 1, cy1, rng, 0.08)
    ab.flat_roof()
    # ---------------- reservatório esvaziado: torre de tomada d'água, ponte, barco encalhado, boia
    tx1, tz1 = 26, 17
    fill(c, tx1, g, tz1, tx1 + 5, CREST + 1, tz1 + 5, CONC)
    fill(c, tx1 + 1, g + 1, tz1 + 1, tx1 + 4, CREST + 3, tz1 + 4, AIR)
    for y in range(g + 1, WL):
        for x in range(tx1 + 1, tx1 + 5):
            put(c, x, y, tz1, S("minecraft:iron_bars")) if y % 4 else None
    _ladder(c, tx1 + 1, tz1 + 4, g + 1, CREST + 1, "north")
    walls(c, tx1, CREST + 2, tz1, tx1 + 5, CREST + 4, tz1 + 5, CONC_T)
    fill(c, tx1, CREST + 5, tz1, tx1 + 5, CREST + 5, tz1 + 5, "immersiveengineering:slab_concrete")
    fill(c, tx1 + 1, CREST + 1, tz1 + 1, tx1 + 4, CREST + 1, tz1 + 4, "factory_blocks:grate")
    fill(c, tx1 + 2, CREST + 2, tz1 + 5, tx1 + 3, CREST + 3, tz1 + 5, AIR)
    protect(c, (tx1 + 2, CREST + 2, tz1 + 5), (tx1 + 3, CREST + 2, tz1 + 5))
    fill(c, tx1 + 2, CREST + 1, tz1 + 6, tx1 + 3, CREST + 1, 29, CONC)
    for z in range(tz1 + 6, 30):
        put(c, tx1 + 1, CREST + 2, z, S(FENCE))
        put(c, tx1 + 4, CREST + 2, z, S(FENCE))
    fill(c, tx1 + 2, CREST + 2, 30, tx1 + 3, CREST + 2, 30, AIR)
    put(c, tx1 + 2, CREST + 1, 30, CONC)
    put(c, tx1 + 3, CREST + 1, 30, CONC)
    for x in (tx1 + 2, tx1 + 3):
        fill(c, x, CREST + 2, tz1 + 2, x, CREST + 2, tz1 + 2, S("minecraft:chain", axis="y"))
    put(c, tx1 + 1, CREST + 2, tz1 + 1, S("minecraft:lever", face="floor", facing="south", powered=False))
    loot(c, tx1 + 4, CREST + 2, tz1 + 1, "p12_hydro_dam", facing="west")
    _hcyl(c, "z", tz1 + 6, 29, g + 2, tx1 + 2, 1, STEEL)
    # barco encalhado e linha de boias caída na lama
    bx = 33
    for k in range(7):
        for w in (-1, 1):
            put(c, bx + w, g + 1, 6 + k, "minecraft:spruce_planks")
        put(c, bx, g + 1, 6 + k, "minecraft:spruce_planks" if k in (0, 6) else "minecraft:mud")
    for w in (-1, 1):
        put(c, bx + w, g + 2, 8, S("minecraft:spruce_fence"))
    put(c, bx, g + 2, 5, S("minecraft:spruce_trapdoor", facing="north", half="bottom", open=True))
    for x in range(20, 72, 2):
        if 38 <= x <= 53 or 24 <= x <= 33:
            continue
        hz = H[(x, 22)]
        put(c, x, hz + 1, 22, S("alexscaves:rusty_barrel", facing="up", open=False) if x % 6 == 0 else S("minecraft:chain", axis="x"))
    # ---------------- margem leste: terraço da subestação, estrada e estacionamento
    for x in range(54, 90):
        for z in range(50, 76):
            if H[(x, z)] > g:
                fill(c, x, g + 1, z, x, H[(x, z)] + 1, z, AIR)
                put(c, x, g, z, "minecraft:gravel" if x >= 62 else "minecraft:grass_block")
    for z in range(50, 76):
        for y in range(g + 1, max(H[(90, z)], H[(91, z)]) + 1):
            put(c, 90, y, z, CONC)
    for x in range(62, 91):
        for y in range(g + 1, H[(x, 49)] + 1):
            put(c, x, y, 49, CONC)
    # saída leste da galeria de inspeção até o pátio da subestação
    fill(c, 79, g + 1, GZ + 2, 80, g + 3, 52, AIR)
    for z in range(GZ + 2, 53):
        put(c, 79, g, z, CONC_T)
        put(c, 80, g, z, CONC_T)
        if z % 5 == 0:
            put(c, 79, g + 3, z, lantern(hanging=True))
    for tx in (66, 72, 78):
        _transformer(c, tx, 56, g, "z", "gray")
    _pylon(c, 70, 68, g, 18, 5, "x")
    _pylon(c, 84, 68, g, 18, 5, "x")
    _perimeter(c, 62, 51, 88, 74, g, gaps={(62, z) for z in range(60, 63)} | {(79, 51), (80, 51)})
    _road(c, 55, 46, 59, 75, g, "z", rng)
    _parking(c, 28, 67, 36, 75, g, rng, "z", cars=2)
    truck(c, 57, g, 70, "north", "white", rng)
    for x, z, f in ((60, 50, "north"), (38, 66, "east")):
        _floodmast(c, x, z, g, 8, f)
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.3, trees=8, kinds=("oak", "birch", "spruce"))
    for x in range(2, c.sx - 2):
        for z in range(2, c.sz - 2):
            h = H[(x, z)]
            if h > WL + 1 and get(c, x, h, z) == "minecraft:grass_block" and is_air(c, x, h + 1, z) and rng.random() < 0.05:
                if rng.random() < 0.3:
                    tree(c, x, h + 1, z, rng.choice(["spruce", "birch"]), rng)
                else:
                    plant(c, x, h + 1, z, rng.choice(["minecraft:short_grass", "minecraft:fern", "minecraft:tall_grass"]))
    weather(c, rng, 0.45, roof_holes=False, glass_loss=0.4)
    weather(c, rng, 0.3, box=(6, g, 36, 37, c.sy - 1, 75), roof_holes=True, vegetation=False, cobwebs=False)
    return _done(c)


def _penstock_x(c, x1, y1, x2, y2, z, r=1, block=STEEL):
    """Conduto forçado inclinado ao longo de x, com selas de concreto a cada 5 até o terreno."""
    n = max(1, abs(x2 - x1))
    for i in range(n + 1):
        x = x1 + (1 if x2 > x1 else -1) * i
        y = round(y1 + (y2 - y1) * i / n)
        for dy, dz in _circle(r):
            put(c, x, y + dy, z + dz, block)
        if i % 5 == 2:
            yy = y - r - 1
            while yy > 0 and is_air(c, x, yy, z):
                put(c, x, yy, z, CONC)
                yy -= 1


def build_hydroelectric_dam_b() -> StructureCanvas:
    """Usina de alta queda com barragem em arco, 88 x 80: reservatório superior fechado no maciço,
    conduto forçado descendo a encosta com a escadaria ao lado, casa de força de tijolo na
    margem do rio e rápido de concreto pela ravina.

    História: a usina foi desligada às pressas quando o conduto rachou; a comporta da tomada
    ficou fechada, o reservatório continua cheio e a casa de força seca. Uma das turbinas
    estava aberta na bancada, com a ponte rolante parada em cima. A caixa de peças finas ficou
    na casinha da comporta, no meio do lago, ao fim da passarela."""
    rng = random.Random(120215)
    g, R, bed = 11, 10, 5
    c = StructureCanvas(88, 58, 80)
    _valley(c, g, R, bed, rng, [], (6, 19))
    MX, MZ, RX, RZ = 60, 40, 28.0, 26.0
    RIM, WATER_Y, FLOOR = 36, 31, 20
    H = {}
    for x in range(c.sx):
        for z in range(c.sz):
            d = math.sqrt(((x - MX) / RX) ** 2 + ((z - MZ) / RZ) ** 2)
            h = g if d >= 1.0 else RIM if d <= 0.72 else int(round(RIM - (d - 0.72) / 0.28 * (RIM - g) + rng.uniform(-0.7, 0.7)))
            h = max(g, min(RIM, h))
            H[(x, z)] = h
            if h > g:
                fill(c, x, g, z, x, h - 1, z, "minecraft:stone")
                put(c, x, h, z, "minecraft:grass_block" if h < RIM or rng.random() > 0.2 else "minecraft:coarse_dirt")
    AX, AZ = 58, 40

    def arc_r(x, z):
        return math.sqrt((x - AX) ** 2 + (z - AZ) ** 2)

    def bowl(x, z):
        return ((x - 62) / 14.0) ** 2 + ((z - 40) / 11.0) ** 2 <= 1.0 or (arc_r(x, z) < 11.5 and x >= 44 and 33 <= z <= 47)
    # ravina de jusante: rápido de concreto em degraus até a margem
    for x in range(28, 46):
        yf = g + max(0, round((x - 30) * 8 / 12))
        for z in range(33, 48):
            if z in (33, 47):
                fill(c, x, yf + 1, z, x, RIM, z, AIR) if x < 30 else None
                continue
            fill(c, x, yf + 1, z, x, RIM + 1, z, AIR)
            nxt = g + max(0, round((x + 1 - 30) * 8 / 12))
            put(c, x, yf, z, stair("immersiveengineering:stairs_concrete", "east") if nxt > yf and 38 <= z <= 42 else
                CONC if 38 <= z <= 42 else rng.choice(["minecraft:stone", "minecraft:gravel", "minecraft:cobblestone"]))
            fill(c, x, g, z, x, yf - 1, z, "minecraft:stone") if yf > g else None
        for z in (38, 42):
            put(c, x, yf + 1, z, S("minecraft:andesite_wall")) if x % 2 else None
    # reservatório
    for x in range(30, 80):
        for z in range(26, 55):
            if bowl(x, z):
                fill(c, x, FLOOR, z, x, FLOOR, z, rng.choice(["minecraft:mud", "minecraft:gravel", "minecraft:clay"]))
                fill(c, x, FLOOR + 1, z, x, WATER_Y, z, WATER)
                fill(c, x, WATER_Y + 1, z, x, RIM + 2, z, AIR)
                H[(x, z)] = WATER_Y
    # barragem em arco (anel 11.5..14.5 do centro AX, AZ), coroamento em RIM com parapeitos
    for x in range(38, 54):
        for z in range(26, 55):
            rr = arc_r(x, z)
            if 11.5 <= rr <= 14.5 and x <= 52:
                fill(c, x, g + 1, z, x, RIM, z, CONC if (x + z) % 7 else CONC_T)
                if rr < 12.4 or rr > 13.6:
                    put(c, x, RIM + 1, z, S("minecraft:andesite_wall"))
                else:
                    put(c, x, RIM, z, ASPHALT if rng.random() > 0.06 else "minecraft:gravel")
                if 38 <= z <= 42:
                    fill(c, x, WATER_Y + 1, z, x, RIM - 1, z, AIR)
                    if rr < 12.0 and z != 40:
                        fill(c, x, WATER_Y + 1, z, x, RIM - 2, z, IRON_SHEET)
                for y in range(g + 2, WATER_Y, 3):
                    if rr > 14.0 and rng.random() < 0.15:
                        _vines_on(c, x - 1, y, z, x - 1, y, z, rng, 1.0)
    for x, z in ((46, 35), (44, 45), (45, 40)):
        put(c, x, 26, z, S("minecraft:pointed_dripstone", thickness="tip", vertical_direction="down", waterlogged=False)) \
            if is_air(c, x, 26, z) else None
    _tower_crane(c, 47, 53, RIM, 12, 9, "x", -1, rng)
    # tomada d'água: torre no lago, passarela até a margem sul, casinha da comporta
    tx1, tz1 = 59, 44
    fill(c, tx1, FLOOR, tz1, tx1 + 4, RIM, tz1 + 4, CONC)
    fill(c, tx1 + 1, FLOOR + 1, tz1 + 1, tx1 + 3, WATER_Y, tz1 + 3, WATER)
    fill(c, tx1 + 1, WATER_Y + 1, tz1 + 1, tx1 + 3, RIM - 1, tz1 + 3, AIR)
    for y in range(FLOOR + 2, WATER_Y, 3):
        for z in range(tz1 + 1, tz1 + 4):
            put(c, tx1, y, z, S("minecraft:iron_bars"))
    fill(c, tx1 + 1, RIM, tz1 + 1, tx1 + 3, RIM, tz1 + 3, "factory_blocks:grate")
    walls(c, tx1, RIM + 1, tz1, tx1 + 4, RIM + 3, tz1 + 4, CONC_T)
    fill(c, tx1, RIM + 4, tz1, tx1 + 4, RIM + 4, tz1 + 4, "immersiveengineering:slab_concrete")
    for x in (tx1 + 1, tx1 + 3):
        put(c, x, RIM + 2, tz1, "minecraft:light_blue_stained_glass")
    fill(c, tx1 + 2, RIM + 1, tz1 + 4, tx1 + 2, RIM + 2, tz1 + 4, AIR)
    protect(c, (tx1 + 2, RIM + 1, tz1 + 4), (tx1 + 2, RIM + 2, tz1 + 4))
    put(c, tx1 + 1, RIM + 1, tz1 + 1, S("minecraft:chain", axis="y"))
    put(c, tx1 + 3, RIM + 1, tz1 + 2, S("minecraft:lever", face="floor", facing="west", powered=False))
    loot(c, tx1 + 1, RIM + 1, tz1 + 3, "p12_hydro_core", facing="east")
    cz1 = tz1 + 5
    cz2 = next(z for z in range(cz1, c.sz) if not bowl(tx1 + 2, z)) - 1
    _catwalk(c, tx1 + 2, cz1, tx1 + 2, cz2, RIM - 1)
    for z in range(cz1, cz2 + 1):
        protect(c, (tx1 + 2, RIM, z), (tx1 + 2, RIM + 1, z))
    # casa da válvula no alto da encosta e conduto forçado descendo até a casa de força
    vb = Building(c, 61, 53, 69, 61, RIM, 1, 5, PLANT_CONCRETE, rng)
    for x in range(61, 70):
        for z in range(53, 62):
            yy = RIM - 1
            while yy > g and is_air(c, x, yy, z):
                put(c, x, yy, z, CONC if x in (61, 69) or z in (53, 61) else "minecraft:stone")
                yy -= 1
            put(c, x, RIM, z, CONC)
    vb.shell()
    vb.entrance("west", 58, 2)
    vb.entrance("north", 65, 2)
    _hcyl(c, "x", 63, 67, RIM + 2, 56, 1, IND, cap=STEEL)
    put(c, 65, RIM + 4, 56, S("minecraft:chain", axis="y"))
    for z in (58, 59):
        put(c, 66, RIM + 1, z, S("refurbished_furniture:workbench", facing="west", powered=False))
    loot(c, 67, RIM + 1, 59, "p12_hydro_dam", facing="west")
    vb.flat_roof(details=False)
    _stair_run(c, 37, 58, g + 1, RIM, "east", "minecraft:polished_andesite_stairs", 2, support="minecraft:stone")
    for k, x in enumerate(range(37, 61)):
        if k % 6 == 3:
            put(c, x, g + k + 4, 58, lantern(hanging=True)) if not is_air(c, x, g + k + 5, 58) else None
    _penstock_x(c, 36, g + 3, 62, RIM + 2, 56, 1)
    # casa de força de tijolo: duas unidades de eixo horizontal, ponte rolante
    ph = Building(c, 20, 50, 36, 68, g, 1, 12, BRICK_WORKS, rng, bay=4)
    ph.shell()
    ph.windows(("west", "south"), h=5, pattern="pairs")
    ph.entrance("north", 26, 2)
    for zz in (55, 61):
        _hcyl(c, "x", 23, 28, g + 3, zz, 2, "immersiveengineering:sheetmetal_colored_red", cap=IRON_SHEET)
        _hcyl(c, "x", 29, 31, g + 3, zz, 2.5, STEEL, cap=IND)
        _hcyl(c, "x", 32, 34, g + 3, zz, 1, STEEL)
    fill(c, 34, g + 3, 55, 34, g + 3, 61, STEEL)
    put(c, ph.wx2, g + 3, 56, STEEL)
    for x in range(29, 32):
        fill(c, x, g + 1, 60, x, g + 5, 62, AIR)
    fill(c, 29, g + 1, 61, 31, g + 1, 61, IND)
    _gantry_crane(c, ph.wx1 + 1, ph.wx2 - 1, ph.wz1 + 1, ph.wz2 - 1, g + 9, 29, rng, hook_to=(30, 61, g + 4),
                  cab=(25, ph.wz2 - 2))
    _hcyl(c, "x", 29, 31, g + 5, 61, 1, STEEL)
    _ladder(c, ph.wx1 + 1, ph.wz2 - 1, g + 1, g + 9, "east")
    put(c, 26, g + 10, ph.wz2 - 2, S("alexscaves:metal_barrel", facing="up", open=False))
    _lights_grid(c, ph.wx1 + 1, ph.wz1 + 2, ph.wx2 - 1, ph.wz2 - 3, g + 11, HALL_LIGHT, 5, rng, HALL_LIGHT_OFF, 0.6)
    for z in range(52, 66, 3):
        put(c, ph.wx1 + 1, g + 1, z, S("alexscaves:rusty_barrel", facing="up", open=False)) if z not in (64, 65) else None
    _decal(c, 33, g + 3, ph.wz1 + 1, "south", "electrical")
    ph.flat_roof(details=True)
    for zz in (55, 61):
        fill(c, 19, bed + 1, zz - 1, 19, bed + 3, zz + 1, CONC_R)
        put(c, 19, bed + 2, zz, WATER)
    # anexo de comando
    ab = Building(c, 20, 69, 34, 78, g, 2, 4, PLANT_OFFICE, rng)
    ab.shell()
    ab.windows(pattern="ribbon")
    ab.entrance("east", 73, 2)
    core = ab.stair_core(ab.wx1 + 1, ab.wz1 + 1, "x")
    plan_corridor(c, ab.wx1 + 1, ab.wz1 + 1, ab.wx2 - 1, ab.wz2 - 1, g + 1, 3, "x", 2, 4, PLANT_OFFICE.interior, PLANT_OFFICE.door,
                  rng, ["locker", "bathroom", "storage"], skip=core, light=PLANT_OFFICE.light, wood="spruce")
    cy1 = ab.fy(1) + 1
    _console(c, ab.wx1 + 8, ab.wz2 - 3, ab.wx2 - 2, ab.wz2 - 3, cy1, "south", rng)
    _mimic_wall(c, [(x, ab.wz2 - 1) for x in range(ab.wx1 + 8, ab.wx2)], cy1, 3, "north", rng, 0.3)
    loot(c, ab.wx2 - 1, cy1, ab.wz1 + 1, "p12_hydro_control", facing="west")
    _papers(c, ab.wx1 + 3, ab.wz1 + 1, ab.wx2 - 1, ab.wz2 - 1, cy1, rng, 0.08)
    ab.flat_roof()
    # margem: subestação, estrada, estacionamento
    for tz in (10, 18, 26):
        _transformer(c, 22, tz, g, "x", "gray")
    _pylon(c, 24, 40, g, 16, 4, "z")
    _perimeter(c, 20, 7, 28, 33, g, gaps={(28, z) for z in range(19, 22)})
    _road(c, 29, 0, 32, 49, g, "z", rng)
    _parking(c, 37, 66, 47, 78, g, rng, "z", cars=3)
    truck(c, 30, g, 44, "north", "white", rng)
    for x, z, f in ((33, 49, "west"), (36, 34, "north")):
        _floodmast(c, x, z, g, 8, f)
    for x in range(2, c.sx - 2):
        for z in range(2, c.sz - 2):
            h = H[(x, z)]
            if h > g + 2 and h != WATER_Y and get(c, x, h, z) == "minecraft:grass_block" and is_air(c, x, h + 1, z) \
                    and rng.random() < 0.06:
                if rng.random() < 0.3:
                    tree(c, x, h + 1, z, rng.choice(["spruce", "oak", "birch"]), rng)
                else:
                    plant(c, x, h + 1, z, rng.choice(["minecraft:short_grass", "minecraft:fern", "minecraft:tall_grass"]))
    _green(c, 0, 0, c.sx - 1, c.sz - 1, g, rng, 0.3, trees=6, kinds=("oak", "birch"))
    weather(c, rng, 0.45, roof_holes=False, glass_loss=0.4)
    weather(c, rng, 0.3, box=(20, g, 50, 36, c.sy - 1, 78), roof_holes=True, vegetation=False, cobwebs=False)
    # Desobstruir a encosta depois da arborização e conectar a passarela à escada.
    fill(c, 37, g, 60, 38, g, 68, CONC)
    fill(c, 37, g+1, 60, 38, g+4, 68, AIR)
    _stair_run(c, 37, 58, g+1, RIM, "east")
    fill(c, 60, RIM, 49, 61, RIM, 57, CONC)
    fill(c, 60, RIM+1, 49, 61, RIM+3, 57, AIR)
    return _done(c)


# =============================================================================
# 6. ABANDONED DATA CENTER & LOGISTICS DEPOT (3 variations)
# =============================================================================

from .campus import district

def build_data_center_a():
    return district(0, industry=True, data=True)

def build_data_center_b():
    return district(1, industry=True, data=True)

def build_data_center_c():
    return district(2, industry=True, data=True)

# =============================================================================
# EXPORTED INDUSTRIAL SPECS (6 types, 14 distinct .nbt templates)
# =============================================================================

INDUSTRIAL_SPECS: list[dict] = [
    {
        "id": "abandoned_nuclear_plant",
        "category": "industrial",
        "title": "Usina Nuclear Cenográfica Abandonada",
        "biomes": INDUSTRIAL_OPEN_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        # sem beard: ele aplaina o terreno no retângulo da caixa. A fundação vem nas peças.
        "start_y": -22,
        "terrain_adaptation": "none",
        "jigsaw_size": 8,
        "max_distance_from_center": 96,
        "ignore_waterlogging": False,
        "spacing": 82,
        "separation": 36,
        "salt": 120201,
        "loot_table": "ascension:chests/p12_nuclear_scenic",
        "additional_loot_tables": ["ascension:chests/p12_nuclear_core", "ascension:chests/p12_nuclear_control",
                                   "ascension:chests/p12_nuclear_hazmat", "ascension:chests/p12_nuclear_workshop",
                                   "ascension:chests/p12_nuclear_admin"],
        "elements": [
            ("abandoned_nuclear_plant_a", 3, build_nuclear_plant_a),
            ("abandoned_nuclear_plant_b", 2, build_nuclear_plant_b),
        ],
    },
    {
        "id": "oil_refinery_complex",
        "category": "industrial",
        "title": "Refinaria Petroquímica Abandonada",
        "biomes": INDUSTRIAL_OPEN_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 74,
        "separation": 32,
        "salt": 120202,
        "loot_table": "ascension:chests/p12_oil_refinery",
        "additional_loot_tables": ["ascension:chests/p12_refinery_core", "ascension:chests/p12_refinery_lab",
                                   "ascension:chests/p12_refinery_control"],
        "elements": [
            ("oil_refinery_complex_a", 3, build_oil_refinery_a),
            ("oil_refinery_complex_b", 2, build_oil_refinery_b),
            ("oil_refinery_complex_c", 2, build_oil_refinery_c),
        ],
    },
    {
        "id": "automotive_factory",
        "category": "industrial",
        "title": "Fábrica de Automóveis e Eletrônicos",
        "biomes": INDUSTRIAL_OPEN_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 76,
        "separation": 34,
        "salt": 120203,
        "loot_table": "ascension:chests/p12_auto_factory",
        "additional_loot_tables": ["ascension:chests/p12_auto_core", "ascension:chests/p12_auto_office"],
        "elements": [
            ("automotive_factory_a", 3, build_automotive_factory_a),
            ("automotive_factory_b", 2, build_automotive_factory_b),
        ],
    },
    {
        "id": "deep_mining_shaft",
        "category": "industrial",
        "title": "Mina Profunda e Laboratório de Materiais",
        "biomes": MINING_HIGHLAND_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        # Enterrada: o modelo traz o próprio envelope de rocha e o chão fica em y = 34.
        "start_y": -35,
        "terrain_adaptation": "none",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 64,
        "separation": 28,
        "salt": 120204,
        "loot_table": "ascension:chests/p12_deep_mine",
        "additional_loot_tables": ["ascension:chests/p12_mine_core", "ascension:chests/p12_mine_workshop",
                                   "ascension:chests/p12_mine_office"],
        "elements": [
            ("deep_mining_shaft_a", 3, build_deep_mining_shaft_a),
            ("deep_mining_shaft_b", 2, build_deep_mining_shaft_b),
        ],
    },
    {
        "id": "hydroelectric_dam",
        "category": "industrial",
        "title": "Complexo Hidrelétrico Abandonado",
        "biomes": RIVER_VALLEY_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        # O modelo traz o próprio trecho de vale; a água do rio (y = 10) fica no nível da água do
        # mundo e "beard" cortaria os esporões que fecham o vale.
        "start_y": -11,
        "terrain_adaptation": "none",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 68,
        "separation": 30,
        "salt": 120205,
        "loot_table": "ascension:chests/p12_hydro_dam",
        "additional_loot_tables": ["ascension:chests/p12_hydro_core", "ascension:chests/p12_hydro_control"],
        "elements": [
            ("hydroelectric_dam_a", 3, build_hydroelectric_dam_a),
            ("hydroelectric_dam_b", 2, build_hydroelectric_dam_b),
        ],
    },
    {
        "id": "abandoned_data_center",
        "category": "industrial",
        "title": "Centro de Dados e Depósito Logístico",
        "biomes": INDUSTRIAL_OPEN_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 72,
        "separation": 30,
        "salt": 120206,
        "loot_table": "ascension:chests/p12_data_center",
        "additional_loot_tables": ["ascension:chests/p12_auto_factory"],
        "elements": [
            ("abandoned_data_center_a", 3, build_data_center_a),
            ("abandoned_data_center_b", 2, build_data_center_b),
            ("abandoned_data_center_c", 2, build_data_center_c),
        ],
    },
]


def _usina_em_pecas():
    """A usina nasce repartida para acompanhar o relevo. Importa no fim: usina_terreno usa este módulo."""
    from . import usina_terreno as u
    spec = INDUSTRIAL_SPECS[0]
    spec["elements"] = [("abandoned_nuclear_plant_a", 3, u.build_nuclear_plant_a),
                        ("abandoned_nuclear_plant_b", 2, u.build_nuclear_plant_b)]
    spec["extra_pools"] = u.EXTRA_POOLS
    assert spec["start_y"] == -u.CHAO_PECA
    spec["village_exclusion"] = 5   # as peças extras são fixas: a distância das vilas não muda


_usina_em_pecas()
