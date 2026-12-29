#!/usr/bin/env python3
"""Fase 12 — família Mar: Atlântida submersa (jigsaw), naufrágios, submarino acidentado e farol com doca seca.

Regras subaquáticas deste módulo:
  * Toda estrutura submersa usa `liquid_settings: ignore_waterlogging`. Célula AR no modelo vira bolha de ar,
    então cada construtor monta os volumes com AR e termina com `submerge()`: o ar fora das zonas secas vira
    água, blocos alagáveis recebem `waterlogged=true` e enfeites que a água destrói saem das áreas molhadas.
  * Zonas secas (`mark_dry`) são interiores selados com antecâmara de portas; `check_seal()` acusa vazamentos.
  * `reef()` cobre as superfícies molhadas com corais, leques, kelp, ervas marinhas e pepinos-do-mar.
  * Alturas relativas ao fundo do mar (OCEAN_FLOOR_WG): piso na camada `g`, `start_y = -(g + 1)`.
"""
from __future__ import annotations

import math
import random
import sys

from nbt_lib import StructureCanvas
from .common import DEEP_OCEAN_BIOMES, place_jigsaw
from .kit import (AIR, H4, OPP, VEC, CW, CCW, S, door, fill, finish, full_block, get, get_props, inb, loot,
                  protect, put, ring, slab, stair, trapdoor, weather)
from .loot import _bonus_pool, _pool

WATER = "minecraft:water"


# =============================================================================
# Água, zonas secas e vedação
# =============================================================================

_WL_MC = ("_stairs", "_slab", "_fence", "_wall", "_pane", "iron_bars", "chain", "lantern", "chest", "trapdoor",
          "ladder", "sea_pickle", "_coral", "_coral_fan", "_wall_fan", "lightning_rod", "candle", "amethyst_cluster",
          "decorated_pot", "glow_lichen", "conduit", "heavy_core", "_sign", "scaffolding", "_grate")
_WL_MOD = ("coral", "jelly_torch", "jelly_wall_torch", "coralstone_stairs", "coralstone_slab", "coralstone_wall",
           "pickerelweed", "_support", "_placard", "_lamp", "iron_ladder", "_wedge", "steel_fence", "pillar_trim",
           "glass_sponge", "tube_sponge", "tube_worm", "_stairs", "_slab")
_NOT_WL = ("_coral_block", "coralstone", "coral_shower", "_wall_lamp_", "lantern_slab")
# Enfeites que a água corrente destrói ou que não fazem sentido molhados.
_WET_FRAGILE = ("carpet", "minecraft:torch", "minecraft:wall_torch", "button", "lever", "cobweb", "flower", "sapling",
                "short_grass", "tall_grass", "fern", "vine", "potted_", "redstone", "cluttered:", "book_pile", "_cup",
                "refurbished_furniture:plate", "azalea", "moss_carpet", "dandelion", "poppy", "lamp_jar", "white_lamp",
                "beautify:hanging_pot", "supplementaries:candle_holder", "minecraft:lantern", "soul_lantern")


def waterloggable(name: str) -> bool:
    short = name.split(":", 1)[1]
    if name.startswith("minecraft:"):
        if short in ("lantern", "soul_lantern", "chain", "iron_bars", "conduit", "heavy_core", "sea_pickle",
                     "glow_lichen", "decorated_pot", "lightning_rod", "candle", "ladder", "chest", "trapped_chest",
                     "scaffolding", "amethyst_cluster"):
            return True
        if "coral" in short and not short.endswith("_block"):
            return True
        return short.endswith(_WL_MC)
    if any(w in short for w in _NOT_WL) and not short.endswith(("_stairs", "_slab", "_wall")):
        return False
    if name.startswith(("upgrade_aquatic:", "hybrid_aquatic:")):
        return ("coral" in short and not short.endswith("_block")) or short.endswith(_WL_MOD)
    if name.startswith("createdeco:"):
        return short.endswith(("_support", "_placard", "_lamp", "iron_ladder", "_wedge"))
    if name.startswith("immersiveengineering:"):
        return short in ("steel_fence", "alu_fence", "treated_fence")
    if name.startswith("handcrafted:"):
        return short.endswith("pillar_trim")
    return False


def dry(c) -> set:
    if not hasattr(c, "dry"):
        c.dry = set()
    return c.dry


def mark_dry(c, x1, y1, z1, x2, y2, z2, pred=None):
    """Registra uma zona seca (casca incluída). Células vazias viram AR explícito para expulsar a água."""
    d = dry(c)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                if inb(c, x, y, z) and (pred is None or pred(x, y, z)):
                    d.add((x, y, z))
                    if (x, y, z) not in c.blocks or get(c, x, y, z) == WATER:
                        c.set(x, y, z, AIR)


def wl(state, on=True):
    name, props = (state, {}) if isinstance(state, str) else state
    props = dict(props)
    props["waterlogged"] = "true" if on else "false"
    return (name, props)


def submerge(c, sea=None):
    """Alaga o modelo: AR fora das zonas secas vira água (até a camada `sea`, se dada)."""
    d = dry(c)
    for pos, (name, pt, nbt) in list(c.blocks.items()):
        if sea is not None and pos[1] > sea:
            continue
        if pos in d:
            continue
        if name in (AIR, "minecraft:cave_air"):
            c.blocks[pos] = (WATER, (), None)
        elif not nbt and any(w in name for w in _WET_FRAGILE) and "jelly" not in name and not waterloggable(name):
            c.blocks[pos] = (WATER, (), None)

    def touches_dry_air(x, y, z):
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p = (x + dx, y + dy, z + dz)
            if p in d and get(c, *p) in (AIR, "minecraft:cave_air"):
                return True
            if sea is not None and p[1] > sea and (p not in c.blocks or get(c, *p) == AIR):
                return True
        return False

    for pos, (name, pt, nbt) in list(c.blocks.items()):
        if name in (AIR, WATER) or not waterloggable(name):
            continue
        props = dict(pt)
        wet = pos not in d and (sea is None or pos[1] <= sea) and not touches_dry_air(*pos)
        props["waterlogged"] = "true" if wet else "false"
        c.blocks[pos] = (name, tuple(sorted(props.items())), nbt)


def reseal(c, block="minecraft:polished_deepslate"):
    """Fecha frestas abertas pelo cisalhamento: vizinho vazio de célula seca recebe chapa do casco."""
    d = dry(c)
    for (x, y, z) in list(d):
        if get(c, x, y, z) != AIR:
            continue
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p = (x + dx, y + dy, z + dz)
            if p in d or not inb(c, *p):
                continue
            if p not in c.blocks or get(c, *p) in (AIR, WATER):
                c.set(*p, block)
                d.add(p)


def check_seal(c, label="", sea=None):
    """Lista vazamentos das zonas secas: vizinho fora do modelo, vazio (mundo), água ou bloco alagado.
    Com `sea`, vizinhos vazios acima do nível do mar são ar livre (doca seca a céu aberto)."""
    d = dry(c)
    leaks = []
    for (x, y, z) in d:
        if get(c, x, y, z) not in (AIR,):
            continue
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p = (x + dx, y + dy, z + dz)
            if p in d:
                continue
            if not inb(c, *p) or p not in c.blocks:
                if sea is not None and p[1] > sea:
                    continue
                leaks.append(p)
                continue
            name = get(c, *p)
            props = get_props(c, *p)
            if dy == -1 and name == WATER:
                continue  # superfície de moon pool: a água não sobe para o ar
            if sea is not None and p[1] > sea and name != WATER and props.get("waterlogged") != "true":
                continue
            if name in (WATER, AIR) or props.get("waterlogged") == "true":
                leaks.append(p)
            elif any(w in name for w in _WET_FRAGILE) and "door" not in name:
                leaks.append(p)
    if leaks:
        print(f"[vedação] {label}: {len(leaks)} vazamentos, ex. {sorted(set(leaks))[:6]}", file=sys.stderr)
    return leaks


# =============================================================================
# Vida marinha
# =============================================================================

CORALS_WARM = ["minecraft:tube", "minecraft:brain", "minecraft:bubble", "minecraft:fire", "minecraft:horn",
               "upgrade_aquatic:acan", "upgrade_aquatic:finger", "upgrade_aquatic:star", "upgrade_aquatic:moss",
               "upgrade_aquatic:petal", "upgrade_aquatic:branch", "upgrade_aquatic:rock", "upgrade_aquatic:pillow",
               "upgrade_aquatic:silk", "upgrade_aquatic:chrome", "hybrid_aquatic:rose", "hybrid_aquatic:sun",
               "hybrid_aquatic:zigzag", "hybrid_aquatic:lophelia"]
CORALS_ATLANTIS = CORALS_WARM + ["upgrade_aquatic:elder_prismarine", "upgrade_aquatic:prismarine"] * 3
CORALS_DEAD = ["minecraft:dead_tube", "minecraft:dead_brain", "minecraft:dead_horn", "upgrade_aquatic:dead_branch",
               "upgrade_aquatic:dead_rock", "hybrid_aquatic:dead_lophelia", "hybrid_aquatic:dead_thorn"]
JELLY = ["blue", "white", "purple", "pink", "green", "yellow", "orange", "red"]


def wet_open(c, x, y, z, sea=None) -> bool:
    if not inb(c, x, y, z) or (x, y, z) in dry(c):
        return False
    if sea is not None and y > sea:
        return False
    return (x, y, z) not in c.blocks or get(c, x, y, z) == WATER


def kelp(c, x, y, z, h, sea=None):
    """Coluna de kelp a partir de (x, y, z) com até h blocos."""
    top = y
    for k in range(h):
        if not wet_open(c, x, y + k, z, sea):
            break
        top = y + k
    if top < y or not wet_open(c, x, y, z, sea):
        return
    for yy in range(y, top):
        c.set(x, yy, z, "minecraft:kelp_plant")
    c.set(x, top, z, "minecraft:kelp")


def reef(c, rng, box=None, density=0.5, corals=None, kelp_p=0.035, kelp_h=(4, 11), pickle_p=0.025, fan_p=0.07,
         grass_p=0.16, coralize_p=0.05, sea=None, lichen_p=0.02, top_only=False):
    """Recife sobre todo bloco cheio com água acima/ao lado (só células molhadas, nunca zonas secas)."""
    corals = corals or CORALS_WARM
    x1, y1, z1, x2, y2, z2 = box or (0, 0, 0, c.sx - 1, c.sy - 1, c.sz - 1)
    solids = [(p, v) for p, v in c.blocks.items() if x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2
              and full_block(v[0]) and p not in dry(c) and not v[2]]
    tops = {}
    avoid = set()
    for (x, y, z), v in c.blocks.items():
        if v[0] not in (AIR, WATER) and y > tops.get((x, z), -1):
            tops[(x, z)] = y
        if any(w in v[0] for w in ("ladder", "door", "chest", "barrel")) or v[2]:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1, 2):
                    for dz in (-1, 0, 1):
                        avoid.add((x + dx, y + dy, z + dz))
    def wopen(c, x, y, z, sea=None):
        return (x, y, z) not in avoid and wet_open(c, x, y, z, sea)
    rng.shuffle(solids)
    for (x, y, z), (name, pt, nbt) in solids:
        if (x, y, z) in protected_cells(c):
            continue
        up = wopen(c, x, y + 1, z, sea)
        if up and tops.get((x, z), -1) > y:
            # interior alagado e escuro: só pepinos-do-mar e líquen luminoso, sem bloquear passagem
            r = rng.random()
            if r < pickle_p * 1.5 * density:
                c.set(x, y + 1, z, "minecraft:sea_pickle", {"pickles": str(rng.randint(1, 3)), "waterlogged": "true"})
            elif r < 0.12 * density:
                c.set(x, y + 1, z, "minecraft:seagrass")
            continue
        if up:
            r = rng.random() / max(0.05, density)
            sp = rng.choice(corals)
            ns, base = sp.split(":")
            if r < coralize_p and "coral" not in name and "glass" not in name and name != "minecraft:sea_lantern":
                c.set(x, y, z, f"{ns}:{base}_coral_block")
            if r < kelp_p:
                kelp(c, x, y + 1, z, rng.randint(*kelp_h), sea)
            elif r < kelp_p + pickle_p:
                c.set(x, y + 1, z, "minecraft:sea_pickle", {"pickles": str(rng.randint(1, 4)), "waterlogged": "true"})
            elif r < kelp_p + pickle_p + 0.12:
                kind = rng.choice(["", "_fan"])
                c.set(x, y + 1, z, f"{ns}:{base}_coral{kind}", {"waterlogged": "true"})
            elif r < kelp_p + pickle_p + 0.12 + grass_p:
                if rng.random() < 0.3 and wopen(c, x, y + 2, z, sea):
                    c.set(x, y + 1, z, "minecraft:tall_seagrass", {"half": "lower"})
                    c.set(x, y + 2, z, "minecraft:tall_seagrass", {"half": "upper"})
                else:
                    c.set(x, y + 1, z, "minecraft:seagrass")
        if top_only:
            continue
        for d in H4:
            dx, dz = VEC[d]
            if wopen(c, x + dx, y, z + dz, sea) and tops.get((x + dx, z + dz), -1) <= y + 1:
                roll = rng.random() / max(0.05, density)
                if roll < fan_p:
                    ns, base = rng.choice(corals).split(":")
                    c.set(x + dx, y, z + dz, f"{ns}:{base}_coral_wall_fan", {"facing": d, "waterlogged": "true"})
                elif roll < fan_p + lichen_p:
                    props = {s: "false" for s in ("north", "east", "south", "west", "up", "down")}
                    props[OPP[d]] = "true"
                    props["waterlogged"] = "true"
                    c.set(x + dx, y, z + dz, "minecraft:glow_lichen", props)


def protected_cells(c):
    return getattr(c, "protected", set())


def jelly(c, x, y, z, rng, wall=None):
    color = rng.choice(JELLY)
    if wall:
        c.set(x, y, z, f"upgrade_aquatic:{color}_jelly_wall_torch", {"facing": wall, "waterlogged": "true"})
    else:
        c.set(x, y, z, f"upgrade_aquatic:{color}_jelly_torch", {"waterlogged": "true"})


def seabed(c, g, rng, mix=None):
    """Camada de leito na altura g (substitui o topo do fundo real): areia, cascalho e argila em manchas."""
    mix = mix or ["minecraft:sand", "minecraft:sand", "minecraft:sand", "minecraft:gravel", "minecraft:clay",
                  "minecraft:sand"]
    for x in range(c.sx):
        for z in range(c.sz):
            if (x, g, z) not in c.blocks or get(c, x, g, z) == WATER:
                n = math.sin(x * 0.31) + math.cos(z * 0.27) + math.sin((x + z) * 0.13)
                st = "minecraft:gravel" if n > 1.4 else "minecraft:clay" if n < -1.8 else rng.choice(mix)
                c.set(x, g, z, st)


def envelope(c, g, r=2):
    """Envoltório de água explícita em volta do casco (acima do leito): limpa terreno que invada a carcaça e
    deixa o teste de caminhada nadar até escotilhas altas, como o jogador faria."""
    sed = ("minecraft:sand", "minecraft:gravel", "minecraft:clay")
    solid = [(x, y, z) for (x, y, z), v in c.blocks.items() if y > g and v[0] not in (AIR, WATER) and v[0] not in sed]
    for (x, y, z) in solid:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    p = (x + dx, y + dy, z + dz)
                    if p[1] > g and inb(c, *p) and p not in c.blocks:
                        c.set(*p, WATER)


def berm(c, g, rng, r=4, hmax=3, ymin=None, ymax=None):
    """Sedimento acumulado contra o casco: rampa de areia/cascalho que some com a distância, sem laje retangular."""
    ymin = g - 2 if ymin is None else ymin
    ymax = g + 3 if ymax is None else ymax
    hull = {(x, z) for (x, y, z), v in c.blocks.items() if ymin <= y <= ymax and y != g and v[0] not in (AIR, WATER)}
    best = {}
    for (hx, hz) in hull:
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = math.hypot(dx, dz)
                if d <= r and (hx + dx, hz + dz) not in hull:
                    k = (hx + dx, hz + dz)
                    if d < best.get(k, 99):
                        best[k] = d
    for (x, z), d in best.items():
        h = int(round((1 - d / (r + 0.5)) * hmax + rng.random() * 0.8))
        for y in range(g + 1, g + 1 + h):
            if inb(c, x, y, z) and ((x, y, z) not in c.blocks or get(c, x, y, z) == WATER):
                c.set(x, y, z, rng.choice(["minecraft:sand", "minecraft:sand", "minecraft:gravel", "minecraft:sand"]))


# =============================================================================
# Geometria: domos, cilindros, arcos
# =============================================================================

def ellipsoid(c, cx, y0, cz, r, ry, shell, inner=AIR, rib=None, ribs=8, rings=(), glass=None, y_min=None,
              cut=None, rng=None, crack=0.0):
    """Meia elipsoide (domo) com nervuras radiais, anéis e painéis de vidro.
    A casca é o conjunto de células sólidas com vizinho externo, então nunca vaza na diagonal.
    `crack` remove painéis de vidro (domo rachado). Devolve o conjunto de células internas."""
    y_min = y0 if y_min is None else y_min

    def solid(x, y, z):
        if y < y_min:
            return False
        e = ((x - cx) / r) ** 2 + ((z - cz) / r) ** 2 + ((y - y0) / ry) ** 2
        return e <= 1.0 + 1e-6

    interior = set()
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            for y in range(y_min, int(y0 + ry) + 2):
                if not solid(x, y, z) or not inb(c, x, y, z):
                    continue
                edge = any(not solid(x + a, y + b, z + d) for a, b, d in
                           ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)))
                if edge:
                    if cut and cut(x, y, z):
                        continue
                    on_rib = False
                    if rib:
                        ang = math.atan2(z - cz, x - cx)
                        frac = (ang / (2 * math.pi) * ribs) % 1.0
                        arc = min(frac, 1 - frac) * 2 * math.pi * math.hypot(x - cx, z - cz) / ribs
                        on_rib = arc < 0.6 or (y - y0) in rings or y >= y0 + ry - 1
                    st = rib if on_rib else (glass or shell)
                    if glass and st == glass and rng and rng.random() < crack:
                        c.set(x, y, z, AIR)
                        continue
                    put(c, x, y, z, st)
                else:
                    interior.add((x, y, z))
                    if inner is not None:
                        c.set(x, y, z, inner)
    return interior


def disc(c, cx, y, cz, r, state, keep=False, r_in=None):
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if d <= r + 0.35 and (r_in is None or d > r_in + 0.35):
                put(c, x, y, z, state, keep=keep)


def cyl_wall(c, cx, y1, y2, cz, r, state, inner=AIR):
    """Cilindro com parede estanque (anel 4-conexo) e miolo preenchido com `inner`."""
    def inside(x, z):
        return math.hypot(x - cx, z - cz) <= r + 0.35
    cells = []
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            if inside(x, z):
                edge = any(not inside(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                cells.append((x, z, edge))
    for y in range(y1, y2 + 1):
        for x, z, edge in cells:
            if edge:
                put(c, x, y, z, state if not callable(state) else state(x, y, z))
            elif inner is not None:
                put(c, x, y, z, inner)
    return [(x, z) for x, z, e in cells if not e]


def arch(c, x1, x2, y_spring, z, state, axis="x", thick=1, keystone=None):
    """Arco semicircular entre x1 e x2 (inclusive) no plano do eixo dado, nascendo em y_spring."""
    span = x2 - x1
    r = span / 2
    cx = (x1 + x2) / 2
    for u in range(x1, x2 + 1):
        dx = abs(u - cx)
        if dx > r:
            continue
        h = math.sqrt(max(0.0, r * r - dx * dx))
        top = y_spring + int(round(r)) + 1
        for y in range(y_spring + int(round(h)), top + 1):
            for t in range(thick):
                x, zz = (u, z + t) if axis == "x" else (z + t, u)
                put(c, x, y, zz, keystone if (keystone and abs(u - cx) < 0.6 and y == top) else state)


# =============================================================================
# Arquitetura atlante (civilização original: bronze verde, mármore branco, prismarinho e ouro)
# =============================================================================

MARBLE = "minecraft:smooth_quartz"
MARBLE_PILLAR = "minecraft:quartz_pillar"
MARBLE_CH = "minecraft:chiseled_quartz_block"
MARBLE_BR = "minecraft:quartz_bricks"
PRIS = "minecraft:prismarine"
PRIS_BR = "minecraft:prismarine_bricks"
PRIS_DK = "minecraft:dark_prismarine"
# telhados em prismarinho escuro (contraste com o mármore); bronze verde só em detalhes
BRONZE = "minecraft:dark_prismarine"
BRONZE_ST = "minecraft:dark_prismarine_stairs"
BRONZE_SL = "minecraft:dark_prismarine_slab"
VERDIGRIS = "minecraft:oxidized_cut_copper"
GOLD = "minecraft:gold_block"
LUMI = "upgrade_aquatic:luminous_prismarine"
ROD = "upgrade_aquatic:prismarine_rod_bundle"
SEA_LANTERN = "minecraft:sea_lantern"
GLASS_A = "minecraft:light_blue_stained_glass"
GLASS_B = "minecraft:cyan_stained_glass"


def column(c, x, y, z, h, rng=None, broken=0, capital=True, shaft=MARBLE_PILLAR):
    """Coluna com base de prismarinho escuro, fuste de quartzo e capitel com volutas de escada invertida.
    broken > 0 corta o fuste (as peças caídas ficam por conta de fallen_column)."""
    put(c, x, y, z, PRIS_DK)
    for d in H4:
        dx, dz = VEC[d]
        put(c, x + dx, y, z + dz, stair("minecraft:dark_prismarine_stairs", OPP[d]), keep=True)
    top = y + h - 1 - broken
    fill(c, x, y + 1, z, x, top, z, S(shaft, axis="y"))
    if broken:
        put(c, x, top + 1, z, slab("minecraft:quartz_slab"))
        return
    if capital:
        put(c, x, y + h, z, MARBLE_CH)
        for d in H4:
            dx, dz = VEC[d]
            put(c, x + dx, y + h, z + dz, stair("minecraft:quartz_stairs", OPP[d], "top"), keep=True)


def fallen_column(c, x, y, z, direction, length, rng):
    """Fuste tombado no chão (feet level y), em gomos com fendas, terminando no capitel."""
    dx, dz = VEC[direction]
    axis = "x" if dx else "z"
    for k in range(length):
        if rng.random() < 0.12 and 0 < k < length - 1:
            put(c, x + dx * k, y, z + dz * k, slab("minecraft:quartz_slab"))
            continue
        put(c, x + dx * k, y, z + dz * k, S(MARBLE_PILLAR, axis=axis))
    put(c, x + dx * length, y, z + dz * length, MARBLE_CH)


def statue(c, x, y, z, facing, rng, kind="guardian", headless=False):
    """Estátua atlante de 5 blocos sobre pedestal: guardião com tridente, sacerdotisa com orbe ou sábio."""
    fill(c, x - 1, y, z - 1, x + 1, y, z + 1, PRIS_DK)
    for d in H4:
        dx, dz = VEC[d]
        for k in (-1, 0, 1):
            px, pz = (x + dx * 2, z + k) if dx else (x + k, z + dz * 2)
            put(c, px, y, pz, stair("minecraft:prismarine_brick_stairs", OPP[d]), keep=True)
    put(c, x, y + 1, z, MARBLE_CH)
    put(c, x, y + 2, z, S("minecraft:quartz_pillar", axis="y"))
    put(c, x, y + 3, z, MARBLE)
    fx, fz = VEC[facing]
    lx, lz = VEC[CCW[facing]]
    rx, rz = VEC[CW[facing]]
    put(c, x + lx, y + 3, z + lz, stair("minecraft:quartz_stairs", CW[facing], "top"))
    put(c, x + rx, y + 3, z + rz, stair("minecraft:quartz_stairs", CCW[facing], "top"))
    if kind == "guardian":
        fill(c, x + rx, y + 2, z + rz, x + rx, y + 5, z + rz, S("minecraft:lightning_rod", facing="up", powered=False))
        put(c, x + rx, y + 1, z + rz, S("minecraft:chain", axis="y"))
    elif kind == "priestess":
        put(c, x + fx, y + 3, z + fz, SEA_LANTERN)
    else:
        put(c, x + lx, y + 2, z + lz, S("minecraft:lectern", facing=facing))
    if not headless:
        put(c, x, y + 4, z, MARBLE_CH if kind != "priestess" else "minecraft:calcite")
        put(c, x, y + 5, z, slab(BRONZE_SL) if kind == "guardian" else slab("minecraft:smooth_quartz_slab"))
    else:
        # cabeça caída ao pé do pedestal
        hx, hz = x + fx * 2 + rx, z + fz * 2 + rz
        put(c, hx, y, hz, MARBLE_CH)


def brazier(c, x, y, z, tall=2):
    """Pira de luz: haste de prismarinho e lanterna do mar com coroa de bronze."""
    fill(c, x, y, z, x, y + tall - 1, z, S("minecraft:prismarine_wall"))
    put(c, x, y + tall, z, SEA_LANTERN)
    put(c, x, y + tall + 1, z, slab(BRONZE_SL))


def rubble(c, x, y, z, r, rng, mix=None):
    """Monte de escombros (pés em y) com blocos, lajes e escadas misturados."""
    mix = mix or [PRIS_BR, PRIS, MARBLE, "minecraft:cracked_stone_bricks", slab("minecraft:prismarine_brick_slab"),
                  slab("minecraft:quartz_slab"), stair("minecraft:prismarine_stairs", "north"), PRIS_DK]
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = math.hypot(dx, dz)
            if d > r + 0.3:
                continue
            h = int(round((r - d) * 0.8 + rng.random()))
            for k in range(h):
                put(c, x + dx, y + k, z + dz, rng.choice(mix[:4]))
            if rng.random() < 0.7:
                put(c, x + dx, y + h, z + dz, rng.choice(mix[4:]), keep=True)


def mosaic(c, x1, y, z1, x2, z2, cx, cz):
    """Piso em anéis concêntricos com raios de quartzo (rosa-dos-ventos)."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            d = math.hypot(x - cx, z - cz)
            band = int(d) % 6
            st = PRIS_DK if band in (0, 1) else PRIS_BR if band in (2, 3, 4) else MARBLE
            if abs(x - cx) < 0.6 or abs(z - cz) < 0.6:
                st = MARBLE
            elif abs(abs(x - cx) - abs(z - cz)) < 0.6 and d < 9:
                st = "minecraft:prismarine"
            put(c, x, y, z, st)


def atl_jigsaw(c, x, y, z, facing, name, target, pool):
    place_jigsaw(c, x, y, z, f"{facing}_up", f"ascension:{name}", f"ascension:{target}", pool,
                 final_state="minecraft:water")


def plinth(c, x1, z1, x2, z2, g, rng, depth=2):
    """Fundação de 2 camadas e piso de lajotas na camada g."""
    fill(c, x1, max(0, g - depth), z1, x2, g - 1, z2, PRIS_DK)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            put(c, x, g, z, rng.choice([PRIS_BR, PRIS_BR, PRIS, PRIS_DK]))


def portico(c, cx, g, cz, facing, rng, width=7, depth=4, h=6, opening=3):
    """Pórtico com colunas e frontão escalonado, abrindo para `facing`."""
    fx, fz = VEC[facing]
    px, pz = VEC[CW[facing]]
    half = width // 2
    for k in range(-half, half + 1, 2):
        bx, bz = cx + px * k + fx * (depth - 1), cz + pz * k + fz * (depth - 1)
        column(c, bx, g + 1, bz, h - 1, capital=False)
    for t in range(depth):
        for k in range(-half - 1, half + 2):
            put(c, cx + px * k + fx * t, g + h + 1, cz + pz * k + fz * t, PRIS_BR)
        # frontão triangular
        for lvl in range(1, half + 2):
            for k in range(-half - 1 + lvl, half + 2 - lvl):
                put(c, cx + px * k + fx * t, g + h + 1 + lvl, cz + pz * k + fz * t,
                    BRONZE if t > 0 else MARBLE_BR)
            for side, k in ((CW[facing], -half - 1 + lvl - 1), (CCW[facing], half + 2 - lvl)):
                put(c, cx + px * k + fx * t, g + h + 1 + lvl, cz + pz * k + fz * t, stair(BRONZE_ST, side))
    put(c, cx + fx * (depth - 1), g + h + 2, cz + fz * (depth - 1), GOLD)


# =============================================================================
# 1. ATLÂNTIDA SUBMERSA — distrito jigsaw no fundo do oceano profundo
# História: a cidade afundou de uma vez. As torres desabaram sobre o grande domo, que rachou e alagou;
# as cúpulas-jardim e o arquivo, selados por antecâmaras, ainda guardam ar. Colunas caíram nas avenidas,
# estátuas perderam a cabeça e o recife cobriu tudo. O templo, no fim da Via Sagrada, guarda o relicário.
# Piso na camada G = 2 (pés em 3); jigsaws na altura dos pés, estado final água.
# =============================================================================

G = 2


def _atl_finish(c, rng, intensity=0.35, density=0.55, corals=None, label=""):
    weather(c, rng, intensity, vegetation=False, roof_holes=False, glass_loss=0, debris=False, lights_off=0.0,
            cobwebs=False)
    submerge(c)
    reef(c, rng, density=density, corals=corals or CORALS_ATLANTIS)
    check_seal(c, label)
    return finish(c)


def _tower(c, x1, z1, size, g, h, rng, cap=True):
    """Torre quadrada de vigia com cantos de quartzo, seteiras e coroa de bronze."""
    x2, z2 = x1 + size - 1, z1 + size - 1
    for y in range(g + 1, g + h + 1):
        ring(c, x1, y, z1, x2, z2, MARBLE_BR if (y - g) % 5 else PRIS_DK)
    fill(c, x1 + 1, g + 1, z1 + 1, x2 - 1, g + h, z2 - 1, AIR)
    for x, z in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        fill(c, x, g + 1, z, x, g + h, z, S(MARBLE_PILLAR, axis="y"))
    mid = size // 2
    for y in range(g + 3, g + h - 1, 4):
        for x, z in ((x1 + mid, z1), (x1 + mid, z2), (x1, z1 + mid), (x2, z1 + mid)):
            put(c, x, y, z, S("minecraft:prismarine_wall"))
            put(c, x, y + 1, z, S("minecraft:prismarine_wall"))
    fill(c, x1, g + h + 1, z1, x2, g + h + 1, z2, PRIS_DK)
    if cap:
        for k in range(mid + 1):
            fill(c, x1 + k, g + h + 2 + k, z1 + k, x2 - k, g + h + 2 + k, z2 - k, BRONZE)
        put(c, x1 + mid, g + h + 3 + mid, z1 + mid, SEA_LANTERN)


def _fallen_tower(c, x0, z0, dx, dz, length, y, rng, width=3):
    """Corpo de torre tombado: prisma de alvenaria em diagonal com gomos quebrados."""
    n = math.hypot(dx, dz)
    ux, uz = dx / n, dz / n
    px, pz = -uz, ux
    for t in range(length):
        if rng.random() < 0.1:
            continue
        for w in range(-(width // 2), width // 2 + 1):
            for h in range(width):
                x = int(round(x0 + ux * t + px * w))
                z = int(round(z0 + uz * t + pz * w))
                edge = abs(w) == width // 2 or h in (0, width - 1)
                st = (MARBLE_PILLAR if (abs(w) == width // 2 and h in (0, width - 1)) else PRIS_BR) if edge else WATER
                if st == MARBLE_PILLAR:
                    st = S(MARBLE_PILLAR, axis="x" if abs(ux) > abs(uz) else "z")
                if inb(c, x, y + h, z):
                    put(c, x, y + h, z, st)


def build_atlantis_sanctuary_hub() -> StructureCanvas:
    """45x24x45 — Santuário central: grande domo de bronze e vidro sobre pódio, quatro pórticos, colunata circular,
    torres de vigia nos cantos (uma tombou e rachou o domo), estátuas guardiãs e quatro saídas de avenida."""
    rng = random.Random(120301)
    c = StructureCanvas(45, 24, 45)
    g = G
    cx = cz = 22
    plinth(c, 0, 0, 44, 44, g, rng)
    mosaic(c, 6, g, 6, 38, 38, cx, cz)
    # eixos das avenidas em quartzo
    for k in range(-3, 4):
        for t in range(0, 45):
            st = MARBLE if abs(k) < 3 else PRIS_DK
            put(c, cx + k, g, t, st)
            put(c, t, g, cz + k, st)
    # pódio em dois degraus
    disc(c, cx, g + 1, cz, 13.5, PRIS_DK)
    disc(c, cx, g + 2, cz, 12.5, PRIS_BR)
    for r_, y_ in ((13.5, g + 1), (12.5, g + 2)):
        for d in H4:
            dx, dz = VEC[d]
            for k in range(-2, 3):
                bx, bz = (cx + dx * int(r_ + 1), cz + k) if dx else (cx + k, cz + dz * int(r_ + 1))
                put(c, bx, y_, bz, stair("minecraft:prismarine_brick_stairs", OPP[d]))
    mosaic(c, cx - 9, g + 2, cz - 9, cx + 9, cz + 9, cx, cz)
    # tambor e domo (rachado a nordeste, onde a torre caiu)
    def breach(x, y, z):
        return x - cx > 3 and cz - z > 3 and (x - cx) + (cz - z) > 11 - (y - g - 3) * 0.15 and y > g + 4
    cyl_wall(c, cx, g + 3, g + 7, cz, 10, lambda x, y, z: (SEA_LANTERN if y == g + 7 and (x + z) % 4 == 0 else
                                                       MARBLE_PILLAR if (x + z) % 3 == 0 else PRIS_BR))
    for (x, y, z) in [(x, y, z) for (x, y, z) in list(c.blocks) if breach(x, y, z) and y <= g + 7 and math.hypot(x - cx, z - cz) > 8.5]:
        if rng.random() < 0.8:
            put(c, x, y, z, AIR)
    ellipsoid(c, cx, g + 8, cz, 10, 9, MARBLE_BR, rib=MARBLE_BR, glass=GLASS_A, ribs=12, rings=(3, 6), rng=rng, crack=0.12,
              cut=lambda x, y, z: breach(x, y, z) and rng.random() < 0.85)
    put(c, cx, g + 17, cz, SEA_LANTERN)
    put(c, cx, g + 18, cz, GOLD)
    # pórticos nas quatro portas
    for d in H4:
        dx, dz = VEC[d]
        for k in range(-1, 2):
            for y in range(g + 3, g + 7):
                bx, bz = (cx + dx * 10, cz + k) if dx else (cx + k, cz + dz * 10)
                put(c, bx, y, bz, AIR)
        portico(c, cx + dx * 11, g + 2, cz + dz * 11, d, rng, width=7, depth=3, h=5)
    # interior: anel de colunas, bancos, altar e relicário
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        x, z = int(round(cx + 6.5 * math.cos(a))), int(round(cz + 6.5 * math.sin(a)))
        column(c, x, g + 3, z, 6, broken=3 if i == 7 else 0)
    fill(c, cx - 1, g + 3, cz - 1, cx + 1, g + 3, cz + 1, PRIS_DK)
    for d in H4:
        dx, dz = VEC[d]
        for k in (-1, 0, 1):
            bx, bz = (cx + dx * 2, cz + k) if dx else (cx + k, cz + dz * 2)
            put(c, bx, g + 3, bz, stair("minecraft:dark_prismarine_stairs", OPP[d]))
    put(c, cx, g + 4, cz, GOLD)
    put(c, cx, g + 5, cz, S("minecraft:chain", axis="y"))
    put(c, cx, g + 6, cz, SEA_LANTERN)
    for d in H4:
        dx, dz = VEC[d]
        put(c, cx + dx, g + 4, cz + dz, S("minecraft:amethyst_cluster", facing="up"))
    loot(c, cx, g + 4, cz + 4, "p12_atlantis_sanctuary", facing="north")
    for d in ("east", "west"):
        dx, _ = VEC[d]
        for z in (cz - 5, cz - 4, cz + 4, cz + 5):
            put(c, cx + dx * 4, g + 3, z, stair("minecraft:prismarine_brick_stairs", d))
    for x, z in ((cx - 7, cz - 2), (cx + 7, cz + 2), (cx - 2, cz + 7), (cx + 2, cz - 7)):
        put(c, x, g + 3, z, S("minecraft:decorated_pot"))
    # estátua tombada dentro do domo rachado, escombros da torre
    rubble(c, cx + 6, g + 3, cz - 6, 2, rng)
    fallen_column(c, cx + 3, g + 3, cz - 8, "west", 5, rng)
    # colunata circular da praça
    for i in range(20):
        a = i * 2 * math.pi / 20
        x, z = int(round(cx + 18 * math.cos(a))), int(round(cz + 18 * math.sin(a)))
        if abs(x - cx) <= 4 or abs(z - cz) <= 4:
            continue
        roll = rng.random()
        column(c, x, g + 1, z, 7, broken=rng.randint(2, 5) if roll < 0.3 else 0)
        if roll < 0.15:
            d = rng.choice(H4)
            dx, dz = VEC[d]
            fallen_column(c, x + dx * 2, g + 1, z + dz * 2, d, 5, rng)
    # estátuas guardiãs nas diagonais
    for (x, z, f, hl) in ((11, 11, "north", False), (33, 11, "east", True), (11, 33, "west", False), (33, 33, "south", False)):
        statue(c, x, g + 1, z, f, rng, "guardian" if (x + z) % 4 == 2 else "priestess", headless=hl)
    # torres de vigia; a do nordeste desabou sobre o domo
    _tower(c, 1, 1, 5, g, 13, rng)
    _tower(c, 1, 39, 5, g, 11, rng)
    _tower(c, 39, 39, 5, g, 13, rng)
    _tower(c, 39, 1, 5, g, 3, rng, cap=False)
    _fallen_tower(c, 39, 6, -1, 1, 14, g + 1, rng)
    rubble(c, 33, g + 1, 12, 2, rng)
    # piras de luz ao longo dos eixos
    for t in (3, 7, 37, 41):
        for k in (-4, 4):
            brazier(c, cx + k, g + 1, t)
            brazier(c, t, g + 1, cz + k)
    for p in ((8, 30), (30, 36), (14, 4), (40, 26)):
        rubble(c, p[0], g + 1, p[1], 1, rng)
    for d, (x, z) in (("north", (cx, 0)), ("south", (cx, 44)), ("west", (0, cz)), ("east", (44, cz))):
        pool = "ascension:atlantis_sacred_way" if d == "north" else "ascension:atlantis_harbor_way" if d == "south" \
            else "ascension:atlantis_ways"
        atl_jigsaw(c, x, g + 1, z, d, "atlantis_gate", "atlantis_way_in", pool)
    return _atl_finish(c, rng, 0.35, 0.5, label="hub")


# --- avenidas ---------------------------------------------------------------

AV_W, AV_L, AV_H = 15, 29, 18


def _avenue_base(rng, kind):
    c = StructureCanvas(AV_W, AV_H, AV_L)
    g = G
    plinth(c, 0, 0, AV_W - 1, AV_L - 1, g, rng)
    for z in range(AV_L):
        for x in range(4, 11):
            put(c, x, g, z, MARBLE if x in (4, 10) else (PRIS_DK if (z // 3) % 2 else PRIS_BR) if x != 7 else MARBLE_BR)
        put(c, 3, g + 1, z, slab("minecraft:prismarine_brick_slab"))
        put(c, 11, g + 1, z, slab("minecraft:prismarine_brick_slab"))
    for x in (3, 11):
        for z in (0, AV_L - 1):
            put(c, x, g + 1, z, PRIS_DK)
    return c, g


def _colonnade(c, x, g, rng, z_from=2, z_to=26, step=4, broken_p=0.2, beam=True):
    zs = list(range(z_from, z_to + 1, step))
    standing = []
    for z in zs:
        b = rng.randint(2, 5) if rng.random() < broken_p else 0
        column(c, x, g + 1, z, 6, broken=b)
        if not b:
            standing.append(z)
    if beam:
        for a, b in zip(zs, zs[1:]):
            if a in standing and b in standing:
                for z in range(a, b + 1):
                    put(c, x, g + 8, z, PRIS_BR)
                    put(c, x, g + 9, z, slab(BRONZE_SL))
                for z in range(a + 1, b):
                    put(c, x, g + 7, z, stair("minecraft:prismarine_brick_stairs", "south" if z - a < 2 else "north", "top"))
            elif a in standing or b in standing:
                # viga partida caída ao pé da coluna
                zz = a + 1 if a in standing else b - 1
                put(c, x + (1 if x < 7 else -1), g + 1, zz, S(MARBLE_PILLAR, axis="z"))
    return standing


def _avenue_finish(c, g, rng, kind, exit_pool, pods=True, label=""):
    if pods:
        atl_jigsaw(c, 0, g + 1, 16, "west", "atlantis_pod_socket", "atlantis_pod_entry", "ascension:atlantis_pods")
        atl_jigsaw(c, AV_W - 1, g + 1, 16, "east", "atlantis_pod_socket", "atlantis_pod_entry", "ascension:atlantis_pods")
    atl_jigsaw(c, 7, g + 1, 0, "north", "atlantis_way_in", "atlantis_gate", "minecraft:empty")
    atl_jigsaw(c, 7, g + 1, AV_L - 1, "south", "atlantis_gate", "atlantis_way_in", exit_pool)
    for z in (0, AV_L - 1):
        for x in range(5, 10):
            for y in range(g + 1, g + 4):
                if (x, y, z) not in c.blocks:
                    put(c, x, y, z, WATER)
    return _atl_finish(c, rng, 0.4, 0.6, label=label)


def build_atlantis_avenue_colonnade() -> StructureCanvas:
    """15x18x29 — Avenida das Colunatas: pista de lajotas com canteiro central de estátuas e piras,
    colunatas com arquitrave dos dois lados; uma coluna tombou atravessada na pista."""
    rng = random.Random(1203011)
    c, g = _avenue_base(rng, "colonnade")
    _colonnade(c, 1, g, rng)
    _colonnade(c, 13, g, rng, broken_p=0.3)
    for z in (6, 22):
        brazier(c, 7, g + 1, z, tall=2)
    statue(c, 7, g + 1, 14, "north", rng, "sage")
    fallen_column(c, 5, g + 1, 19, "east", 5, rng)
    rubble(c, 12, g + 1, 9, 1, rng)
    for z in (3, 11, 25):
        put(c, 2, g + 1, z, S("minecraft:decorated_pot"))
    return _avenue_finish(c, g, rng, "colonnade", "ascension:atlantis_ends", label="av_colunata")


def build_atlantis_avenue_aqueduct() -> StructureCanvas:
    """15x18x29 — Avenida do Aqueduto: arcada alta de pilares e arcos carregando o canal de água doce que
    abastecia os jardins; um vão desabou e os blocos do canal estão espalhados na pista."""
    rng = random.Random(1203012)
    c, g = _avenue_base(rng, "aqueduct")
    _colonnade(c, 1, g, rng, broken_p=0.15)
    piers = [1, 8, 17, 24]  # vão de 7 entre 8 e 17 deixa livre a entrada lateral (z = 16)
    for z in piers:
        fill(c, 12, g + 1, z, 13, g + 11, z + 1, PRIS_BR)
        fill(c, 12, g + 1, z, 13, g + 1, z + 1, PRIS_DK)
        put(c, 12, g + 6, z, SEA_LANTERN)
    collapsed = (17, 24)
    for a, b in zip(piers, piers[1:]):
        if (a, b) == collapsed:
            continue
        for xx in (12, 13):
            arch(c, a + 2, b - 1, g + 6, xx, PRIS_BR, axis="z", keystone=MARBLE_CH)
    for z in range(0, AV_L):
        if collapsed[0] + 2 <= z <= collapsed[1] - 1:
            continue
        put(c, 12, g + 12, z, PRIS_DK)
        put(c, 13, g + 12, z, PRIS_DK)
        put(c, 11, g + 12, z, slab("minecraft:dark_prismarine_slab", "top"))
        put(c, 14, g + 12, z, slab("minecraft:dark_prismarine_slab", "top"))
        put(c, 11, g + 13, z, S("minecraft:prismarine_wall"))
        put(c, 14, g + 13, z, S("minecraft:prismarine_wall"))
        put(c, 12, g + 13, z, BRONZE)
        put(c, 13, g + 13, z, BRONZE)
    for z in range(collapsed[0] + 2, collapsed[1]):
        rubble(c, rng.choice([9, 10, 12]), g + 1, z, 1, rng)
    put(c, 12, g + 1, 21, S(MARBLE_PILLAR, axis="z"))
    brazier(c, 7, g + 1, 4)
    brazier(c, 7, g + 1, 25)
    return _avenue_finish(c, g, rng, "aqueduct", "ascension:atlantis_ends", label="av_aqueduto")


def build_atlantis_avenue_ruined() -> StructureCanvas:
    """15x18x29 — Avenida Partida: o terremoto do naufrágio abriu uma fenda na pista; colunas quebradas,
    uma torre de vigia caiu de través e o recife tomou os escombros."""
    rng = random.Random(1203013)
    c, g = _avenue_base(rng, "ruined")
    _colonnade(c, 1, g, rng, broken_p=0.6, beam=False)
    _colonnade(c, 13, g, rng, broken_p=0.7, beam=False)
    # fenda na pista
    for z in range(9, 20):
        w = 1 + int(2 * math.sin((z - 9) / 11 * math.pi))
        x0 = 7 + int(1.5 * math.sin(z * 0.8))
        for x in range(x0 - w, x0 + w + 1):
            for y in range(1, g + 1):
                put(c, x, y, z, WATER)
            put(c, x, 0, z, "minecraft:magma_block" if (x + z) % 7 == 0 else "minecraft:gravel")
    _fallen_tower(c, 0, 23, 1, 0.15, 15, g + 1, rng)
    for p in ((4, 5), (10, 13), (5, 21), (11, 26)):
        rubble(c, p[0], g + 1, p[1], rng.randint(1, 2), rng)
    fallen_column(c, 9, g + 1, 3, "south", 4, rng)
    statue(c, 12, g + 1, 13, "west", rng, "guardian", headless=True)
    return _avenue_finish(c, g, rng, "ruined", "ascension:atlantis_ends", label="av_partida")


def build_atlantis_avenue_harbor() -> StructureCanvas:
    """15x18x29 — Avenida do Porto: leva ao atracadouro; ânforas tombadas, carrinho de carga largado,
    postes de amarração e placas de bronze indicando a doca."""
    rng = random.Random(1203014)
    c, g = _avenue_base(rng, "harbor")
    _colonnade(c, 1, g, rng, step=6, broken_p=0.2)
    _colonnade(c, 13, g, rng, step=6, broken_p=0.2)
    for z in range(3, 27, 5):
        put(c, 4, g + 1, z, S("minecraft:decorated_pot"))
        put(c, 10, g + 1, z + 2, S("minecraft:decorated_pot"))
    # carrinho de carga
    fill(c, 6, g + 1, 12, 8, g + 1, 15, "minecraft:stripped_dark_oak_wood")
    for x in (6, 8):
        for z in (12, 15):
            put(c, x, g + 1, z, S("minecraft:dark_oak_trapdoor", facing="north", half="bottom", open=True, powered=False))
    put(c, 7, g + 2, 13, S("minecraft:barrel", facing="up", open=False))
    put(c, 7, g + 2, 14, S("minecraft:decorated_pot"))
    put(c, 6, g + 2, 14, S("minecraft:decorated_pot"))
    for z in (8, 20):
        brazier(c, 7, g + 1, z)
    put(c, 12, g + 1, 27, S("create_high_seas:anchor", facing="west", has_cable=False))
    return _avenue_finish(c, g, rng, "harbor", "ascension:atlantis_berths", label="av_porto")


def build_atlantis_sacred_way() -> StructureCanvas:
    """15x18x29 — Via Sagrada: alameda de guardiões com tridentes e obeliscos que leva ao templo;
    as piras ainda brilham, mas metade dos guardiões caiu."""
    rng = random.Random(1203015)
    c, g = _avenue_base(rng, "sacred")
    for i, z in enumerate(range(3, 27, 6)):
        for x, f in ((2, "east"), (12, "west")):
            fallen = (i + x) % 3 == 0
            if fallen:
                fill(c, x - 1, g + 1, z - 1, x + 1, g + 1, z + 1, PRIS_DK)
                fallen_column(c, x, g + 2, z + 1, "south", 3, rng)
                put(c, x + (2 if x < 7 else -2), g + 1, z - 1, MARBLE_CH)
            else:
                statue(c, x, g + 1, z, f, rng, "guardian")
    for z in (0, 28):
        pass
    for z in (6, 12, 18, 24):
        for x in (4, 10):
            put(c, x, g + 1, z, S("minecraft:prismarine_wall"))
            put(c, x, g + 2, z, SEA_LANTERN)
    # obelisco no eixo
    fill(c, 6, g + 1, 13, 8, g + 1, 15, PRIS_DK)
    fill(c, 7, g + 2, 14, 7, g + 9, 14, LUMI)
    put(c, 7, g + 10, 14, GOLD)
    return _avenue_finish(c, g, rng, "sacred", "ascension:atlantis_temple", pods=True, label="via_sagrada")


# --- módulos laterais (pods): 19 x 19, entrada na borda z = 18 voltada para a avenida -------------------

POD = 19


def _pod_entry(c, g, x=9):
    atl_jigsaw(c, x, g + 1, POD - 1, "south", "atlantis_pod_entry", "atlantis_pod_socket", "minecraft:empty")


def _airlock(c, x, g, z_out, z_in, block="mcwdoors:metal_reinforced_door", wall=PRIS_DK):
    """Antecâmara reta ao longo de z: porta externa em z_out, porta interna em z_in, câmara seca entre elas."""
    lo, hi = min(z_out, z_in), max(z_out, z_in)
    for z in range(lo, hi + 1):
        for y in range(g, g + 5):
            for xx in (x - 2, x - 1, x, x + 1, x + 2):
                edge = xx in (x - 2, x + 2) or y in (g, g + 4)
                if abs(xx - x) <= 1 and not edge:
                    put(c, xx, y, z, AIR)
                else:
                    put(c, xx, y, z, wall)
        put(c, x - 2, g + 2, z, LUMI)
    for z in (z_out, z_in):
        for xx in (x - 1, x + 1):
            for y in range(g + 1, g + 4):
                put(c, xx, y, z, wall)
        put(c, x, g + 3, z, wall)
        door(c, x, g + 1, z, block, "south" if z_out > z_in else "north")
    put(c, x + 1, g + 3, (lo + hi) // 2, SEA_LANTERN)
    mark_dry(c, x - 2, g, lo, x + 2, g + 4, hi)


def build_atlantis_dome_garden() -> StructureCanvas:
    """19x17x19 — Cúpula-Jardim: estufa de vidro com nervuras de bronze, ainda seca por trás da antecâmara.
    Canteiros em terraços, azaleias floridas, trepadeiras luminosas no zênite e a bancada da jardineira largada
    com mudas por plantar."""
    rng = random.Random(1203021)
    c = StructureCanvas(POD, 17, POD)
    g = G
    plinth(c, 0, 0, POD - 1, POD - 1, g, rng)
    cx, cz, r, ry = 9, 7, 7, 8
    disc(c, cx, g, cz, r + 1.2, PRIS_DK)
    ring_cells = []
    inside = ellipsoid(c, cx, g + 1, cz, r, ry, MARBLE_BR, rib=MARBLE_BR, glass=GLASS_A, ribs=8, rings=(3,))
    mark_dry(c, cx - r - 1, g, cz - r - 1, cx + r + 1, g + ry + 2, cz + r + 1,
             pred=lambda x, y, z: ((x - cx) / r) ** 2 + ((z - cz) / r) ** 2 + ((y - g - 1) / ry) ** 2 <= 1.0 + 1e-6
             or (y == g and math.hypot(x - cx, z - cz) <= r + 0.5))
    # soleira de prismarinho em volta da base
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            d = math.hypot(x - cx, z - cz)
            if r + 0.3 < d <= r + 1.4 and z < POD - 1:
                put(c, x, g + 1, z, slab("minecraft:dark_prismarine_slab"))
    # solo e canteiros em terraço
    for (x, y, z) in inside:
        if y == g + 1:
            d = math.hypot(x - cx, z - cz)
            put(c, x, g, z, "minecraft:moss_block" if d > 4.5 else "minecraft:grass_block" if d > 1.5 else MARBLE)
            if 4.5 < d < 6.3 and rng.random() < 0.9:
                put(c, x, g + 1, z, "minecraft:rooted_dirt" if rng.random() < 0.5 else "minecraft:moss_block")
    for (x, y, z) in inside:
        d = math.hypot(x - cx, z - cz)
        if y == g + 1 and 2 <= d <= 4.5 and rng.random() < 0.55:
            put(c, x, y, z, rng.choice(["minecraft:short_grass", "minecraft:fern", "minecraft:torchflower", "minecraft:poppy",
                                        "minecraft:azure_bluet", "minecraft:lily_of_the_valley", "minecraft:cornflower"]))
        if y == g + 2 and 4.5 < d < 6.3 and get(c, x, y - 1, z) in ("minecraft:moss_block", "minecraft:rooted_dirt") \
                and rng.random() < 0.45:
            put(c, x, y, z, rng.choice(["minecraft:flowering_azalea", "minecraft:azalea", "minecraft:fern"]))
    # caminho em cruz, fonte seca e bancos
    for k in range(-6, 7):
        for x, z in ((cx + k, cz), (cx, cz + k)):
            if (x, g + 1, z) in inside:
                put(c, x, g, z, MARBLE if abs(k) > 1 else PRIS_DK)
                if get(c, x, g + 1, z) != AIR:
                    put(c, x, g + 1, z, AIR)
    fill(c, cx - 1, g + 1, cz - 1, cx + 1, g + 1, cz + 1, slab("minecraft:prismarine_brick_slab"))
    put(c, cx, g + 1, cz, PRIS_DK)
    put(c, cx, g + 2, cz, S("minecraft:prismarine_wall"))
    put(c, cx, g + 3, cz, SEA_LANTERN)
    for (bx, bz, f) in ((cx - 3, cz + 2, "north"), (cx + 3, cz - 2, "south")):
        put(c, bx, g + 1, bz, stair("minecraft:dark_oak_stairs", f))
        put(c, bx + 1, g + 1, bz, stair("minecraft:dark_oak_stairs", f))
    # trepadeiras luminosas pendendo do zênite
    for (x, z) in ((cx - 2, cz - 1), (cx + 2, cz + 1), (cx + 1, cz - 3), (cx - 1, cz + 3), (cx, cz)):
        top = max(y for (xx, y, zz) in inside if xx == x and zz == z)
        n = rng.randint(2, 4) if (x, z) != (cx, cz) else 2
        for k in range(n):
            y = top - k
            last = k == n - 1
            put(c, x, y, z, S("minecraft:cave_vines" if last else "minecraft:cave_vines_plant", berries=rng.random() < 0.7))
    for (x, z) in ((cx - 4, cz - 4), (cx + 4, cz + 4), (cx + 4, cz - 4), (cx - 4, cz + 4)):
        put(c, x, g, z, SEA_LANTERN)
    # bancada da jardineira e baú
    put(c, cx + 4, g + 1, cz + 3, S("beautify:botanist_workbench", facing="west"))
    put(c, cx + 5, g + 1, cz + 2, S("minecraft:composter", level=3))
    put(c, cx + 4, g + 1, cz + 1, "minecraft:potted_azalea_bush")
    loot(c, cx + 2, g + 1, cz - 3, "p12_atlantis_garden", facing="west")
    _airlock(c, cx, g, POD - 2, 14)
    for y in (g + 2, g + 3):
        put(c, cx, y, 13, AIR)
    _pod_entry(c, g, x=12)
    return _atl_finish(c, rng, 0.25, 0.5, label="cupula_jardim")


def build_atlantis_dome_archive() -> StructureCanvas:
    """19x16x19 — Arquivo das Marés: salão de leitura frontal rachado e alagado (estantes caídas, tábuas de
    pedra espalhadas) e, atrás da porta-estanque, o acervo seco com galeria, lecternas e o baú do arquivista."""
    rng = random.Random(1203022)
    c = StructureCanvas(POD, 16, POD)
    g = G
    plinth(c, 0, 0, POD - 1, POD - 1, g, rng)
    x1, x2, z1, z2 = 2, 16, 1, 16
    top = g + 9
    # casca
    for y in range(g, top + 1):
        ring(c, x1, y, z1, x2, z2, PRIS_DK if y <= g + 1 else MARBLE_BR if y < top - 1 else PRIS_BR)
    fill(c, x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, PRIS_DK)
    fill(c, x1 + 1, g + 1, z1 + 1, x2 - 1, top - 1, z2 - 1, AIR)
    fill(c, x1, top, z1, x2, top, z2, PRIS_DK)
    for x in range(x1, x2 + 1, 2):
        for z in (z1, z2):
            fill(c, x, g + 1, z, x, top - 1, z, PRIS_DK if x % 4 == 2 else PRIS_BR)
    for z in range(z1, z2 + 1, 3):
        for x in (x1, x2):
            fill(c, x, g + 1, z, x, top - 1, z, PRIS_DK)
    # telhado de bronze escalonado
    for k in range(4):
        fill(c, x1 + k, top + 1 + k, z1, x2 - k, top + 1 + k, z2, BRONZE)
        fill(c, x1 + k, top + 1 + k, z1 + 1, x2 - k, top + 1 + k, z2 - 1, PRIS_DK if k < 3 else BRONZE)
    for k in range(4):
        for z in range(z1, z2 + 1):
            put(c, x1 + k - 1, top + 1 + k, z, stair(BRONZE_ST, "east"))
            put(c, x2 - k + 1, top + 1 + k, z, stair(BRONZE_ST, "west"))
    # parede estanque entre o salão alagado (z 11..15) e o acervo seco (z 2..9)
    zb = 10
    fill(c, x1, g + 1, zb, x2, top - 1, zb, PRIS_DK)
    door(c, 9, g + 1, zb, "mcwdoors:metal_reinforced_door", "south")
    mark_dry(c, x1, g, z1, x2, top, zb)
    # acervo seco: estantes em fileiras, galeria e escada
    for x in (5, 8, 11, 14):
        for z in range(z1 + 1, zb - 2):
            if x in (8, 11) and z == 5:
                continue
            fill(c, x, g + 1, z, x, g + 3, z, "minecraft:bookshelf")
    # galeria superior (piso em g+4, z 2..4) com estantes na parede do fundo e guarda-corpo
    for x in range(x1 + 1, x2):
        for z in (z1 + 1, z1 + 2, z1 + 3):
            put(c, x, g + 4, z, slab("minecraft:dark_oak_slab", "top") if z > z1 + 1 else PRIS_BR)
        for y in range(g + 5, g + 8):
            put(c, x, y, z1 + 1, "minecraft:bookshelf" if x % 4 else LUMI)
        put(c, x, g + 5, z1 + 3, S("minecraft:prismarine_wall") if x != x1 + 1 else AIR)
    for k, z in enumerate((8, 7, 6, 5)):
        put(c, x1 + 1, g + 1 + k, z, stair("minecraft:dark_oak_stairs", "north"))
        for y in range(g + 2 + k, g + 5 + k):
            if y < top:
                put(c, x1 + 1, y, z, AIR)
    for z in (z1 + 1, z1 + 2, z1 + 3):
        for y in (g + 5, g + 6):
            put(c, x1 + 1, y, z, AIR) if z > z1 + 1 else None
    for x, f in ((10, "south"), (6, "north"), (13, "north")):
        put(c, x, g + 1, 8, S("minecraft:lectern", facing=f))
    put(c, 9, g + 1, 2, S("minecraft:chiseled_bookshelf", facing="south", slot_0_occupied=True, slot_1_occupied=True,
                          slot_2_occupied=False, slot_3_occupied=True, slot_4_occupied=False, slot_5_occupied=True))
    loot(c, 10, g + 1, z1 + 1, "p12_atlantis_archive", facing="south")
    for x, z in ((6, 3), (12, 7), (7, 9), (15, 2)):
        put(c, x, g + 1, z, rng.choice(["supplementaries:book_pile", S("minecraft:candle", candles="3", lit=False)]))
    for x in (5, 9, 13):
        put(c, x, top - 1, 5, S("minecraft:lantern", hanging=True))
    # salão frontal alagado: estantes tombadas, tábuas de pedra, janelas rachadas
    for z in range(zb + 1, z2):
        for x in (3, 15):
            put(c, x, g + 1, z, rng.choice(["minecraft:bookshelf", PRIS_BR, slab("minecraft:prismarine_brick_slab")]))
    for x, z in ((6, 12), (12, 13), (8, 14)):
        put(c, x, g + 1, z, S("minecraft:bookshelf") if rng.random() < 0.5 else MARBLE_CH)
        put(c, x + 1, g + 1, z, slab("minecraft:smooth_quartz_slab"))
    for x in range(x1 + 2, x2 - 1, 4):
        for y in (g + 4, g + 5, g + 6):
            put(c, x, y, z2, AIR if rng.random() < 0.6 else S("minecraft:cyan_stained_glass_pane"))
    # portal aberto para a avenida
    for x in (8, 9, 10):
        for y in range(g + 1, g + 5):
            put(c, x, y, z2, AIR)
    put(c, 9, g + 5, z2, MARBLE_CH)
    for x in (7, 11):
        column(c, x, g + 1, z2 + 1, 5, capital=True)
    for x in range(7, 12):
        put(c, x, g + 7, z2 + 1, PRIS_BR)
    _pod_entry(c, g)
    return _atl_finish(c, rng, 0.3, 0.55, label="arquivo")


def _round_house(c, cx, cz, g, rng, r=3.5, h=4, collapsed=False, door_dir="south"):
    """Casa redonda atlante: paredes de prismarinho, faixa de quartzo, cúpula de bronze e mobília de pedra."""
    cells = cyl_wall(c, cx, g + 1, g + h, cz, r, lambda x, y, z: PRIS_DK if y == g + h else
                     PRIS_BR if y == g + 1 else "minecraft:calcite")
    if not collapsed:
        ellipsoid(c, cx, g + h + 1, cz, r + 0.6, 3, BRONZE, rib=PRIS_DK, ribs=6, glass=BRONZE)
        put(c, cx, g + h + 4, cz, SEA_LANTERN)
    else:
        rubble(c, cx, g + 1, cz, 2, rng, [BRONZE, PRIS_BR, MARBLE, PRIS, slab(BRONZE_SL), stair(BRONZE_ST, "east"),
                                          slab("minecraft:prismarine_brick_slab"), PRIS_DK])
    dx, dz = VEC[door_dir]
    ex, ez = cx + int(dx * (r + 0.5)), cz + int(dz * (r + 0.5))
    for y in range(g + 1, g + 4):
        put(c, ex, y, ez, AIR)
    # janelas redondas
    for d in H4:
        if d == door_dir:
            continue
        wx, wz = VEC[d]
        put(c, cx + int(wx * (r + 0.5)), g + 2, cz + int(wz * (r + 0.5)), AIR)
    if collapsed:
        return
    # mobília de pedra (resiste à água)
    bdir = OPP[door_dir]
    bx, bz = VEC[bdir]
    px, pz = VEC[CW[door_dir]]
    put(c, cx + bx * 2 + px, g + 1, cz + bz * 2 + pz, S("minecraft:cyan_bed", facing=bdir, part="head", occupied=False))
    put(c, cx + bx * 1 + px, g + 1, cz + bz * 1 + pz, S("minecraft:cyan_bed", facing=bdir, part="foot", occupied=False))
    put(c, cx - px * 2, g + 1, cz - pz * 2, slab("minecraft:smooth_quartz_slab", "top"))
    put(c, cx - px * 2 + dx, g + 1, cz - pz * 2 + dz, stair("minecraft:prismarine_stairs", OPP[door_dir]))
    put(c, cx - px * 2, g + 2, cz - pz * 2, S("minecraft:decorated_pot"))
    put(c, cx, g + h, cz, S("minecraft:chain", axis="y"))


def build_atlantis_residences() -> StructureCanvas:
    """19x14x19 — Bairro das Conchas: três casas redondas em volta de um pátio com cisterna; uma cúpula ruiu,
    as camas ainda estão feitas e a família deixou a louça na mesa ao fugir."""
    rng = random.Random(1203023)
    c = StructureCanvas(POD, 14, POD)
    g = G
    plinth(c, 0, 0, POD - 1, POD - 1, g, rng)
    for x in range(POD):
        for z in range(POD):
            if math.hypot(x - 9, z - 10) < 3.2 or abs(x - 9) <= 1:
                put(c, x, g, z, MARBLE if (x + z) % 2 else MARBLE_BR)
    _round_house(c, 4, 5, g, rng, door_dir="east")
    _round_house(c, 14, 5, g, rng, door_dir="west", collapsed=True)
    _round_house(c, 4, 14, g, rng, r=3.2, door_dir="east")
    # cisterna do pátio
    ring(c, 8, g + 1, 9, 10, 11, PRIS_DK)
    put(c, 9, g, 10, WATER)
    put(c, 9, g - 1, 10, PRIS_DK)
    put(c, 9, g + 1, 10, AIR)
    for x in (8, 10):
        put(c, x, g + 2, 9, S("minecraft:prismarine_wall"))
    for x in range(8, 11):
        put(c, x, g + 3, 9, slab(BRONZE_SL))
    # varal de ânforas e baú de família
    for z in (12, 14, 16):
        put(c, 16, g + 1, z, S("minecraft:decorated_pot"))
    statue(c, 14, g + 1, 14, "west", rng, "priestess")
    loot(c, 5, g + 1, 7, "p12_atlantis_dwelling", facing="north")
    loot(c, 15, g + 1, 3, "p12_atlantis_dwelling", facing="south")
    brazier(c, 11, g + 1, 16)
    _pod_entry(c, g)
    return _atl_finish(c, rng, 0.45, 0.65, label="residencias")


# --- terminais ------------------------------------------------------------------------------------------

def build_atlantis_statue_terrace() -> StructureCanvas:
    """19x18x17 — Terraço do Colosso: o rei-marinheiro de mármore tombou do pedestal; a cabeça colossal
    rolou para a escadaria e o recife cresceu sobre o rosto."""
    rng = random.Random(1203031)
    c = StructureCanvas(19, 18, 17)
    g = G
    plinth(c, 0, 0, 18, 16, g, rng)
    for x in range(19):
        for z in range(17):
            if math.hypot(x - 9, z - 2) > 10.5:
                c.blocks.pop((x, g, z), None)
                c.blocks.pop((x, g - 1, z), None)
                c.blocks.pop((x, g - 2, z), None)
    # degraus descendo ao leito
    for x in range(19):
        for z in range(17):
            d = math.hypot(x - 9, z - 2)
            if 10.5 < d <= 11.5:
                put(c, x, g - 1, z, slab("minecraft:prismarine_brick_slab", "top"))
    # pedestal e pernas do colosso
    fill(c, 6, g + 1, 6, 12, g + 2, 11, PRIS_DK)
    fill(c, 7, g + 3, 7, 11, g + 3, 10, MARBLE_BR)
    for x in (8, 10):
        fill(c, x, g + 4, 8, x, g + 8, 9, MARBLE)
    put(c, 9, g + 4, 8, MARBLE)
    fill(c, 8, g + 9, 8, 10, g + 9, 9, MARBLE)
    put(c, 9, g + 10, 8, slab("minecraft:quartz_slab"))
    # tronco caído e cabeça
    fill(c, 3, g + 1, 12, 6, g + 3, 13, MARBLE)
    fill(c, 2, g + 1, 12, 2, g + 2, 13, MARBLE_BR)
    fill(c, 12, g + 1, 13, 16, g + 5, 16, MARBLE)
    put(c, 13, g + 4, 13, SEA_LANTERN)
    put(c, 15, g + 4, 13, SEA_LANTERN)
    put(c, 14, g + 3, 13, stair("minecraft:quartz_stairs", "north"))
    fill(c, 12, g + 6, 13, 16, g + 6, 16, BRONZE)
    for x in range(12, 17, 2):
        put(c, x, g + 7, 14, S("minecraft:lightning_rod", facing="up", powered=False))
    fallen_column(c, 1, g + 1, 4, "east", 4, rng)
    for x, z in ((3, 3), (15, 4)):
        brazier(c, x, g + 1, z)
    rubble(c, 4, g + 1, 9, 1, rng)
    atl_jigsaw(c, 9, g + 1, 0, "north", "atlantis_way_in", "atlantis_gate", "minecraft:empty")
    return _atl_finish(c, rng, 0.45, 0.7, label="colosso")


def build_atlantis_fallen_gate() -> StructureCanvas:
    """15x16x13 — Porta dos Ventos: arco triunfal no limite da cidade; metade da arcada desabou e a placa de bronze
    com o brasão está caída no leito."""
    rng = random.Random(1203032)
    c = StructureCanvas(15, 16, 13)
    g = G
    plinth(c, 0, 0, 14, 8, g, rng)
    for x in (1, 2, 12, 13):
        fill(c, x, g + 1, 2, x, g + 9, 5, PRIS_BR)
    for x in (1, 13):
        fill(c, x, g + 1, 2, x, g + 9, 2, S(MARBLE_PILLAR, axis="y"))
        fill(c, x, g + 1, 5, x, g + 9, 5, S(MARBLE_PILLAR, axis="y"))
    for z in (2, 3, 4, 5):
        arch(c, 3, 11, g + 5, z, PRIS_BR, axis="x", keystone=GOLD)
    fill(c, 1, g + 10, 2, 7, g + 11, 5, PRIS_DK)
    fill(c, 1, g + 12, 2, 6, g + 12, 5, BRONZE)
    # metade leste desabada
    for (x, y, z) in list(c.blocks):
        if x >= 8 and y >= g + 8 and 2 <= z <= 5 and rng.random() < 0.9:
            c.blocks.pop((x, y, z), None)
    fill(c, 12, g + 7, 2, 13, g + 9, 5, AIR)
    rubble(c, 10, g + 1, 9, 2, rng)
    fill(c, 4, g + 1, 9, 7, g + 1, 11, BRONZE)
    put(c, 5, g + 2, 10, GOLD)
    for x in range(5, 10):
        put(c, x, g, 7 + (x % 2), PRIS_DK)
    atl_jigsaw(c, 7, g + 1, 0, "north", "atlantis_way_in", "atlantis_gate", "minecraft:empty")
    return _atl_finish(c, rng, 0.5, 0.7, label="porta")


def build_atlantis_temple_shrine() -> StructureCanvas:
    """31x22x31 — Templo do Abismo (ponto difícil): zigurate de três terraços com escadaria monumental e naos de
    bronze no topo. Atrás do altar, um poço escuro desce ao labirinto alagado; um ramo termina no ossuário dos
    sacerdotes afogados, o outro na antecâmara do relicário, a única sala do templo que ainda tem ar."""
    rng = random.Random(1203041)
    c = StructureCanvas(31, 22, 31)
    g = G
    plinth(c, 0, 0, 30, 30, g, rng)
    tiers = [(2, 3, 28, 29, g + 1, g + 4), (6, 7, 24, 25, g + 5, g + 8), (10, 11, 20, 21, g + 9, g + 11)]
    for ti, (x1, z1, x2, z2, y1, y2) in enumerate(tiers):
        fill(c, x1, y1, z1, x2, y2, z2, (PRIS_BR, MARBLE_BR, PRIS_BR)[ti])
        ring(c, x1, y1, z1, x2, z2, PRIS_DK)
        ring(c, x1, y2, z1, x2, z2, MARBLE)
        for x in range(x1, x2 + 1, 4):
            for z in (z1, z2):
                fill(c, x, y1 + 1, z, x, y2 - 1, z, LUMI if (x // 4) % 2 else MARBLE_PILLAR)
        for z in range(z1, z2 + 1, 4):
            for x in (x1, x2):
                fill(c, x, y1 + 1, z, x, y2 - 1, z, LUMI if (z // 4) % 2 else MARBLE_PILLAR)
        for x in range(x1, x2 + 1):
            put(c, x, y2 + 1, z1, stair(BRONZE_ST, "south"), keep=True)
            put(c, x, y2 + 1, z2, stair(BRONZE_ST, "north"), keep=True)
        for z in range(z1 + 1, z2):
            put(c, x1, y2 + 1, z, stair(BRONZE_ST, "east"), keep=True)
            put(c, x2, y2 + 1, z, stair(BRONZE_ST, "west"), keep=True)
    # escadaria monumental na face norte
    for k in range(11):
        z, y = 3 + k, g + 1 + k
        for x in range(13, 18):
            put(c, x, y, z, stair("minecraft:prismarine_brick_stairs", "south") if 13 < x < 17 else PRIS_DK)
            for yy in range(y + 1, g + 13):
                if 13 < x < 17:
                    put(c, x, yy, z, AIR)
        for x in (12, 18):
            put(c, x, y, z, MARBLE)
            put(c, x, y + 1, z, S("minecraft:prismarine_wall"))
    for x in (12, 18):
        brazier(c, x, g + 1, 1)
    # naos no topo
    top = g + 11
    fill(c, 12, top, 13, 18, top, 19, MARBLE_BR)
    for x in (12, 14, 16, 18):
        column(c, x, top + 1, 13, 4, capital=True)
    fill(c, 12, top + 1, 15, 12, top + 4, 19, PRIS_BR)
    fill(c, 18, top + 1, 15, 18, top + 4, 19, PRIS_BR)
    fill(c, 12, top + 1, 19, 18, top + 4, 19, PRIS_BR)
    for k in range(4):
        fill(c, 11 + k, top + 5 + k, 12 + k, 19 - k, top + 5 + k, 20 - k, BRONZE)
    put(c, 15, top + 9, 16, GOLD)
    # estátua de culto e altar; o poço se esconde atrás do altar
    statue(c, 15, top + 1, 18, "north", rng, "priestess")
    fill(c, 14, top + 1, 15, 16, top + 1, 15, PRIS_DK)
    put(c, 15, top + 2, 15, SEA_LANTERN)
    for x in (13, 17):
        put(c, x, top + 1, 14, S("minecraft:decorated_pot"))
    shaft = [(13, 17), (13, 18)]
    for (x, z) in shaft:
        for y in range(g + 1, top + 1):
            put(c, x, y, z, AIR)
        put(c, x, top + 1, z, AIR)
    # labirinto alagado no núcleo do primeiro terraço (escuro de propósito)
    corridors = [((7, 18), (13, 18)), ((7, 18), (7, 25)), ((7, 25), (9, 25)), ((4, 18), (7, 18)), ((4, 12), (4, 18))]
    for (ax, az), (bx, bz) in corridors:
        for x in range(min(ax, bx), max(ax, bx) + 1):
            for z in range(min(az, bz), max(az, bz) + 1):
                for y in (g + 1, g + 2, g + 3):
                    put(c, x, y, z, AIR)
    # ossuário dos sacerdotes (beco sem saída)
    fill(c, 3, g + 1, 9, 6, g + 3, 12, AIR)
    for x, z in ((3, 9), (6, 9), (3, 10)):
        put(c, x, g + 1, z, S("minecraft:bone_block", axis="y"))
    put(c, 5, g + 1, 9, "minecraft:skeleton_skull")
    put(c, 4, g + 1, 10, S("minecraft:bone_block", axis="x"))
    put(c, 6, g + 2, 9, "minecraft:skeleton_skull")
    put(c, 3, g + 1, 12, S("minecraft:decorated_pot"))
    # antecâmara e relicário seco
    for y in range(g + 1, g + 4):
        put(c, 10, y, 25, PRIS_DK)
        put(c, 12, y, 25, PRIS_DK)
    fill(c, 11, g + 1, 24, 11, g + 3, 24, PRIS_DK)
    fill(c, 11, g + 1, 26, 11, g + 3, 26, PRIS_DK)
    put(c, 10, g + 1, 25, AIR)
    put(c, 10, g + 2, 25, AIR)
    door(c, 10, g + 1, 25, "mcwdoors:metal_reinforced_door", "east")
    put(c, 11, g + 1, 25, AIR)
    put(c, 11, g + 2, 25, AIR)
    put(c, 11, g + 3, 25, PRIS_DK)
    vx1, vz1, vx2, vz2 = 12, 21, 20, 27
    fill(c, vx1, g, vz1, vx2, g + 4, vz2, PRIS_DK)
    fill(c, vx1 + 1, g + 1, vz1 + 1, vx2 - 1, g + 3, vz2 - 1, AIR)
    door(c, vx1, g + 1, 25, "mcwdoors:metal_reinforced_door", "east")
    mark_dry(c, 10, g, 21, vx2, g + 4, vz2)
    fill(c, vx1 + 1, g, vz1 + 1, vx2 - 1, g, vz2 - 1, GOLD)
    fill(c, vx1 + 2, g, vz1 + 2, vx2 - 2, g, vz2 - 2, MARBLE_BR)
    for x, z in ((vx1 + 1, vz1 + 1), (vx2 - 1, vz1 + 1), (vx2 - 1, vz2 - 1)):
        put(c, x, g + 1, z, MARBLE_PILLAR)
        put(c, x, g + 2, z, SEA_LANTERN)
        put(c, x, g + 3, z, MARBLE_CH)
    fill(c, 15, g + 1, 22, 17, g + 1, 22, PRIS_DK)
    loot(c, 16, g + 2, 22, "p12_atlantis_temple", facing="south")
    loot(c, 18, g + 1, 25, "p12_atlantis_sanctuary", facing="west")
    put(c, 15, g + 2, 22, S("minecraft:amethyst_cluster", facing="up"))
    put(c, 17, g + 2, 22, S("minecraft:amethyst_cluster", facing="up"))
    put(c, 14, g + 1, 25, S("minecraft:decorated_pot"))
    put(c, 15, g + 3, 24, S("minecraft:lantern", hanging=True))
    # canto sudeste do segundo terraço desmoronou
    for (x, y, z) in list(c.blocks):
        if x >= 21 and z >= 22 and y >= g + 5 and rng.random() < 0.7:
            c.blocks.pop((x, y, z), None)
    rubble(c, 27, g + 5, 27, 2, rng)
    for x, z in ((3, 1), (27, 1)):
        statue(c, x, g + 1, z + 1, "north", rng, "guardian", headless=x > 20)
    atl_jigsaw(c, 15, g + 1, 0, "north", "atlantis_way_in", "atlantis_gate", "minecraft:empty")
    return _atl_finish(c, rng, 0.35, 0.6, label="templo")


def build_atlantis_sub_berth() -> StructureCanvas:
    """25x18x31 — Atracadouro Abobadado: baía de 9x10x23 sob abóbada de prismarinho, aberta para o mar e com
    tamanho para submarinos do Create. Cais dos dois lados, guindaste de bronze, armazém de ânforas, um
    esquife atlante afundado e a sala do mestre do porto, seca atrás da antecâmara."""
    rng = random.Random(1203051)
    c = StructureCanvas(25, 18, 31)
    g = G
    plinth(c, 0, 0, 24, 30, g, rng)
    # praça de chegada e pilares do portal
    for x in (9, 15):
        column(c, x, g + 1, 3, 7)
    for x in range(9, 16):
        put(c, x, g + 9, 3, PRIS_BR)
    # baía: fundo rebaixado até y = 0, água de 1 a g+9
    bx1, bx2, bz1, bz2 = 8, 16, 7, 30
    for x in range(bx1, bx2 + 1):
        for z in range(bz1, bz2 + 1):
            put(c, x, 0, z, "minecraft:gravel" if rng.random() < 0.3 else PRIS_DK)
            for y in range(1, g + 10):
                put(c, x, y, z, AIR)
    for z in range(bz1, bz2 + 1):
        for x in (bx1 - 1, bx2 + 1):
            fill(c, x, 0, z, x, g + 2, z, PRIS_DK)
    fill(c, bx1, 0, bz1 - 1, bx2, g + 2, bz1 - 1, PRIS_DK)
    # cais elevados
    for (qx1, qx2) in ((1, bx1 - 1), (bx2 + 1, 23)):
        fill(c, qx1, g + 1, bz1, qx2, g + 2, 29, PRIS_BR)
        for z in range(bz1, 30):
            put(c, qx2 if qx1 == 1 else qx1, g + 2, z, MARBLE)
    for k, z in enumerate((5, 6)):
        for x in list(range(2, 7)) + list(range(18, 23)):
            put(c, x, g + 1 + k, z, stair("minecraft:prismarine_brick_stairs", "south"))
    # abóbada sobre a baía
    for z in range(bz1, bz2):
        arch(c, bx1 - 1, bx2 + 1, g + 9, z, PRIS_BR if z % 5 else PRIS_DK, axis="x", keystone=SEA_LANTERN if z % 5 == 0 else None)
    for z in range(bz1, bz2, 5):
        for x in (bx1 - 1, bx2 + 1):
            fill(c, x, g + 3, z, x, g + 9, z, S(MARBLE_PILLAR, axis="y"))
    for z in range(bz1 + 2, bz2, 5):
        for x in (bx1 - 1, bx2 + 1):
            fill(c, x, g + 3, z, x, g + 8, z, PRIS_BR)
    # portal de mar com faróis-pilone
    for x in (bx1 - 2, bx2 + 2):
        fill(c, x, g + 1, 29, x, g + 14, 30, PRIS_DK)
        put(c, x, g + 15, 29, SEA_LANTERN)
        put(c, x, g + 15, 30, SEA_LANTERN)
        put(c, x, g + 16, 29, slab(BRONZE_SL))
    for x in range(bx1 - 1, bx2 + 2):
        put(c, x, g + 15, 30, BRONZE)
    put(c, 12, g + 15, 30, GOLD)
    # cabeços de amarração e argolas de corrente
    for z in range(9, 29, 4):
        for x in (bx1 - 1, bx2 + 1):
            put(c, x + (-1 if x < 12 else 1), g + 3, z, S("minecraft:prismarine_wall"))
            put(c, x, g + 3, z + 1, S("minecraft:chain", axis="x"))
    # sala do mestre do porto (seca)
    ox1, oz1, ox2, oz2 = 1, 10, 6, 18
    fill(c, ox1, g + 2, oz1, ox2, g + 7, oz2, PRIS_DK)
    fill(c, ox1 + 1, g + 3, oz1 + 1, ox2 - 1, g + 6, oz2 - 1, AIR)
    for z in (oz1 + 2, oz1 + 5):
        put(c, ox1, g + 4, z, S("minecraft:cyan_stained_glass_pane"))
        put(c, ox1, g + 5, z, S("minecraft:cyan_stained_glass_pane"))
    # antecâmara voltada para o cais (eixo x)
    fill(c, ox1, g + 2, 7, ox2, g + 7, 9, PRIS_DK)
    fill(c, ox1 + 2, g + 3, 8, ox2 - 1, g + 4, 8, AIR)
    fill(c, ox1 + 2, g + 3, 9, ox1 + 2, g + 4, 9, AIR)
    door(c, ox2, g + 3, 8, "mcwdoors:metal_reinforced_door", "west")
    fill(c, ox1 + 2, g + 3, oz1, ox1 + 2, g + 4, oz1, AIR)
    door(c, ox1 + 2, g + 3, oz1, "mcwdoors:metal_reinforced_door", "south")
    mark_dry(c, ox1, g + 2, 7, ox2, g + 7, oz2)
    put(c, 4, g + 5, 8, SEA_LANTERN)
    put(c, 2, g + 3, oz1 + 2, S("minecraft:lectern", facing="east"))
    put(c, 2, g + 3, oz1 + 3, "minecraft:cartography_table")
    put(c, 5, g + 3, oz2 - 1, S("minecraft:white_bed", facing="south", part="head", occupied=False))
    put(c, 5, g + 3, oz2 - 2, S("minecraft:white_bed", facing="south", part="foot", occupied=False))
    put(c, 2, g + 3, oz2 - 1, "minecraft:bookshelf")
    put(c, 2, g + 4, oz2 - 1, "supplementaries:book_pile")
    put(c, 3, g + 6, oz1 + 4, S("minecraft:lantern", hanging=True))
    loot(c, 5, g + 3, oz1 + 2, "p12_atlantis_berth", facing="west")
    # armazém leste alagado e guindaste de bronze
    fill(c, 19, g + 3, 11, 23, g + 7, 19, PRIS_BR)
    fill(c, 20, g + 3, 12, 22, g + 6, 18, AIR)
    fill(c, 19, g + 3, 14, 19, g + 5, 16, AIR)
    for z in range(12, 19, 2):
        put(c, 22, g + 3, z, S("minecraft:decorated_pot"))
        put(c, 22, g + 4, z, S("minecraft:decorated_pot")) if z % 4 == 0 else None
    put(c, 20, g + 3, 18, S("minecraft:barrel", facing="up", open=False))
    fill(c, 19, g + 3, 23, 19, g + 8, 23, BRONZE)
    for x in range(14, 20):
        put(c, x, g + 9, 23, slab(BRONZE_SL, "top") if x < 19 else BRONZE)
    put(c, 14, g + 8, 23, S("minecraft:chain", axis="y"))
    put(c, 14, g + 7, 23, S("minecraft:chain", axis="y"))
    put(c, 14, g + 6, 23, S("minecraft:lightning_rod", facing="down", powered=False))
    # esquife atlante afundado num canto da baía
    for z in range(18, 25):
        w = 1 if z in (18, 24) else 2
        for x in range(13 - w + 1, 13 + w):
            put(c, x, 1, z, "minecraft:dark_oak_planks")
        put(c, 13 - w, 2, z, stair("minecraft:dark_oak_stairs", "east"))
        put(c, 13 + w - 1 + 1, 2, z, stair("minecraft:dark_oak_stairs", "west"))
    put(c, 13, 2, 21, S("minecraft:decorated_pot"))
    fill(c, 13, 2, 20, 13, 6, 20, S("minecraft:dark_oak_fence"))
    atl_jigsaw(c, 12, g + 1, 0, "north", "atlantis_way_in", "atlantis_gate", "minecraft:empty")
    return _atl_finish(c, rng, 0.3, 0.55, label="atracadouro")



# =============================================================================
# KIT NAVAL: casco paramétrico no "espaço do navio" e cópia por colunas (guinada, banda e caturro)
# =============================================================================

RUST = ["factory_blocks:rust", "factory_blocks:rust_plates", "factory_blocks:srust", "factory_blocks:vrust"]
CONTAINER_COLORS = ["red", "blue", "orange", "green", "white", "gray", "yellow", "brown", "light_blue", "cyan"]


class Ship:
    """Casco de aço: x = comprimento (proa em x alto), z = boca, y = altura a partir da quilha.
    O perfil arredonda o bojo, afina a proa com roda inclinada e levanta o fundo na popa (vão da hélice)."""

    def __init__(self, L, B, D, sy, bow_len=16, stern_len=12, keel_rise=4, wl=None, bottom="minecraft:red_terracotta",
                 side="minecraft:blue_concrete", stripe="minecraft:white_terracotta", deck="immersiveengineering:sheetmetal_iron"):
        self.L, self.B, self.D = L, B, D
        self.c = StructureCanvas(L, sy, B)
        self.zc = (B - 1) / 2
        self.bow_len, self.stern_len, self.keel_rise = bow_len, stern_len, keel_rise
        self.wl = wl if wl is not None else int(D * 0.45)
        self.bottom, self.side, self.stripe, self.deck_block = bottom, side, stripe, deck

    def ymin(self, x):
        if x < self.stern_len:
            s = (self.stern_len - x) / self.stern_len
            return int(round(self.keel_rise * s ** 1.3))
        if x > self.L - self.bow_len:
            t = (x - (self.L - self.bow_len)) / self.bow_len
            return int(round(2.5 * t ** 2))
        return 0

    def hw(self, x, y):
        base = self.B / 2
        if x > self.L - self.bow_len - 1:
            t = (x - (self.L - self.bow_len - 1)) / self.bow_len - (self.D - y) / self.D * 0.22
            if t >= 1:
                return -1
            base *= math.sqrt(max(0.0, 1 - max(0.0, t) ** 1.8))
        if x < self.stern_len:
            s = (self.stern_len - x) / self.stern_len
            base *= 1 - 0.3 * s ** 2
        lo = self.ymin(x)
        if y == lo:
            base -= 2
        elif y == lo + 1:
            base -= 0.8
        return base

    def inside(self, x, y, z):
        if not (0 <= x < self.L) or y > self.D or y < self.ymin(x):
            return False
        return abs(z - self.zc) <= self.hw(x, y) + 0.01

    def build(self, rng, rust=0.08):
        c = self.c
        for x in range(self.L):
            for z in range(self.B):
                for y in range(0, self.D + 1):
                    if not self.inside(x, y, z):
                        continue
                    shell = any(not self.inside(x + a, y + b, z + d) for a, b, d in
                                ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                    if shell:
                        if y == self.D and not self.inside(x, y + 1, z) and abs(z - self.zc) < self.hw(x, y) - 0.6:
                            st = self.deck_block
                        elif y < self.wl:
                            st = self.bottom
                        elif y == self.wl:
                            st = self.stripe
                        else:
                            st = self.side
                        if rng.random() < rust:
                            st = rng.choice(RUST)
                        c.set(x, y, z, st)
                    else:
                        c.set(x, y, z, AIR)
        # teto do duplo fundo
        for x in range(self.L):
            lo = self.ymin(x)
            for z in range(self.B):
                if self.inside(x, lo + 1, z) and get(c, x, lo + 1, z) == AIR:
                    c.set(x, lo + 1, z, "immersiveengineering:sheetmetal_steel")
        # bulwark com corrimão no convés
        for x in range(self.L):
            for z in range(self.B):
                if self.inside(x, self.D, z) and not self.inside(x, self.D, z - 1 if z <= self.zc else z + 1):
                    put(c, x, self.D + 1, z, S("minecraft:iron_bars"))
        return self

    def cross(self, x, y1, y2, state=None, keep_air=True):
        """Antepara transversal estanque (preenche o interior do casco na estação x)."""
        for y in range(y1, y2 + 1):
            for z in range(self.B):
                if self.inside(x, y, z) and get(self.c, x, y, z) == AIR:
                    put(self.c, x, y, z, state or "immersiveengineering:sheetmetal_steel")

    def flat(self, y, x1, x2, state="immersiveengineering:sheetmetal_iron"):
        for x in range(x1, x2 + 1):
            for z in range(self.B):
                if self.inside(x, y, z) and get(self.c, x, y, z) == AIR:
                    put(self.c, x, y, z, state)

    def open_deck(self, x1, x2, z1, z2, coaming=True):
        """Escotilha de porão: abre o convés e ergue a braçola."""
        c = self.c
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                put(c, x, self.D, z, AIR)
        if coaming:
            for x in range(x1 - 1, x2 + 2):
                for z in (z1 - 1, z2 + 1):
                    put(c, x, self.D + 1, z, "immersiveengineering:sheetmetal_colored_yellow")
            for z in range(z1 - 1, z2 + 2):
                for x in (x1 - 1, x2 + 1):
                    put(c, x, self.D + 1, z, "immersiveengineering:sheetmetal_colored_yellow")


def container(c, x, y, z, length=5, color="red", axis="x", w=2, h=2):
    """Contêiner do Create Deco (2x2 de seção, comprimento ao longo de `axis`)."""
    st = S(f"createdeco:{color}_shipping_container", axis=axis, large=False)
    for k in range(length):
        for a in range(w):
            for b in range(h):
                if axis == "x":
                    put(c, x + k, y + b, z + a, st)
                else:
                    put(c, x + a, y + b, z + k, st)


def copy_section(dst, src, x_range, ox, oy, oz, yaw=0.0, roll=0.0, pitch=0.0, pivot_x=0, zc=None, ragged=None,
                 rng=None, y_cut=None):
    """Copia as colunas x em x_range do modelo `src` para `dst` com guinada (graus, em torno de pivot_x),
    banda (roll: inclinação transversal) e caturro (pitch) por cisalhamento vertical de colunas inteiras:
    portas, escadas e baús de uma coluna nunca se partem. `ragged=(x_borda, profundidade)` rasga a borda."""
    zc = (src.sz - 1) / 2 if zc is None else zc
    a = math.radians(yaw)
    ca, sa = math.cos(a), math.sin(a)
    tr, tp = math.tan(math.radians(roll)), math.tan(math.radians(pitch))
    cols = {}
    for (x, y, z), v in src.blocks.items():
        if x_range[0] <= x <= x_range[1]:
            cols.setdefault((x, z), []).append((y, v))
    xs = [x_range[0], x_range[1]]
    corners = [(x - pivot_x, z - zc) for x in xs for z in (0, src.sz - 1)]
    wx = [ox + u * ca - w * sa for u, w in corners]
    wz = [oz + u * sa + w * ca for u, w in corners]
    used_nbt = set()
    sdry = getattr(src, "dry", set())
    for X in range(int(min(wx)) - 2, int(max(wx)) + 3):
        for Z in range(int(min(wz)) - 2, int(max(wz)) + 3):
            u, w = (X - ox) * ca + (Z - oz) * sa, -(X - ox) * sa + (Z - oz) * ca
            x, z = int(round(u + pivot_x)), int(round(w + zc))
            col = cols.get((x, z))
            if not col:
                continue
            dy = int(round(tr * (z - zc) + tp * (x - pivot_x)))
            for y, (name, pt, nbt) in col:
                if y_cut is not None and y > y_cut:
                    continue
                if ragged:
                    edge, depth = ragged
                    dist = abs(x - edge)
                    if dist < depth and rng.random() < (1 - dist / depth) * (0.55 + 0.4 * math.sin(y * 1.7 + z)):
                        continue
                if nbt:
                    key = (x, y, z)
                    if key in used_nbt:
                        continue
                    used_nbt.add(key)
                Y = y + oy + dy
                if inb(dst, X, Y, Z):
                    dst.blocks[(X, Y, Z)] = (name, pt, nbt)
                    if (x, y, z) in sdry:
                        dry(dst).add((X, Y, Z))
    _fix_pairs(dst)


def _fix_pairs(c):
    """Remove metades órfãs de camas e portas depois de transformações."""
    for (x, y, z), (name, pt, nbt) in list(c.blocks.items()):
        props = dict(pt)
        if name.endswith("_bed") and "part" in props and "facing" in props:
            dx, dz = VEC[props["facing"]]
            sgn = 1 if props["part"] == "foot" else -1
            other = (x + dx * sgn, y, z + dz * sgn)
            if not get(c, *other).endswith("_bed"):
                c.blocks[(x, y, z)] = (AIR, (), None)
        if "door" in name and "trapdoor" not in name and props.get("half") in ("lower", "upper"):
            other = (x, y + (1 if props["half"] == "lower" else -1), z)
            if get(c, *other) != name:
                c.blocks[(x, y, z)] = (AIR, (), None)


def pilot_ladder(c, x, g, from_side="north"):
    """Escada de prático no costado (já no mundo): sobe do leito até acima da borda na coluna x."""
    zs = range(c.sz) if from_side == "north" else range(c.sz - 1, -1, -1)
    prev = None
    for z in zs:
        col = [y for y in range(g + 1, c.sy) if get(c, x, y, z) not in (AIR, WATER, "minecraft:sand", "minecraft:gravel",
                                                                          "minecraft:clay") and (x, y, z) in c.blocks
               and (full_block(get(c, x, y, z)) or "bars" in get(c, x, y, z))]
        if col and max(col) > g + 4:
            if prev is None:
                return
            facing = "north" if from_side == "north" else "south"
            top = max(col)
            for y in range(g + 1, top + 1):
                if (x, y, prev) not in c.blocks or get(c, x, y, prev) in (AIR, WATER):
                    c.set(x, y, prev, "minecraft:ladder", {"facing": facing, "waterlogged": "true"})
            return
        prev = z


def debris(c, x, y, z, rng, kind="steel"):
    """Destroço solto no leito: chapas, tambores, caixas e cabos (com areia por baixo para não flutuar)."""
    put(c, x, y - 1, z, rng.choice(["minecraft:sand", "minecraft:gravel"]), keep=True)
    pick = rng.random()
    if pick < 0.3:
        put(c, x, y, z, rng.choice(RUST + ["immersiveengineering:sheetmetal_iron"]))
    elif pick < 0.55:
        put(c, x, y, z, S("minecraft:iron_trapdoor", facing=rng.choice(H4), half="bottom", open=False, powered=False))
    elif pick < 0.75:
        put(c, x, y, z, rng.choice(["immersiveengineering:metal_barrel", S("minecraft:barrel", facing="up", open=False)]))
    elif pick < 0.9:
        put(c, x, y, z, S("minecraft:chain", axis=rng.choice(["x", "z"])))
    else:
        put(c, x, y, z, rng.choice(["hybrid_aquatic:spruce_crate", "hybrid_aquatic:oak_crate"]))


def _wreck_finish(c, rng, label, density=0.4, corals=None, kelp_p=0.03, sea=None):
    submerge(c, sea=sea)
    reef(c, rng, density=density, corals=corals or (CORALS_WARM[:8] + CORALS_DEAD), kelp_p=kelp_p, coralize_p=0.02,
         grass_p=0.2, sea=sea)
    check_seal(c, label)
    return finish(c)


# =============================================================================
# 2. GRANDE NAUFRÁGIO CARGUEIRO
# =============================================================================

def _superstructure(s, rng, x1, x2, z1, z2, decks, fh=4, color="minecraft:white_concrete", loot_key=None):
    """Castelo de popa: refeitório e cozinha, camarotes, passadiço com asas, escada interna e chaminé."""
    c = s.c
    y0 = s.D
    top = y0 + decks * fh
    for y in range(y0 + 1, top + 1):
        ring(c, x1, y, z1, x2, z2, color)
    fill(c, x1 + 1, y0 + 1, z1 + 1, x2 - 1, top - 1, z2 - 1, AIR)
    for i in range(1, decks):
        fill(c, x1 + 1, y0 + i * fh, z1 + 1, x2 - 1, y0 + i * fh, z2 - 1, "immersiveengineering:sheetmetal_iron")
    fill(c, x1, top, z1, x2, top, z2, color)
    # janelas em fita por deque; o passadiço tem vidraça corrida
    for i in range(decks):
        y = y0 + i * fh + 2
        for x in range(x1 + 1, x2):
            if x % 2 == 0 or i == decks - 1:
                for z in (z1, z2):
                    put(c, x, y, z, S("minecraft:glass_pane") if rng.random() > 0.4 else AIR)
        for z in range(z1 + 1, z2):
            if z % 2 == 0 or i == decks - 1:
                put(c, x2, y, z, S("minecraft:glass_pane") if rng.random() > 0.4 else AIR)
                if i == decks - 1:
                    put(c, x2, y - 1, z, S("minecraft:glass_pane") if rng.random() > 0.5 else AIR)
    # asas do passadiço
    by = y0 + (decks - 1) * fh
    for z in range(0, s.B):
        for x in (x2 - 1, x2):
            if z < z1 or z > z2:
                put(c, x, by, z, "immersiveengineering:sheetmetal_iron")
                put(c, x, by + 1, z, S("minecraft:iron_bars"))
    # escada interna em U (duas pistas junto à parede de bombordo)
    xs = x1 + 1
    for i in range(decks - 1):
        base = y0 + i * fh
        lane = i % 2
        for k in range(fh):
            xx = xs + 1 + k if lane == 0 else xs + fh - k
            zz = z1 + 1 + lane
            y = base + 1 + k
            put(c, xx, y, zz, stair("minecraft:spruce_stairs", "east" if lane == 0 else "west"))
            for yy in range(y + 1, y + 4):
                if yy < top:
                    put(c, xx, yy, zz, AIR)
    # porta de acesso ao convés
    zm = (z1 + z2) // 2
    door(c, x2, y0 + 1, zm, "mcwdoors:metal_door", "east")
    door(c, x2, y0 + 1, zm + 2, "mcwdoors:metal_door", "east") if z2 - z1 > 8 else None
    # deque 1: refeitório e cozinha
    y = y0 + 1
    for z in range(z1 + 3, z2 - 1, 3):
        put(c, x1 + 5, y, z, S("mcwfurnitures:spruce_table", north=False, south=False, east=False, west=False))
        put(c, x1 + 4, y, z, stair("minecraft:spruce_stairs", "west"))
        put(c, x1 + 6, y, z, stair("minecraft:spruce_stairs", "east"))
    put(c, x1 + 1, y, z2 - 1, S("refurbished_furniture:light_stove", facing="east", open=False))
    put(c, x1 + 1, y, z2 - 2, S("refurbished_furniture:light_fridge", facing="east", open=False))
    put(c, x1 + 1, y + 1, z2 - 2, S("refurbished_furniture:light_freezer", facing="east", open=False))
    put(c, x1 + 1, y, z2 - 3, S("refurbished_furniture:white_kitchen_sink", facing="east"))
    # deque 2: camarotes com beliches
    if decks >= 3:
        y = y0 + fh + 1
        for z in range(z1 + 4, z2, 3):
            put(c, x1 + 1, y, z, S("minecraft:white_bed", facing="west", part="head", occupied=False))
            put(c, x1 + 2, y, z, S("minecraft:white_bed", facing="west", part="foot", occupied=False))
            put(c, x2 - 1, y, z, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="bottom"))
            put(c, x2 - 1, y + 1, z, S("mcwfurnitures:spruce_wardrobe", facing="west", hinge="left", connection="top"))
        fill(c, x1 + 4, y, z1 + 3, x1 + 4, y + 1, z2 - 1, color)
        for z in range(z1 + 4, z2, 3):
            put(c, x1 + 4, y, z, AIR)
            put(c, x1 + 4, y + 1, z, AIR)
    # passadiço: consoles, carta náutica, rádio
    y = by + 1
    for z in range(z1 + 2, z2 - 1):
        put(c, x2 - 1, y, z, "factory_blocks:pgcircuit" if z % 2 else "factory_blocks:circuit")
    put(c, x2 - 2, y, (z1 + z2) // 2, stair("minecraft:spruce_stairs", "west"))
    put(c, x1 + 2, y, z2 - 2, "minecraft:cartography_table")
    put(c, x1 + 3, y, z2 - 2, "factory_blocks:metalbox")
    if loot_key:
        loot(c, x1 + 2, y, z2 - 1, loot_key, facing="east")
    return top


def _funnel(c, x1, x2, z1, z2, y1, y2, band="minecraft:red_concrete"):
    for y in range(y1, y2 + 1):
        ring(c, x1, y, z1, x2, z2, band if y2 - y in (2, 3) else "minecraft:black_concrete" if y == y2 else "minecraft:light_gray_concrete")
    fill(c, x1 + 1, y1, z1 + 1, x2 - 1, y2, z2 - 1, AIR)
    put(c, x1 + 1, y2, z1 + 1, "factory_blocks:exhaust")


def _propeller(c, x, yc, zc, r=3, block="minecraft:oxidized_copper"):
    put(c, x, yc, zc, "minecraft:copper_block")
    for k in range(1, r + 1):
        for dy, dz in ((k, 0), (-k, 0), (0, k), (0, -k)):
            put(c, x, yc + dy, zc + dz, block if k < r else stair("minecraft:oxidized_cut_copper_stairs", "east"))


def build_cargo_shipwreck_a() -> StructureCanvas:
    """112x30x46 — Porta-contêineres partido em dois: o casco rachou a meia-nau numa tormenta. A popa assentou
    reta e afundada no lodo; a proa girou, adernou e parou a 10 blocos. Entre as metades, contêineres
    espalhados, tampas de escotilha arrancadas e a baleeira esmagada. Os turcos da baleeira estão vazios:
    a tripulação fugiu. Loot no passadiço, na oficina da praça de máquinas e num contêiner arrombado."""
    rng = random.Random(1203020)
    s = Ship(94, 17, 10, 28, bow_len=18, stern_len=12, keel_rise=4)
    s.build(rng)
    sc = s.c
    # anteparas e porões
    for x in (21, 36, 50, 64, 78):
        s.cross(x, 1, s.D - 1)
    s.flat(5, 4, 20)
    for (a, b) in ((22, 35), (37, 49), (51, 63), (65, 77)):
        s.open_deck(a + 1, b - 1, 3, 13)
    # contêineres nos porões (pilhas celulares) e no convés
    for (a, b) in ((22, 35), (37, 49), (51, 63), (65, 77)):
        for zz in (3, 5, 7, 9, 11):
            if rng.random() < 0.8:
                hh = rng.choice([2, 4, 6])
                for t in range(0, hh, 2):
                    container(sc, a + 2, 2 + t, zz, length=min(5, b - a - 3), color=rng.choice(CONTAINER_COLORS))
                    if b - a > 11:
                        container(sc, a + 7, 2 + t, zz, length=5, color=rng.choice(CONTAINER_COLORS))
        for zz in (2, 4, 6, 8, 10, 12, 14):
            tiers = rng.choice([0, 1, 1, 2, 2, 3])
            for t in range(tiers):
                if zz in (2, 14) and t > 0:
                    continue
                container(sc, a + 1, s.D + 2 + t * 2, min(zz, 13), length=6, color=rng.choice(CONTAINER_COLORS))
                if b - a > 12:
                    container(sc, a + 7, s.D + 2 + t * 2, min(zz, 13), length=6, color=rng.choice(CONTAINER_COLORS))
    # contêiner arrombado com baú
    loot(sc, 54, 2, 8, "p12_cargo_shipwreck", facing="east")
    # castelo de popa, chaminé e mastro
    top = _superstructure(s, rng, 8, 17, 2, 14, 3, loot_key="p12_cargo_shipwreck")
    _funnel(sc, 4, 7, 6, 10, s.D + 1, top + 1)
    fill(sc, 13, top + 1, 8, 13, top + 3, 8, S("minecraft:iron_bars"))
    put(sc, 13, top + 4, 8, S("minecraft:lightning_rod", facing="up", powered=False))
    fill(sc, 11, top + 3, 6, 15, top + 3, 6, S("minecraft:iron_bars"))
    # turcos vazios da baleeira
    for z in (1, 15):
        put(sc, 9, s.D + 4, z, S("minecraft:iron_bars"))
        put(sc, 9, s.D + 5, z, S("minecraft:iron_bars"))
        put(sc, 9, s.D + 5, z + (-1 if z == 1 else 1), S("minecraft:chain", axis="z"))
    # praça de máquinas: motor, catwalk, oficina
    for x in range(8, 18):
        for z in (6, 7, 9, 10):
            put(sc, x, 2, z, "create:industrial_iron_block")
            put(sc, x, 3, z, "factory_blocks:large_plating" if x % 2 else "factory_blocks:gears")
        put(sc, x, 4, 8, "factory_blocks:large_pipes")
    for x in range(8, 18, 2):
        put(sc, x, 4, 6, "factory_blocks:exhaust")
        put(sc, x, 4, 10, "factory_blocks:exhaust")
    for x in range(6, 20):
        put(sc, x, 4, 3, S("createdeco:iron_catwalk", bottom=True))
        put(sc, x, 4, 13, S("createdeco:iron_catwalk", bottom=True))
    for y in range(2, 10):
        put(sc, 19, y, 4, S("minecraft:ladder", facing="west"))
    put(sc, 19, s.D, 4, S("minecraft:iron_trapdoor", facing="east", half="top", open=True, powered=False))
    # sala de controle e oficina no deque intermediário da praça de máquinas
    put(sc, 10, 6, 13, "minecraft:smithing_table")
    put(sc, 11, 6, 13, S("minecraft:anvil", facing="north"))
    put(sc, 14, 6, 13, S("minecraft:grindstone", face="floor", facing="north"))
    for x in range(9, 17):
        put(sc, x, 6, 3, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:wireframe")
    loot(sc, 12, 6, 13, "p12_cargo_shipwreck", facing="north")
    # leme e hélice
    fill(sc, 0, 1, 8, 1, 5, 8, "minecraft:iron_block")
    _propeller(sc, 3, 3, 8, 2)
    # castelo de proa: cabrestante, âncoras e mastro de vante
    s.flat(s.D, 80, 93)
    for x in range(80, 93):
        for z in range(s.B):
            if s.inside(x, s.D, z):
                put(sc, x, s.D + 1, z, "immersiveengineering:sheetmetal_iron")
    for z in (6, 10):
        put(sc, 84, s.D + 2, z, "minecraft:iron_block")
        put(sc, 85, s.D + 2, z, S("minecraft:chain", axis="x"))
    fill(sc, 87, s.D + 2, 8, 87, s.D + 8, 8, S("minecraft:iron_bars"))
    put(sc, 87, s.D + 9, 8, S("minecraft:lantern", hanging=False))
    for z in (0, 16):
        for x in range(s.L - 1, 0, -1):
            if s.inside(x, s.D - 2, z if z == 0 else z):
                break
    put(sc, 85, s.D - 2, 1, S("create_high_seas:anchor", facing="north", has_cable=False))
    put(sc, 85, s.D - 2, 15, S("create_high_seas:anchor", facing="south", has_cable=False))

    # --- montagem no leito ---
    g = 4
    c = StructureCanvas(112, 30, 46)
    copy_section(c, sc, (0, 49), ox=3, oy=g - 4, oz=6, roll=4, ragged=(49, 5), rng=rng)
    copy_section(c, sc, (51, 93), ox=64, oy=g - 2, oz=28, yaw=-17, roll=-12, pitch=-2, pivot_x=51, zc=8,
                 ragged=(51, 5), rng=rng)
    seabed(c, g, rng)
    berm(c, g, rng, r=4, hmax=3)
    for x, side in ((24, "north"), (40, "south"), (84, "north")):
        pilot_ladder(c, x, g, side)
    # campo de destroços entre as metades
    for _ in range(14):
        x, z = rng.randint(50, 66), rng.randint(4, 40)
        color = rng.choice(CONTAINER_COLORS)
        container(c, x, g + 1, z, length=rng.randint(3, 5), color=color, axis=rng.choice(["x", "z"]), h=rng.choice([1, 2]))
    for _ in range(60):
        debris(c, rng.randint(44, 74), g + 1, rng.randint(0, 45), rng)
    for x0, z0 in ((58, 12), (40, 30)):
        fill(c, x0, g + 1, z0, x0 + 6, g + 1, z0 + 3, "immersiveengineering:sheetmetal_colored_yellow")
    # baleeira esmagada
    for x in range(30, 37):
        for z in (35, 36, 37):
            put(c, x, g + 1, z, "minecraft:orange_concrete" if z != 36 or x in (30, 36) else WATER)
        put(c, x, g + 2, 35, "minecraft:white_concrete" if x % 2 else WATER)
    return _wreck_finish(c, rng, "cargueiro_a")


def build_cargo_shipwreck_b() -> StructureCanvas:
    """84x30x30 — Graneleiro adernado: bateu de proa num recife, adernou 14 graus e assentou inteiro.
    As escotilhas abriram e o minério escorreu pelo costado; um dos guindastes de convés tombou sobre o porão 2.
    Loot no passadiço e na casa do guindaste caído."""
    rng = random.Random(1203021)
    s = Ship(74, 15, 10, 28, bow_len=14, stern_len=10, keel_rise=4, side="minecraft:green_terracotta",
             stripe="minecraft:white_concrete", bottom="minecraft:red_terracotta")
    s.build(rng, rust=0.14)
    sc = s.c
    for x in (18, 30, 42, 54, 63):
        s.cross(x, 1, s.D - 1)
    s.flat(5, 3, 17)
    holds = ((19, 29, "minecraft:raw_iron_block"), (31, 41, "minecraft:coal_block"), (43, 53, "minecraft:raw_copper_block"),
             (55, 62, "minecraft:gravel"))
    for (a, b, ore) in holds:
        s.open_deck(a + 2, b - 2, 4, 10)
        for x in range(a + 1, b):
            for z in range(1, s.B - 1):
                h = 2 + int(4 * (1 - abs(z - 7) / 7) * (1 - abs(x - (a + b) / 2) / ((b - a) / 2 + 1)) + rng.random())
                for y in range(2, 2 + h):
                    if s.inside(x, y, z) and get(sc, x, y, z) == AIR:
                        put(sc, x, y, z, ore if rng.random() < 0.8 else "minecraft:gravel")
    # guindastes de convés entre os porões
    for i, x in enumerate((30, 42, 54)):
        fill(sc, x, s.D + 1, 6, x, s.D + 5, 8, "minecraft:yellow_concrete")
        fill(sc, x - 1, s.D + 6, 6, x + 1, s.D + 8, 8, "minecraft:yellow_concrete")
        put(sc, x + 1, s.D + 7, 7, S("minecraft:glass_pane"))
        if i == 1:
            continue
        for k in range(1, 9):
            put(sc, x + k, s.D + 8 + k // 3, 7, S("minecraft:iron_bars") if k % 2 else "minecraft:yellow_concrete")
        put(sc, x + 8, s.D + 7, 7, S("minecraft:chain", axis="y"))
    # guindaste 2 caído: lança atravessada no porão e casa com baú
    for k in range(10):
        put(sc, 42 - 1 - k, s.D + 1, 7 + (k // 4), "minecraft:yellow_concrete" if k % 3 else S("minecraft:iron_bars"))
    fill(sc, 42, s.D + 7, 7, 42, s.D + 7, 7, AIR)
    put(sc, 43, s.D + 7, 7, AIR)
    put(sc, 43, s.D + 8, 7, AIR)
    loot(sc, 42, s.D + 7, 7, "p12_cargo_shipwreck", facing="east")
    for y in range(s.D + 1, s.D + 7):
        put(sc, 43, y, 7, S("minecraft:ladder", facing="east"))
    top = _superstructure(s, rng, 6, 14, 2, 12, 3, color="minecraft:white_concrete", loot_key="p12_cargo_shipwreck")
    _funnel(sc, 2, 5, 5, 9, s.D + 1, top + 1, band="minecraft:blue_concrete")
    _propeller(sc, 2, 3, 7, 2)
    fill(sc, 0, 1, 7, 0, 5, 7, "minecraft:iron_block")
    # rombo na proa (colisão com o recife)
    for x in range(64, 71):
        for y in range(1, 6):
            for z in range(0, 4):
                if (x - 67) ** 2 / 9 + (y - 3) ** 2 / 4 <= 1.2 and get(sc, x, y, z) != AIR:
                    put(sc, x, y, z, AIR)
    g = 4
    c = StructureCanvas(84, 30, 30)
    copy_section(c, sc, (0, 73), ox=42, oy=g - 4, oz=14, roll=14, pitch=-1.5, pivot_x=37)
    seabed(c, g, rng)
    berm(c, g, rng, r=4, hmax=3)
    for x, side in ((30, "north"), (52, "north"), (40, "south")):
        pilot_ladder(c, x, g, side)
    # minério derramado pelo costado de bombordo e chapas arrancadas
    for x in range(22, 60):
        for z in range(0, 7):
            if rng.random() < 0.5 - (6 - z) * 0.06:
                put(c, x, g + 1, z, rng.choice(["minecraft:raw_iron_block", "minecraft:gravel", "minecraft:coal_block",
                                                "minecraft:raw_copper_block"]))
    for _ in range(40):
        debris(c, rng.randint(0, 83), g + 1, rng.randint(0, 29), rng)
    # recife que rasgou a proa
    for x in range(74, 84):
        for z in range(0, 12):
            h = int(5 - math.hypot(x - 79, z - 4) * 0.8 + rng.random() * 2)
            for y in range(g, g + max(0, h)):
                put(c, x, y, z, rng.choice(["minecraft:stone", "minecraft:tuff", "minecraft:andesite", "minecraft:brain_coral_block",
                                            "upgrade_aquatic:rock_coral_block"]))
    return _wreck_finish(c, rng, "cargueiro_b", density=0.5)



# =============================================================================
# 3. NAVIO DE PESQUISA NAUFRAGADO
# =============================================================================

def _hollow(c, x1, y1, z1, x2, y2, z2, wall, inner=AIR):
    fill(c, x1, y1, z1, x2, y2, z2, wall)
    fill(c, x1 + 1, y1 + 1, z1 + 1, x2 - 1, y2 - 1, z2 - 1, inner)


def _u_stair(c, xs, z1, y0, fh, flights, top, block="minecraft:spruce_stairs"):
    for i in range(flights):
        base = y0 + i * fh
        lane = i % 2
        for k in range(fh):
            xx = xs + 1 + k if lane == 0 else xs + fh - k
            zz = z1 + lane
            y = base + 1 + k
            put(c, xx, y, zz, stair(block, "east" if lane == 0 else "west"))
            for yy in range(y + 1, y + 4):
                if yy < top:
                    put(c, xx, yy, zz, AIR)


def _rov(c, x, y, z, rng):
    """Veículo operado remotamente: chassi amarelo, flutuador, propulsores e faróis."""
    fill(c, x, y, z, x + 3, y, z + 2, S("minecraft:iron_bars"))
    fill(c, x, y + 1, z, x + 3, y + 1, z + 2, "minecraft:yellow_concrete")
    fill(c, x, y + 2, z, x + 3, y + 2, z + 2, "minecraft:white_concrete")
    put(c, x + 4, y + 1, z, SEA_LANTERN)
    put(c, x + 4, y + 1, z + 2, SEA_LANTERN)
    put(c, x + 4, y + 1, z + 1, S("factory_blocks:fan", facing="east", on=False))
    put(c, x - 1, y + 1, z + 1, S("factory_blocks:fan", facing="west", on=False))
    put(c, x + 4, y, z + 1, S("minecraft:lightning_rod", facing="east", powered=False))


def build_research_vessel_a() -> StructureCanvas:
    """74x28x32 — Navio oceanográfico meio enterrado e adernado 16 graus. Popa de trabalho com pórtico em A,
    ROV largado no convés e roseta de coleta; poço central (moon pool) com o sino de mergulho entalado;
    castelo de vante com laboratório úmido, sala do sonar (vitrine com tábuas atlantes recém-resgatadas) e
    passadiço. A câmara dos congeladores de amostras foi lacrada pela equipe e ainda tem ar."""
    rng = random.Random(1203030)
    s = Ship(62, 15, 8, 26, bow_len=14, stern_len=8, keel_rise=3, side="minecraft:orange_terracotta",
             stripe="minecraft:white_concrete", bottom="minecraft:gray_terracotta", deck="minecraft:light_gray_concrete")
    s.build(rng, rust=0.07)
    sc = s.c
    D = s.D
    for x in (14, 30, 36, 52):
        s.cross(x, 1, D - 1)
    # moon pool atravessando o casco
    for y in range(0, D + 1):
        for x in range(30, 36):
            for z in range(5, 10):
                if s.inside(x, y, z):
                    edge = x in (30, 35) or z in (5, 9)
                    put(sc, x, y, z, "immersiveengineering:sheetmetal_steel" if edge and y < D else AIR)
    for x in range(30, 36):
        for z in range(5, 10):
            if x in (30, 35) or z in (5, 9):
                put(sc, x, D + 1, z, S("minecraft:iron_bars") if (x, z) != (35, 7) else AIR)
    # sino de mergulho entalado no poço, pendurado no pórtico
    _hollow(sc, 31, D - 1, 6, 33, D + 2, 8, "minecraft:copper_block", WATER)
    put(sc, 32, D + 2, 7, "minecraft:cut_copper")
    put(sc, 33, D, 7, S("minecraft:glass_pane"))
    for y in range(D + 3, D + 7):
        put(sc, 32, y, 7, S("minecraft:chain", axis="y"))
    for x in (30, 34):
        fill(sc, x, D + 1, 4, x, D + 7, 4, "minecraft:yellow_concrete")
        fill(sc, x, D + 1, 10, x, D + 7, 10, "minecraft:yellow_concrete")
    fill(sc, 30, D + 7, 4, 34, D + 7, 4, "minecraft:yellow_concrete")
    fill(sc, 30, D + 7, 10, 34, D + 7, 10, "minecraft:yellow_concrete")
    fill(sc, 32, D + 7, 4, 32, D + 7, 10, "minecraft:yellow_concrete")
    # popa de trabalho: pórtico em A, guinchos, ROV, roseta e contêineres-laboratório
    for z in (1, 13):
        fill(sc, 2, D + 1, z, 2, D + 8, z, "minecraft:yellow_concrete")
    fill(sc, 2, D + 9, 1, 2, D + 9, 13, "minecraft:yellow_concrete")
    fill(sc, 2, D + 5, 7, 2, D + 8, 7, S("minecraft:chain", axis="y"))
    for z in (4, 10):
        put(sc, 11, D + 1, z, "minecraft:iron_block")
        put(sc, 12, D + 1, z, S("minecraft:chain", axis="x"))
        put(sc, 13, D + 1, z, "minecraft:iron_block")
        put(sc, 12, D + 2, z, "minecraft:iron_block")
    _rov(sc, 5, D + 1, 6, rng)
    container(sc, 16, D + 1, 1, length=6, color="white")
    container(sc, 16, D + 1, 12, length=6, color="white")
    put(sc, 22, D + 1, 1, AIR)
    for (rx, rz) in ((26, 3), (26, 11)):
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            put(sc, rx + dx, D + 1, rz + dz, S("minecraft:iron_bars"))
            put(sc, rx + dx, D + 2, rz + dz, "minecraft:glass")
    fill(sc, 28, D + 1, 12, 28, D + 5, 12, "minecraft:yellow_concrete")
    for k in range(5):
        put(sc, 28 - k, D + 5 + (1 if k < 3 else 0), 12, "minecraft:yellow_concrete")
    # praça de máquinas e paiol científico abaixo do convés
    for x in range(3, 12):
        for z in (6, 8):
            put(sc, x, 2, z, "create:industrial_iron_block")
            put(sc, x, 3, z, "factory_blocks:gears" if x % 2 else "factory_blocks:large_plating")
    for y in range(2, D):
        put(sc, 13, y, 3, S("minecraft:ladder", facing="west"))
    put(sc, 13, D, 3, S("minecraft:iron_trapdoor", facing="east", half="top", open=True, powered=False))
    for x in range(16, 29, 2):
        for z in (2, 12):
            put(sc, x, 2, z, rng.choice([S("minecraft:barrel", facing="up", open=False), "hybrid_aquatic:oak_crate",
                                         "immersiveengineering:metal_barrel"]))
    # castelo de vante
    X1, X2, Z1, Z2, fh = 38, 52, 1, 13, 4
    top = D + 3 * fh
    for y in range(D + 1, top + 1):
        ring(sc, X1, y, Z1, X2, Z2, "minecraft:white_concrete")
    fill(sc, X1 + 1, D + 1, Z1 + 1, X2 - 1, top - 1, Z2 - 1, AIR)
    for i in (1, 2):
        fill(sc, X1 + 1, D + i * fh, Z1 + 1, X2 - 1, D + i * fh, Z2 - 1, "minecraft:light_gray_concrete")
    fill(sc, X1, top, Z1, X2, top, Z2, "minecraft:white_concrete")
    for i in range(3):
        y = D + i * fh + 2
        for x in range(X1 + 1, X2, 2):
            for z in (Z1, Z2):
                put(sc, x, y, z, S("minecraft:glass_pane") if rng.random() > 0.35 else AIR)
        for z in range(Z1 + 1, Z2):
            if i == 2 or z % 3 == 0:
                put(sc, X2, y, z, S("minecraft:glass_pane") if rng.random() > 0.3 else AIR)
                if i == 2:
                    put(sc, X2, y + 1, z, S("minecraft:glass_pane") if rng.random() > 0.4 else AIR)
    door(sc, X1, D + 1, 10, "mcwdoors:metal_door", "west")
    _u_stair(sc, X1 + 1, Z1 + 1, D, fh, 2, top)
    # deque 1: câmara dos congeladores (seca) e laboratório úmido
    fx1, fx2, fz1, fz2 = 45, 51, 1, 8
    fill(sc, fx1, D, fz1, fx2, D + fh, fz2, "minecraft:white_concrete")
    fill(sc, fx1 + 1, D + 1, fz1 + 1, fx2 - 1, D + fh - 1, fz2 - 1, AIR)
    fill(sc, fx1 + 1, D + 1, 6, fx2 - 1, D + fh - 1, 6, "minecraft:white_concrete")
    door(sc, 48, D + 1, 6, "mcwdoors:metal_hospital_door", "south")
    door(sc, 48, D + 1, fz2, "mcwdoors:metal_hospital_door", "south")
    mark_dry(sc, fx1, D, fz1, fx2, D + fh, fz2)
    for z in (2, 3, 4, 5):
        put(sc, 46, D + 1, z, S("refurbished_furniture:light_freezer", facing="east", open=False))
        put(sc, 46, D + 2, z, S("refurbished_furniture:light_fridge", facing="east", open=False))
        put(sc, 50, D + 1, z, S("refurbished_furniture:light_freezer", facing="west", open=z == 4))
    put(sc, 50, D + 2, 3, "supplementaries:jar")
    put(sc, 50, D + 2, 5, "supplementaries:jar")
    loot(sc, 48, D + 1, 2, "p12_research_vessel", facing="south")
    put(sc, 49, D + 3, 4, S("minecraft:lantern", hanging=True))
    for z in (10, 12):
        for x in range(42, 51, 2):
            put(sc, x, D + 1, z, "minecraft:smooth_quartz")
            put(sc, x, D + 2, z, rng.choice(["minecraft:brewing_stand", S("minecraft:glass"), S("minecraft:sea_pickle", pickles="3")]))
    for x in range(40, 45):
        put(sc, x, D + 1, 8, "minecraft:glass")
        put(sc, x, D + 2, 8, "minecraft:glass")
        put(sc, x, D + 1, 7, "minecraft:glass")
    put(sc, 41, D + 1, 5, S("refurbished_furniture:white_kitchen_sink", facing="east"))
    put(sc, 41, D + 1, 4, S("refurbished_furniture:white_kitchen_sink", facing="east"))
    # deque 2: sala do sonar e vitrine dos achados atlantes
    y = D + fh + 1
    for z in range(3, 12):
        put(sc, X2 - 1, y, z, "factory_blocks:pgcircuit" if z % 2 else "factory_blocks:wireframe")
        put(sc, X2 - 1, y + 1, z, S("refurbished_furniture:television", facing="west", powered=False) if z % 3 == 0 else "factory_blocks:circuit")
    for z in (5, 9):
        put(sc, X2 - 3, y, z, stair("minecraft:spruce_stairs", "west"))
    fill(sc, 46, y, 1 + 1, 49, y, 2, "minecraft:dark_prismarine")
    for x in (46, 48):
        put(sc, x, y + 1, 2, S("minecraft:chiseled_quartz_block"))
    put(sc, 47, y + 1, 2, S("minecraft:prismarine_brick_slab", type="bottom"))
    loot(sc, 49, y + 1, 2, "p12_atlantis_archive", facing="south")
    put(sc, 44, y, 12, "minecraft:cartography_table")
    put(sc, 43, y, 12, S("minecraft:lectern", facing="north"))
    # deque 3: passadiço
    y = D + 2 * fh + 1
    for z in range(2, 13):
        put(sc, X2 - 1, y, z, "factory_blocks:pgcircuit" if z != 7 else "factory_blocks:metalbox")
    put(sc, X2 - 3, y, 7, stair("minecraft:spruce_stairs", "west"))
    fill(sc, 46, top + 1, 7, 46, top + 3, 7, S("minecraft:iron_bars"))
    fill(sc, 44, top + 3, 7, 48, top + 3, 7, "minecraft:light_gray_concrete")
    put(sc, 46, top + 4, 7, S("minecraft:lightning_rod", facing="up", powered=False))
    # --- no leito
    g = 4
    c = StructureCanvas(74, 28, 32)
    copy_section(c, sc, (0, 61), ox=6, oy=g - 5, oz=15, roll=-16, pitch=2.5, pivot_x=0)
    seabed(c, g, rng)
    berm(c, g, rng, r=5, hmax=4)
    for x, side in ((26, "north"), (40, "south"), (54, "north")):
        pilot_ladder(c, x, g, side)
    # ROV de reserva e carretel de cabo no leito, rastro de destroços
    _rov(c, 2, g + 1, 24, rng)
    for k in range(18):
        put(c, 6 + k, g + 1, 24 + (k // 6), S("minecraft:chain", axis="x"))
    for _ in range(30):
        debris(c, rng.randint(0, 73), g + 1, rng.randint(0, 31), rng)
    return _wreck_finish(c, rng, "pesquisa_a", density=0.45)


def build_research_vessel_b() -> StructureCanvas:
    """76x26x40 — Navio-sonda de geologia marinha: afundou de popa e adernou; a torre de perfuração partiu na base
    e jaz sobre o leito ao lado do casco. Convés com tubos de perfuração empilhados, laboratório de testemunhos
    em contêiner, heliponto na proa e paiol de testemunhos no porão. O comandante guardava no camarote as
    tábuas atlantes encontradas pela sondagem."""
    rng = random.Random(1203031)
    s = Ship(60, 15, 8, 26, bow_len=14, stern_len=9, keel_rise=3, side="minecraft:red_terracotta",
             stripe="minecraft:white_concrete", bottom="minecraft:black_terracotta", deck="minecraft:gray_concrete")
    s.build(rng, rust=0.1)
    sc = s.c
    D = s.D
    for x in (16, 34, 46):
        s.cross(x, 1, D - 1)
    top = _superstructure(s, rng, 3, 14, 2, 12, 3, color="minecraft:white_concrete", loot_key="p12_atlantis_archive")
    fill(sc, 8, top + 1, 7, 8, top + 3, 7, S("minecraft:iron_bars"))
    put(sc, 8, top + 4, 7, S("minecraft:lightning_rod", facing="up", powered=False))
    # piso de perfuração e moon pool
    fill(sc, 22, D + 1, 3, 30, D + 1, 11, "immersiveengineering:sheetmetal_steel")
    for y in range(0, D + 2):
        for x in range(25, 28):
            for z in range(6, 9):
                if s.inside(x, y, z) or y == D + 1:
                    put(sc, x, y, z, AIR)
    for x, z in ((22, 3), (30, 3), (22, 11), (30, 11)):
        fill(sc, x, D + 2, z, x, D + 7, z, "immersiveengineering:steel_scaffolding_standard")
    fill(sc, 23, D + 4, 3, 29, D + 4, 3, S("minecraft:iron_bars"))
    fill(sc, 23, D + 4, 11, 29, D + 4, 11, S("minecraft:iron_bars"))
    # cabine do sondador
    _hollow(sc, 18, D + 1, 2, 21, D + 4, 5, "minecraft:white_concrete", AIR)
    put(sc, 21, D + 2, 3, AIR)
    put(sc, 21, D + 3, 3, AIR)
    put(sc, 19, D + 2, 4, "factory_blocks:pgcircuit")
    put(sc, 18, D + 3, 4, S("minecraft:glass_pane"))
    # tubos de perfuração empilhados
    for x in range(34, 44):
        for z in (2, 3, 4, 10, 11, 12):
            put(sc, x, D + 1, z, S("minecraft:chain", axis="x") if z in (3, 11) else "factory_blocks:large_pipes")
            if z in (2, 12) and x % 2:
                put(sc, x, D + 2, z, "factory_blocks:large_pipes")
    # laboratório de testemunhos (contêiner com porta) e baú de pesquisa
    container(sc, 34, D + 1, 6, length=7, color="white", h=3, w=3)
    fill(sc, 35, D + 2, 7, 39, D + 2, 7, AIR)
    fill(sc, 35, D + 3, 7, 39, D + 3, 7, AIR)
    put(sc, 40, D + 2, 7, AIR)
    put(sc, 40, D + 3, 7, AIR)
    put(sc, 36, D + 2, 7, "minecraft:smooth_quartz")
    put(sc, 37, D + 2, 7, S("minecraft:brewing_stand"))
    loot(sc, 35, D + 2, 7, "p12_research_vessel", facing="east")
    # paiol de testemunhos no porão (amostras cilíndricas em prateleiras)
    for x in range(36, 45):
        for z in (2, 12):
            for y in (2, 3, 4):
                if s.inside(x, y, z):
                    put(sc, x, y, z, rng.choice([S("minecraft:polished_basalt", axis="x"), S("minecraft:mud_bricks"),
                                                 S("minecraft:packed_mud"), S("minecraft:clay")]))
    for y in range(2, D):
        put(sc, 45, y, 7, S("minecraft:ladder", facing="west"))
    put(sc, 45, D, 7, S("minecraft:iron_trapdoor", facing="east", half="top", open=True, powered=False))
    # heliponto na proa
    for x in range(47, 58):
        for z in range(1, 14):
            if s.inside(x, D, z) or abs(z - 7) < 6:
                put(sc, x, D + 4, z, "minecraft:green_concrete")
    for x, z in ((48, 3), (48, 11), (56, 7)):
        fill(sc, x, D + 1, z, x, D + 3, z, "immersiveengineering:steel_scaffolding_standard")
    for k in range(-2, 3):
        put(sc, 50, D + 4, 7 + k, "minecraft:white_concrete")
        put(sc, 54, D + 4, 7 + k, "minecraft:white_concrete")
    for x in range(51, 54):
        put(sc, x, D + 4, 7, "minecraft:white_concrete")
    _propeller(sc, 2, 3, 7, 2)
    g = 4
    c = StructureCanvas(76, 26, 40)
    copy_section(c, sc, (0, 59), ox=8, oy=g - 4, oz=12, roll=10, pitch=-4, pivot_x=0)
    seabed(c, g, rng)
    berm(c, g, rng, r=5, hmax=4)
    # torre de perfuração tombada no leito (treliça)
    bx, bz = 35, 22
    for k in range(26):
        x = bx + int(k * 0.9)
        z = bz + int(k * 0.45)
        w = max(1, 3 - k // 9)
        for a in range(-w, w + 1):
            for h in range(0, 2 * w + 1):
                edge = abs(a) == w or h in (0, 2 * w)
                if edge and (k % 3 == 0 or (abs(a) == w and h in (0, 2 * w))):
                    put(c, x, g + 1 + h, z + a, "immersiveengineering:steel_scaffolding_standard" if k % 3 == 0 else S("minecraft:iron_bars"))
    put(c, bx + 24, g + 1, bz + 11, "minecraft:yellow_concrete")
    for _ in range(30):
        debris(c, rng.randint(0, 75), g + 1, rng.randint(0, 39), rng)
    return _wreck_finish(c, rng, "pesquisa_b", density=0.45)



# =============================================================================
# 4. SUBMARINO ACIDENTADO E ESTAÇÃO ABISSAL
# =============================================================================

HULL_SUB = ["minecraft:polished_deepslate", "minecraft:polished_deepslate", "minecraft:deepslate_tiles",
            "minecraft:polished_blackstone"]


class SubHull:
    """Casco de pressão cilíndrico ao longo de x (eixo em y = yc, z = zc), proa elíptica e popa cônica."""

    def __init__(self, L, r, sy, sz=None, bow=8, stern=12):
        self.L, self.r = L, r
        self.c = StructureCanvas(L, sy, sz or (2 * r + 7))
        self.yc, self.zc = r + 1, (self.c.sz - 1) // 2
        self.bow, self.stern = bow, stern

    def radius(self, x):
        if x < 0 or x >= self.L:
            return -1
        if x >= self.L - self.bow:
            t = (x - (self.L - self.bow)) / self.bow
            return self.r * math.sqrt(max(0.0, 1 - t * t))
        if x < self.stern:
            return 1.2 + (self.r - 1.2) * (x / self.stern) ** 0.8
        return self.r

    def inside(self, x, y, z):
        rr = self.radius(x)
        return rr > 0 and (y - self.yc) ** 2 + (z - self.zc) ** 2 <= rr * rr + 0.3

    def build(self, rng):
        c = self.c
        for x in range(self.L):
            for y in range(c.sy):
                for z in range(c.sz):
                    if not self.inside(x, y, z):
                        continue
                    shell = any(not self.inside(x + a, y + b, z + d) for a, b, d in
                                ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                    c.set(x, y, z, rng.choice(HULL_SUB) if shell else AIR)
        # piso interno
        fy = self.yc - self.r + 2
        for x in range(self.L):
            for z in range(c.sz):
                if self.inside(x, fy, z) and get(c, x, fy, z) == AIR:
                    c.set(x, fy, z, "immersiveengineering:sheetmetal_steel")
        self.floor = fy
        # convés de casco (casing) liso no dorso
        for x in range(self.stern - 2, self.L - self.bow + 2):
            for z in (self.zc - 1, self.zc, self.zc + 1):
                put(c, x, self.yc + self.r + 1, z, "minecraft:deepslate_tiles")
        return self

    def bulkhead(self, x, door_z=None, block="mcwdoors:metal_reinforced_door"):
        c = self.c
        for y in range(c.sy):
            for z in range(c.sz):
                if self.inside(x, y, z) and get(c, x, y, z) == AIR:
                    put(c, x, y, z, "minecraft:iron_block")
        if door_z is not None:
            door(c, x, self.floor + 1, door_z, block, "east")


def build_crashed_submarine_a() -> StructureCanvas:
    """70x26x30 — Submarino de carga perdido: perdeu o controle de profundidade, cravou a proa no leito e
    rasgou o casco a boreste. O compartimento de vante alagou; a tripulação fechou as anteparas e a sala de
    controle sob a vela ficou seca, com o tronco de escape (duas escotilhas) ainda funcionando. O baú do
    comandante está na sala de controle; o do porão de carga, entre as caixas tombadas na proa alagada."""
    rng = random.Random(1203040)
    h = SubHull(60, 4, 22, sz=13, bow=9, stern=13)
    h.build(rng)
    sc, fy, yc, zc = h.c, h.floor, h.yc, h.zc
    for x, dz in ((14, zc), (26, zc), (44, zc), (50, zc)):
        h.bulkhead(x, dz)
    # vela (torre) com tronco de escape seco
    vx1, vx2 = 31, 39
    top_hull = yc + h.r + 1
    for y in range(top_hull, top_hull + 7):
        for x in range(vx1, vx2 + 1):
            w = 1 if x in (vx1, vx2) else 2
            for z in range(zc - w, zc + w + 1):
                edge = x in (vx1, vx2) or abs(z - zc) == w or y == top_hull + 6
                put(sc, x, y, z, rng.choice(HULL_SUB) if edge else AIR)
    for z in (zc - 4, zc - 3, zc + 3, zc + 4):
        put(sc, 34, top_hull + 4, z, slab("minecraft:polished_deepslate_slab"))
        put(sc, 35, top_hull + 4, z, slab("minecraft:polished_deepslate_slab"))
    fill(sc, 37, top_hull + 7, zc, 37, top_hull + 9, zc, S("minecraft:iron_bars"))
    put(sc, 36, top_hull + 7, zc, S("minecraft:lightning_rod", facing="up", powered=False))
    # tronco: escotilha inferior no teto da sala de controle, escotilha superior no topo da vela
    tx = 33
    for y in range(fy + 1, top_hull + 7):
        if y > fy + 3:
            put(sc, tx, y, zc, S("minecraft:ladder", facing="west"))
            put(sc, tx - 1, y, zc, rng.choice(HULL_SUB)) if get(sc, tx - 1, y, zc) in (AIR,) and y >= top_hull else None
    for y in range(fy + 1, fy + 4):
        put(sc, tx, y, zc, S("minecraft:ladder", facing="west"))
    put(sc, tx - 1, fy + 1, zc, "factory_blocks:metalbox")
    put(sc, tx - 1, fy + 2, zc, "factory_blocks:metalbox")
    put(sc, tx - 1, fy + 3, zc, "factory_blocks:metalbox")
    put(sc, tx, yc + h.r, zc, trapdoor("mcwtrpdoors:metal_trapdoor", "east", "top"))
    put(sc, tx, top_hull + 6, zc, trapdoor("mcwtrpdoors:metal_trapdoor", "east", "top"))
    for y in range(yc + h.r - 1, top_hull + 6):
        if get(sc, tx, y, zc) == AIR:
            put(sc, tx, y, zc, S("minecraft:ladder", facing="west"))
    for y in range(top_hull, top_hull + 6):
        put(sc, tx - 1, y, zc, rng.choice(HULL_SUB))

    def dry_pred(x, y, z):
        if 26 <= x <= 44 and h.inside(x, y, z):
            return True
        return vx1 <= x <= vx2 and top_hull - 1 <= y <= top_hull + 6 and abs(z - zc) <= 2
    mark_dry(sc, 26, 0, 0, 44, sc.sy - 1, sc.sz - 1, pred=dry_pred)
    # sala de controle: periscópio, consoles, mesa de cartas, sonar e baú do comandante
    y = fy + 1
    fill(sc, 36, y, zc, 36, yc + h.r + 3, zc, S("minecraft:iron_bars"))
    for x in range(28, 43):
        for z in (zc - 2, zc + 2):
            if x not in (33, 36) and h.inside(x, y, z):
                put(sc, x, y, z, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:circuit")
                put(sc, x, y + 1, z, S("refurbished_furniture:television", facing="south" if z < zc else "north",
                                       powered=False) if x % 4 == 0 else "factory_blocks:wireframe")
    put(sc, 30, y, zc, "minecraft:cartography_table")
    put(sc, 40, y, zc - 1, stair("minecraft:spruce_stairs", "south"))
    put(sc, 40, y, zc + 1, stair("minecraft:spruce_stairs", "north"))
    loot(sc, 42, y, zc + 1, "p12_crashed_submarine", facing="west")
    for x in (29, 38, 42):
        put(sc, x, yc + h.r - 1, zc, S("minecraft:lantern", hanging=True))
    # alojamento (vante da sala de controle) e refeitório (ré): alagados
    for x in range(45, 50, 2):
        for z in (zc - 2, zc + 2):
            put(sc, x, fy + 1, z, S("minecraft:light_gray_bed", facing="east", part="foot", occupied=False))
            put(sc, x + 1, fy + 1, z, S("minecraft:light_gray_bed", facing="east", part="head", occupied=False))
            put(sc, x, fy + 3, z, slab("minecraft:smooth_stone_slab", "top"))
            put(sc, x + 1, fy + 3, z, slab("minecraft:smooth_stone_slab", "top"))
    for x in range(16, 25, 3):
        put(sc, x, fy + 1, zc, S("mcwfurnitures:spruce_table", north=False, south=False, east=False, west=False))
        put(sc, x, fy + 1, zc - 1, stair("minecraft:spruce_stairs", "south"))
        put(sc, x, fy + 1, zc + 1, stair("minecraft:spruce_stairs", "north"))
    put(sc, 15, fy + 1, zc - 2, S("refurbished_furniture:light_stove", facing="east", open=False))
    put(sc, 15, fy + 1, zc + 2, S("refurbished_furniture:light_fridge", facing="east", open=False))
    # praça de máquinas
    for x in range(3, 13):
        put(sc, x, fy + 1, zc - 1, "create:industrial_iron_block")
        put(sc, x, fy + 1, zc + 1, "create:industrial_iron_block")
        put(sc, x, fy + 2, zc - 1, "factory_blocks:gears" if x % 2 else "factory_blocks:large_plating")
        put(sc, x, fy + 2, zc + 1, "factory_blocks:small_pipes")
    put(sc, 12, fy + 3, zc, "factory_blocks:large_pipes")
    # porão de carga na proa: caixas tombadas e cilindros de carga
    for x in range(51, 57):
        for z in (zc - 2, zc + 2):
            if h.inside(x, fy + 1, z):
                put(sc, x, fy + 1, z, rng.choice(["hybrid_aquatic:spruce_crate", "immersiveengineering:metal_barrel",
                                                  S("minecraft:barrel", facing="up", open=False)]))
                if h.inside(x, fy + 2, z) and rng.random() < 0.5:
                    put(sc, x, fy + 2, z, "hybrid_aquatic:oak_crate")
    loot(sc, 52, fy + 1, zc - 1, "p12_crashed_submarine", facing="east")
    # rombo a boreste na proa
    for x in range(46, 55):
        for y2 in range(yc - 2, yc + 4):
            for z in range(zc + 2, sc.sz):
                if (x - 50) ** 2 / 12 + (y2 - yc - 1) ** 2 / 5 <= 1 and get(sc, x, y2, z) not in (AIR, "mcwdoors:metal_reinforced_door") \
                        and (x, y2, z) not in dry(sc):
                    put(sc, x, y2, z, AIR)
    for x in (46, 49, 53):
        put(sc, x, yc + 3, sc.sz - 2, S("minecraft:iron_trapdoor", facing="south", half="top", open=True, powered=False))
    # popa: hélice e lemes em cruz
    for d in (-3, -2, 2, 3):
        put(sc, 1, yc + d, zc, rng.choice(HULL_SUB))
        put(sc, 1, yc, zc + d, rng.choice(HULL_SUB))
    _propeller(sc, 0, yc, zc, 2)
    g = 5
    c = StructureCanvas(70, 26, 30)
    copy_section(c, sc, (0, 59), ox=36, oy=g - 4, oz=15, roll=8, pitch=-7, pivot_x=30)
    reseal(c)
    seabed(c, g, rng)
    berm(c, g, rng, r=5, hmax=4)
    # destroços: escotilha arrancada, cilindros de carga e cabo
    for _ in range(24):
        debris(c, rng.randint(40, 69), g + 1, rng.randint(14, 29), rng)
    for k in range(14):
        put(c, 50 + k, g + 1, 25, S("minecraft:chain", axis="x"))
    envelope(c, g, 2)
    return _wreck_finish(c, rng, "submarino_a", density=0.35, corals=CORALS_DEAD + ["minecraft:tube", "minecraft:horn"])


def build_crashed_submarine_b() -> StructureCanvas:
    """52x26x46 — Estação Abissal Tétis: duas esferas de pressão sobre pernas, ligadas por um túnel. Um
    minissubmarino de serviço perdeu o rumo e rachou a esfera do laboratório, que alagou; a porta-estanque do
    túnel segurou e a esfera-habitat continua seca, com moon pool aberta por baixo (o ar não escapa).
    Os cientistas estudavam tábuas atlantes: o baú do arquivo está no habitat; o do acidente, no laboratório."""
    rng = random.Random(1203041)
    g = 3
    c = StructureCanvas(52, 26, 46)
    seabed(c, g, rng)
    hab, lab = (15, 22), (37, 22)
    cy, r = g + 10, 7
    # pernas e travamentos
    for (cx, cz) in (hab, lab):
        for dx, dz in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
            fill(c, cx + dx, g + 1, cz + dz, cx + dx, cy - 3, cz + dz, "minecraft:polished_deepslate")
            put(c, cx + dx, g + 1, cz + dz, "minecraft:deepslate_tiles")
        for dx, dz in ((-4, -4), (4, 4)):
            for k in range(1, 8):
                put(c, cx + dx + (k if dx < 0 else -k), g + 1 + k // 2, cz + dz, S("minecraft:iron_bars"))

    def sphere(cx, cz, inner):
        def solid(x, y, z):
            return (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= r * r + 0.5
        cells = set()
        for x in range(cx - r - 1, cx + r + 2):
            for y in range(cy - r - 1, cy + r + 2):
                for z in range(cz - r - 1, cz + r + 2):
                    if not solid(x, y, z):
                        continue
                    edge = any(not solid(x + a, y + b, z + d) for a, b, d in
                               ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                    if edge:
                        win = abs(y - cy) <= 1 and (abs(x - cx) <= 1 or abs(z - cz) <= 1)
                        put(c, x, y, z, "minecraft:cyan_stained_glass" if win else
                            "minecraft:white_concrete" if (y - cy) % 4 else "minecraft:light_gray_concrete")
                    else:
                        put(c, x, y, z, inner)
                        cells.add((x, y, z))
        return solid, cells

    hs, hcells = sphere(*hab, AIR)
    ls, lcells = sphere(*lab, AIR)
    floor_y = cy - 3
    for (cx, cz) in (hab, lab):
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                if (x, floor_y, z) in hcells or (x, floor_y, z) in lcells:
                    put(c, x, floor_y, z, "immersiveengineering:sheetmetal_steel")
    # túnel de ligação com porta-estanque no lado do habitat
    for x in range(hab[0] + r - 1, lab[0] - r + 2):
        for y in range(floor_y, floor_y + 4):
            for z in range(hab[1] - 2, hab[1] + 3):
                edge = y in (floor_y, floor_y + 3) or abs(z - hab[1]) == 2
                if (x, y, z) in hcells or (x, y, z) in lcells:
                    continue
                put(c, x, y, z, "minecraft:light_gray_concrete" if edge else AIR)
    for y in (floor_y + 1, floor_y + 2):
        for z in range(hab[1] - 1, hab[1] + 2):
            put(c, hab[0] + r, y, z, "minecraft:iron_block")
            put(c, lab[0] - r, y, z, AIR)
    door(c, hab[0] + r, floor_y + 1, hab[1], "mcwdoors:metal_reinforced_door", "east")
    # moon pool do habitat: poço aberto por baixo, ar retido acima da superfície
    mx, mz = hab[0] - 3, hab[1]
    for y in range(cy - r - 1, floor_y + 1):
        for x in range(mx - 1, mx + 2):
            for z in range(mz - 1, mz + 2):
                put(c, x, y, z, WATER)
        for x in range(mx - 2, mx + 3):
            for z in range(mz - 2, mz + 3):
                if (abs(x - mx) == 2 or abs(z - mz) == 2) and get(c, x, y, z) in (AIR, WATER):
                    put(c, x, y, z, "minecraft:light_gray_concrete")
    for x in range(mx - 1, mx + 2):
        for z in range(mz - 1, mz + 2):
            put(c, x, floor_y + 1, z, AIR)
    for x in range(mx - 2, mx + 3):
        for z in (mz - 2, mz + 2):
            put(c, x, floor_y + 1, z, S("minecraft:iron_bars") if x != mx else AIR)
    for y in range(g + 1, floor_y + 2):
        put(c, mx - 1, y, mz - 1, S("minecraft:ladder", facing="east")) if y < cy - r - 1 else None
    for y in range(cy - r - 1, floor_y + 1):
        put(c, mx - 1, y, mz, S("minecraft:ladder", facing="east"))
    put(c, mx - 2, floor_y + 1, mz, AIR)
    mark_dry(c, hab[0] - r - 1, cy - r - 1, hab[1] - r - 1, hab[0] + r, cy + r + 1, hab[1] + r + 1,
             pred=lambda x, y, z: hs(x, y, z) and get(c, x, y, z) != WATER and not (get(c, x, y, z) == "minecraft:ladder" and y <= floor_y))
    for y in range(g + 1, cy - r - 1):
        put(c, mx - 1, y, mz, S("minecraft:ladder", facing="east"))
        put(c, mx - 2, y, mz, "minecraft:polished_deepslate")
    # habitat: beliches, copa, bancada e vitrine das tábuas atlantes
    y = floor_y + 1
    cx, cz = hab
    for z in (cz - 4, cz - 2):
        put(c, cx + 3, y, z, S("minecraft:cyan_bed", facing="east", part="foot", occupied=False))
        put(c, cx + 4, y, z, S("minecraft:cyan_bed", facing="east", part="head", occupied=False))
    put(c, cx + 4, y, cz + 3, S("refurbished_furniture:light_fridge", facing="west", open=False))
    put(c, cx + 4, y, cz + 2, S("refurbished_furniture:light_stove", facing="west", open=False))
    put(c, cx + 1, y, cz + 4, S("mcwfurnitures:spruce_table", north=False, south=False, east=False, west=False))
    put(c, cx, y, cz + 4, stair("minecraft:spruce_stairs", "east"))
    put(c, cx + 1, y + 1, cz + 4, "supplementaries:book_pile")
    fill(c, cx - 1, y, cz - 5, cx + 1, y, cz - 5, "minecraft:dark_prismarine")
    put(c, cx - 1, y + 1, cz - 5, "minecraft:chiseled_quartz_block")
    put(c, cx + 1, y + 1, cz - 5, "minecraft:sea_lantern")
    loot(c, cx, y + 1, cz - 5, "p12_atlantis_archive", facing="south")
    put(c, cx, cy + 4, cz, S("minecraft:lantern", hanging=True))
    put(c, cx + 3, cy + 3, cz, S("minecraft:lantern", hanging=True))
    # laboratório rachado pelo minissubmarino
    lx, lz = lab
    for x in range(lx + 2, lx + r + 2):
        for yy in range(cy - 2, cy + 3):
            for z in range(lz - 2, lz + 3):
                if (x - lx - 5) ** 2 / 9 + (yy - cy) ** 2 / 6 + (z - lz) ** 2 / 6 <= 1 and (x, yy, z) not in dry(c):
                    put(c, x, yy, z, WATER)
    for x in range(lx - 4, lx + 3):
        put(c, x, floor_y + 1, lz + 4, "minecraft:smooth_quartz")
        put(c, x, floor_y + 2, lz + 4, rng.choice(["minecraft:brewing_stand", "minecraft:glass", S("minecraft:sea_pickle", pickles="2")]))
    put(c, lx - 3, floor_y + 1, lz - 4, S("refurbished_furniture:computer", facing="south", powered=False))
    put(c, lx - 3, floor_y + 1, lz - 3, "factory_blocks:pgcircuit")
    # minissubmarino de serviço cravado na esfera
    sx0, sz0, sy0 = lx + 4, lz, cy
    for k in range(10):
        x = sx0 + k
        rr = 1 if k in (0, 9) else 2 if k in (1, 8) else 2
        for yy in range(sy0 - rr, sy0 + rr + 1):
            for z in range(sz0 - rr, sz0 + rr + 1):
                if (yy - sy0) ** 2 + (z - sz0) ** 2 <= rr * rr + 0.5:
                    edge = (yy - sy0) ** 2 + (z - sz0) ** 2 > (rr - 1) ** 2 + 0.5 or k in (0, 9)
                    put(c, x, yy, z, ("minecraft:yellow_concrete" if yy < sy0 + 1 else "minecraft:orange_concrete") if edge else WATER)
    for yy in (sy0, sy0 + 1):
        put(c, sx0 + 2, yy, sz0, WATER)
    put(c, sx0 + 1, sy0 + 2, sz0, "minecraft:glass")
    put(c, sx0 + 2, sy0 + 2, sz0, "minecraft:glass")
    fill(c, sx0 + 4, sy0 + 3, sz0, sx0 + 6, sy0 + 3, sz0, "minecraft:orange_concrete")
    put(c, sx0 + 10, sy0, sz0, S("factory_blocks:fan", facing="east", on=False))
    put(c, sx0 + 10, sy0 + 2, sz0, S("minecraft:lightning_rod", facing="east", powered=False))
    fill(c, sx0 + 3, sy0, sz0, sx0 + 4, sy0, sz0, WATER)
    loot(c, sx0 + 3, sy0 - 1, sz0, "p12_crashed_submarine", facing="west")
    # mastro de comunicação, holofotes e caixas de suprimento no leito
    fill(c, hab[0], cy + r, hab[1], hab[0], cy + r + 5, hab[1], S("minecraft:iron_bars"))
    put(c, hab[0], cy + r + 6, hab[1], S("minecraft:lightning_rod", facing="up", powered=False))
    for (x, z) in ((6, 10), (44, 34), (27, 38)):
        put(c, x, g + 1, z, "hybrid_aquatic:spruce_crate")
        put(c, x + 1, g + 1, z, S("minecraft:barrel", facing="up", open=False))
    for k in range(30):
        put(c, 2 + k, g + 1, 40 - k // 5, S("minecraft:chain", axis="x"))
    for (x, z) in ((25, 14), (25, 30)):
        put(c, x, g + 1, z, S("minecraft:prismarine_wall"))
        put(c, x, g + 2, z, SEA_LANTERN)
    for _ in range(18):
        debris(c, rng.randint(30, 51), g + 1, rng.randint(10, 40), rng)
    berm(c, g, rng, r=2, hmax=1)
    envelope(c, g, 2)
    return _wreck_finish(c, rng, "estacao_abissal", density=0.3, corals=CORALS_DEAD + ["minecraft:tube"])



# =============================================================================
# 5. FAROL COSTEIRO E DOCA SECA (WORLD_SURFACE_WG; mar a leste, nível do mar na camada SL)
# =============================================================================

from .kit import Building, TIMBER_MEDIEVAL, INDUSTRIAL_STEEL, street_lamp, crate_stack, overgrow_ground  # noqa: E402
from .interiors import plan_corridor, place_room_loot  # noqa: E402

SL = 9          # topo da água do mar
Q = SL + 2      # piso do cais / terreno
KEEPER = TIMBER_MEDIEVAL.with_(wall="minecraft:calcite", accent="minecraft:stone_bricks", base="minecraft:stone_bricks",
                               base_slab="minecraft:stone_brick_slab", parapet="minecraft:stone_brick_wall",
                               pilaster="minecraft:stripped_spruce_log", window="mcwwindows:spruce_window")
ROCK = ["minecraft:stone", "minecraft:stone", "minecraft:andesite", "minecraft:cobblestone", "minecraft:tuff",
        "minecraft:mossy_cobblestone", "minecraft:diorite"]


def _coast_base(c, rng, shore, sea_floor=1):
    """Terreno: rocha até Q no lado de terra (x <= shore(z)), leito e água explícita até SL no lado do mar."""
    for x in range(c.sx):
        for z in range(c.sz):
            sx = shore(z)
            if x <= sx:
                cliff = sx - x < 2
                top = Q if not cliff else Q - rng.randint(0, 2)
                for y in range(0, top + 1):
                    c.set(x, y, z, rng.choice(ROCK))
                if not cliff:
                    c.set(x, Q, z, rng.choice(["minecraft:grass_block", "minecraft:grass_block", "minecraft:coarse_dirt",
                                               "minecraft:stone"]))
                for y in range(top + 1, Q + 1):
                    c.set(x, y, z, WATER if y <= SL else AIR)
            else:
                depth = min(sea_floor + (x - sx) // 3, 3)
                for y in range(0, 3 - min(depth, 2)):
                    c.set(x, y, z, rng.choice(["minecraft:sand", "minecraft:gravel", "minecraft:sand"]))
                for y in range(3 - min(depth, 2), SL + 1):
                    c.set(x, y, z, WATER)


def _rock_islet(c, cx, cz, r, top, rng):
    for x in range(cx - r - 2, cx + r + 3):
        for z in range(cz - r - 2, cz + r + 3):
            d = math.hypot(x - cx, z - cz) + rng.random() * 1.2
            if d > r + 1.5 or not inb(c, x, 0, z):
                continue
            h = top - int(max(0, d - r * 0.6) * 1.3)
            for y in range(0, h + 1):
                put(c, x, y, z, rng.choice(ROCK))


def lighthouse(c, cx, cz, base, gal, rng, r=4, bands=("minecraft:white_concrete", "minecraft:red_concrete"),
               door_side="west", loot_key="p12_lighthouse_drydock"):
    """Farol cilíndrico afunilado com escada em caracol real em volta da coluna central, galeria com
    guarda-corpo, sala da lanterna envidraçada e cúpula de cobre. Devolve a altura do topo."""
    for y in range(base, gal):
        rr = r - (1 if y > base + (gal - base) * 0.55 else 0)
        band = bands[((y - base) // 4) % 2]
        cyl_wall(c, cx, y, y, cz, rr, band)
    put(c, cx, base, cz, "minecraft:stone_bricks")
    fill(c, cx, base + 1, cz, cx, gal, cz, "minecraft:stone_bricks")
    ring8 = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    k, y = 0, base + 1
    last = []
    while y < gal:
        dx, dz = ring8[k % 8]
        px, pz = ring8[(k - 1) % 8]
        face = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx - px, dz - pz)]
        put(c, cx + dx, y, cz + dz, stair("minecraft:stone_brick_stairs", face))
        last.append((cx + dx, cz + dz))
        k += 1
        y += 1
    # piso da galeria e lanterna
    disc(c, cx, gal, cz, r + 1.4, "minecraft:polished_andesite")
    for (x, z) in last[-3:]:
        put(c, x, gal, z, AIR)
    for (x, z) in last[-2:]:
        put(c, x, gal + 1, z, AIR)
    disc(c, cx, gal + 1, cz, r + 1.4, S("minecraft:iron_bars"), r_in=r + 0.4)
    # sala da lanterna
    for y in range(gal + 1, gal + 5):
        cyl_wall(c, cx, y, y, cz, 2.4, S("minecraft:glass_pane") if y < gal + 4 else "minecraft:polished_andesite", inner=None)
    fill(c, cx, gal + 1, cz, cx, gal + 3, cz, SEA_LANTERN)
    for d in H4:
        dx, dz = VEC[d]
        put(c, cx + dx, gal + 2, cz + dz, S("minecraft:end_rod", facing=d))
    for (x, z) in last[-2:]:
        put(c, x, gal + 1, z, AIR)
        put(c, x, gal + 2, z, AIR)
    disc(c, cx, gal + 5, cz, 2.5, "minecraft:cut_copper")
    disc(c, cx, gal + 6, cz, 1.5, "minecraft:cut_copper")
    put(c, cx, gal + 7, cz, S("minecraft:lightning_rod", facing="up", powered=False))
    # porta e janelas
    ddx, ddz = VEC[door_side]
    dx_, dz_ = cx + ddx * r, cz + ddz * r
    door(c, dx_, base + 1, dz_, "minecraft:spruce_door", OPP[door_side])
    for y in range(base + 6, gal - 2, 6):
        for d in H4:
            if d == door_side and y < base + 7:
                continue
            wx, wz = VEC[d]
            rr = r - (1 if y > base + (gal - base) * 0.55 else 0)
            put(c, cx + wx * rr, y, cz + wz * rr, S("minecraft:glass_pane"))
    if loot_key:
        lx, lz = cx + ring8[(k + 2) % 8][0] * 2, cz + ring8[(k + 2) % 8][1] * 2
        loot(c, cx + 2, gal + 1, cz, loot_key, facing="west") if (cx + 2, cz) not in last[-3:] else \
            loot(c, cx - 2, gal + 1, cz, loot_key, facing="east")
    return gal + 7


def portal_crane(c, x, z, side_dir, q, rng, height=9, jib=11, fallen=False):
    """Guindaste de pórtico sobre trilhos: pernas, cabine, contra-lança e lança sobre a doca."""
    dz = 1 if side_dir == "south" else -1
    for xx in (x, x + 3):
        for zz in (z - 1, z + 1):
            fill(c, xx, q + 1, zz, xx, q + height, zz, "minecraft:yellow_concrete")
    fill(c, x, q + height, z - 1, x + 3, q + height, z + 1, "minecraft:yellow_concrete")
    fill(c, x, q + height + 1, z - 1, x + 3, q + height + 3, z + 1, "minecraft:yellow_concrete")
    fill(c, x + 1, q + height + 2, z - 1, x + 2, q + height + 2, z + 1, AIR)
    put(c, x + 1, q + height + 2, z - 1, S("minecraft:glass_pane"))
    put(c, x + 2, q + height + 2, z - 1, S("minecraft:glass_pane"))
    put(c, x + 1, q + height + 2, z + 1, S("minecraft:glass_pane"))
    for k in range(1, 4):
        put(c, x + 1, q + height + 2, z - dz * (1 + k), "minecraft:gray_concrete")
    if not fallen:
        for k in range(2, jib + 2):
            put(c, x + 1, q + height + 3, z + dz * k, "minecraft:yellow_concrete" if k % 2 else S("minecraft:iron_bars"))
            put(c, x + 2, q + height + 3, z + dz * k, S("minecraft:iron_bars"))
        for yy in range(q + height - 3, q + height + 3):
            put(c, x + 1, yy, z + dz * (jib + 1), S("minecraft:chain", axis="y"))
    for xx in range(c.sx):
        if inb(c, xx, q + 1, z - 1) and get(c, xx, q, z - 1) not in (AIR, WATER) and (xx < x or xx > x + 3):
            put(c, xx, q + 1, z - 1, S("minecraft:rail", shape="east_west"), keep=True)
            put(c, xx, q + 1, z + 1, S("minecraft:rail", shape="east_west"), keep=True)


def _coast_finish(c, rng, label, intensity=0.45):
    weather(c, rng, intensity, climate="temperate", roof_holes=True, lights_off=0.5)
    submerge(c, sea=SL)
    reef(c, rng, density=0.35, corals=CORALS_DEAD + ["minecraft:tube"], kelp_p=0.05, kelp_h=(2, 6), sea=SL,
         coralize_p=0.0, pickle_p=0.02)
    check_seal(c, label, sea=SL)
    return finish(c)


def build_lighthouse_drydock_a() -> StructureCanvas:
    """58x48x48 — Farol da Ponta e Doca Seca nº 2. A comporta-batel ainda segura o mar: a bacia de 13x9x42
    está seca, com um rebocador de patrulha sobre picadeiros, meio chapeado, e andaimes dos dois lados.
    Um dos guindastes de pórtico perdeu a lança na tempestade; a hélice desmontada ficou no fundo da doca.
    Casa do faroleiro com diário no escritório, oficina de reparos e casa de bombas junto à comporta.
    Loot: escritório do faroleiro, oficina e sala da lanterna (ponto alto)."""
    rng = random.Random(1203050)
    c = StructureCanvas(58, 48, 48)
    shore = lambda z: 24 + int(2 * math.sin(z * 0.35))  # noqa: E731
    _coast_base(c, rng, shore)
    # quebra-mar rochoso até o farol
    for x in range(20, 52):
        for z in range(1, 11):
            if abs(z - 6) <= 3 + int(math.sin(x * 0.7) * 1.2):
                for y in range(0, Q + 1):
                    put(c, x, y, z, rng.choice(ROCK))
                put(c, x, Q, z, "minecraft:stone" if rng.random() < 0.6 else "minecraft:cobblestone")
    for x in range(22, 44):
        for z in (5, 6, 7):
            put(c, x, Q, z, "mcwpaths:cobblestone_basket_weave_paving")
    _rock_islet(c, 48, 6, 6, Q + 2, rng)
    base = Q + 2
    lighthouse(c, 48, 6, base, Q + 26, rng, door_side="west")
    for k in range(3):
        put(c, 43 - k, Q + 1, 6, AIR)
    for k, x in enumerate((44, 43)):
        put(c, x, Q + 1 + (1 - k), 6, stair("minecraft:stone_brick_stairs", "east"))
    # doca seca ao longo de x, comporta a leste
    dz1, dz2 = 14, 30
    hx = 8
    for x in range(hx - 2, 53):
        for z in range(dz1 - 2, dz2 + 3):
            inner = hx <= x <= 50 and dz1 <= z <= dz2
            for y in range(0, Q + 1):
                if inner:
                    if y == 1 or (y <= 3 and z in (dz1, dz2)) or y == 0:
                        c.set(x, y, z, "minecraft:stone_bricks" if y else "minecraft:cobblestone")
                    else:
                        c.set(x, y, z, AIR)
                else:
                    c.set(x, y, z, "minecraft:stone_bricks" if (y + x + z) % 7 else "minecraft:cracked_stone_bricks")
            if not inner:
                c.set(x, Q, z, "minecraft:smooth_stone" if z in (dz1 - 1, dz2 + 1) else "minecraft:stone_bricks")
    for z in range(dz1, dz2 + 1):
        for y in range(1, Q + 1):
            c.set(51, y, z, "immersiveengineering:sheetmetal_steel")
            c.set(52, y, z, "immersiveengineering:sheetmetal_steel" if y < Q else "immersiveengineering:steel_catwalk")
        c.set(52, Q, z, "immersiveengineering:sheetmetal_iron")
    for z in (dz1 - 1, dz2 + 1):
        put(c, 51, Q + 1, z, "minecraft:iron_block")
    mark_dry(c, hx, 1, dz1, 50, SL, dz2)
    # poças de chuva, picadeiros e escada de acesso no fundo
    for (x, z) in ((14, 18), (30, 27), (42, 17)):
        put(c, x, 1, z, "minecraft:mud")
    for x in range(14, 44, 3):
        for z in (21, 23):
            fill(c, x, 2, z, x, 3, z, S("minecraft:stripped_spruce_log", axis="z"))
    for k in range(Q - 1):
        put(c, hx, Q - k, dz1 + 1 + k, stair("minecraft:stone_brick_stairs", "north"))
        for yy in range(Q - k + 1, Q - k + 4):
            if yy <= Q:
                put(c, hx, yy, dz1 + 1 + k, AIR)
        put(c, hx, Q - k - 1, dz1 + 1 + k, "minecraft:stone_bricks") if Q - k - 1 >= 2 else None
    put(c, hx, Q, dz1, AIR)
    put(c, hx, Q + 1, dz1, AIR)
    # rebocador em reparo sobre os picadeiros
    s = Ship(30, 9, 6, 14, bow_len=8, stern_len=6, keel_rise=2, side="minecraft:black_concrete",
             stripe="minecraft:red_concrete", bottom="minecraft:red_terracotta", deck="minecraft:spruce_planks")
    s.build(rng, rust=0.12)
    sc = s.c
    _hollow(sc, 8, s.D, 2, 14, s.D + 4, 6, "minecraft:white_concrete")
    for z in (3, 4, 5):
        put(sc, 14, s.D + 2, z, S("minecraft:glass_pane"))
    put(sc, 8, s.D + 1, 4, AIR)
    put(sc, 8, s.D + 2, 4, AIR)
    fill(sc, 11, s.D + 5, 4, 11, s.D + 7, 4, S("minecraft:iron_bars"))
    for x in range(10, 24, 4):
        for y in range(2, s.D):
            put(sc, x, y, 8, AIR)
            put(sc, x + 1, y, 8, AIR)
    copy_section(c, sc, (0, 29), ox=13, oy=4, oz=22)
    for x in range(13, 43, 4):
        for z in (16, 28):
            fill(c, x, 2, z, x, Q, z, "immersiveengineering:steel_scaffolding_standard")
        for z in range(16, 18):
            put(c, x, 8, z, "immersiveengineering:steel_scaffolding_standard")
    for x in range(13, 43):
        put(c, x, 8, 17, slab("minecraft:spruce_slab"))
        put(c, x, 8, 27, slab("minecraft:spruce_slab"))
    _propeller(c, 46, 4, 24, 2)
    fill(c, 45, 2, 22, 47, 2, 26, "minecraft:spruce_planks")
    # guindastes de pórtico (o do sul sem a lança: ela está caída na doca)
    portal_crane(c, 24, dz1 - 2, "south", Q, rng)
    portal_crane(c, 34, dz2 + 2, "north", Q, rng, fallen=True)
    for k in range(11):
        put(c, 36, 2 + (k // 4), dz2 - 1 - k, "minecraft:yellow_concrete" if k % 2 else S("minecraft:iron_bars"))
    # casa do faroleiro (2 pavimentos)
    b = Building(c, 2, 1, 14, 10, Q, 2, 4, KEEPER, rng, bay=3)
    b.shell()
    b.windows(pattern="bay")
    b.entrance("south", 8, 1, canopy=False)
    core = b.stair_core(b.wx1 + 1, b.wz1 + 1, "x")
    plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, Q + 1, 3, "x", 1, 5, KEEPER.interior, KEEPER.door, rng,
                  ["kitchen", "living"], skip=core, light=KEEPER.light, wood="spruce")
    rooms, _ = plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, Q + 5, 3, "x", 1, 5, KEEPER.interior,
                             KEEPER.door, rng, ["office", "bedroom"], skip=core, light=KEEPER.light, wood="spruce")
    for r_ in rooms:
        if place_room_loot(r_, "p12_lighthouse_drydock"):
            break
    b.pitched_roof("x")
    # oficina de reparos
    w = Building(c, 2, 34, 20, 46, Q, 1, 7, INDUSTRIAL_STEEL, rng, bay=4)
    w.shell()
    w.windows(pattern="ribbon", h=2)
    w.entrance("north", 11, 2, canopy=True)
    plan_corridor(c, w.wx1 + 1, w.wz1 + 1, w.wx2 - 1, w.wz2 - 1, Q + 1, 5, "x", 3, 8, INDUSTRIAL_STEEL.interior,
                  INDUSTRIAL_STEEL.door, rng, ["workshop", "storage", "workshop"], light=INDUSTRIAL_STEEL.light,
                  wood="spruce", loot_rooms=["p12_lighthouse_drydock"])
    w.flat_roof()
    # casa de bombas junto à comporta
    _hollow(c, 44, Q, 33, 50, Q + 5, 38, "minecraft:light_gray_concrete")
    put(c, 44, Q + 1, 35, AIR)
    put(c, 44, Q + 2, 35, AIR)
    for x in range(45, 50):
        put(c, x, Q + 1, 37, "factory_blocks:large_pipes")
        put(c, x, Q + 1, 34, "create:industrial_iron_block" if x % 2 else "factory_blocks:gears")
    for z in range(31, 34):
        put(c, 47, Q, z, "factory_blocks:large_pipes")
    # cais: postes, cabeços, caixotes e vegetação
    for x in (20, 30, 40):
        street_lamp(c, x, Q, dz1 - 4)
        street_lamp(c, x, Q, dz2 + 4)
    for x in range(12, 50, 6):
        put(c, x, Q + 1, dz2 + 3, S("minecraft:stone_brick_wall"))
    for (x, z) in ((18, 31), (19, 31), (40, 11), (26, 36)):
        crate_stack(c, x, Q + 1, z, rng)
    overgrow_ground(c, 0, 0, 23, 47, Q, rng, density=0.25)
    return _coast_finish(c, rng, "farol_a")


def build_lighthouse_drydock_b() -> StructureCanvas:
    """58x46x50 — Farol do Molhe e Carreira de Submarinos. Um molhe de pedra leva à torre quadrada com lanterna
    octogonal. Em terra, o galpão da carreira cobre a rampa que desce ao mar: um submarino de pesquisa está no
    berço, preso ao cabo do guincho, à espera de um lançamento que nunca aconteceu. Píer de madeira com barco
    amarrado e chalé do faroleiro. Loot: casa do guincho, chalé e lanterna do farol."""
    rng = random.Random(1203051)
    c = StructureCanvas(58, 46, 50)
    shore = lambda z: 26 + int(2 * math.cos(z * 0.3))  # noqa: E731
    _coast_base(c, rng, shore)
    # molhe até a torre
    for x in range(20, 56):
        for z in range(1, 8):
            for y in range(0, Q + 1):
                put(c, x, y, z, "minecraft:stone_bricks" if z in (1, 7) and y > SL - 2 else rng.choice(ROCK))
            put(c, x, Q, z, "minecraft:stone_bricks" if z in (1, 7) else "mcwpaths:cobblestone_basket_weave_paving")
        put(c, x, Q + 1, 1, S("minecraft:stone_brick_wall")) if x % 2 else None
    # torre quadrada afunilada
    tx1, tz1, tx2, tz2 = 47, 0, 54, 7
    top = Q + 22
    for y in range(Q + 1, top):
        inset = 0 if y < Q + 12 else 1
        ring(c, tx1 + inset, y, tz1 + inset, tx2 - inset, tz2 - inset, "minecraft:white_concrete" if (y // 5) % 2 else "minecraft:stone_bricks")
        fill(c, tx1 + inset + 1, y, tz1 + inset + 1, tx2 - inset - 1, y, tz2 - inset - 1, AIR)
    # escada em U interna (degraus junto às paredes)
    yy = Q + 1
    path = [(tx1 + 1 + i, tz1 + 2) for i in range(5)] + [(tx2 - 2, tz1 + 2 + i) for i in range(1, 4)] + \
           [(tx2 - 2 - i, tz2 - 2) for i in range(1, 5)] + [(tx1 + 2, tz2 - 2 - i) for i in range(1, 3)]
    k = 0
    while yy < top - 1:
        x, z = path[k % len(path)]
        px, pz = path[(k - 1) % len(path)]
        dx, dz = x - px, z - pz
        if abs(dx) + abs(dz) != 1:
            k += 1
            continue
        if yy >= Q + 12 and (x in (tx1 + 1, tx2 - 1) or z in (tz1 + 1, tz2 - 1)):
            k += 1
            continue
        face = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx, dz)]
        put(c, x, yy, z, stair("minecraft:stone_brick_stairs", face))
        for h in range(1, 4):
            if yy + h < top:
                put(c, x, yy + h, z, AIR)
        k += 1
        yy += 1
    fill(c, tx1 + 1, top - 1, tz1 + 1, tx2 - 1, top - 1, tz2 - 1, AIR)
    fill(c, tx1, top, tz1, tx2, top, tz2, "minecraft:polished_andesite")
    lastx, lastz = x, z
    put(c, lastx, top, lastz, AIR)
    put(c, lastx + (1 if lastx < tx2 - 1 else -1), top, lastz, AIR)
    for x in range(tx1, tx2 + 1):
        for z in (tz1, tz2):
            put(c, x, top + 1, z, S("minecraft:iron_bars"))
    for z in range(tz1, tz2 + 1):
        for x in (tx1, tx2):
            put(c, x, top + 1, z, S("minecraft:iron_bars"))
    cyl_wall(c, 50.5, top + 1, top + 3, 3.5, 2.0, S("minecraft:glass_pane"), inner=AIR)
    fill(c, 50, top + 1, 3, 51, top + 2, 4, SEA_LANTERN)
    disc(c, 50.5, top + 4, 3.5, 2.4, "minecraft:cut_copper")
    put(c, 50, top + 5, 3, S("minecraft:lightning_rod", facing="up", powered=False))
    loot(c, 48, top + 1, 6, "p12_lighthouse_drydock", facing="east")
    door(c, tx1, Q + 1, tz1 + 4, "minecraft:spruce_door", "east")
    for y in range(Q + 4, top - 2, 5):
        put(c, tx2, y, 4, S("minecraft:glass_pane"))
        put(c, 50, y, tz2, S("minecraft:glass_pane"))
    # carreira (rampa 1:3) e galpão
    sz1, sz2 = 17, 29
    for x in range(10, 50):
        ramp_top = Q - max(0, (x - 18) // 3)
        for z in range(sz1 - 1, sz2 + 2):
            edge = z in (sz1 - 1, sz2 + 1)
            if ramp_top < 2:
                break
            for y in range(0, ramp_top + 1):
                put(c, x, y, z, "minecraft:stone_bricks" if edge or y < ramp_top else "minecraft:smooth_stone")
            for y in range(ramp_top + 1, SL + 1):
                put(c, x, y, z, WATER if x > shore(z) else AIR)
            if x <= shore(z):
                for y in range(ramp_top + 1, Q + 1):
                    put(c, x, y, z, AIR)
        for z in (21, 25):
            if ramp_top >= 2:
                put(c, x, ramp_top, z, S("minecraft:stripped_dark_oak_log", axis="x"))
    # galpão da carreira: pórticos de aço e cobertura de chapa ondulada
    gx1, gx2 = 12, 36
    for x in range(gx1, gx2 + 1, 4):
        for z in (sz1 - 2, sz2 + 2):
            fill(c, x, Q + 1 if x < 28 else 2, z, x, Q + 9, z, "immersiveengineering:steel_scaffolding_standard")
        for k in range(sz1 - 2, sz2 + 3):
            hh = Q + 10 + min(k - (sz1 - 2), (sz2 + 2) - k) // 2
            put(c, x, hh, k, "immersiveengineering:sheetmetal_steel")
    for x in range(gx1, gx2 + 1):
        for k in range(sz1 - 3, sz2 + 4):
            hh = Q + 10 + min(k - (sz1 - 2), (sz2 + 2) - k) // 2
            if (x - gx1) % 7 == 3 and abs(k - (sz1 + sz2) // 2) < 2:
                put(c, x, hh + 1, k, "minecraft:glass")
            else:
                put(c, x, hh + 1, k, "immersiveengineering:sheetmetal_colored_green" if rng.random() > 0.08 else AIR)
        if x <= 26:
            for z in (sz1 - 2, sz2 + 2):
                for y in range(Q + 1, Q + 10):
                    if (x - gx1) % 4:
                        put(c, x, y, z, "immersiveengineering:sheetmetal_colored_green" if y < Q + 7 or (x % 3) else S("minecraft:glass_pane"))
    # submarino no berço
    hsub = SubHull(22, 3, 12, sz=11, bow=6, stern=7)
    hsub.build(rng)
    ssc = hsub.c
    fill(ssc, 9, hsub.yc + 3, 5, 13, hsub.yc + 5, 5, "minecraft:yellow_concrete")
    fill(ssc, 9, hsub.yc + 4, 4, 13, hsub.yc + 4, 6, "minecraft:yellow_concrete")
    for x in range(ssc.sx):
        for y in range(ssc.sy):
            for z in range(ssc.sz):
                if get(ssc, x, y, z) in HULL_SUB:
                    ssc.set(x, y, z, "minecraft:yellow_concrete" if y > hsub.yc else "minecraft:orange_concrete")
    put(ssc, 21, hsub.yc, 5, "minecraft:glass")
    for x in range(14, 34, 3):
        rt = Q - max(0, (x - 18) // 3)
        fill(c, x, rt + 1, 21, x, rt + 1, 25, "minecraft:stripped_dark_oak_wood")
    copy_section(c, ssc, (0, 21), ox=13, oy=Q - 1, oz=23, pitch=-17, pivot_x=0)
    for x in range(9, 14):
        put(c, x, Q + 1, 23, S("minecraft:chain", axis="x"))
    # casa do guincho
    _hollow(c, 2, Q, 18, 8, Q + 5, 28, "minecraft:bricks")
    door(c, 8, Q + 1, 23, "minecraft:spruce_door", "west")
    for z in range(20, 27):
        put(c, 4, Q + 1, z, S("minecraft:stripped_spruce_log", axis="z"))
        put(c, 4, Q + 2, z, S("minecraft:chain", axis="z") if z % 2 else "minecraft:barrel")
    put(c, 3, Q + 1, 19, "factory_blocks:gears")
    put(c, 3, Q + 1, 27, "minecraft:crafting_table")
    loot(c, 7, Q + 1, 19, "p12_lighthouse_drydock", facing="west")
    put(c, 5, Q + 4, 23, S("minecraft:lantern", hanging=True))
    for k in range(3, 8):
        put(c, k, Q + 6, 18, stair("minecraft:brick_stairs", "south"))
        put(c, k, Q + 6, 28, stair("minecraft:brick_stairs", "north"))
    fill(c, 3, Q + 6, 19, 7, Q + 6, 27, "minecraft:bricks")
    # chalé do faroleiro
    b = Building(c, 2, 34, 14, 45, Q, 2, 4, KEEPER, rng, bay=3)
    b.shell()
    b.windows(pattern="bay")
    b.entrance("north", 8, 1, canopy=False)
    core = b.stair_core(b.wx1 + 1, b.wz2 - 2, "x")
    plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, Q + 1, 3, "x", 1, 5, KEEPER.interior, KEEPER.door, rng,
                  ["living", "kitchen"], skip=core, light=KEEPER.light, wood="spruce")
    plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, Q + 5, 3, "x", 1, 5, KEEPER.interior, KEEPER.door, rng,
                  ["bedroom", "office"], skip=core, light=KEEPER.light, wood="spruce", loot_rooms=["p12_lighthouse_drydock"])
    b.pitched_roof("x")
    # píer de madeira com barco
    for x in range(24, 46):
        for z in (40, 41, 42):
            put(c, x, Q - 1, z, "minecraft:spruce_planks" if rng.random() > 0.06 else AIR)
        if x % 4 == 0:
            for z in (40, 42):
                fill(c, x, 2, z, x, Q - 2, z, S("minecraft:spruce_log", axis="y"))
                put(c, x, Q, z, S("minecraft:spruce_fence"))
    for x in range(34, 41):
        for z in (44, 45):
            put(c, x, SL, z, "minecraft:spruce_planks" if x in (34, 40) or z == 45 else S("minecraft:spruce_slab", type="bottom"))
        put(c, x, SL + 1, 44, AIR)
    put(c, 34, Q, 43, S("minecraft:chain", axis="z"))
    for x in (20, 30):
        street_lamp(c, x, Q, 12)
    for (x, z) in ((14, 31), (16, 14), (40, 10)):
        crate_stack(c, x, Q + 1, z, rng)
    overgrow_ground(c, 0, 0, 25, 49, Q, rng, density=0.3, trees=2, tree_kinds=("spruce",))
    return _coast_finish(c, rng, "farol_b")


# =============================================================================
# LOOT PRÓPRIO DA FAMÍLIA (Era IV: mergulho e exploração)
# =============================================================================

EXTRA_LOOT: dict[str, dict] = {
    "p12_atlantis_garden": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:torchflower_seeds", 16, 2, 5),
                ("minecraft:pitcher_pod", 10, 1, 2),
                ("minecraft:glow_berries", 18, 3, 8),
                ("minecraft:bone_meal", 18, 4, 10),
                ("minecraft:moss_block", 14, 2, 6),
                ("minecraft:flowering_azalea", 10, 1, 2),
            ]),
            _bonus_pool([("minecraft:sniffer_egg", 8), (None, 92)]),
        ],
    },
    "p12_atlantis_dwelling": {
        "type": "minecraft:chest",
        "pools": [
            _pool(2, 4, [
                ("minecraft:gold_nugget", 20, 3, 9),
                ("hybrid_aquatic:pearl", 12, 1, 2),
                ("minecraft:amethyst_shard", 14, 2, 5),
                ("minecraft:angler_pottery_sherd", 8, 1, 1),
                ("minecraft:shelter_pottery_sherd", 6, 1, 1),
                ("minecraft:heart_pottery_sherd", 4, 1, 1),
                ("minecraft:dried_kelp", 16, 3, 8),
                ("minecraft:prismarine_shard", 14, 2, 6),
            ]),
            _bonus_pool([("minecraft:nautilus_shell", 30), (None, 70)]),
        ],
    },
    "p12_atlantis_berth": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("hybrid_aquatic:diving_helmet", 6, 1, 1),
                ("hybrid_aquatic:diving_boots", 6, 1, 1),
                ("create_submarine:diving_chestplate", 4, 1, 1),
                ("hybrid_aquatic:diving_weight", 8, 1, 2),
                ("minecraft:lead", 12, 1, 2),
                ("create:copper_sheet", 18, 3, 8),
                ("minecraft:chain", 14, 2, 6),
                ("minecraft:prismarine_shard", 16, 3, 8),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 15), (None, 85)]),
        ],
    },
    "p12_atlantis_temple": {
        "type": "minecraft:chest",
        "pools": [
            _pool(4, 6, [
                ("minecraft:gold_ingot", 20, 3, 8),
                ("minecraft:diamond", 10, 1, 3),
                ("minecraft:prismarine_crystals", 16, 4, 10),
                ("hybrid_aquatic:black_pearl", 8, 1, 2),
                ("hybrid_aquatic:pearl", 14, 1, 3),
                ("minecraft:experience_bottle", 14, 2, 6),
                ("minecraft:nautilus_shell", 10, 1, 3),
            ]),
            _bonus_pool([
                ("minecraft:heart_of_the_sea", 30),
                ("ascension:abyssal_catalyst", 25),
                ("minecraft:tide_armor_trim_smithing_template", 20),
                ("minecraft:trident", 8),
                (None, 17),
            ]),
        ],
    },
}


# Praias de verdade: o farol fica em terra e a doca avança para o mar (sem biomas de oceano aberto).
SHORE_BIOMES = ["minecraft:beach", "minecraft:stony_shore", "regions_unexplored:grassy_beach",
                "regions_unexplored:gravel_beach"]


def _t(key):
    return f"ascension:chests/{key}"


MAR_SPECS: list[dict] = [
    {
        "id": "submerged_atlantis_district",
        "category": "mar",
        "title": "Cidade Submersa Modular / Atlântida",
        "biomes": DEEP_OCEAN_BIOMES,
        "heightmap": "OCEAN_FLOOR_WG",
        "start_y": -(G + 1),
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 3,
        "max_distance_from_center": 100,
        "ignore_waterlogging": True,
        "spacing": 76,
        "separation": 34,
        "salt": 120301,
        "loot_table": _t("p12_atlantis_sanctuary"),
        "additional_loot_tables": [_t("p12_atlantis_archive"), _t("p12_atlantis_garden"), _t("p12_atlantis_dwelling"),
                                   _t("p12_atlantis_berth"), _t("p12_atlantis_temple")],
        "elements": [
            ("atlantis_sanctuary_hub", 1, build_atlantis_sanctuary_hub),
        ],
        "extra_pools": {
            "atlantis_ways": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_avenue_colonnade", 3, build_atlantis_avenue_colonnade),
                ("atlantis_avenue_aqueduct", 2, build_atlantis_avenue_aqueduct),
                ("atlantis_avenue_ruined", 2, build_atlantis_avenue_ruined),
            ]},
            "atlantis_sacred_way": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_sacred_way", 1, build_atlantis_sacred_way),
            ]},
            "atlantis_harbor_way": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_avenue_harbor", 1, build_atlantis_avenue_harbor),
            ]},
            "atlantis_temple": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_temple_shrine", 1, build_atlantis_temple_shrine),
            ]},
            "atlantis_berths": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_sub_berth", 1, build_atlantis_sub_berth),
            ]},
            "atlantis_ends": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_statue_terrace", 2, build_atlantis_statue_terrace),
                ("atlantis_fallen_gate", 2, build_atlantis_fallen_gate),
            ]},
            "atlantis_pods": {"fallback": "minecraft:empty", "elements": [
                ("atlantis_dome_garden", 3, build_atlantis_dome_garden),
                ("atlantis_dome_archive", 2, build_atlantis_dome_archive),
                ("atlantis_residences", 3, build_atlantis_residences),
            ]},
        },
    },
    {
        "id": "cargo_shipwreck",
        "category": "mar",
        "title": "Grande Naufrágio Cargueiro",
        "biomes": DEEP_OCEAN_BIOMES,
        "heightmap": "OCEAN_FLOOR_WG",
        "start_y": -5,
        "terrain_adaptation": "none",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 58,
        "separation": 24,
        "salt": 120302,
        "loot_table": _t("p12_cargo_shipwreck"),
        "additional_loot_tables": [],
        "elements": [
            ("cargo_shipwreck_a", 3, build_cargo_shipwreck_a),
            ("cargo_shipwreck_b", 2, build_cargo_shipwreck_b),
        ],
    },
    {
        "id": "research_vessel_wreck",
        "category": "mar",
        "title": "Navio de Pesquisa Naufragado e Lab Marinho",
        "biomes": DEEP_OCEAN_BIOMES,
        "heightmap": "OCEAN_FLOOR_WG",
        "start_y": -5,
        "terrain_adaptation": "none",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 64,
        "separation": 28,
        "salt": 120303,
        "loot_table": _t("p12_research_vessel"),
        "additional_loot_tables": [_t("p12_atlantis_archive")],
        "elements": [
            ("research_vessel_wreck_a", 3, build_research_vessel_a),
            ("research_vessel_wreck_b", 2, build_research_vessel_b),
        ],
    },
    {
        "id": "crashed_submarine",
        "category": "mar",
        "title": "Submarino Acidentado e Estação Abissal Avançada",
        "biomes": DEEP_OCEAN_BIOMES,
        "heightmap": "OCEAN_FLOOR_WG",
        "start_y": -6,
        "terrain_adaptation": "none",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 62,
        "separation": 26,
        "salt": 120304,
        "loot_table": _t("p12_crashed_submarine"),
        "additional_loot_tables": [_t("p12_atlantis_archive")],
        "elements": [
            ("crashed_submarine_a", 3, build_crashed_submarine_a),
            ("crashed_submarine_b", 2, build_crashed_submarine_b),
        ],
    },
    {
        "id": "coastal_lighthouse_drydock",
        "category": "mar",
        "title": "Farol Costeiro e Doca Seca de Submarinos",
        "biomes": SHORE_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -(SL + 1),
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": True,
        "spacing": 64,
        "separation": 28,
        "salt": 120305,
        "loot_table": _t("p12_lighthouse_drydock"),
        "additional_loot_tables": [],
        "elements": [
            ("coastal_lighthouse_drydock_a", 3, build_lighthouse_drydock_a),
            ("coastal_lighthouse_drydock_b", 2, build_lighthouse_drydock_b),
        ],
    },
]
