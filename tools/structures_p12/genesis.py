#!/usr/bin/env python3
"""Fase 12 — família Gênese: o parque de genética e fauna pré-histórica do pacote.

Identidade própria da "Reserva Gênese" (nada copiado de mapas, portões, logotipos ou prédios de franquias):
  * modernismo tropical de madeira de araucária e aço corrugado sobre embasamento de pedra reforçada;
  * pavilhões de telhado de sapê (thatch) com beirais largos, torres de observação de treliça;
  * cores da marca: verde-petróleo (terracota ciano) e laranja-poente, com o emblema da amonite
    em espiral feito de blocos nos portais, totens e placas.

História comum: falha de contenção seguida de evacuação. Cercas elétricas rompidas com barras tortas,
pegadas enormes, marcas de garras, jipes capotados, barricadas, ninhos com cascas, caminhos alagados
ou tomados pela mata. Nenhum dinossauro vivo é gerado; esqueletos de exposição são de blocos de osso.
Máquinas do Jurassic Reborn (dna_*, embrião, cultivador, incubadora) não aparecem: chocadeiras e
equipamentos são cenografia de blocos decorativos.

Cinco estruturas:
  1. ascension:genesis_island_complex — jigsaw (~190 blocos de lado): centro de operações → estradas
     → entroncamentos → alas (genética, herbívoros, veterinária, manutenção, bunker) e terminais
     (portão, estrada levada pela enxurrada, mirante).
  2. ascension:genesis_visitor_center — rotunda e salão longo (2 variações).
  3. ascension:genesis_aviary_dome — cúpula geodésica e tenda tensionada (2 variações).
  4. ascension:genesis_aquatic_lagoon — túnel submerso e anfiteatro aquático (2 variações).
  5. ascension:genesis_monorail_quarantine — estação elevada e complexo de quarentena (2 variações).
"""
from __future__ import annotations

import math
import random

from nbt_lib import StructureCanvas

from .common import GENESIS_LAGOON_BIOMES, GENESIS_TROPICAL_BIOMES, place_jigsaw
from .interiors import Room, corridor_dressing, furnish, place_room_loot, plan_corridor
from .kit import (AIR, CCW, CW, H4, LAB_CLEAN, OPP, VEC, Building, S, Style, bench, car, crate_stack, door,
                  double_door, fill, finish, full_block, get, hvac, inb, is_air, lantern, leaves, loot,
                  overgrow_ground, pipe_run, plant, protect, protected, put, ring, scatter_plants, shrub, sign_board,
                  slab, stair, street_lamp, tank, trapdoor, tree, truck, walls, weather)

# =============================================================================
# Paleta da Reserva Gênese
# =============================================================================

JR = "jurassicreborn:"
STEEL = JR + "corrugated_steel"
STEEL_SLAB = JR + "corrugated_steel_slab"
STEEL_STAIRS = JR + "corrugated_steel_stairs"
STEEL_BLOCK = JR + "steel_block"
STEEL_BARS = JR + "steel_bars"
TIMBER = JR + "stripped_araucaria_log"
LOG = JR + "araucaria_log"
PLANK = JR + "araucaria_planks"
PLANK_SLAB = JR + "araucaria_slab"
PLANK_STAIRS = JR + "araucaria_stairs"
RSTONE = JR + "reinforced_stone"
RSTONE_SLAB = JR + "reinforced_stone_slab"
RTILES = JR + "reinforced_stone_tiles"
RBRICK = JR + "reinforced_bricks"
GYPSUM = JR + "gypsum_bricks"
GPANEL = JR + "refined_gypsum_panel"
GTILES = JR + "gypsum_tiles"
GPATH = JR + "gypsum_pathway"
GPATH_SLAB = JR + "gypsum_pathway_slab"
GLASS = JR + "clear_glass_pane"
GLASS_BLOCK = JR + "clear_glass"
TEAL = "minecraft:cyan_terracotta"
ORANGE = "minecraft:orange_terracotta"
THATCH = "mcwroofs:thatch_roof"
THATCH_STEEP = "mcwroofs:thatch_steep_roof"
THATCH_CAP = "upgrade_aquatic:beachgrass_thatch_slab"
THATCH_BLOCK = "upgrade_aquatic:beachgrass_thatch"
BONE = "minecraft:bone_block"
FAN_LIGHT = S("mcwlights:jungle_ceiling_fan_light")
RED_LAMP = S("createdeco:red_industrial_iron_lamp", facing="down", inverted=False, lit=True, waterlogged=False)
WARN_LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="up", inverted=False, lit=False, waterlogged=False)
HEAT_LAMP = S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=True, waterlogged=False)

PAVILION = Style(
    wall=STEEL, accent=PLANK, pilaster=TIMBER, base=RSTONE, base_slab=RSTONE_SLAB, trim_slab=PLANK_SLAB,
    cornice=PLANK_STAIRS, parapet="minecraft:jungle_fence", floor=GTILES, ceiling=PLANK, roof=PLANK,
    interior=GPANEL, door="mcwdoors:jungle_tropical_door", glass=GLASS, light=FAN_LIGHT,
    furniture_wood="jungle", rug="cyan")
OPS = Style(
    wall=RBRICK, accent=TEAL, pilaster=RTILES, base=RSTONE, base_slab=RSTONE_SLAB, trim_slab=RSTONE_SLAB,
    cornice="minecraft:polished_deepslate_stairs", parapet="minecraft:polished_deepslate_wall", floor=GTILES,
    ceiling=GPANEL, roof=RSTONE, interior=GPANEL, door="mcwdoors:metal_reinforced_door", glass=GLASS,
    light=S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=True),
    furniture_wood="jungle", rug="gray")
SHED = Style(
    wall=STEEL, accent=ORANGE, pilaster=TIMBER, base=RSTONE, base_slab=RSTONE_SLAB, trim_slab=RSTONE_SLAB,
    cornice=STEEL_STAIRS, parapet=STEEL_SLAB, floor="immersiveengineering:concrete", ceiling=STEEL,
    roof=STEEL, interior=STEEL, door="mcwdoors:metal_warning_door", glass=GLASS, window="mcwwindows:metal_window",
    light=S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=True, waterlogged=False),
    furniture_wood="spruce", rug="gray")
PARK_LAB = LAB_CLEAN.with_(base=RSTONE, base_slab=RSTONE_SLAB, pilaster=RTILES, glass=GLASS, accent=TEAL,
                           cornice="minecraft:polished_deepslate_stairs", floor="minecraft:smooth_quartz",
                           door="mcwdoors:metal_windowed_door")
VET = PARK_LAB.with_(accent=ORANGE, pilaster=TIMBER, door="mcwdoors:metal_hospital_door", rug="light_blue")

PREHISTORIC = [JR + n for n in ("cinnamon_fern", "bristle_fern", "small_cycad", "small_royal_fern", "small_chain_fern",
                                "dictyophyllum", "raphaelia", "woolly_stalked_begonia", "ladinia_simplex",
                                "largestipule_leather_root", "cry_pansy", "bennettitalean_cycadeoidea")]
PREHISTORIC_TALL = [JR + n for n in ("cycad_zamites", "dicksonia", "dicroidium_zuberi", "encephalartos", "heliconia",
                                     "liriodendrites", "rhacophyton", "scaly_tree_fern", "serenna_veriformans",
                                     "tempskya", "umaltolepis", "graminidites_bambusoides")] + \
    ["regions_unexplored:elephant_ear", "regions_unexplored:bladed_tall_grass", "minecraft:large_fern"]
TROPICAL_TREES = ("palm", "jungle", "araucaria", "ginkgo", "palm")
SOILS = ("minecraft:grass_block", "minecraft:podzol", "minecraft:coarse_dirt", "minecraft:moss_block",
         "minecraft:rooted_dirt", "minecraft:mud", "minecraft:dirt")
# Blocos cheios que o kit não reconhece como cheios (cercas e painéis devem se ligar a eles).
EXTRA_SOLID = {STEEL, STEEL_BLOCK, RSTONE, RTILES, RBRICK, GYPSUM, GPANEL, GTILES, PLANK, TIMBER, LOG,
               "immersiveengineering:concrete", "factory_blocks:metalbox", THATCH_BLOCK}
PANE_LIKE = (STEEL_BARS, "minecraft:iron_bars")

# Emblema da amonite (espiral). '#': laranja, '+': petróleo, '.': fundo.
AMMONITE = ["..###..",
            ".#+++#.",
            "#+##+#.",
            "#+#.#+#",
            "#+#..+#",
            ".#+++#.",
            "..###.."]


# =============================================================================
# Auxiliares locais
# =============================================================================

def canvas(sx, sy, sz, g, soil="minecraft:grass_block", sub="minecraft:dirt"):
    """Terreno com chão na camada g e ar explícito acima (a clareira do parque)."""
    c = StructureCanvas(sx, sy, sz)
    fill(c, 0, 0, 0, sx - 1, g - 1, sz - 1, sub)
    fill(c, 0, g, 0, sx - 1, g, sz - 1, soil)
    fill(c, 0, g + 1, 0, sx - 1, sy - 1, sz - 1, AIR)
    return c


def mottle(c, g, rng, x1=0, z1=0, x2=None, z2=None, p=0.12):
    """Manchas de podzol, terra grossa e musgo no gramado."""
    x2 = c.sx - 1 if x2 is None else x2
    z2 = c.sz - 1 if z2 is None else z2
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if get(c, x, g, z) == "minecraft:grass_block" and rng.random() < p:
                put(c, x, g, z, rng.choice(["minecraft:podzol", "minecraft:coarse_dirt", "minecraft:moss_block",
                                            "minecraft:rooted_dirt"]))


def plant_tall(c, x, y, z, name):
    if not (inb(c, x, y + 1, z) and is_air(c, x, y, z) and is_air(c, x, y + 1, z)):
        return False
    if get(c, x, y - 1, z) not in SOILS:
        return False
    put(c, x, y, z, S(name, half="lower"))
    put(c, x, y + 1, z, S(name, half="upper"))
    return True


def flora(c, x1, z1, x2, z2, g, rng, density=0.3, tall=0.25):
    """Sub-bosque pré-histórico: samambaias, cicadáceas e capins altos no solo da camada g."""
    for x in range(max(0, x1), min(c.sx - 1, x2) + 1):
        for z in range(max(0, z1), min(c.sz - 1, z2) + 1):
            if rng.random() > density or get(c, x, g, z) not in SOILS or not is_air(c, x, g + 1, z):
                continue
            if (x, g + 1, z) in protected(c):
                continue
            if rng.random() < tall:
                plant_tall(c, x, g + 1, z, rng.choice(PREHISTORIC_TALL))
            else:
                plant(c, x, g + 1, z, rng.choice(PREHISTORIC + ["minecraft:fern", "minecraft:short_grass",
                                                                "regions_unexplored:bladed_grass"]))


def trees(c, g, rng, spots, kinds=TROPICAL_TREES):
    for (x, z) in spots:
        if get(c, x, g, z) in SOILS and is_air(c, x, g + 1, z):
            put(c, x, g, z, "minecraft:grass_block")
            tree(c, x, g + 1, z, rng.choice(kinds), rng)


def edge_jungle(c, g, rng, margin=4, n=10, keep=()):
    """Árvores e moitas na faixa da borda, deixando livres os retângulos de `keep` (x1, z1, x2, z2)."""
    tries = 0
    placed = 0
    while placed < n and tries < n * 40:
        tries += 1
        side = rng.choice(H4)
        if side in ("north", "south"):
            x, z = rng.randint(2, c.sx - 3), rng.randint(1, margin) if side == "north" else rng.randint(c.sz - 1 - margin, c.sz - 2)
        else:
            z, x = rng.randint(2, c.sz - 3), rng.randint(1, margin) if side == "west" else rng.randint(c.sx - 1 - margin, c.sx - 2)
        if any(a - 3 <= x <= b + 3 and cz1 - 3 <= z <= cz2 + 3 for a, cz1, b, cz2 in keep):
            continue
        if get(c, x, g, z) in SOILS and all(is_air(c, x + dx, g + 1, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
            put(c, x, g, z, "minecraft:grass_block")
            if rng.random() < 0.3:
                shrub(c, x, g + 1, z, rng, rng.choice(["minecraft:jungle_leaves", JR + "ginkgo_leaves"]), 1)
            else:
                tree(c, x, g + 1, z, rng.choice(TROPICAL_TREES), rng)
            placed += 1


def connect_extra(c):
    """Complementa kit.connect: barras de aço do Jurassic Reborn e ligação a blocos cheios do parque."""
    for (x, y, z), (name, pt, nbt) in list(c.blocks.items()):
        short = name.split(":", 1)[1] if ":" in name else name
        bars = name == STEEL_BARS
        pane = bars or short.endswith("_pane") or name == "minecraft:iron_bars"
        fence = short.endswith("_fence") and not pane
        if not (pane or fence):
            continue
        props = dict(pt)
        for d in H4:
            dx, dz = VEC[d]
            n = get(c, x + dx, y, z + dz)
            nshort = n.split(":", 1)[1] if ":" in n else n
            ok = n in EXTRA_SOLID
            if pane:
                ok = ok or n in PANE_LIKE or nshort.endswith("_pane") or (bars and full_block(n))
            if fence:
                ok = ok or (n == name)
            if bars:
                props[d] = "true" if ok else "false"
            elif ok:
                props[d] = "true"
        c.blocks[(x, y, z)] = (name, tuple(sorted(props.items())), nbt)


def done(c):
    finish(c)
    connect_extra(c)
    return c


def protect_water(c):
    for p, v in c.blocks.items():
        if v[0] == "minecraft:water":
            protected(c).add(p)


def hip_roof(c, x1, z1, x2, z2, y, roof=THATCH, cap=THATCH_CAP, max_k=99, top=None):
    """Telhado de quatro águas em degraus (sapê ou aço). Cantos com formas externas de escada."""
    k = 0
    while True:
        a1, b1, a2, b2 = x1 + k, z1 + k, x2 - k, z2 - k
        yy = y + k
        if a1 > a2 or b1 > b2:
            break
        if a2 - a1 < 1 or b2 - b1 < 1 or k >= max_k:
            fill(c, a1, yy, b1, a2, yy, b2, slab(cap) if top is None else top)
            break
        for x in range(a1 + 1, a2):
            put(c, x, yy, b1, stair(roof, "south"))
            put(c, x, yy, b2, stair(roof, "north"))
        for z in range(b1 + 1, b2):
            put(c, a1, yy, z, stair(roof, "east"))
            put(c, a2, yy, z, stair(roof, "west"))
        put(c, a1, yy, b1, stair(roof, "south", shape="outer_left"))
        put(c, a2, yy, b1, stair(roof, "south", shape="outer_right"))
        put(c, a1, yy, b2, stair(roof, "north", shape="outer_right"))
        put(c, a2, yy, b2, stair(roof, "north", shape="outer_left"))
        if a1 + 1 <= a2 - 1 and b1 + 1 <= b2 - 1:
            fill(c, a1 + 1, yy, b1 + 1, a2 - 1, yy, b2 - 1, AIR)
        k += 1
    return y + k


def gable(c, x1, z1, x2, z2, y, axis="x", roof=STEEL_STAIRS, cap=STEEL_SLAB, gable_block=None, ends=None):
    """Telhado de duas águas com cumeeira ao longo de `axis`; `ends` = coordenadas das empenas a fechar."""
    if axis == "x":
        span = z2 - z1 + 1
        for k in range((span + 1) // 2):
            a, b = z1 + k, z2 - k
            yy = y + k
            if a == b:
                fill(c, x1, yy, a, x2, yy, a, slab(cap))
                break
            fill(c, x1, yy, a, x2, yy, a, stair(roof, "south"))
            fill(c, x1, yy, b, x2, yy, b, stair(roof, "north"))
            if gable_block and ends and k > 0:
                for ex in ends:
                    fill(c, ex, yy, a + 1, ex, yy, b - 1, gable_block)
                    for ey in range(y, yy):
                        fill(c, ex, ey, a + 1, ex, ey, b - 1, gable_block)
    else:
        span = x2 - x1 + 1
        for k in range((span + 1) // 2):
            a, b = x1 + k, x2 - k
            yy = y + k
            if a == b:
                fill(c, a, yy, z1, a, yy, z2, slab(cap))
                break
            fill(c, a, yy, z1, a, yy, z2, stair(roof, "east"))
            fill(c, b, yy, z1, b, yy, z2, stair(roof, "west"))
            if gable_block and ends and k > 0:
                for ez in ends:
                    fill(c, a + 1, yy, ez, b - 1, yy, ez, gable_block)
                    for ey in range(y, yy):
                        fill(c, a + 1, ey, ez, b - 1, ey, ez, gable_block)


def gable_low(c, x1, z1, x2, z2, y, axis="x", mat=STEEL_SLAB, full=STEEL, ends=(), end_block=None):
    """Telhado de duas águas de pouca inclinação feito de lajes (meio bloco por fileira)."""
    span = (z2 - z1 + 1) if axis == "x" else (x2 - x1 + 1)
    for k in range((span + 1) // 2):
        yy = y + k // 2
        st = slab(mat, "bottom" if k % 2 == 0 else "top")
        rows = (z1 + k, z2 - k) if axis == "x" else (x1 + k, x2 - k)
        for r in set(rows):
            if axis == "x":
                fill(c, x1, yy, r, x2, yy, r, st)
            else:
                fill(c, r, yy, z1, r, yy, z2, st)
            if end_block:
                for e in ends:
                    pos = [(e, ey, r) if axis == "x" else (r, ey, e) for ey in range(y, yy)]
                    for p_ in pos:
                        put(c, *p_, end_block)
    return y + span // 4


def hip_low(c, x1, z1, x2, z2, y, mat=STEEL_SLAB, top=None):
    """Telhado de quatro águas baixo em anéis de lajes."""
    k = 0
    while x1 + k <= x2 - k and z1 + k <= z2 - k:
        yy = y + k // 2
        st = slab(mat, "bottom" if k % 2 == 0 else "top")
        a1, b1, a2, b2 = x1 + k, z1 + k, x2 - k, z2 - k
        if top is not None and k >= 6:
            fill(c, a1, yy, b1, a2, yy, b2, top)
            break
        ring(c, a1, yy, b1, a2, b2, st)
        k += 1


def emblem(c, x, y, z, plane="x", flip=False, bg=None):
    """Emblema da amonite 7x7 num plano vertical (plane 'x' = parede ao longo de X)."""
    for r, row in enumerate(AMMONITE):
        for k, ch in enumerate(row[::-1] if flip else row):
            st = {"#": ORANGE, "+": TEAL}.get(ch, bg)
            if st is None:
                continue
            if plane == "x":
                put(c, x + k, y + 6 - r, z, st)
            else:
                put(c, x, y + 6 - r, z + k, st)


def placard(c, x, y, z, facing, color="orange"):
    name = f"createdeco:{'light_gray' if color == 'white' else color}_placard"
    put(c, x, y, z, S(name, face="wall", facing=facing, powered=False, waterlogged=False))


def signboard(c, x, g, z, facing, width=3, colors=("orange", "cyan", "white"), posts=True, h=2):
    """Placa de sinalização: painel de araucária em dois postes, com placas coloridas viradas para `facing`."""
    rdx, rdz = VEC[CW[facing]]
    fdx, fdz = VEC[facing]
    for k in range(width):
        bx, bz = x + rdx * k, z + rdz * k
        for dy in range(h):
            put(c, bx, g + 2 + dy, bz, PLANK)
            placard(c, bx + fdx, g + 2 + dy, bz + fdz, facing, colors[(k + dy) % len(colors)])
        put(c, bx, g + 2 + h, bz, slab(PLANK_SLAB))
    if posts:
        for k in (0, width - 1):
            put(c, x + rdx * k, g + 1, z + rdz * k, S(TIMBER, axis="y"))


def tiki(c, x, g, z, lit=False):
    for i, part in enumerate(("base", "bottom", "middle", "top")):
        put(c, x, g + 1 + i, z, S("mcwlights:jungle_tiki_torch", lit=lit, part=part))


def jeep(c, x, g, z, facing, rng, overturned=False, color="cyan", stripe="orange"):
    """Jipe da reserva, 3 x 5. Pintura petróleo com faixa laranja; capotado = de rodas para o ar."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    body = f"minecraft:{color}_terracotta"
    band = f"minecraft:{stripe}_terracotta"
    wheel = "minecraft:black_concrete"

    def at(L, W, dy, st):
        px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
        yy = (g + 4 - dy) if overturned else (g + dy)
        put(c, px, yy, pz, st)

    for L in range(-2, 3):
        for W in (-1, 0, 1):
            if abs(L) == 2 and W != 0:
                at(L, W, 1, wheel)
            else:
                at(L, W, 1, band if W != 0 else body)
    for W in (-1, 0, 1):
        at(2, W, 2, slab(STEEL_SLAB) if not overturned else STEEL_SLAB)
        at(1, W, 2, GLASS if W == 0 else "minecraft:iron_bars")
        at(-2, W, 2, body)
    for L in (-1, 0):
        at(L, -1, 2, body)
        at(L, 1, 2, body)
        at(L, 0, 2, stair("minecraft:dark_oak_stairs", OPP[facing], "top" if overturned else "bottom"))
    for L in (-2, 0):
        for W in (-1, 1):
            at(L, W, 3, "minecraft:iron_bars")
    for L in (-2, -1, 0):
        for W in (-1, 0, 1):
            at(L, W, 4, slab(STEEL_SLAB, "top" if overturned else "bottom") if not overturned else
               slab(STEEL_SLAB, "bottom"))
    if not overturned:
        at(-3, 0, 1, "minecraft:black_concrete")  # estepe
    else:
        at(-3, 0, 3, "minecraft:black_concrete")
        put(c, x + fdx * 3, g + 1, z + fdz * 3, "minecraft:black_carpet")


def footprints(c, x, z, g, facing, n, rng, block=None, big=True):
    """Trilha de pegadas de três dedos (lama/podzol no chão), alternando os pés."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    shape = [(-1, 0), (0, 0), (1, 0), (0, 1), (-1, -1), (0, -1), (1, -1), (-2, -2), (-3, -3), (0, -2), (0, -3),
             (2, -2), (3, -3)] if big else [(0, 0), (-1, -1), (0, -1), (1, -1)]
    stride = 6 if big else 3
    for i in range(n):
        side = 2 if i % 2 else -2
        if not big:
            side = side // 2
        cx = x + fdx * stride * i + rdx * side
        cz = z + fdz * stride * i + rdz * side
        for W, F in shape:
            px, pz = cx + rdx * W - fdx * F, cz + rdz * W - fdz * F
            if not inb(c, px, g, pz) or (px, g + 1, pz) in protected(c):
                continue
            cur = get(c, px, g, pz)
            if cur in SOILS or cur in ("minecraft:packed_mud", GPATH, "minecraft:gravel", "minecraft:mud_bricks"):
                put(c, px, g, pz, block or ("minecraft:mud" if cur in SOILS else "minecraft:coarse_dirt"))
                if not is_air(c, px, g + 1, pz) and get(c, px, g + 1, pz) in ("minecraft:short_grass", "minecraft:fern"):
                    put(c, px, g + 1, pz, AIR)


def claw_marks(c, x, y, z, plane, mark="minecraft:cracked_deepslate_tiles", length=4):
    """Três riscos diagonais paralelos numa parede (plane 'x' = parede ao longo de X)."""
    for i in range(3):
        for k in range(length):
            px, pz = (x + i * 2 + k, z) if plane == "x" else (x, z + i * 2 + k)
            py = y + length - 1 - k
            here = get(c, px, py, pz)
            if inb(c, px, py, pz) and (full_block(here) or here in EXTRA_SOLID):
                put(c, px, py, pz, mark)


def efence(c, x1, z1, x2, z2, g, h=4, breach=None, rng=None, post_every=4):
    """Cerca elétrica reta: sapata de pedra, postes de aço com lâmpada de alerta e barras de aço.
    breach=(a, b): trecho rompido (barras arrancadas, algumas tortas para fora, poste tombado)."""
    rng = rng or random.Random(x1 * 7 + z1)
    along_x = z1 == z2
    n = (x2 - x1) if along_x else (z2 - z1)
    for k in range(n + 1):
        x, z = (x1 + k, z1) if along_x else (x1, z1 + k)
        u = x if along_x else z
        broken = breach is not None and breach[0] <= u <= breach[1]
        post = k % post_every == 0 or k == n
        put(c, x, g + 1, z, RSTONE_SLAB if broken and rng.random() < 0.5 else RSTONE)
        if broken:
            if rng.random() < 0.35:
                put(c, x, g + 1, z, slab(RSTONE_SLAB))
            continue
        if post:
            fill(c, x, g + 2, z, x, g + h + 1, z, STEEL_BLOCK)
            put(c, x, g + h + 2, z, WARN_LAMP)
        else:
            fill(c, x, g + 2, z, x, g + h + 1, z, S(STEEL_BARS))
            put(c, x, g + h + 1, z, S("minecraft:chain", axis="x" if along_x else "z", waterlogged=False))
    if breach:
        a, b = breach
        ox, oz = (0, 1) if along_x else (1, 0)
        for u in (a - 1, b + 1):
            x, z = (u, z1) if along_x else (x1, u)
            for dy in range(2, h + 1):
                if rng.random() < 0.6:
                    put(c, x + ox * (1 if dy % 2 else 0), g + dy, z + oz * (1 if dy % 2 else 0), S(STEEL_BARS))
        # poste tombado e cabos soltos no chão do lado de fora
        mid = (a + b) // 2
        for k in range(3):
            x, z = (mid - 1 + k, z1 + 2 * oz) if along_x else (x1 + 2 * ox, mid - 1 + k)
            put(c, x, g + 1, z, S("minecraft:chain", axis="x" if along_x else "z", waterlogged=False))
        x, z = (mid, z1 - 2 * oz) if along_x else (x1 - 2 * ox, mid)
        put(c, x, g + 1, z, STEEL_BLOCK)
        put(c, x + (1 if along_x else 0), g + 1, z + (0 if along_x else 1), STEEL_BLOCK)
        put(c, x - (1 if along_x else 0), g + 1, z - (0 if along_x else 1), slab(STEEL_SLAB))


def nest(c, cx, cz, g, rng, r=3):
    """Ninho de galhos e capim com cascas de ovo (velas brancas apagadas) no centro."""
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = math.hypot(dx, dz)
            x, z = cx + dx, cz + dz
            if not inb(c, x, g, z):
                continue
            if d <= r - 1.2:
                put(c, x, g, z, "minecraft:coarse_dirt" if rng.random() < 0.6 else "minecraft:podzol")
                put(c, x, g + 1, z, AIR)
                if rng.random() < 0.35:
                    put(c, x, g + 1, z, S("minecraft:white_candle", candles=str(rng.randint(1, 3)), lit=False,
                                          waterlogged=False))
                elif rng.random() < 0.15:
                    put(c, x, g + 1, z, "minecraft:white_carpet")
            elif d <= r + 0.3:
                put(c, x, g + 1, z, rng.choice([S("minecraft:hay_block", axis="y"), S(JR + "paleo_bale_fern", axis="y"),
                                                 "minecraft:mangrove_roots", S("minecraft:hay_block", axis="x")]))
                if rng.random() < 0.3:
                    put(c, x, g + 2, z, "minecraft:moss_carpet")


def barricade(c, x1, z1, x2, z2, g, rng, gap=None):
    """Barricada de evacuação: barreiras laranja e brancas, sacos, cavalos de frisa e caixotes."""
    along_x = z1 == z2
    n = (x2 - x1) if along_x else (z2 - z1)
    for k in range(n + 1):
        x, z = (x1 + k, z1) if along_x else (x1, z1 + k)
        u = x if along_x else z
        if gap and gap[0] <= u <= gap[1]:
            continue
        roll = rng.random()
        if roll < 0.35:
            put(c, x, g + 1, z, "minecraft:orange_concrete" if k % 2 else "minecraft:white_concrete")
            put(c, x, g + 2, z, slab("minecraft:smooth_stone_slab"))
        elif roll < 0.6:
            put(c, x, g + 1, z, S("supplementaries:sack", open=False))
            if rng.random() < 0.6:
                put(c, x, g + 2, z, S("supplementaries:sack", open=False))
        elif roll < 0.8:
            put(c, x, g + 1, z, S("mcwfences:iron_cheval_de_frise", north=False, south=False, east=False, west=False))
        else:
            crate_stack(c, x, g + 1, z, rng, 2)


def puddles(c, x1, z1, x2, z2, g, rng, p=0.12, block="minecraft:water"):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if rng.random() < p and is_air(c, x, g + 1, z) and (x, g + 1, z) not in protected(c):
                if all(not is_air(c, x + dx, g, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    put(c, x, g, z, block)


def road_surface(c, x1, z1, x2, z2, g, rng, curb=True, axis="z"):
    """Estrada de saibro compactado da reserva, com sulcos de pneu e meio-fio de gesso."""
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = (x in (x1, x2)) if axis == "z" else (z in (z1, z2))
            if curb and edge:
                put(c, x, g, z, GPATH)
                continue
            r = rng.random()
            put(c, x, g, z, "minecraft:packed_mud" if r < 0.7 else "minecraft:coarse_dirt" if r < 0.85 else
                "minecraft:gravel" if r < 0.93 else "minecraft:mud_bricks")
            fill(c, x, g + 1, z, x, g + 3, z, AIR)


def lay_path(c, x1, z1, x2, z2, g, block=GPATH):
    fill(c, x1, g, z1, x2, g, z2, block)
    fill(c, x1, g + 1, z1, x2, g + 2, z2, AIR)


def picket(c, x1, z1, x2, z2, g, wood="jungle", gaps=()):
    along_x = z1 == z2
    n = (x2 - x1) if along_x else (z2 - z1)
    for k in range(n + 1):
        x, z = (x1 + k, z1) if along_x else (x1, z1 + k)
        if (x, z) in gaps:
            continue
        if k % 4 == 0:
            put(c, x, g + 1, z, S(TIMBER, axis="y"))
            put(c, x, g + 2, z, S(f"mcwfences:{wood}_wired_fence", north=False, south=False, east=False, west=False))
        else:
            put(c, x, g + 1, z, S(f"mcwfences:{wood}_wired_fence", north=False, south=False, east=False, west=False))


def jig(c, x, y, z, front, name, target="minecraft:empty", pool="minecraft:empty"):
    place_jigsaw(c, x, y, z, f"{front}_up", name, target, pool)
    protect(c, (x, y, z), (x, y + 1, z))


def rooms_floor(c, b, i, kinds, core=frozenset(), loot_rooms=None, axis="x", room_len=5, cw=2, abandoned=0.6):
    y = b.fy(i) + 1
    rooms, corr = plan_corridor(c, b.wx1 + 1, b.wz1 + 1, b.wx2 - 1, b.wz2 - 1, y, b.fh - 1, axis, cw, room_len,
                                b.style.interior, b.style.door, b.rng, kinds, skip=core, light=b.style.light,
                                wood=b.style.furniture_wood, color=b.style.rug, abandoned=abandoned,
                                loot_rooms=loot_rooms)
    corridor_dressing(c, corr, y, b.fh - 1, b.rng, b.style.light)
    return rooms, corr


def monitor_wall(c, x1, x2, z, y, facing, rng, h=3):
    """Parede de monitores da sala de controle (TVs e computadores apagados sobre bancada de circuitos)."""
    for x in range(x1, x2 + 1):
        put(c, x, y, z, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:wireframe")
        for dy in range(1, h):
            put(c, x, y + dy, z, S("refurbished_furniture:television", facing=facing, powered=rng.random() < 0.1)
                if (x + dy) % 3 else S("refurbished_furniture:computer", facing=facing, powered=False))
        put(c, x, y + h, z, "factory_blocks:bwireframe")


def console_row(c, x1, x2, z, y, facing, rng, wood="jungle"):
    """Fileira de consoles de operador com cadeiras; algumas cadeiras derrubadas na fuga."""
    back = OPP[facing]
    for x in range(x1, x2 + 1):
        put(c, x, y, z, S(f"mcwfurnitures:{wood}_modern_desk", facing="north", connection="single"))
        put(c, x, y + 1, z, S("refurbished_furniture:computer", facing=back, powered=False) if x % 2 else
            rng.choice([S("cluttered:book_open", facing=back, waterlogged=False), "minecraft:white_carpet",
                        S("refurbished_furniture:computer", facing=back, powered=False)]))
        bx, bz = x + VEC[back][0], z + VEC[back][1]
        if x % 2 and rng.random() < 0.8:
            put(c, bx, y, bz, S(f"refurbished_furniture:{wood}_chair", facing=rng.choice([facing, facing, CW[facing], back]),
                                tucked=False))


def wall_map(c, x, y, z1, z2, rng, plane="z", h=4):
    """Mapa da ilha em mosaico numa parede: mar azul, ilha verde, setores laranja, cerca vermelha."""
    w = z2 - z1 + 1
    for k in range(w):
        for dy in range(h):
            u = (k + 0.5) / w * 2 - 1
            v = (dy + 0.5) / h * 2 - 1
            d = (u / 0.85) ** 2 + (v / 0.8) ** 2
            st = "minecraft:blue_terracotta" if d > 1 else "minecraft:green_terracotta" if d > 0.55 else \
                "minecraft:lime_terracotta"
            if d <= 1 and rng.random() < 0.12:
                st = ORANGE
            if 0.5 < d < 0.62:
                st = "minecraft:red_terracotta"
            pos = (x, y + dy, z1 + k) if plane == "z" else (z1 + k, y + dy, x)
            put(c, *pos, st)


def loot_at(c, x, y, z, table, facing="north", barrel=False):
    loot(c, x, y, z, table, facing=facing, barrel=barrel)


def stair_run(c, x, y, z, direction, n, block, width=1, support=None):
    """Escada externa reta de n degraus subindo em `direction` (pés começam em y)."""
    dx, dz = VEC[direction]
    rdx, rdz = VEC[CW[direction]]
    for k in range(n):
        for w in range(width):
            px, pz = x + dx * k + rdx * w, z + dz * k + rdz * w
            put(c, px, y + k, pz, stair(block, direction))
            for yy in range(y + k + 1, y + k + 4):
                if is_air(c, px, yy, pz) or get(c, px, yy, pz) != AIR:
                    if (px, yy, pz) not in protected(c):
                        put(c, px, yy, pz, AIR)
            if support:
                fill(c, px, y, pz, px, y + k - 1, pz, support)
            protect(c, (px, y + k, pz), (px, y + k + 1, pz), (px, y + k + 2, pz))


def deck(c, x1, z1, x2, z2, y, block=PLANK, rail="minecraft:jungle_fence", posts=True, gaps=(), post_block=TIMBER, g=None):
    """Plataforma elevada de madeira com guarda-corpo e pilares até o chão."""
    fill(c, x1, y, z1, x2, y, z2, block)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            if edge and (x, z) not in gaps and rail:
                put(c, x, y + 1, z, S(rail))
    if posts and g is not None:
        for x in range(x1, x2 + 1, 4):
            for z in (z1, z2):
                fill(c, x, g + 1, z, x, y - 1, z, S(post_block, axis="y"))
        for z in range(z1, z2 + 1, 4):
            for x in (x1, x2):
                fill(c, x, g + 1, z, x, y - 1, z, S(post_block, axis="y"))
        for x, z in ((x1, z1), (x1, z2), (x2, z1), (x2, z2)):
            fill(c, x, g + 1, z, x, y - 1, z, S(post_block, axis="y"))


# =============================================================================
# 1. COMPLEXO INSULAR GÊNESE (jigsaw)
#   hub (47x47) → estradas (15x20) → entroncamentos (15x33) → alas (33x32) e terminais (31x21)
#   Encaixes na camada g+1, frente para fora. Todas as peças usam g = 2 (o bunker usa g próprio).
# =============================================================================

HUB_OUT = "ascension:genesis_hub_out"
ROAD_IN = "ascension:genesis_road_in"
ROAD_OUT = "ascension:genesis_road_out"
JUNC_IN = "ascension:genesis_junction_in"
WING_SOCKET = "ascension:genesis_wing_socket"
WING_IN = "ascension:genesis_wing_in"
TERM_SOCKET = "ascension:genesis_term_socket"
TERM_IN = "ascension:genesis_term_in"
GJ = 2  # chão das peças do jigsaw


def build_genesis_ops_hub() -> StructureCanvas:
    """Centro de operações (47x26x47). Quatro quadras em volta de uma praça com o totem da amonite:
    sede de controle e segurança (NO), refeitório e alojamentos (NE), garagem dos jipes (SO) e casa de força (SE).

    História: a ordem de evacuação saiu da sala de controle; a barricada da estrada norte ficou pela metade,
    um jipe capotou na praça e uma trilha de pegadas enormes cruza o pátio, passando pelas marcas de garra
    na parede leste da sede. As luzes vermelhas de emergência ainda estão acesas."""
    rng = random.Random(1204011)
    g = GJ
    c = canvas(47, 27, 47, g)
    mottle(c, g, rng)
    # --- vias internas e praça
    road_surface(c, 21, 0, 25, 46, g, rng, curb=False, axis="z")
    road_surface(c, 0, 21, 46, 25, g, rng, curb=False, axis="x")
    for k in range(47):
        for u in (20, 26):
            put(c, u, g, k, GPATH)
            put(c, k, g, u, GPATH)
    for x in range(14, 33):
        for z in range(14, 33):
            d = math.hypot(x - 23, z - 23)
            if d <= 8.5:
                put(c, x, g, z, "mcwpaths:stone_flagstone" if d > 3 else RTILES)
                fill(c, x, g + 1, z, x, g + 3, z, AIR)
            elif d <= 9.3:
                put(c, x, g, z, GPATH)
    # totem da amonite: pilar com o emblema nas duas faces e mastro com a bandeira da reserva
    fill(c, 19, g + 1, 21, 27, g + 1, 25, RSTONE)
    fill(c, 20, g + 2, 23, 26, g + 8, 23, RTILES)
    emblem(c, 20, g + 2, 22, "x")
    emblem(c, 20, g + 2, 24, "x", flip=True)
    fill(c, 23, g + 9, 23, 23, g + 14, 23, S("minecraft:iron_bars"))
    put(c, 24, g + 14, 23, S("supplementaries:flag_cyan"))
    put(c, 24, g + 13, 23, S("supplementaries:flag_orange"))
    for (x, z) in ((17, 17), (29, 17), (17, 29), (29, 29)):
        street_lamp(c, x, g, z, lit=False)
    for (x, z, f) in ((18, 23, "east"), (28, 23, "west")):
        bench(c, x, g + 1, z - 1, f, 3, "jungle")

    # --- NO: sede de operações (controle no 2º andar, segurança e armaria no térreo)
    hq = Building(c, 2, 2, 18, 18, g, 2, 5, OPS, rng)
    hq.shell()
    hq.windows(sides=("south", "east"), floors=[0], pattern="pairs")
    hq.windows(sides=("north", "west"), floors=[0], pattern="pairs")
    hq.curtain_wall("south", 4, 16, floors=[1])
    hq.curtain_wall("east", 4, 16, floors=[1])
    hq.entrance("east", 10, 2)
    hq.entrance("south", 13, 1, canopy=False)
    core = hq.stair_core(4, 15, "x")
    rooms, _ = rooms_floor(c, hq, 0, ["office", "storage", "locker", "bathroom"], core, axis="x")
    sec = rooms[0] if rooms else None
    if sec:
        place_room_loot(sec, "p12_genesis_armory", barrel=True)
    # sala de controle (andar 1)
    y1 = hq.fy(1) + 1
    monitor_wall(c, 4, 16, 4, y1, "south", rng, h=3)
    console_row(c, 5, 15, 7, y1, "north", rng)
    console_row(c, 6, 14, 10, y1, "north", rng)
    wall_map(c, 3, y1, 5, 13, rng, plane="z", h=3)
    fill(c, 11, y1, 14, 16, y1 + 3, 14, GPANEL)
    door(c, 13, y1, 14, "mcwdoors:metal_reinforced_door", "south")
    srv = Room(c, 11, 15, 16, 16, y1, 4, doors=[(13, 14)], kind="server", rng=random.Random(5), wood="jungle")
    furnish(srv, OPS.light)
    loot_at(c, 16, y1, 13, "p12_genesis_ops", facing="west")
    for (x, z) in ((7, 12), (12, 12), (9, 5), (14, 5)):
        put(c, x, y1 + 3, z, RED_LAMP)
    put(c, 4, y1, 12, S("minecraft:lever", face="floor", facing="east", powered=True))
    for _ in range(8):
        x, z = rng.randint(5, 15), rng.randint(6, 12)
        if is_air(c, x, y1, z):
            put(c, x, y1, z, "minecraft:white_carpet")
    hip_roof(c, 1, 1, 19, 19, hq.top, roof="minecraft:polished_deepslate_stairs", cap="minecraft:polished_deepslate_slab", max_k=3,
             top=RSTONE)
    hvac(c, 7, hq.top + 4, 7, 3, 2, rng)
    fill(c, 14, hq.top + 4, 6, 14, hq.top + 9, 6, S("minecraft:iron_bars"))
    put(c, 14, hq.top + 10, 6, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    claw_marks(c, 18, g + 2, 4, "z")
    sign_board(c, 19, g + 3, 7, "east", "cyan")

    # --- NE: refeitório (térreo) e alojamentos (andar 1)
    mess = Building(c, 28, 2, 44, 18, g, 2, 5, PAVILION, rng)
    mess.shell()
    mess.windows(pattern="pairs")
    mess.entrance("west", 10, 2)
    mess.entrance("south", 36, 1, canopy=False)
    core2 = mess.stair_core(35, 4, "x")
    rooms_floor(c, mess, 0, ["cafe", "kitchen", "storage", "bathroom"], core2, loot_rooms=["p12_genesis_canteen"])
    rooms_floor(c, mess, 1, ["dorm", "bathroom", "dorm", "locker", "dorm"], core2, loot_rooms=["p12_genesis_ops"])
    hip_roof(c, 27, 1, 45, 19, mess.top)
    for z in range(4, 17, 4):
        put(c, 27, g + 4, z, S("supplementaries:awning_green", facing="west", bottom=False, slanted=True))

    # --- SO: garagem dos jipes com oficina
    gar = Building(c, 2, 28, 18, 44, g, 1, 7, SHED, rng)
    gar.shell()
    gar.windows(sides=("west", "south", "north"), pattern="pairs")
    for z0, state in ((30, "open"), (35, "closed"), (40, "torn")):
        for z in range(z0, z0 + 3):
            fill(c, 17, g + 1, z, 18, g + 3, z, AIR)
            put(c, 17, g + 4, z, ORANGE)
            if state == "closed":
                put(c, 17, g + 1, z, S("mcwdoors:garage_gray_door", facing="east", open=False, part="middle"))
                put(c, 17, g + 2, z, S("mcwdoors:garage_gray_door", facing="east", open=False, part="top"))
                put(c, 17, g + 3, z, STEEL)
            elif state == "open":
                put(c, 17, g + 3, z, S("mcwdoors:garage_gray_door", facing="east", open=True, part="top"))
            else:
                put(c, 19, g + 1, z, slab(STEEL_SLAB))
            protect(c, (16, g + 1, z), (16, g + 2, z), (17, g + 1, z), (17, g + 2, z))
    jeep(c, 9, g, 31, "east", rng)
    jeep(c, 10, g, 41, "east", rng, color="orange", stripe="cyan")
    fill(c, 7, g + 1, 35, 11, g + 1, 37, "minecraft:iron_block")
    jeep(c, 9, g + 1, 36, "east", rng)
    gr = Room(c, 4, 30, 5, 42, g + 1, 6, kind="garage", rng=random.Random(9), wood="spruce")
    furnish(gr, SHED.light)
    loot_at(c, 4, g + 1, 33, "p12_genesis_workshop", facing="east", barrel=True)
    for z in range(30, 43, 3):
        put(c, 6, g + 1, z, "minecraft:black_carpet")
    gable_low(c, 1, 27, 19, 45, gar.top + 1, axis="z", ends=(29, 43), end_block=STEEL)

    # --- SE: casa de força, tanques de diesel e pátio de transformadores
    pw = Building(c, 33, 29, 45, 41, g, 1, 7, SHED, rng)
    pw.shell()
    pw.windows(sides=("north", "east"), pattern="pairs")
    pw.entrance("west", 35, 2, door_block="mcwdoors:metal_warning_door")
    gen = Room(c, pw.wx1 + 1, pw.wz1 + 1, pw.wx2 - 1, pw.wz2 - 1, g + 1, 6, doors=[(pw.wx1, 35), (pw.wx1, 34)],
               kind="generator", rng=random.Random(13), wood="spruce")
    furnish(gen, SHED.light)
    loot_at(c, 43, g + 1, 39, "p12_genesis_workshop", facing="west")
    gable_low(c, 32, 28, 46, 42, pw.top + 1, axis="x", ends=(34, 44), end_block=STEEL)
    tank(c, 30, g + 1, g + 6, 43, 2, "immersiveengineering:sheetmetal_steel", band="immersiveengineering:sheetmetal_colored_orange")
    tank(c, 37, g + 1, g + 5, 44, 2, "immersiveengineering:sheetmetal_steel", band="immersiveengineering:sheetmetal_colored_orange")
    pipe_run(c, 32, g + 2, 43, 34, 43)
    pipe_run(c, 34, g + 2, 42, 34, 42)
    # pátio de transformadores, cerca rompida
    for x in range(28, 33):
        for z in (29, 37):
            put(c, x, g + 1, z, S("mcwfences:mesh_metal_fence", fencepart="bottom", north=False, south=False, east=False, west=False))
    for z in range(29, 38):
        if z not in (33, 34):
            put(c, 28, g + 1, z, S("mcwfences:mesh_metal_fence", fencepart="bottom", north=False, south=False, east=False, west=False))
    for (x, z) in ((30, 31), (30, 35)):
        fill(c, x, g + 1, z, x + 1, g + 2, z, "factory_blocks:metalbox")
        put(c, x, g + 3, z, "factory_blocks:insulation")
    placard(c, 27, g + 2, 31, "west", "yellow")
    # cabos aéreos até a sede
    for x in (19, 27, 31):
        fill(c, x, g + 1, 27, x, g + 6, 27, S(TIMBER, axis="y"))
    fill(c, 20, g + 6, 27, 30, g + 6, 27, S("minecraft:chain", axis="x", waterlogged=False))
    put(c, 27, g + 6, 27, S(TIMBER, axis="y"))

    # --- cerca de perímetro do pátio e paisagismo
    for k in range(47):
        if not 19 <= k <= 27:
            for (x, z) in ((k, 0), (k, 46), (0, k), (46, k)):
                put(c, x, g + 1, z, S("mcwfences:jungle_wired_fence", north=False, south=False, east=False, west=False))
            if k % 6 == 0:
                for (x, z) in ((k, 0), (k, 46), (0, k), (46, k)):
                    put(c, x, g + 1, z, S(TIMBER, axis="y"))
    flora(c, 0, 0, 46, 46, g, rng, 0.22)
    trees(c, g, rng, [(15, 21), (31, 21), (21, 15), (27, 31), (31, 26), (15, 26)])

    # --- história: barricada inacabada, jipe capotado, pegadas atravessando o pátio
    barricade(c, 20, 4, 26, 4, g, rng, gap=(22, 24))
    jeep(c, 30, g, 25, "north", rng, overturned=True)
    footprints(c, 40, 22, g, "west", 7, rng)
    puddles(c, 21, 26, 25, 45, g, rng, 0.06)

    jig(c, 23, g + 1, 0, "north", HUB_OUT, ROAD_IN, "ascension:genesis_roads")
    jig(c, 23, g + 1, 46, "south", HUB_OUT, ROAD_IN, "ascension:genesis_roads")
    jig(c, 0, g + 1, 23, "west", HUB_OUT, ROAD_IN, "ascension:genesis_roads")
    jig(c, 46, g + 1, 23, "east", HUB_OUT, ROAD_IN, "ascension:genesis_roads")
    weather(c, rng, 0.45, climate="tropical")
    return done(c)



def _road_base(c, g, rng, z1=0, z2=None):
    z2 = c.sz - 1 if z2 is None else z2
    road_surface(c, 4, z1, 10, z2, g, rng, axis="z")
    mottle(c, g, rng, 0, z1, 3, z2, 0.2)
    mottle(c, g, rng, 11, z1, c.sx - 1, z2, 0.2)
    # mata invadindo as bordas da pista
    for z in range(z1, z2 + 1):
        for x in (5, 9):
            if rng.random() < 0.18:
                put(c, x, g, z, rng.choice(["minecraft:grass_block", "minecraft:moss_block"]))


def build_genesis_road_fenced() -> StructureCanvas:
    """Estrada de serviço cercada (15x12x20): cerca de arame com postes de araucária, tochas tiki,
    placa de setor e uma palmeira caída sobre o acostamento. Faixas de lama mostram a fuga dos jipes."""
    rng = random.Random(1204012)
    g = GJ
    c = canvas(15, 12, 20, g)
    _road_base(c, g, rng)
    picket(c, 1, 0, 1, 19, g)
    picket(c, 13, 0, 13, 19, g, gaps={(13, 9), (13, 10)})
    for z in (3, 11, 18):
        tiki(c, 3, g, z, lit=False)
        tiki(c, 11, g, z + 3 if z + 3 < 20 else z, lit=False)
    signboard(c, 12, g, 7, "west", 3, ("orange", "cyan", "white"))
    # palmeira caída
    fill(c, 0, g + 1, 14, 3, g + 1, 14, S("minecraft:jungle_log", axis="x"))
    shrub(c, 4, g + 1, 14, rng, "regions_unexplored:palm_leaves", 1)
    for z in range(2, 19, 4):
        put(c, 6 + (z // 4) % 2 * 2, g, z, "minecraft:mud")
    flora(c, 0, 0, 14, 19, g, rng, 0.3)
    trees(c, g, rng, [(2, 6), (12, 15)])
    jig(c, 7, g + 1, 0, "north", ROAD_IN)
    jig(c, 7, g + 1, 19, "south", ROAD_OUT, JUNC_IN, "ascension:genesis_junctions")
    weather(c, rng, 0.5, climate="tropical")
    return done(c)


def build_genesis_road_breach() -> StructureCanvas:
    """Trecho da cerca elétrica rompida (15x12x20). A cerca leste foi arrancada; barras tortas,
    poste tombado e pegadas enormes atravessam a pista. Um jipe capotou no acostamento oeste e a placa
    de alerta ficou riscada de garras."""
    rng = random.Random(1204013)
    g = GJ
    c = canvas(15, 12, 20, g)
    _road_base(c, g, rng)
    efence(c, 13, 0, 13, 19, g, 4, breach=(8, 12), rng=rng)
    picket(c, 1, 0, 1, 19, g, gaps={(1, 4), (1, 5)})
    footprints(c, 14, 10, g, "west", 3, rng)
    jeep(c, 2, g, 8, "south", rng, overturned=True)
    put(c, 12, g + 1, 4, S(TIMBER, axis="y"))
    put(c, 12, g + 2, 4, STEEL)
    placard(c, 11, g + 2, 4, "west", "yellow")
    claw_marks(c, 12, g + 1, 3, "z", length=3)
    for z in range(9, 13):
        put(c, 8, g + 1, z, slab("minecraft:cobblestone_slab"))
    for _ in range(5):
        put(c, rng.randint(5, 9), g + 1, rng.randint(6, 14), "minecraft:moss_carpet")
    flora(c, 0, 0, 14, 19, g, rng, 0.3)
    trees(c, g, rng, [(3, 16), (3, 1)])
    jig(c, 7, g + 1, 0, "north", ROAD_IN)
    jig(c, 7, g + 1, 19, "south", ROAD_OUT, JUNC_IN, "ascension:genesis_junctions")
    weather(c, rng, 0.5, climate="tropical")
    return done(c)


def build_genesis_road_culvert() -> StructureCanvas:
    """Bueiro sobre o córrego (15x12x20). A água corre sob a pista por uma galeria de concreto;
    a enchente lavou a borda leste da estrada e deixou poças e juncos. Guarda-corpos de barras de aço."""
    rng = random.Random(1204014)
    g = GJ
    c = canvas(15, 12, 20, g)
    _road_base(c, g, rng)
    # córrego leste-oeste
    for x in range(15):
        for z in range(8, 12):
            under = 4 <= x <= 10
            put(c, x, 0, z, "minecraft:gravel")
            put(c, x, 1, z, "minecraft:water")
            if not under:
                put(c, x, g, z, "minecraft:water")
                if rng.random() < 0.12:
                    put(c, x, g + 1, z, "minecraft:lily_pad")
        for z in (7, 12):
            if not 4 <= x <= 10:
                put(c, x, g, z, rng.choice(["minecraft:mud", "minecraft:mud", "minecraft:coarse_dirt"]))
                if rng.random() < 0.4:
                    plant(c, x, g + 1, z, "minecraft:sugar_cane", soil_only=False)
    for x in (4, 10):
        for z in range(7, 13):
            put(c, x, g, z, RSTONE)
            put(c, x, g + 1, z, RSTONE if z in (7, 12) else S(STEEL_BARS))
        put(c, x, 1, 7, RSTONE)
        put(c, x, 1, 12, RSTONE)
    fill(c, 5, g, 8, 9, g, 11, RTILES)
    # erosão: borda leste lavada
    for (x, z) in ((9, 8), (9, 9), (9, 10), (8, 9)):
        put(c, x, g, z, "minecraft:water")
    put(c, 10, g + 1, 9, AIR)
    put(c, 10, g + 1, 10, AIR)
    puddles(c, 5, 2, 9, 17, g, rng, 0.15)
    for z in (2, 16):
        signboard(c, 12, g, z, "west", 2, ("yellow", "orange"))
    flora(c, 0, 0, 14, 19, g, rng, 0.3)
    trees(c, g, rng, [(2, 3), (12, 17), (1, 15)])
    jig(c, 7, g + 1, 0, "north", ROAD_IN)
    jig(c, 7, g + 1, 19, "south", ROAD_OUT, JUNC_IN, "ascension:genesis_junctions")
    weather(c, rng, 0.5, climate="tropical")
    protect_water(c)
    return done(c)


def _junction_base(c, g, rng):
    _road_base(c, g, rng)
    for side_x in ((0, 3), (11, 14)):
        for x in range(side_x[0], side_x[1] + 1):
            for z in range(13, 20):
                put(c, x, g, z, GPATH if z in (13, 19) else "minecraft:packed_mud")
    for x in (4, 10):
        for z in range(14, 19):
            put(c, x, g, z, "minecraft:packed_mud")
    jig(c, 7, g + 1, 0, "north", JUNC_IN)
    jig(c, 0, g + 1, 16, "west", WING_SOCKET, WING_IN, "ascension:genesis_wings")
    jig(c, 14, g + 1, 16, "east", WING_SOCKET, WING_IN, "ascension:genesis_wings")
    jig(c, 7, g + 1, 32, "south", TERM_SOCKET, TERM_IN, "ascension:genesis_terminators")


def build_genesis_junction_a() -> StructureCanvas:
    """Entroncamento com ponto de ônibus de sapê (15x14x33): acessos laterais às alas, placa
    direcional, postes e quiosque de mapas. A lixeira tombada e as mochilas largadas no banco mostram
    a pressa do último grupo de visitantes."""
    rng = random.Random(1204015)
    g = GJ
    c = canvas(15, 14, 33, g)
    _junction_base(c, g, rng)
    # abrigo do ônibus
    fill(c, 11, g, 3, 13, g, 9, GPATH)
    for (x, z) in ((11, 3), (13, 3), (11, 9), (13, 9)):
        fill(c, x, g + 1, z, x, g + 3, z, S(TIMBER, axis="y"))
    for z in range(4, 9):
        put(c, 13, g + 1, z, stair("minecraft:jungle_stairs", "west"))
    put(c, 12, g + 1, 5, S("supplementaries:sack", open=True))
    put(c, 12, g + 1, 7, S(JR + "trash_can", facing="west"))
    hip_roof(c, 10, 2, 14, 10, g + 4)
    # placa direcional e quiosque
    signboard(c, 12, g, 22, "west", 3, ("cyan", "orange", "lime"))
    signboard(c, 2, g, 24, "east", 3, ("orange", "cyan", "white"))
    fill(c, 1, g + 1, 5, 2, g + 1, 6, PLANK)
    put(c, 1, g + 2, 5, S("supplementaries:notice_board", facing="east", has_book=False))
    put(c, 2, g + 2, 6, AIR)
    loot_at(c, 2, g + 1, 8, "p12_genesis_visitor", facing="east")
    for z in (11, 21, 29):
        street_lamp(c, 3, g, z, lit=False)
        street_lamp(c, 11, g, z, lit=False)
    for z in range(23, 32, 3):
        put(c, 7, g, z, "minecraft:mud")
    flora(c, 0, 0, 14, 32, g, rng, 0.3)
    trees(c, g, rng, [(1, 1), (13, 30), (1, 29), (13, 25)])
    weather(c, rng, 0.5, climate="tropical")
    return done(c)


def build_genesis_junction_b() -> StructureCanvas:
    """Posto de controle de segurança (15x14x33): guarita de aço, cancela listrada e barricada de
    evacuação que alguém atravessou de jipe. Caixas de dardos tranquilizantes ficaram na guarita."""
    rng = random.Random(1204016)
    g = GJ
    c = canvas(15, 14, 33, g)
    _junction_base(c, g, rng)
    hut = Building(c, 10, 2, 14, 8, g, 1, 4, SHED, rng, relief=False)
    hut.shell()
    hut.windows(sides=("west", "south"), h=1)
    door(c, 12, g + 1, 8, SHED.door, "north")
    protect(c, (12, g + 1, 9), (12, g + 2, 9))
    put(c, 11, g + 1, 4, S("mcwfurnitures:jungle_modern_desk", facing="north", connection="single"))
    put(c, 11, g + 2, 4, S("cluttered:traditional_radio", facing="east", has_record=False))
    put(c, 12, g + 1, 4, S("refurbished_furniture:jungle_chair", facing="west", tucked=False))
    loot_at(c, 13, g + 1, 4, "p12_genesis_armory", facing="west")
    put(c, 12, g + 3, 5, RED_LAMP)
    fill(c, 10, g + 5, 2, 14, g + 5, 8, slab(STEEL_SLAB))
    # cancela (aberta, apontando para o céu)
    put(c, 10, g + 1, 10, STEEL_BLOCK)
    for k in range(4):
        put(c, 10, g + 2 + k, 10, "minecraft:white_concrete" if k % 2 else "minecraft:red_concrete")
    # barricada na saída sul com brecha aberta por um veículo
    barricade(c, 4, 26, 10, 26, g, rng, gap=(6, 8))
    for x in (6, 7, 8):
        put(c, x, g + 1, 27, slab("minecraft:smooth_stone_slab"))
    jeep(c, 2, g, 29, "south", rng, color="orange", stripe="cyan")
    footprints(c, 0, 20, g, "east", 3, rng)
    claw_marks(c, 10, g + 1, 5, "z", length=3)
    for z in (11, 21, 30):
        street_lamp(c, 3, g, z, lit=False)
    flora(c, 0, 0, 14, 32, g, rng, 0.3)
    trees(c, g, rng, [(1, 3), (13, 30), (13, 23)])
    weather(c, rng, 0.5, climate="tropical")
    return done(c)


# ----------------------------------------------------------------------------- terminais

def build_genesis_term_gate() -> StructureCanvas:
    """Portão do perímetro (31x20x21): torres de treliça de araucária com chapéu de sapê e a viga
    com o emblema da amonite, cerca elétrica de perímetro rompida a leste. Uma folha do portão foi
    arrancada; a barricada de fora tem a brecha por onde os jipes fugiram, e pegadas seguem para a mata."""
    rng = random.Random(1204017)
    g = GJ
    c = canvas(31, 20, 21, g)
    mottle(c, g, rng)
    road_surface(c, 12, 0, 18, 20, g, rng, axis="z")
    # cerca de perímetro com torres
    efence(c, 0, 10, 9, 10, g, 5, rng=rng)
    efence(c, 21, 10, 30, 10, g, 5, breach=(24, 27), rng=rng)
    for tx in (8, 19):
        fill(c, tx, g, 8, tx + 3, g, 12, RSTONE)
        for (x, z) in ((tx, 8), (tx + 3, 8), (tx, 12), (tx + 3, 12)):
            fill(c, x, g + 1, z, x, g + 11, z, S(TIMBER, axis="y"))
        for y in range(g + 1, g + 12):
            for (x1, z1, x2, z2) in ((tx + 1, 8, tx + 2, 8), (tx + 1, 12, tx + 2, 12), (tx, 9, tx, 11), (tx + 3, 9, tx + 3, 11)):
                if y in (g + 1, g + 2, g + 4, g + 5, g + 7, g + 8, g + 10):
                    fill(c, x1, y, z1, x2, y, z2, STEEL)
                else:
                    fill(c, x1, y, z1, x2, y, z2, S("minecraft:jungle_fence"))
        fill(c, tx + 1, g + 1, 9, tx + 2, g + 10, 11, AIR)
        fill(c, tx, g + 11, 8, tx + 3, g + 11, 12, PLANK)
        hip_roof(c, tx - 1, 7, tx + 4, 13, g + 12)
        door(c, tx + 1 if tx == 19 else tx + 2, g + 1, 12, "mcwdoors:jungle_tropical_door", "south")
        put(c, tx + 1 if tx == 19 else tx + 2, g + 1, 13, AIR)
    # viga do portão com o emblema
    fill(c, 12, g + 9, 9, 18, g + 11, 11, PLANK)
    fill(c, 12, g + 12, 10, 18, g + 12, 10, slab(PLANK_SLAB))
    emblem(c, 12, g + 4, 9, "x", bg=None)
    emblem(c, 12, g + 4, 11, "x", flip=True)
    fill(c, 12, g + 4, 10, 18, g + 8, 10, PLANK)
    fill(c, 12, g + 1, 9, 18, g + 3, 11, AIR)
    # folhas do portão: uma aberta encostada, outra caída na estrada
    fill(c, 13, g + 1, 13, 13, g + 3, 16, S("minecraft:jungle_fence"))
    for z in range(13, 17):
        put(c, 13, g + 4, z, slab(STEEL_SLAB))
    for x in range(14, 18):
        for z in range(14, 17):
            put(c, x, g + 1, z, trapdoor("minecraft:jungle_trapdoor", "north"))
    # barricada externa e veículos
    barricade(c, 9, 17, 21, 17, g, rng, gap=(14, 16))
    jeep(c, 22, g, 16, "east", rng)
    footprints(c, 25, 4, g, "south", 3, rng)
    placard(c, 7, g + 3, 11, "south", "yellow")
    placard(c, 23, g + 3, 9, "north", "red")
    for (x, z) in ((10, 4), (20, 4)):
        street_lamp(c, x, g, z, lit=False)
    loot_at(c, 21, g + 1, 9, "p12_genesis_ops", facing="north")
    jig(c, 15, g + 1, 0, "north", TERM_IN)
    flora(c, 0, 0, 30, 20, g, rng, 0.3)
    trees(c, g, rng, [(3, 3), (27, 2), (4, 16), (28, 17), (2, 19)])
    weather(c, rng, 0.5, climate="tropical")
    return done(c)


def build_genesis_term_washout() -> StructureCanvas:
    """Estrada levada pela enxurrada (31x14x21): a pista termina num barranco com córrego, pedaços de
    asfalto inclinados e o tubo do bueiro exposto. Um jipe mergulhou de frente no barranco; a barreira de
    alerta ficou para trás, ainda com a lâmpada amarela."""
    rng = random.Random(1204018)
    g = 4
    c = canvas(31, 14, 21, g)
    mottle(c, g, rng)
    road_surface(c, 12, 0, 18, 9, g, rng, axis="z")
    road_surface(c, 12, 18, 18, 20, g, rng, axis="z")
    for x in range(31):
        w = 4 + int(1.5 * math.sin(x * 0.4))
        for z in range(13 - w // 2 - 1, 13 + w // 2 + 2):
            depth = 3 if abs(z - 13) <= w // 2 - 1 else 1
            for y in range(g - depth + 1, g + 1):
                put(c, x, y, z, AIR)
            put(c, x, g - depth, z, "minecraft:gravel" if depth == 3 else "minecraft:mud")
            if depth == 3:
                fill(c, x, g - 2, z, x, g - 1, z, "minecraft:water")
                if rng.random() < 0.07:
                    put(c, x, g, z, "minecraft:lily_pad")
            elif rng.random() < 0.3:
                plant(c, x, g - depth + 1, z, "minecraft:sugar_cane", soil_only=False)
    # blocos de pista inclinados e tubo exposto
    for (x, z, f) in ((13, 10, "south"), (15, 11, "north"), (17, 10, "south"), (14, 16, "north")):
        put(c, x, g - 1, z, stair("minecraft:mud_brick_stairs", f))
    for z in range(9, 18):
        put(c, 22, g - 2, z, S("factory_blocks:large_pipes"))
    put(c, 22, g - 1, 12, AIR)
    jeep(c, 8, g - 2, 12, "south", rng)
    barricade(c, 11, 7, 19, 7, g, rng, gap=(15, 15))
    put(c, 15, g + 1, 6, S(TIMBER, axis="y"))
    put(c, 15, g + 2, 6, WARN_LAMP)
    signboard(c, 20, g, 5, "north", 2, ("yellow", "red"))
    flora(c, 0, 0, 30, 20, g, rng, 0.35)
    trees(c, g, rng, [(4, 3), (26, 4), (5, 19), (25, 19)])
    jig(c, 15, g + 1, 0, "north", TERM_IN)
    weather(c, rng, 0.5, climate="tropical")
    protect_water(c)
    return done(c)


def build_genesis_term_overlook() -> StructureCanvas:
    """Mirante sobre o vale (31x18x21): retorno de jipes, afloramento de pedra com deque de araucária,
    abrigo de sapê, painéis de interpretação e luneta. As mochilas largadas no deque e o jipe capotado
    no retorno marcam a fuga do último passeio guiado."""
    rng = random.Random(1204019)
    g = GJ
    c = canvas(31, 18, 21, g)
    mottle(c, g, rng)
    road_surface(c, 12, 0, 18, 4, g, rng, axis="z")
    for x in range(31):
        for z in range(21):
            d = math.hypot(x - 15, z - 9)
            if d <= 7:
                put(c, x, g, z, "minecraft:packed_mud" if d > 3 else "minecraft:grass_block")
            elif d <= 7.8:
                put(c, x, g, z, GPATH)
    # afloramento rochoso ao sul
    for x in range(4, 27):
        for z in range(15, 21):
            h = int(3 + 1.5 * math.sin(x * 0.5) + (z - 15) * 0.4)
            fill(c, x, g + 1, z, x, g + h, z, rng.choice(["minecraft:andesite", "minecraft:tuff", "minecraft:stone",
                                                           "minecraft:mossy_cobblestone"]))
            if rng.random() < 0.35:
                put(c, x, g + h + 1, z, "minecraft:moss_carpet")
    dy = 5
    deck(c, 9, 14, 21, 20, g + dy, PLANK, gaps={(15, 14)}, g=g)
    stair_run(c, 15, g + 1, 9, "south", dy - 1, PLANK_STAIRS, width=1, support=PLANK)
    fill(c, 15, g + dy, 13, 15, g + dy, 14, PLANK)
    for (x, z) in ((11, 16), (19, 16), (11, 19), (19, 19)):
        fill(c, x, g + dy + 1, z, x, g + dy + 3, z, S(TIMBER, axis="y"))
    hip_roof(c, 10, 15, 20, 20, g + dy + 4)
    bench(c, 13, g + dy + 1, 19, "south", 5, "jungle")
    put(c, 20, g + dy + 1, 18, S("minecraft:jungle_fence"))
    put(c, 20, g + dy + 2, 18, S("minecraft:lightning_rod", facing="south", powered=False, waterlogged=False))
    put(c, 12, g + dy + 1, 16, S("supplementaries:sack", open=True))
    put(c, 17, g + dy + 1, 17, S("supplementaries:sack", open=False))
    loot_at(c, 10, g + dy + 1, 17, "p12_genesis_visitor", facing="east")
    signboard(c, 6, g, 12, "north", 3, ("cyan", "orange", "white"))
    signboard(c, 22, g, 12, "north", 3, ("orange", "lime", "cyan"))
    jeep(c, 9, g, 7, "north", rng, overturned=True)
    nest(c, 25, 5, g, rng, 3)
    for (x, z) in ((7, 3), (23, 3)):
        tiki(c, x, g, z)
    flora(c, 0, 0, 30, 14, g, rng, 0.3)
    trees(c, g, rng, [(2, 2), (28, 9), (2, 12), (28, 14)])
    jig(c, 15, g + 1, 0, "north", TERM_IN)
    weather(c, rng, 0.45, climate="tropical")
    return done(c)



# ----------------------------------------------------------------------------- alas (33 x 32, encaixe ao norte)

def _wing_drive(c, g, rng, z2=6):
    road_surface(c, 13, 0, 19, z2, g, rng, axis="z")
    jig(c, 16, g + 1, 0, "north", WING_IN)


def incubator_row(c, x1, x2, z, g, rng, hatched=False):
    """Fileira de chocadeiras cenográficas: gabinete escuro, bandeja com ovos, lâmpada de aquecimento."""
    for x in range(x1, x2 + 1, 2):
        put(c, x, g + 1, z, "factory_blocks:metalbox")
        if hatched:
            put(c, x, g + 2, z, S("minecraft:white_candle", candles=str(rng.randint(1, 4)), lit=False, waterlogged=False))
        else:
            put(c, x, g + 2, z, S("minecraft:turtle_egg", eggs=str(rng.randint(2, 4)), hatch="0"))
        put(c, x + 1, g + 1, z, "factory_blocks:circuit" if x % 4 else "factory_blocks:pgcircuit")
        put(c, x + 1, g + 2, z, GLASS)
        put(c, x, g + 5, z, S("minecraft:chain", axis="y", waterlogged=False))
        put(c, x, g + 4, z, HEAT_LAMP if not hatched or rng.random() < 0.3 else
            S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))


def build_genesis_wing_genetics() -> StructureCanvas:
    """Ala de genética (33x20x32): bloco de laboratórios limpos em dois andares e salão de incubação.
    História: a energia caiu durante a evacuação; a última fileira de chocadeiras eclodiu sozinha.
    Cascas ficaram nas bandejas e pegadas pequenas saem pela porta leste arrombada, riscada de garras."""
    rng = random.Random(1204021)
    g = GJ
    c = canvas(33, 20, 32, g)
    mottle(c, g, rng)
    _wing_drive(c, g, rng, 5)
    lab = Building(c, 3, 5, 29, 19, g, 2, 5, PARK_LAB, rng)
    lab.shell()
    lab.windows(sides=("north", "east", "west"), pattern="ribbon")
    lab.entrance("north", 16, 2)
    protect(c, (15, g + 1, 17), (15, g + 2, 17), (16, g + 1, 17), (16, g + 2, 17))
    core = lab.stair_core(5, 7, "x")
    rooms_floor(c, lab, 0, ["lab", "locker", "lab", "server", "storage"], core, loot_rooms=["p12_genesis_genetics"])
    rooms_floor(c, lab, 1, ["office", "lab", "archive", "bathroom", "lab"], core, loot_rooms=["p12_genesis_genetics"])
    lab.flat_roof()
    # salão de incubação
    hall = Building(c, 7, 20, 25, 30, g, 1, 7, PARK_LAB, rng)
    hall.shell()
    hall.windows(sides=("west", "south"), pattern="pairs")
    fill(c, 15, g + 1, 18, 16, g + 3, 21, AIR)
    fill(c, 15, g, 18, 16, g, 21, "minecraft:smooth_quartz")
    for z in (18, 21):
        double_door(c, 15, g + 1, z, "mcwdoors:metal_windowed_door", "south" if z == 18 else "north", 1, 0)
    for z in (19, 20):
        fill(c, 14, g + 1, z, 14, g + 3, z, "minecraft:white_concrete")
        fill(c, 17, g + 1, z, 17, g + 3, z, "minecraft:white_concrete")
        fill(c, 15, g + 4, z, 16, g + 4, z, "minecraft:white_concrete")
    incubator_row(c, 9, 21, 23, g, rng)
    incubator_row(c, 9, 21, 25, g, rng)
    incubator_row(c, 9, 21, 27, g, rng, hatched=True)
    put(c, 23, g + 1, 23, S("mcwfurnitures:birch_modern_desk", facing="east", connection="single"))
    put(c, 23, g + 2, 23, S("refurbished_furniture:computer", facing="west", powered=False))
    put(c, 23, g + 2, 25, S("supplementaries:notice_board", facing="west", has_book=False))
    loot_at(c, 23, g + 1, 27, "p12_genesis_genetics", facing="west")
    # porta leste arrombada
    fill(c, 24, g + 1, 26, 24, g + 2, 27, AIR)
    fill(c, 25, g + 1, 26, 25, g + 2, 27, AIR)
    claw_marks(c, 24, g + 2, 23, "z", length=3)
    for (x, z) in ((20, 28), (22, 27), (24, 26), (26, 27), (28, 28)):
        put(c, x, g + 1 if x < 24 else g, z, "minecraft:white_carpet" if x < 24 else "minecraft:mud")
    hall.flat_roof(skylight=(10, 23, 22, 23))
    fill(c, 10, hall.top, 27, 22, hall.top, 27, "minecraft:glass")
    ring(c, hall.wx1, hall.top + 1, hall.wz1, hall.wx2, hall.wz2, TEAL)
    # exterior: estacionamento, placa, canteiros
    fill(c, 21, g, 1, 30, g, 4, GPATH)
    jeep(c, 24, g, 2, "west", rng)
    signboard(c, 9, g, 3, "north", 4, ("cyan", "white", "cyan", "white"))
    for x in (4, 28):
        street_lamp(c, x, g, 3, lit=False)
    footprints(c, 30, 28, g, "north", 3, rng, big=False)
    flora(c, 0, 0, 32, 31, g, rng, 0.3)
    trees(c, g, rng, [(1, 22), (31, 22), (2, 29), (30, 31), (1, 2)])
    weather(c, rng, 0.45, climate="tropical")
    return done(c)


def build_genesis_wing_herbivore() -> StructureCanvas:
    """Cercado de herbívoros (33x20x32): plataforma de observação coberta de sapê, cercado elétrico com
    lagoa, cicadáceas e torre de alimentação com fardos. A cerca leste foi derrubada pelo rebanho:
    pegadas enormes saem da lagoa direto para a brecha. Um ninho com cascas ficou junto às raízes."""
    rng = random.Random(1204022)
    g = GJ
    c = canvas(33, 20, 32, g)
    mottle(c, g, rng, p=0.2)
    _wing_drive(c, g, rng, 2)
    # plataforma de observação
    dy = 5
    deck(c, 9, 3, 23, 8, g + dy, PLANK, gaps={(9, 4)}, g=g)
    stair_run(c, 8, g + 1, 8, "north", dy, PLANK_STAIRS, support=PLANK)
    for (x, z) in ((9, 3), (23, 3), (9, 8), (23, 8), (16, 3), (16, 8)):
        fill(c, x, g + dy + 1, z, x, g + dy + 3, z, S(TIMBER, axis="y"))
    hip_roof(c, 8, 2, 24, 9, g + dy + 4, max_k=3, top=THATCH_BLOCK)
    bench(c, 12, g + dy + 1, 7, "south", 4, "jungle")
    bench(c, 18, g + dy + 1, 7, "south", 4, "jungle")
    for x in (11, 21):
        signboard(c, x, g + dy - 1, 8, "north", 2, ("lime", "cyan"), posts=False, h=1)
    loot_at(c, 22, g + dy + 1, 4, "p12_genesis_visitor", facing="west")
    # cercado
    efence(c, 1, 10, 31, 10, g, 4, rng=rng)
    efence(c, 1, 30, 31, 30, g, 4, rng=rng)
    efence(c, 1, 10, 1, 30, g, 4, rng=rng)
    efence(c, 31, 10, 31, 30, g, 4, breach=(17, 23), rng=rng)
    put(c, 16, g + 2, 10, S("immersiveengineering:steel_fence_gate", facing="south", in_wall=False, open=True))
    fill(c, 16, g + 3, 10, 16, g + 5, 10, AIR)
    put(c, 16, g + 6, 10, STEEL_BLOCK)
    # lagoa
    for x in range(4, 14):
        for z in range(19, 28):
            if ((x - 8.5) / 5) ** 2 + ((z - 23) / 4.2) ** 2 <= 1:
                put(c, x, g, z, "minecraft:water")
                put(c, x, g - 1, z, "minecraft:mud")
                if rng.random() < 0.08:
                    put(c, x, g + 1, z, "minecraft:lily_pad")
            elif ((x - 8.5) / 6) ** 2 + ((z - 23) / 5.2) ** 2 <= 1:
                put(c, x, g, z, "minecraft:mud")
    # torre de alimentação
    for (x, z) in ((22, 14), (26, 14), (22, 18), (26, 18)):
        fill(c, x, g + 1, z, x, g + 6, z, S(TIMBER, axis="y"))
    deck(c, 22, 14, 26, 18, g + 6, PLANK, rail="minecraft:jungle_fence", posts=False, gaps={(24, 18)})
    fill(c, 24, g + 1, 18, 24, g + 5, 18, S(TIMBER, axis="y"))
    for k in range(6):
        put(c, 24, g + 1 + k, 19, S("minecraft:ladder", facing="south", waterlogged=False))
    put(c, 24, g + 6, 18, PLANK)
    put(c, 24, g + 7, 18, AIR)
    fill(c, 23, g + 7, 15, 25, g + 7, 16, S(JR + "paleo_bale_cycad", axis="x"))
    fill(c, 25, g + 7, 17, 25, g + 9, 17, S(TIMBER, axis="y"))
    fill(c, 25, g + 10, 17, 25, g + 10, 21, S(TIMBER, axis="z"))
    fill(c, 25, g + 5, 21, 25, g + 9, 21, S("minecraft:chain", axis="y", waterlogged=False))
    put(c, 25, g + 4, 21, S("minecraft:hay_block", axis="y"))
    loot_at(c, 23, g + 7, 17, "p12_genesis_vet", facing="east")
    for (x, z) in ((20, 15), (20, 17), (21, 20)):
        put(c, x, g + 1, z, S("minecraft:hay_block", axis="x"))
        put(c, x, g + 1, z + 1, S(JR + "food_crate_herbivore", facing="west"))
    # vegetação do cercado, ninho e trilha de fuga
    trees(c, g, rng, [(5, 13), (12, 15), (28, 27), (19, 27), (4, 29), (14, 28)], kinds=("araucaria", "ginkgo", "palm"))
    nest(c, 23, 26, g, rng, 2)
    footprints(c, 12, 22, g, "east", 4, rng)
    for x in range(26, 33):
        put(c, x, g, 20, "minecraft:coarse_dirt")
    flora(c, 2, 11, 30, 29, g, rng, 0.4, tall=0.35)
    flora(c, 0, 0, 32, 9, g, rng, 0.25)
    weather(c, rng, 0.45, climate="tropical")
    protect_water(c)
    return done(c)


def build_genesis_wing_vet() -> StructureCanvas:
    """Centro veterinário (33x20x32): bloco clínico (consultório, farmácia, enfermaria, escritório) e baia
    de tratamento de animais grandes com pórtico, maca de pedra e correntes de contenção.
    História: o paciente acordou da sedação. As correntes arrebentadas estão no chão, o portão de carga
    foi forçado de dentro para fora e as pegadas saem para a mata; os dardos ficaram na bancada."""
    rng = random.Random(1204023)
    g = GJ
    c = canvas(33, 20, 32, g)
    mottle(c, g, rng)
    _wing_drive(c, g, rng, 4)
    clin = Building(c, 3, 4, 29, 17, g, 1, 5, VET, rng)
    clin.shell()
    clin.windows(pattern="pairs")
    clin.entrance("north", 16, 2)
    protect(c, (16, g + 1, 15), (16, g + 2, 15))
    rooms_floor(c, clin, 0, ["clinic", "pharmacy", "office", "ward", "storage", "clinic"],
                loot_rooms=["p12_genesis_vet", "p12_genesis_vet"])
    hip_roof(c, 2, 3, 30, 18, clin.top, max_k=4, top=THATCH_BLOCK)
    # baia de tratamento
    bay = Building(c, 5, 18, 27, 31, g, 1, 8, VET.with_(wall=STEEL), rng)
    bay.shell()
    bay.windows(sides=("east", "west"), pattern="pairs", h=3)
    fill(c, 16, g + 1, 16, 16, g + 3, 19, AIR)
    fill(c, 16, g, 16, 16, g, 19, "minecraft:smooth_quartz")
    door(c, 16, g + 1, 16, "mcwdoors:metal_hospital_door", "south")
    fill(c, 13, g + 1, 23, 19, g + 1, 26, "minecraft:smooth_quartz")
    fill(c, 13, g + 2, 23, 19, g + 2, 26, slab("minecraft:smooth_quartz_slab"))
    for x in (7, 25):
        fill(c, x, g + 1, 24, x, g + 7, 24, STEEL_BLOCK)
    fill(c, 7, g + 8, 24, 25, g + 8, 24, STEEL_BLOCK)
    fill(c, 16, g + 4, 24, 16, g + 7, 24, S("minecraft:chain", axis="y", waterlogged=False))
    put(c, 16, g + 3, 24, "minecraft:iron_block")
    for x in (13, 19):
        put(c, x, g + 3, 23, S("minecraft:chain", axis="y", waterlogged=False))
    for (x, z) in ((12, 27), (14, 28), (18, 22), (20, 27), (21, 29)):
        put(c, x, g + 1, z, S("minecraft:chain", axis="x" if x % 2 else "z", waterlogged=False))
    for z in (21, 27):
        put(c, 9, g + 1, z, S("minecraft:iron_bars"))
        put(c, 9, g + 2, z, S("minecraft:chain", axis="y", waterlogged=False))
        put(c, 9, g + 3, z, S("supplementaries:jar"))
    for z in range(20, 30, 2):
        put(c, 26, g + 1, z, S("refurbished_furniture:birch_storage_cabinet", facing="west", hinge="left", open=z % 4 == 0))
        put(c, 26, g + 2, z, S("cluttered:assorted_glass_jars", facing="west", waterlogged=False))
    fill(c, 6, g + 1, 28, 8, g + 2, 30, S("minecraft:hay_block", axis="y"))
    loot_at(c, 21, g + 1, 23, "p12_genesis_armory", facing="west")
    for (x, z) in ((10, 20), (22, 20), (10, 28), (22, 28)):
        put(c, x, g + 7, z, HEAT_LAMP)
    # portão de carga forçado (sul)
    fill(c, 13, g + 1, 30, 19, g + 5, 31, AIR)
    for x in (12, 20):
        claw_marks(c, x, g + 2, 30, "z", length=2)
    for x in range(13, 20, 2):
        put(c, x, g + 1, 31, trapdoor("minecraft:iron_trapdoor", "north"))
    gable_low(c, 4, 17, 28, 32, bay.top + 1, axis="z", ends=(19, 30), end_block=STEEL)
    signboard(c, 6, g, 2, "north", 3, ("orange", "white", "orange"))
    jeep(c, 24, g, 2, "west", rng, color="white", stripe="orange")
    footprints(c, 16, 26, g, "south", 1, rng)
    flora(c, 0, 0, 32, 31, g, rng, 0.3)
    trees(c, g, rng, [(1, 20), (31, 21), (1, 30), (31, 30)])
    weather(c, rng, 0.45, climate="tropical")
    return done(c)


def build_genesis_wing_maintenance() -> StructureCanvas:
    """Galpão de manutenção (33x16x32): oficina de aço corrugado, depósito de cercas, bomba de combustível,
    caminhão de serviço e carretéis de cabo. A equipe de reparo largou o serviço no meio: um trecho de
    cerca elétrica novo ficou pela metade ao sul, com o carretel desenrolado até ele."""
    rng = random.Random(1204024)
    g = GJ
    c = canvas(33, 16, 32, g)
    mottle(c, g, rng)
    _wing_drive(c, g, rng, 8)
    fill(c, 13, g, 8, 30, g, 20, "immersiveengineering:concrete")
    shed = Building(c, 2, 8, 12, 26, g, 1, 6, SHED, rng)
    shed.shell()
    shed.windows(sides=("west", "south"), pattern="pairs")
    for z in range(13, 18):
        fill(c, 11, g + 1, z, 12, g + 4, z, AIR)
        put(c, 11, g + 4, z, S("mcwdoors:garage_gray_door", facing="east", open=True, part="top"))
        protect(c, (10, g + 1, z), (10, g + 2, z))
    w = Room(c, shed.wx1 + 1, shed.wz1 + 1, shed.wx2 - 1, shed.wz1 + 6, g + 1, 5, doors=[], kind="workshop",
             rng=random.Random(4), wood="spruce")
    furnish(w, SHED.light)
    st = Room(c, shed.wx1 + 1, shed.wz2 - 5, shed.wx2 - 1, shed.wz2 - 1, g + 1, 5, doors=[], kind="storage",
              rng=random.Random(6), wood="spruce")
    furnish(st, SHED.light)
    loot_at(c, 4, g + 1, 16, "p12_genesis_workshop", facing="east")
    gable_low(c, 1, 7, 13, 27, shed.top + 1, axis="z", ends=(9, 25), end_block=STEEL)
    # pátio: cobertura, caminhão, bomba
    for (x, z) in ((20, 10), (29, 10), (20, 19), (29, 19)):
        fill(c, x, g + 1, z, x, g + 4, z, STEEL_BLOCK)
    fill(c, 20, g + 5, 10, 29, g + 5, 19, slab(STEEL_SLAB))
    truck(c, 25, g, 15, "north", "orange", rng, cargo="createdeco:green_shipping_container")
    tank(c, 16, g + 1, g + 4, 22, 2, "immersiveengineering:sheetmetal_colored_orange", band="immersiveengineering:sheetmetal_steel")
    put(c, 19, g + 1, 22, "factory_blocks:metalbox")
    put(c, 19, g + 2, 22, "factory_blocks:piping")
    # depósito de material de cerca
    for x in range(22, 30, 2):
        fill(c, x, g + 1, 23, x, g + 2, 23, S(STEEL_BARS))
    fill(c, 22, g + 1, 25, 25, g + 1, 25, STEEL_BLOCK)
    for (x, z) in ((27, 25), (29, 25)):
        put(c, x, g + 1, z, S("minecraft:stripped_jungle_log", axis="z"))
        put(c, x, g + 2, z, "minecraft:black_wool")
    # cerca nova pela metade e carretel desenrolado
    efence(c, 2, 30, 18, 30, g, 4, rng=rng)
    fill(c, 19, g + 1, 30, 30, g + 1, 30, RSTONE)
    for x in (22, 26, 30):
        fill(c, x, g + 2, 30, x, g + 3, 30, STEEL_BLOCK)
    for z in range(26, 30):
        put(c, 27, g + 1, z, S("minecraft:chain", axis="z", waterlogged=False))
    crate_stack(c, 20, g + 1, 28, rng, 2)
    flora(c, 0, 0, 32, 31, g, rng, 0.25)
    trees(c, g, rng, [(31, 3), (1, 3), (31, 28)])
    weather(c, rng, 0.45, climate="tropical")
    return done(c)


def build_genesis_wing_bunker() -> StructureCanvas:
    """Bunker de emergência (33x18x32, chão em g=8): casamata de concreto com porta blindada, sacos de areia,
    mastro de rádio e ponto de resgate pintado. Embaixo, um abrigo com alojamento, sala de rádio, enfermaria,
    despensa e armaria trancada. História: os últimos funcionários esperaram um resgate que não veio; o
    rádio ficou ligado, as rações acabaram e as marcas de dias riscadas cobrem uma parede."""
    rng = random.Random(1204025)
    g = 8
    c = canvas(33, 18 + 6, 32, g)
    mottle(c, g, rng)
    _wing_drive(c, g, rng, 2)
    # abrigo subterrâneo
    fill(c, 3, 0, 9, 29, 6, 29, RSTONE)
    fill(c, 4, 2, 10, 28, 5, 28, AIR)
    fill(c, 4, 1, 10, 28, 1, 28, RTILES)
    # escada de descida (antes do plano, para abrir a passagem até o corredor)
    for k in range(8):
        z, y = 3 + k, g - k
        for x in (15, 16):
            put(c, x, y, z, stair(JR + "reinforced_stone_stairs", "north"))
            for yy in range(y + 1, y + 4):
                put(c, x, yy, z, AIR)
            protect(c, (x, y + 1, z), (x, y + 2, z), (x, y + 3, z))
        if z <= 9:
            for x in (14, 17):
                fill(c, x, max(1, y - 1), z, x, y + 3, z, RSTONE)
        if y + 4 <= g:
            fill(c, 15, y + 4, z, 16, g, z, RSTONE)
    for x in (15, 16):
        put(c, x, 1, 10, RTILES)
        for z in range(10, 18):
            fill(c, x, 2, z, x, 4, z, AIR)
            protect(c, (x, 2, z), (x, 3, z), (x, 4, z))
    rooms, corr = plan_corridor(c, 4, 10, 28, 28, 2, 4, "x", 2, 6, GPANEL, "mcwdoors:metal_reinforced_door", rng,
                                ["dorm", "control", "storage", "clinic", "dorm", "storage"], light=OPS.light,
                                wood="spruce", color="gray", abandoned=0.7,
                                loot_rooms=["p12_genesis_canteen", "p12_genesis_ops"])
    corridor_dressing(c, corr, 2, 4, rng, OPS.light)
    # armaria trancada no fim do corredor (melhor recompensa)
    ax1 = corr[2] - 3
    fill(c, ax1, 2, corr[1], ax1, 5, corr[3], GPANEL)
    fill(c, ax1 + 1, 2, corr[1], corr[2], 4, corr[3], AIR)
    door(c, ax1, 2, corr[1], "jurassicreborn:security_door", "west")
    loot_at(c, corr[2], 2, corr[1], "p12_genesis_armory", facing="west")
    loot_at(c, corr[2], 2, corr[3], "p12_genesis_fossil", facing="west")
    put(c, ax1 + 1, 4, corr[3], RED_LAMP)
    # marcas de dias riscadas na parede oeste do corredor
    for dy in (3, 4):
        for z in range(corr[1], corr[3] + 1):
            put(c, 3, dy, z, "minecraft:cracked_deepslate_tiles" if (z + dy) % 2 else RSTONE)
    put(c, corr[0], 2, corr[1], S("cluttered:traditional_radio", facing="east", has_record=False))
    # casamata
    fill(c, 12, g, 1, 19, g, 8, RTILES)
    walls(c, 12, g + 1, 1, 19, g + 4, 8, RSTONE)
    fill(c, 12, g + 5, 1, 19, g + 5, 8, RSTONE)
    fill(c, 13, g + 1, 2, 18, g + 4, 7, AIR)
    for k in range(5):
        fill(c, 15, g - k + 1, 3 + k, 16, g + 4, 3 + k, AIR)
    double_door(c, 15, g + 1, 1, "mcwdoors:metal_reinforced_door", "south", 1, 0)
    for x in (13, 18):
        put(c, x, g + 3, 1, "minecraft:iron_bars")
    put(c, 14, g + 4, 2, RED_LAMP)
    fill(c, 17, g + 6, 6, 17, g + 12, 6, S("minecraft:iron_bars"))
    put(c, 17, g + 13, 6, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
    for (x, z) in ((10, 3), (21, 3), (10, 9), (21, 9)):
        put(c, x, g + 1, z, S("factory_blocks:large_pipes"))
        put(c, x, g + 2, z, "factory_blocks:vent")
    barricade(c, 11, 0, 11, 6, g, rng)
    barricade(c, 20, 0, 20, 6, g, rng)
    # ponto de resgate (círculo laranja na clareira)
    for x in range(2, 31):
        for z in range(12, 31):
            d = math.hypot(x - 16, z - 21)
            if 6.3 <= d <= 7.3:
                put(c, x, g, z, ORANGE)
            elif d < 6.3:
                put(c, x, g, z, "minecraft:gray_concrete" if rng.random() < 0.8 else "minecraft:moss_block")
    for x in range(14, 19):
        put(c, x, g, 21, "minecraft:white_concrete")
    footprints(c, 31, 18, g, "west", 4, rng)
    flora(c, 0, 0, 32, 31, g, rng, 0.25)
    trees(c, g, rng, [(3, 4), (29, 4), (2, 30), (30, 30)])
    weather(c, rng, 0.45, climate="tropical", box=(0, g - 1, 0, 32, c.sy - 1, 31))
    weather(c, rng, 0.25, climate="tropical", box=(0, 0, 0, 32, g - 2, 31), vegetation=False, roof_holes=False)
    return done(c)



# =============================================================================
# 2. CENTRO DE VISITANTES
# =============================================================================

def vitrine(c, x, g, z, exhibit, rng):
    """Vitrine 3x3: base de ardósia polida, peça no centro, laterais de vidro e tampo de vidro."""
    fill(c, x - 1, g + 1, z - 1, x + 1, g + 1, z + 1, "minecraft:polished_deepslate")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx or dz:
                put(c, x + dx, g + 2, z + dz, GLASS)
    put(c, x, g + 2, z, exhibit)
    fill(c, x - 1, g + 3, z - 1, x + 1, g + 3, z + 1, slab("minecraft:smooth_quartz_slab"))
    if rng.random() < 0.3:
        put(c, x + rng.choice((-1, 1)), g + 2, z, AIR)


def strata_wall(c, x1, x2, z, y1, y2):
    """Parede de estratos geológicos (painel didático): faixas de terracota."""
    bands = ["minecraft:brown_terracotta", "minecraft:red_terracotta", ORANGE, "minecraft:yellow_terracotta",
             "minecraft:white_terracotta", "minecraft:light_gray_terracotta", TEAL]
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(c, x, y, z, bands[(y - y1 + (x // 5) % 2) % len(bands)])


def theropod_skeleton(c, x0, y0, z0, rng, fallen_skull=True):
    """Esqueleto de terópode em blocos de osso, voltado para +X, apoiado sobre plinto (y0 = topo do plinto)."""
    B = lambda ax: S(BONE, axis=ax)  # noqa: E731
    for x in range(x0, x0 + 9):       # cauda subindo até o quadril
        y = y0 + 2 + (x - x0) // 3
        put(c, x, y, z0, B("x"))
    hip = x0 + 9
    fill(c, hip - 1, y0 + 5, z0 - 1, hip + 1, y0 + 5, z0 + 1, B("z"))
    for dz in (-1, 1):                 # pernas
        fill(c, hip, y0 + 1, z0 + dz, hip, y0 + 4, z0 + dz, B("y"))
        put(c, hip + 1, y0 + 1, z0 + dz, B("x"))
    for x in range(hip + 1, hip + 6):  # tronco
        put(c, x, y0 + 6, z0, B("x"))
    for x in range(hip + 2, hip + 5):  # costelas
        for dz in (-1, 1):
            fill(c, x, y0 + 4, z0 + dz, x, y0 + 5, z0 + dz, B("y"))
    for dz in (-1, 1):                 # braços curtos
        put(c, hip + 5, y0 + 4, z0 + dz, B("x"))
    put(c, hip + 6, y0 + 7, z0, B("y"))   # pescoço
    put(c, hip + 7, y0 + 8, z0, B("x"))
    if fallen_skull:
        fill(c, hip + 8, y0 - 0, z0 + 3, hip + 10, y0, z0 + 4, B("x"))
    else:
        fill(c, hip + 8, y0 + 8, z0, hip + 10, y0 + 9, z0, B("x"))
        put(c, hip + 10, y0 + 7, z0, B("x"))


def sauropod_skeleton(c, x0, y0, z0, rng, collapsed=True):
    """Esqueleto de saurópode (pescoço longo) em blocos de osso, voltado para +X."""
    B = lambda ax: S(BONE, axis=ax)  # noqa: E731
    for x in range(x0, x0 + 10):      # cauda
        put(c, x, y0 + 2 + (x - x0) // 2, z0, B("x"))
    for x in range(x0 + 10, x0 + 19):  # dorso arqueado
        put(c, x, y0 + 7 + (1 if x0 + 12 < x < x0 + 17 else 0), z0, B("x"))
    for (lx) in (x0 + 11, x0 + 17):    # quatro pernas
        for dz in (-1, 1):
            fill(c, lx, y0 + 1, z0 + dz, lx, y0 + 6, z0 + dz, B("y"))
    for x in range(x0 + 12, x0 + 17):  # costelas
        for dz in (-1, 1):
            fill(c, x, y0 + 5, z0 + dz, x, y0 + 7, z0 + dz, B("y"))
    neck = [(x0 + 19 + k, y0 + 8 + k) for k in range(7)]
    for i, (x, y) in enumerate(neck):
        if collapsed and i >= 4:
            break
        put(c, x, y, z0, B("x"))
        put(c, x, y + 1, z0, B("y"))
    if collapsed:   # pescoço e crânio despencados no chão
        for k in range(5):
            put(c, x0 + 23 + k, y0, z0 + 2 + (k // 2), B("x"))
        fill(c, x0 + 28, y0, z0 + 4, x0 + 29, y0, z0 + 4, B("x"))
    else:
        fill(c, x0 + 26, y0 + 15, z0, x0 + 27, y0 + 15, z0, B("x"))


def theater(c, x1, z1, x2, z2, g, rng, screen="west", tiers=4):
    """Auditório de briefing: tela na parede `screen` (oeste), plateia em degraus subindo para leste,
    corredor central de escadas e corredor lateral no nível do chão (z1)."""
    fill(c, x1, g + 2, z1 + 2, x1, g + 6, z2 - 2, "minecraft:white_concrete")
    for i in range(tiers):
        xa = x1 + 2 + 2 * i
        for x in (xa, xa + 1):
            for z in range(z1 + 1, z2 + 1):
                if i:
                    fill(c, x, g + 1, z, x, g + i, z, PLANK)
        mid = (z1 + 1 + z2) // 2
        for z in range(z1 + 1, z2 + 1):
            if z == mid:
                if i:
                    put(c, xa, g + i, z, stair(PLANK_STAIRS, "east"))
                    protect(c, (xa, g + i + 1, z), (xa, g + i + 2, z))
                continue
            seat = stair("minecraft:jungle_stairs", "east")
            if rng.random() < 0.12:
                seat = stair("minecraft:jungle_stairs", rng.choice(["north", "south"]))
            put(c, xa + 1, g + 1 + i, z, seat)
    put(c, x1 + 1, g + 1, (z1 + z2) // 2, S("mcwfurnitures:jungle_modern_desk", facing="east", connection="single"))
    put(c, x1 + 1, g + 2, (z1 + z2) // 2, S("refurbished_furniture:computer", facing="east", powered=False))


def rotunda(c, cx, cz, g, r, h, rng, doors=(), gallery_y=None, dome_mat=THATCH_BLOCK, broken=(), dome_hole=None):
    """Rotunda de vidro e araucária com galeria circular e cúpula de sapê com óculo de vidro.
    doors: direções com portal (3 de largura); broken: setores (ângulos em graus) de vidro quebrado."""
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            d = math.hypot(x - cx, z - cz)
            if d > r + 0.5:
                continue
            fill(c, x, g + 1, z, x, g + h + 12, z, AIR)
            put(c, x, g, z, GTILES if d < r - 3 else RTILES if d < r - 2 else GTILES)
            if d <= r - 0.5:
                continue
            ang = (math.degrees(math.atan2(z - cz, x - cx)) + 360) % 360
            post = round(ang) % 30 < 7
            for y in range(g + 1, g + h + 1):
                if y == g + 1:
                    st = RSTONE
                elif post:
                    st = S(TIMBER, axis="y")
                elif gallery_y and y in (gallery_y, gallery_y + 1) or y == g + h:
                    st = PLANK
                else:
                    st = GLASS
                if st == GLASS and any(a - 12 <= ang <= a + 12 for a in broken) and rng.random() < 0.7:
                    st = AIR
                put(c, x, y, z, st)
    for dname in doors:
        dx, dz = VEC[dname]
        for k in range(r - 1, r + 2):
            for w in (-1, 0, 1):
                x, z = cx + dx * k + (w if dz else 0), cz + dz * k + (w if dx else 0)
                fill(c, x, g + 1, z, x, g + 4, z, AIR)
                put(c, x, g, z, RTILES)
                put(c, x, g + 5, z, PLANK)
    if gallery_y:
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                d = math.hypot(x - cx, z - cz)
                if r - 3.5 < d <= r - 0.5:
                    put(c, x, gallery_y, z, PLANK)
                    if d <= r - 2.5:
                        put(c, x, gallery_y + 1, z, S("minecraft:jungle_fence"))
                elif r - 4.2 < d <= r - 3.5 and rng.random() < 0.25:
                    put(c, x, gallery_y - 1, z, lantern(True))
    top = g + h + 1
    for L in range(12):
        rr = r + 1.5 - L * 1.25
        if rr <= 0.6:
            break
        for x in range(cx - r - 2, cx + r + 3):
            for z in range(cz - r - 2, cz + r + 3):
                d = math.hypot(x - cx, z - cz)
                if rr - 1.6 < d <= rr:
                    ang = (math.degrees(math.atan2(z - cz, x - cx)) + 360) % 360
                    if dome_hole and 1 <= L <= 6 and min(abs(ang - dome_hole[0]), 360 - abs(ang - dome_hole[0])) <= dome_hole[1] \
                            and rng.random() < 0.8:
                        if L == 1 and rng.random() < 0.5:
                            put(c, x, top + L, z, slab(THATCH_CAP))
                        continue
                    put(c, x, top + L, z, GLASS_BLOCK if rr < 3 else (STEEL if L % 3 == 1 else dome_mat))
    return top


def build_genesis_visitor_a() -> StructureCanvas:
    """Rotunda da Amonite (57x30x52). Átrio circular de vidro e araucária com cúpula de sapê e galeria superior,
    esqueleto de terópode no centro; alas de exposição com loja (norte, 2 andares), auditório de briefing (oeste),
    restaurante com terraço (leste) e saguão de bilheteria com pórtico (sul).
    História: o vento derrubou parte do vidro leste e uma palmeira cresceu sob o rombo da cúpula; o crânio do
    esqueleto despencou no chão. Pegadas entram pelo pórtico arrombado; as filas da bilheteria ficaram
    derrubadas, a loja foi saqueada e o restaurante largado com os pratos na mesa."""
    rng = random.Random(1204031)
    g = 2
    c = canvas(57, 30, 52, g)
    mottle(c, g, rng)
    cx, cz, r = 28, 26, 10
    # --- ala norte: exposição + loja (térreo), galeria do acervo (andar 1)
    nw = Building(c, 16, 2, 40, 15, g, 2, 5, PAVILION, rng)
    nw.shell()
    nw.windows(sides=("north", "west", "east"), pattern="pairs")
    core = nw.stair_core(32, 4, "x")
    y0 = g + 1
    fill(c, 25, y0, 4, 25, y0 + 3, 13, GPANEL)
    door(c, 25, y0, 9, PAVILION.door, "east")
    shop = Room(c, 18, 4, 24, 13, y0, 4, doors=[(25, 9)], kind="shop", rng=random.Random(31), wood="jungle")
    furnish(shop, FAN_LIGHT)
    place_room_loot(shop, "p12_genesis_visitor")
    for z in range(5, 13, 3):
        put(c, rng.randint(19, 23), y0, z, S("cluttered:cardboard_box_open", facing="east", open_state="empty",
                                              waterlogged=False))
    strata_wall(c, 26, 31, 4, y0, y0 + 3)
    for (vx, vz, ex) in ((28, 8, "minecraft:honey_block"), (31, 8, S(BONE, axis="y")), (34, 8, "minecraft:skeleton_skull"),
                         (37, 11, "minecraft:honey_block"), (34, 11, S(BONE, axis="x"))):
        vitrine(c, vx, g, vz, ex, rng)
    for z in (6, 12):
        put(c, 38, y0 + 1, z, S("supplementaries:notice_board", facing="west", has_book=False))
    rooms_floor(c, nw, 1, ["archive", "office", "lab", "storage"], core, loot_rooms=["p12_genesis_fossil", "p12_genesis_genetics"])
    hip_roof(c, 15, 1, 41, 16, nw.top, max_k=4, top=THATCH_BLOCK)
    # --- ala oeste: auditório
    tw = Building(c, 2, 18, 17, 34, g, 1, 8, PAVILION, rng)
    tw.shell()
    tw.windows(sides=("north", "south"), pattern="pairs", floors=[0])
    theater(c, tw.wx1 + 1, tw.wz1 + 1, tw.wx2 - 2, tw.wz2 - 1, g, rng)
    loot_at(c, tw.wx2 - 1, g + 1, tw.wz2 - 1, "p12_genesis_genetics", facing="north")
    for z in range(tw.wz1 + 2, tw.wz2 - 1, 4):
        put(c, tw.wx1 + 7, g + 7, z, FAN_LIGHT)
    hip_roof(c, 1, 17, 18, 35, tw.top, max_k=4, top=THATCH_BLOCK)
    # --- ala leste: restaurante e cozinha, terraço ao sul
    ew = Building(c, 39, 18, 54, 34, g, 1, 6, PAVILION, rng)
    ew.shell()
    ew.windows(sides=("east", "south", "north"), pattern="bay")
    fill(c, 49, y0, ew.wz1 + 1, 49, y0 + 4, ew.wz2 - 1, GPANEL)
    door(c, 49, y0, 23, PAVILION.door, "east")
    dining = Room(c, 41, 20, 48, 32, y0, 5, doors=[(40, 25), (40, 26), (40, 27), (49, 23)], kind="cafe",
                  rng=random.Random(33), wood="jungle")
    furnish(dining, FAN_LIGHT)
    kit_ = Room(c, 50, 20, 52, 32, y0, 5, doors=[(49, 23)], kind="kitchen", rng=random.Random(34), wood="jungle")
    furnish(kit_, FAN_LIGHT)
    place_room_loot(kit_, "p12_genesis_canteen")
    for _ in range(4):
        x, z = rng.randint(42, 47), rng.randint(21, 31)
        if is_air(c, x, y0, z):
            put(c, x, y0, z, S("refurbished_furniture:jungle_chair", facing=rng.choice(H4), tucked=False))
    hip_roof(c, 38, 17, 55, 35, ew.top, max_k=4, top=THATCH_BLOCK)
    deck(c, 40, 36, 54, 44, g, PLANK, rail="minecraft:jungle_fence", posts=False, gaps={(47, 36), (40, 40)})
    door(c, 47, y0, ew.wz2, PAVILION.door, "south")
    put(c, 47, y0, ew.z2, AIR)
    put(c, 47, y0 + 1, ew.z2, AIR)
    for (tx, tz) in ((43, 39), (50, 39), (46, 42), (52, 42)):
        put(c, tx, g + 1, tz, S("refurbished_furniture:jungle_table", north=False, south=False, east=False, west=False))
        for d in H4:
            if rng.random() < 0.7:
                put(c, tx + VEC[d][0], g + 1, tz + VEC[d][1], S("refurbished_furniture:jungle_chair",
                                                                facing=OPP[d] if rng.random() < 0.8 else d, tucked=False))
        fill(c, tx, g + 2, tz, tx, g + 3, tz, S("minecraft:jungle_fence"))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                put(c, tx + dx, g + 4, tz + dz, "minecraft:orange_wool" if (dx + dz) % 2 else "minecraft:white_wool")
    # --- saguão sul com bilheteria e pórtico
    sh = Building(c, 21, 37, 35, 46, g, 1, 7, PAVILION, rng)
    sh.shell()
    sh.windows(sides=("east", "west"), pattern="pairs")
    sh.entrance("south", 28, 2, canopy=False)
    lob = Room(c, 23, 39, 33, 44, y0, 6, doors=[(27, 45), (28, 45), (27, 38), (28, 38), (29, 38)], kind="lobby",
               rng=random.Random(35), wood="jungle")
    furnish(lob, FAN_LIGHT)
    place_room_loot(lob, "p12_genesis_visitor")
    for x in (24, 32):
        for z in range(41, 45):
            put(c, x, y0, z, S("minecraft:chain", axis="z", waterlogged=False) if rng.random() < 0.6 else
                S("minecraft:jungle_fence"))
    hip_roof(c, 20, 36, 36, 47, sh.top, max_k=4, top=THATCH_BLOCK)
    # pórtico: colunas altas e frontão com o emblema
    for x in (23, 26, 30, 33):
        fill(c, x, g + 1, 48, x, g + 9, 48, S(TIMBER, axis="y"))
    fill(c, 22, g + 10, 47, 34, g + 10, 49, PLANK)
    hip_roof(c, 21, 46, 35, 50, g + 11, max_k=2, top=THATCH_BLOCK)
    for (px, pz) in ((14, 47), (42, 47)):
        fill(c, px - 3, g + 1, pz, px + 3, g + 8, pz, RTILES)
        emblem(c, px - 3, g + 1, pz + 0, "x", bg=RTILES)
        put(c, px, g + 9, pz, slab(RSTONE_SLAB))
    fill(c, 26, g, 46, 30, g, 51, GPATH)
    for z in range(48, 52):
        for x in (25, 31):
            put(c, x, g, z, "mcwpaths:stone_flagstone")
    for z in (49, 51):
        tiki(c, 24, g, z)
        tiki(c, 32, g, z)
    # --- rotunda central (por último: limpa telhados vizinhos)
    rotunda(c, cx, cz, g, r, 11, rng, doors=("north", "south", "east", "west"), gallery_y=g + 5, broken=(20, 340),
            dome_hole=(325, 28))
    fill(c, 27, g + 6, 14, 29, g + 8, 16, AIR)
    fill(c, 27, g + 5, 14, 29, g + 5, 16, PLANK)
    for (x1, z1, x2, z2) in ((16, 25, 18, 27), (38, 25, 40, 27), (27, 14, 29, 16), (27, 36, 29, 38)):
        fill(c, x1, g + 1, z1, x2, g + 4, z2, AIR)
        fill(c, x1, g, z1, x2, g, z2, RTILES)
    # plinto e esqueleto
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 3, cz + 4):
            if ((x - cx) / 7.5) ** 2 + ((z - cz) / 3.4) ** 2 <= 1:
                put(c, x, g + 1, z, "minecraft:polished_deepslate")
    for (x, z) in ((cx - 8, cz), (cx + 8, cz), (cx, cz - 4), (cx, cz + 4), (cx - 5, cz - 3), (cx + 5, cz + 3),
                   (cx - 5, cz + 3), (cx + 5, cz - 3)):
        put(c, x, g + 1, z, S("minecraft:jungle_fence"))
        put(c, x, g + 2, z, lantern(False) if rng.random() < 0.3 else AIR)
    theropod_skeleton(c, cx - 8, g + 1, cz, rng, fallen_skull=True)
    for (x, z, ax) in ((cx + 6, cz - 5, "z"), (cx - 3, cz + 5, "x")):
        put(c, x, g + 1, z, S(BONE, axis=ax))
    # palmeira crescendo sob o rombo da cúpula, no lado leste
    for (x, z) in ((cx + 6, cz - 5), (cx + 7, cz - 4), (cx + 6, cz - 4), (cx + 7, cz - 5)):
        put(c, x, g, z, "minecraft:grass_block")
    tree(c, cx + 7, g + 1, cz - 5, "palm", rng, h=9)
    footprints(c, 28, 50, g, "north", 4, rng)
    claw_marks(c, 22, g + 2, 46, "x", length=3)
    loot_at(c, cx - 7, g + 6, cz - 5, "p12_genesis_fossil", facing="south")
    # --- paisagismo
    flora(c, 0, 0, 56, 51, g, rng, 0.28)
    trees(c, g, rng, [(4, 4), (50, 6), (4, 44), (52, 48), (10, 15), (46, 14), (3, 38), (54, 30), (19, 48), (37, 50)])
    edge_jungle(c, g, rng, 2, 8, keep=[(20, 45, 36, 51)])
    weather(c, rng, 0.45, climate="tropical")
    return done(c)



def build_genesis_visitor_b() -> StructureCanvas:
    """Salão do Tempo Profundo (63x28x44). Nave longa de araucária e aço com janelas altas, claraboia na
    cumeeira e galerias superiores ligadas por uma ponte; esqueleto de saurópode no centro, auditório anexo a
    leste, loja e lanchonete no anexo sul com varanda sobre o lago, pórtico de entrada com o emblema a oeste.
    História: durante o alerta os visitantes se trancaram no auditório atrás de bancos empilhados. A chuva
    entrou pela claraboia quebrada, alagou parte da nave e derrubou o pescoço do saurópode no chão."""
    rng = random.Random(1204032)
    g = 2
    c = canvas(63, 28, 44, g)
    mottle(c, g, rng)
    # --- nave principal
    hall = Building(c, 9, 8, 44, 28, g, 1, 12, PAVILION, rng, bay=5)
    hall.shell()
    hall.windows(sides=("north", "south"), pattern="bay", h=7)
    hall.entrance("west", 18, 2, canopy=False)
    y0 = g + 1
    gable_low(c, 7, 6, 46, 30, hall.top + 1, axis="x", ends=(10, 43), end_block=STEEL)
    ridge = hall.top + 1 + (25 // 4)
    for x in range(14, 41):
        for z in (17, 18, 19):
            yy = max(y for y in range(hall.top + 1, hall.top + 10) if not is_air(c, x, y, z)) if any(
                not is_air(c, x, y, z) for y in range(hall.top + 1, hall.top + 10)) else ridge
            if 20 <= x <= 25 and rng.random() < 0.6:
                put(c, x, yy, z, AIR)
            else:
                put(c, x, yy, z, GLASS_BLOCK)
    # galerias superiores e ponte
    my = g + 6
    for (za, zb, rz, sz) in ((10, 12, 13, 13), (24, 26, 23, 23)):
        fill(c, 14, my, za, 40, my, zb, PLANK)
        for x in range(21, 41):
            put(c, x, my + 1, rz, S("minecraft:jungle_fence"))
        for x in range(14, 41, 4):
            fill(c, x, g + 1, rz, x, my - 1, rz, S(TIMBER, axis="y"))
        stair_run(c, 15, g + 1, sz, "east", 6, PLANK_STAIRS, support=PLANK)
    fill(c, 39, my, 13, 40, my, 23, PLANK)
    for z in range(13, 24):
        put(c, 38, my + 1, z, S("minecraft:jungle_fence"))
        put(c, 41, my + 1, z, S("minecraft:jungle_fence"))
    for z in range(11, 26, 3):
        put(c, 42, my + 1, z, "minecraft:bookshelf")
    loot_at(c, 40, my + 1, 11, "p12_genesis_fossil", facing="west")
    loot_at(c, 16, my + 1, 25, "p12_genesis_genetics", facing="east")
    for (vx, vz, ex) in ((24, 11, "minecraft:honey_block"), (30, 11, "minecraft:skeleton_skull"),
                         (36, 11, S(BONE, axis="y"))):
        put(c, vx, my + 1, vz, "minecraft:polished_deepslate")
        put(c, vx, my + 2, vz, ex)
    # piso didático: linha do tempo no eixo da nave
    for x in range(11, 43):
        put(c, x, g, 18, ["minecraft:red_terracotta", ORANGE, "minecraft:yellow_terracotta", "minecraft:lime_terracotta",
                          TEAL][(x - 11) // 7])
    strata_wall(c, 14, 40, 9, y0, y0 + 3)
    # plinto e saurópode
    for x in range(10, 43):
        for z in range(14, 23):
            if ((x - 24) / 13.5) ** 2 + ((z - 18) / 3.6) ** 2 <= 1:
                put(c, x, g + 1, z, "minecraft:polished_deepslate")
    sauropod_skeleton(c, 12, g + 1, 18, rng, collapsed=True)
    for x in range(12, 42, 5):
        for z in (14, 22):
            if get(c, x, g + 2, z) == AIR:
                put(c, x, g + 2, z, S("minecraft:jungle_fence"))
    for (x, z) in ((18, 15), (30, 21), (36, 15)):
        fill(c, x, hall.top - 2, z, x, hall.top - 1, z, S("minecraft:chain", axis="y", waterlogged=False))
        put(c, x, hall.top - 3, z, lantern(True))
    puddles(c, 18, 11, 28, 25, g, rng, 0.22)  # chuva da claraboia quebrada
    for x in range(19, 27):
        for z in range(15, 22):
            if get(c, x, g + 1, z) == "minecraft:polished_deepslate" and rng.random() < 0.3:
                put(c, x, g + 2, z, "minecraft:moss_carpet")
    # --- auditório anexo (leste), barricado por dentro
    th = Building(c, 45, 10, 58, 26, g, 1, 7, PAVILION, rng)
    th.shell()
    th.windows(sides=("north", "south", "east"), h=1, pattern="pairs")
    theater(c, th.wx1 + 1, th.wz1 + 1, th.wx2 - 1, th.wz2 - 1, g, rng)
    fill(c, 43, g + 1, 12, 46, g + 3, 12, AIR)
    fill(c, 43, g, 12, 46, g, 12, GTILES)
    fill(c, 44, g + 4, 11, 45, g + 4, 13, slab(PLANK_SLAB))
    door(c, 46, g + 1, 12, PAVILION.door, "east")
    for (x, z) in ((48, 13), (48, 14), (49, 13)):
        put(c, x, g + 1, z, stair("minecraft:jungle_stairs", rng.choice(H4)))
    crate_stack(c, 48, g + 1, 15, rng, 2)
    loot_at(c, th.wx2 - 1, g + 4, th.wz2 - 1, "p12_genesis_armory", facing="west")
    hip_roof(c, 44, 9, 59, 27, th.top, max_k=4, top=THATCH_BLOCK)
    # --- anexo sul: loja e lanchonete com varanda
    an = Building(c, 10, 30, 34, 40, g, 1, 5, PAVILION, rng)
    an.shell()
    an.windows(pattern="pairs")
    an.entrance("north", 22, 2, canopy=False)
    an.entrance("south", 28, 1, canopy=False)
    rooms_floor(c, an, 0, ["shop", "cafe", "kitchen", "bathroom"], loot_rooms=["p12_genesis_visitor", "p12_genesis_canteen"])
    hip_roof(c, 9, 29, 35, 41, an.top, max_k=4, top=THATCH_BLOCK)
    fill(c, 21, g + 1, 27, 22, g + 3, 30, AIR)
    fill(c, 21, g, 27, 22, g, 30, GTILES)
    fill(c, 20, g + 4, 28, 23, g + 4, 30, slab(PLANK_SLAB))
    door(c, 21, g + 1, 27, PAVILION.door, "north", "left")
    door(c, 22, g + 1, 27, PAVILION.door, "north", "right")
    deck(c, 10, 41, 34, 43, g, PLANK, rail=None, posts=False)
    for x in range(10, 35, 4):
        fill(c, x, g + 1, 43, x, g + 3, 43, S(TIMBER, axis="y"))
    fill(c, 10, g + 4, 41, 34, g + 4, 43, slab(THATCH_CAP))
    for x in (13, 19, 25, 31):
        bench(c, x, g + 1, 42, "south", 2, "jungle")
    # --- lago a leste do anexo, com passarela e quiosque
    for x in range(36, 62):
        for z in range(29, 43):
            e = ((x - 49) / 12.5) ** 2 + ((z - 36) / 6.3) ** 2
            if e <= 1:
                put(c, x, g, z, "minecraft:water")
                put(c, x, g - 1, z, "minecraft:water" if e < 0.5 else "minecraft:mud")
                if rng.random() < 0.07:
                    put(c, x, g + 1, z, "minecraft:lily_pad")
            elif e <= 1.25:
                put(c, x, g, z, "minecraft:mud" if rng.random() < 0.5 else "minecraft:grass_block")
                if rng.random() < 0.3:
                    plant(c, x, g + 1, z, "minecraft:sugar_cane", soil_only=False)
    fill(c, 35, g, 35, 49, g, 36, slab(PLANK_SLAB, "top"))
    fill(c, 35, g + 1, 35, 49, g + 1, 36, AIR)
    for (x, z) in ((47, 34), (51, 34), (47, 38), (51, 38)):
        fill(c, x, g, z, x, g + 3, z, S(TIMBER, axis="y"))
    fill(c, 47, g, 34, 51, g, 38, PLANK)
    fill(c, 48, g + 1, 35, 50, g + 1, 37, AIR)
    hip_roof(c, 46, 33, 52, 39, g + 4)
    loot_at(c, 50, g + 1, 37, "p12_genesis_visitor", facing="west")  # caixa de lembranças do quiosque
    put(c, 48, g + 1, 35, S("supplementaries:sack"))
    # --- pórtico oeste com o emblema e pátio de chegada
    for z in (13, 16, 20, 23):
        fill(c, 5, g + 1, z, 5, g + 5, z, S(TIMBER, axis="y"))
    hip_roof(c, 3, 11, 9, 25, g + 6, max_k=2, top=THATCH_BLOCK)
    fill(c, 4, g, 12, 9, g, 24, GPATH)
    emblem(c, 9, g + 8, 15, "z", bg=PLANK)
    fill(c, 0, g, 16, 3, g, 20, GPATH)
    jeep(c, 3, g, 30, "north", rng, overturned=True)
    truck(c, 3, g, 6, "south", "cyan", rng, cargo="createdeco:orange_shipping_container")
    for (x, z) in ((1, 11), (1, 25)):
        fill(c, x, g + 1, z, x, g + 8, z, S("minecraft:iron_bars"))
        put(c, x + 1, g + 8, z, S("supplementaries:flag_orange" if z == 11 else "supplementaries:flag_cyan"))
    footprints(c, 0, 18, g, "east", 2, rng)
    claw_marks(c, 9, g + 2, 13, "z", length=3)
    flora(c, 0, 0, 62, 43, g, rng, 0.28)
    trees(c, g, rng, [(3, 2), (50, 3), (60, 8), (60, 28), (4, 40), (36, 41), (56, 2), (24, 2)])
    weather(c, rng, 0.5, climate="tropical")
    protect_water(c)
    return done(c)


# =============================================================================
# 3. CÚPULA DO AVIÁRIO GÊNESE
#   a: cúpula geodésica de vidro e malha sobre plinto, penhascos de nidificação, passarelas na copa.
#   b: tenda tensionada de malha sobre mastros ao longo de um desfiladeiro com rio e torres de rocha.
# =============================================================================

PHI = (1 + 5 ** 0.5) / 2


def _nrm(p):
    n = math.sqrt(sum(a * a for a in p)) or 1.0
    return tuple(a / n for a in p)


def _icosa_tris(freq):
    """Triângulos de um icosaedro subdividido na frequência `freq`, projetado na esfera unitária e
    girado para ter um vértice no topo (padrão clássico de cúpula geodésica)."""
    v = [(-1, PHI, 0), (1, PHI, 0), (-1, -PHI, 0), (1, -PHI, 0), (0, -1, PHI), (0, 1, PHI), (0, -1, -PHI),
         (0, 1, -PHI), (PHI, 0, -1), (PHI, 0, 1), (-PHI, 0, -1), (-PHI, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    t = -math.atan(1 / PHI)
    V = [_nrm((x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t), z)) for x, y, z in v]
    tris = []
    for a, b, cc in f:
        A, B, C = V[a], V[b], V[cc]
        P = {}
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                P[i, j] = _nrm(tuple(A[k] + (B[k] - A[k]) * i / freq + (C[k] - A[k]) * j / freq for k in range(3)))
        for i in range(freq):
            for j in range(freq - i):
                tris.append((P[i, j], P[i + 1, j], P[i, j + 1]))
                if i + j < freq - 1:
                    tris.append((P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]))
    return tris


def _angd(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def geodesic_dome(c, cx, cz, y0, r, rng, freq=3, broken=(), mesh=0.35, overgrown=(), frame="minecraft:white_concrete",
                  node=TEAL, panel=GLASS_BLOCK, edge_w=0.5):
    """Cúpula geodésica de uma camada: barras de aço nas arestas dos triângulos, nós petróleo, painéis de vidro
    (em cima) e de malha de aço (embaixo). broken: (azimute, elevação, raio em graus) de painéis arrancados;
    overgrown: setores (azimute, raio) onde a mata atravessou os painéis baixos. Devolve as células da casca."""
    tris = [t for t in _icosa_tris(freq) if sum(p[1] for p in t) / 3 > -0.1]
    cents = [_nrm(tuple(sum(p[k] for p in t) / 3 for k in range(3))) for t in tris]
    edges = [[_nrm((t[i][1] * t[(i + 1) % 3][2] - t[i][2] * t[(i + 1) % 3][1],
                    t[i][2] * t[(i + 1) % 3][0] - t[i][0] * t[(i + 1) % 3][2],
                    t[i][0] * t[(i + 1) % 3][1] - t[i][1] * t[(i + 1) % 3][0])) for i in range(3)] for t in tris]
    kinds = []
    for ce in cents:
        az = (math.degrees(math.atan2(ce[2], ce[0])) + 360) % 360
        el = math.degrees(math.asin(max(-1.0, min(1.0, ce[1]))))
        k = "mesh" if el < 30 and rng.random() < mesh else "glass"
        for (baz, bel, spread) in broken:
            if _angd(az, baz) <= spread and abs(el - bel) <= spread * 0.7 and rng.random() < 0.8:
                k = "air"
        for (oaz, spread) in overgrown:
            if _angd(az, oaz) <= spread and el < 22 and rng.random() < 0.7:
                k = "leaf"
        kinds.append(k)
    shell = []
    ri = int(r) + 1
    for x in range(cx - ri, cx + ri + 1):
        for z in range(cz - ri, cz + ri + 1):
            for y in range(y0, y0 + ri + 1):
                dx, dy, dz = x - cx, y - y0, z - cz
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if not (r - 1 < d <= r) or not inb(c, x, y, z):
                    continue
                n = (dx / d, dy / d, dz / d)
                i = max(range(len(cents)), key=lambda j: n[0] * cents[j][0] + n[1] * cents[j][1] + n[2] * cents[j][2])
                e = min(abs(n[0] * en[0] + n[1] * en[1] + n[2] * en[2]) for en in edges[i]) * r
                vtx = min(math.dist(n, p) for p in tris[i]) * r
                k = kinds[i]
                if vtx < 1.0:
                    st = node if not (k == "air" and rng.random() < 0.5) else AIR
                elif e < edge_w:
                    st = frame if not (k == "air" and rng.random() < 0.35) else AIR
                elif k == "air":
                    st = S(STEEL_BARS) if rng.random() < 0.06 else AIR
                elif k == "leaf":
                    st = leaves("minecraft:jungle_leaves") if rng.random() < 0.8 else AIR
                elif k == "mesh":
                    st = S(STEEL_BARS)
                else:
                    st = panel
                put(c, x, y, z, st)
                shell.append((x, y, z))
    return shell


def _noise2(rng, sx, sz, cell=4):
    """Ruído suave determinístico (interpolação bilinear numa grade grossa), valores em 0..1."""
    gx, gz = sx // cell + 2, sz // cell + 2
    grid = [[rng.random() for _ in range(gz)] for _ in range(gx)]

    def f(x, z):
        u, v = x / cell, z / cell
        i, j = int(u), int(v)
        fu, fv = u - i, v - j
        i, j = max(0, min(gx - 2, i)), max(0, min(gz - 2, j))
        a = grid[i][j] * (1 - fu) + grid[i + 1][j] * fu
        b = grid[i][j + 1] * (1 - fu) + grid[i + 1][j + 1] * fu
        return a * (1 - fv) + b * fv
    return f


ROCK = ("minecraft:stone", "minecraft:andesite", "minecraft:tuff", "minecraft:stone", "minecraft:cobblestone")


def rock_column(c, x, z, y1, y2, rng, top=None, streak=0.12):
    """Coluna de rocha estratificada de y1 a y2, com musgo e escorridos claros de guano (calcita)."""
    for y in range(y1, y2 + 1):
        band = ROCK[(y // 2 + (x + z) // 7) % len(ROCK)]
        if rng.random() < 0.1:
            band = "minecraft:mossy_cobblestone"
        put(c, x, y, z, band)
    if rng.random() < streak:
        for y in range(max(y1, y2 - rng.randint(2, 5)), y2 + 1):
            put(c, x, y, z, "minecraft:calcite")
    put(c, x, y2, z, top or rng.choice(["minecraft:moss_block", "minecraft:coarse_dirt", "minecraft:podzol",
                                        "minecraft:grass_block"]))


def giant_tree(c, x, z, g, h, rng, leaf="minecraft:jungle_leaves", log="minecraft:jungle_log"):
    """Árvore emergente 2x2 com sapopemas, galhos em camadas e copa larga sob a cúpula."""
    for dx in (0, 1):
        for dz in (0, 1):
            fill(c, x + dx, g + 1, z + dz, x + dx, g + h, z + dz, S(log, axis="y"))
    for (bx, bz, ax) in ((-1, 0, "x"), (2, 1, "x"), (0, -1, "z"), (1, 2, "z")):
        fill(c, x + bx, g + 1, z + bz, x + bx, g + rng.randint(2, 3), z + bz, S(log, axis="y"))
    for (yy, rr) in ((g + h - 6, 4), (g + h - 2, 5), (g + h + 1, 4), (g + h + 3, 2)):
        for dx in range(-rr - 1, rr + 2):
            for dz in range(-rr - 1, rr + 2):
                dd = math.hypot(dx - 0.5, dz - 0.5)
                if dd <= rr + rng.random() * 0.8 and is_air(c, x + dx, yy, z + dz):
                    put(c, x + dx, yy, z + dz, leaves(leaf))
                    if rng.random() < 0.08 and is_air(c, x + dx, yy - 1, z + dz):
                        put(c, x + dx, yy - 1, z + dz, S("minecraft:vine", north=dz < 0, south=dz > 0, east=dx > 1,
                                                          west=dx < 0, up=True))
        for (ddx, ddz, ax) in ((rr, 0, "x"), (-rr + 1, 1, "x"), (0, rr, "z"), (1, -rr + 1, "z")):
            k0 = 2 if ddx > 0 or ddz > 0 else -1
            for k in range(abs(ddx or ddz) - 1):
                px = x + (k0 + (k if ddx > 0 else -k) if ax == "x" else ddx)
                pz = z + (k0 + (k if ddz > 0 else -k) if ax == "z" else ddz)
                put(c, px, yy - 1, pz, S(log, axis=ax))


def spiral_tower(c, x, z, y1, y2, rng, mat=PLANK_STAIRS, post=TIMBER, cage=True):
    """Torre de escada em caracol 3x3 em volta de um poste (sobe no sentido horário), com gaiola de barras."""
    ring = [(0, -1, "east"), (1, -1, "south"), (1, 0, "south"), (1, 1, "west"), (0, 1, "west"), (-1, 1, "north"),
            (-1, 0, "north"), (-1, -1, "east")]
    fill(c, x, y1, z, x, y2 + 2, z, S(post, axis="y"))
    k = 0
    y = y1
    while y < y2:
        dx, dz, f = ring[k % 8]
        put(c, x + dx, y, z + dz, stair(mat, f))
        for yy in range(y + 1, y + 4):
            if inb(c, x + dx, yy, z + dz):
                put(c, x + dx, yy, z + dz, AIR)
        protect(c, (x + dx, y, z + dz), (x + dx, y + 1, z + dz), (x + dx, y + 2, z + dz))
        k += 1
        y += 1
    # patamar no topo: deixa abertas as duas últimas casas da rampa (altura livre)
    for j, (dx, dz, _) in enumerate(ring):
        if j in ((k - 1) % 8, (k - 2) % 8):
            fill(c, x + dx, y2, z + dz, x + dx, y2 + 2, z + dz, AIR)
        else:
            put(c, x + dx, y2, z + dz, PLANK)
    if cage:
        for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
            fill(c, x + dx, y1, z + dz, x + dx, y2 + 2, z + dz, S(post, axis="y"))
        for yy in range(y1 + 1, y2):
            for t in range(-1, 2):
                for (px, pz) in ((x + t, z - 2), (x + t, z + 2), (x - 2, z + t), (x + 2, z + t)):
                    if is_air(c, px, yy, pz) and (yy - y1) % 4 != 0:
                        put(c, px, yy, pz, S(STEEL_BARS))
        fill(c, x - 1, y1, z - 2, x, y1 + 2, z - 2, AIR)  # entrada da gaiola pelo norte, ao pé do 1º degrau
    return k


def canopy_walk(c, x1, z1, x2, z2, y, rng, width=3, gap=None, hang_max=None):
    """Passarela da copa ao longo de X ou Z (x1..x2 ou z1..z2, largura `width` a partir da linha), piso de
    araucária e guarda-corpo de cerca; tirantes de corrente até a estrutura acima ou poste até o chão.
    gap=(a, b): trecho desabado, com tábuas caídas e correntes soltas."""
    along_x = z1 == z2
    a, b = (x1, x2) if along_x else (z1, z2)
    g_floor = None
    for u in range(min(a, b), max(a, b) + 1):
        broke = gap is not None and gap[0] <= u <= gap[1]
        for w in range(width):
            x, z = (u, z1 + w) if along_x else (x1 + w, u)
            if broke:
                if rng.random() < 0.25:
                    put(c, x, y, z, slab(PLANK_SLAB, "top"))
                continue
            put(c, x, y, z, PLANK)
            edge = w in (0, width - 1)
            if edge and is_air(c, x, y + 1, z):
                put(c, x, y + 1, z, S("minecraft:jungle_fence"))
            if edge and u % 5 == 0:
                top = None
                for yy in range(y + 2, (hang_max or c.sy - 1) + 1):
                    if not is_air(c, x, yy, z):
                        top = yy
                        break
                if top is not None:
                    fill(c, x, y + 2, z, x, top - 1, z, S("minecraft:chain", axis="y", waterlogged=False))
                else:
                    yy = y - 1
                    while yy > 0 and is_air(c, x, yy, z):
                        put(c, x, yy, z, S(TIMBER, axis="y"))
                        yy -= 1
        if broke and g_floor is None:
            g_floor = u
    if gap:
        for u in (gap[0], gap[1]):
            for w in (0, width - 1):
                x, z = (u, z1 + w) if along_x else (x1 + w, u)
                fill(c, x, y - 3, z, x, y - 1, z, S("minecraft:chain", axis="y", waterlogged=False))


def debris_below(c, x1, z1, x2, z2, rng, n=10, items=None):
    """Tábuas, chapas e vidro caídos no chão (o primeiro bloco livre sobre o solo)."""
    items = items or [slab(PLANK_SLAB), slab(STEEL_SLAB), S(GLASS), S("minecraft:jungle_fence"), slab(PLANK_SLAB)]
    for _ in range(n):
        x, z = rng.randint(x1, x2), rng.randint(z1, z2)
        for y in range(c.sy - 2, 0, -1):
            if not is_air(c, x, y, z):
                if is_air(c, x, y + 1, z) and full_block(get(c, x, y, z)) and (x, y + 1, z) not in protected(c):
                    put(c, x, y + 1, z, rng.choice(items))
                break


def feeding_gantry(c, x, z, y1, y2, hook_y, rng, facing="south", length=5):
    """Pórtico de alimentação dos voadores: torre 2x2 de madeira de y1 a y2, braço em `facing` e corrente
    com gancho e caldeirão-balde pendurados em hook_y."""
    fdx, fdz = VEC[facing]
    for (dx, dz) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        fill(c, x + dx, y1, z + dz, x + dx, y2, z + dz, S(TIMBER, axis="y"))
    fill(c, x, y2 + 1, z, x + 1, y2 + 1, z + 1, PLANK)
    for k in range(1, length + 1):
        put(c, x + fdx * k, y2 + 1, z + fdz * k, S(TIMBER, axis="x" if fdx else "z"))
    ex, ez = x + fdx * length, z + fdz * length
    fill(c, ex, hook_y + 1, ez, ex, y2, ez, S("minecraft:chain", axis="y", waterlogged=False))
    put(c, ex, hook_y, ez, S("minecraft:tripwire_hook", attached=False, facing=facing, powered=False))
    put(c, ex, hook_y - 1, ez, "minecraft:cauldron")


def build_genesis_aviary_dome_a() -> StructureCanvas:
    """Cúpula do Céu (78x38x66). Cúpula geodésica de 27 blocos de raio sobre plinto de pedra reforçada, com
    nós petróleo, painéis de vidro no alto e malha de aço embaixo. Dentro: penhascos de nidificação a oeste
    com ninhos nos terraços, lago e riacho, árvore emergente central, torre em caracol e passarelas na copa
    até o mirante do penhasco e o pórtico de alimentação. A leste, posto dos tratadores com eclusa dupla.
    História: um temporal arrancou um setor do alto da cúpula e os voadores fugiram por ali. A eclusa ficou
    com a porta interna arrombada, a passarela sul desabou e a mata entrou pelos painéis baixos do norte."""
    rng = random.Random(1204041)
    g = 3
    c = canvas(78, 38, 66, g)
    mottle(c, g, rng, p=0.18)
    cx, cz, r = 32, 33, 27
    y0 = g + 3
    nz = _noise2(rng, 78, 66, 5)
    # --- plinto e piso interno
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            d = math.hypot(x - cx, z - cz)
            if r - 1.6 < d <= r + 0.4:
                fill(c, x, g + 1, z, x, y0 - 1, z, RSTONE if (x + z) % 9 else RTILES)
                put(c, x, g, z, RSTONE)
            elif r + 0.4 < d <= r + 1.5:
                put(c, x, g, z, GPATH if rng.random() < 0.8 else "minecraft:coarse_dirt")
    shell = geodesic_dome(c, cx, cz, y0, r, rng, broken=[(215, 62, 22)], overgrown=[(270, 30)])
    protect(c, *shell)  # o intemperismo não mexe na casca: os danos já estão desenhados
    # --- penhascos de nidificação (oeste): terraços de 3 em 3 blocos encostados na cúpula
    heights = {}
    for x in range(cx - r + 1, cx - 3):
        for z in range(cz - 18, cz + 19):
            d = math.hypot(x - cx, z - cz)
            if d > r - 1.5:
                continue
            u = max(0.0, min(1.0, (cx - 4 - x) / (r - 8)))
            wz = max(0.0, 1 - ((z - cz) / 18.5) ** 2)
            hh = 20 * u ** 0.9 * wz ** 0.6 + (nz(x, z) - 0.5) * 6
            cap = (y0 + math.sqrt(max(0, r * r - d * d)) - 4) - g
            hh = min(hh, cap)
            if hh < 1.5:
                continue
            hq = int(hh // 3 * 3) or 1
            heights[x, z] = g + hq
    # mirante do penhasco no nível da passarela
    W = g + 13
    for x in range(12, 18):
        for z in range(28, 35):
            if (x, z) in heights or x >= 14:
                heights[x, z] = W
    for (x, z), top in heights.items():
        rock_column(c, x, z, g + 1, top, rng)
    # gruta no pé do penhasco, com o ninho mais antigo e um baú dos tratadores
    for x in range(13, 28):
        for z in range(38, 43):
            if (x, z) in heights and ((x < 18 and heights[x, z] > g + 4) or z in (40, 41)):
                fill(c, x, g + 1, z, x, g + 3, z, AIR)
                put(c, x, g, z, "minecraft:coarse_dirt")
                protect(c, (x, g + 1, z), (x, g + 2, z))
    put(c, 14, g + 1, 40, S("minecraft:white_candle", candles="3", lit=False, waterlogged=False))
    loot_at(c, 13, g + 1, 39, "p12_genesis_aviary", facing="east")
    put(c, 15, g + 1, 41, S(BONE, axis="x"))
    # ninhos nos terraços (procura patamares planos)
    nests = 0
    for (x, z) in sorted(heights, key=lambda p: (-heights[p], p)):
        if nests >= 4:
            break
        top = heights[x, z]
        if top < g + 6 or top == W:
            continue
        if all(heights.get((x + dx, z + dz)) == top for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) and \
                all(is_air(c, x + dx, top + 2, z + dz) for dx in range(-1, 2) for dz in range(-1, 2)):
            if all(math.hypot(x - a, z - b) > 6 for a, b in getattr(c, "_nests", [])):
                nest(c, x, z, top, rng, 2)
                c._nests = getattr(c, "_nests", []) + [(x, z)]
                nests += 1
    # --- lago ao pé do penhasco e riacho até a grelha leste
    for x in range(cx - 12, cx + 4):
        for z in range(cz + 4, cz + 17):
            e = ((x - (cx - 4)) / 7.5) ** 2 + ((z - (cz + 10)) / 5.5) ** 2
            if e <= 1 and (x, z) not in heights:
                put(c, x, g, z, "minecraft:water")
                put(c, x, g - 1, z, "minecraft:water" if e < 0.45 else "minecraft:mud")
                put(c, x, g - 2, z, "minecraft:clay")
                if rng.random() < 0.06:
                    put(c, x, g + 1, z, "minecraft:lily_pad")
            elif e <= 1.35 and (x, z) not in heights:
                put(c, x, g, z, "minecraft:mud" if rng.random() < 0.6 else "minecraft:grass_block")
    sx_ = cx + 4
    sz_ = cz + 10
    while sx_ < cx + r - 1:
        for w in (0, 1):
            put(c, sx_, g, sz_ + w, "minecraft:water")
            put(c, sx_, g - 1, sz_ + w, "minecraft:gravel")
            fill(c, sx_, g + 1, sz_ + w, sx_, g + 2, sz_ + w, AIR)
        sx_ += 1
        if rng.random() < 0.25:
            sz_ += rng.choice((-1, 1))
            sz_ = max(cz + 6, min(cz + 14, sz_))
    for w in (0, 1):
        for xx in range(sx_, sx_ + 3):
            if get(c, xx, g + 1, sz_ + w) == RSTONE or get(c, xx, g + 1, sz_ + w) == RTILES:
                put(c, xx, g + 1, sz_ + w, S("minecraft:iron_bars"))
    # --- árvore emergente central e plataforma
    tx, tz = 33, 27
    giant_tree(c, tx, tz, g, 17, rng)
    for x in range(tx - 3, tx + 5):
        for z in range(tz - 3, tz + 5):
            if is_air(c, x, W, z) or get(c, x, W, z).endswith("leaves"):
                put(c, x, W, z, PLANK)
            if (x in (tx - 3, tx + 4) or z in (tz - 3, tz + 4)) and is_air(c, x, W + 1, z):
                put(c, x, W + 1, z, S("minecraft:jungle_fence"))
            if (x, z) in ((tx - 3, tz - 3), (tx + 4, tz - 3), (tx - 3, tz + 4), (tx + 4, tz + 4)):
                fill(c, x, g + 1, z, x, W - 1, z, S(TIMBER, axis="y"))
    for x in range(tx - 2, tx + 4):
        for z in range(tz - 2, tz + 4):
            if x in (tx - 2, tx + 3) or z in (tz - 2, tz + 3):
                for yy in (W + 1, W + 2):
                    if get(c, x, yy, z).endswith("leaves"):
                        put(c, x, yy, z, AIR)
    # --- torre em caracol junto à eclusa e passarelas
    ttx, ttz = 51, 30
    spiral_tower(c, ttx, ttz, g + 1, W, rng)
    for (px, pz) in ((ttx - 2, ttz - 1), (ttx - 2, ttz), (ttx - 2, ttz + 1)):
        for yy in range(W - 2, W + 3):
            put(c, px, yy, pz, AIR)
    canopy_walk(c, tx + 5, ttz - 1, ttx - 2, ttz - 1, W, rng)            # torre → árvore
    canopy_walk(c, 17, 29, tx - 4, 29, W, rng)                            # árvore → mirante
    canopy_walk(c, tx, tz + 5, tx, 52, W, rng, gap=(41, 45))              # árvore → alimentação (desabada)
    for (x, z) in [(tx - 3, 29), (tx - 3, 30), (tx - 3, 31), (tx + 4, 29), (tx + 4, 30), (tx + 4, 31),
                   (tx, tz + 4), (tx + 1, tz + 4), (tx + 2, tz + 4)]:
        put(c, x, W + 1, z, AIR)
    debris_below(c, tx - 1, 40, tx + 3, 46, rng, 12)
    # mirante: abrigo de observação no penhasco
    fill(c, 13, W + 1, 29, 13, W + 4, 33, S(TIMBER, axis="y"))
    for z in range(29, 34):
        put(c, 13, W + 1, z, PLANK)
        put(c, 13, W + 2, z, GLASS if z % 2 else PLANK)
    hip_roof(c, 12, 28, 17, 34, W + 4, max_k=2, top=THATCH_BLOCK)
    for z in (29, 33):
        fill(c, 16, W + 1, z, 16, W + 3, z, S(TIMBER, axis="y"))
    bench(c, 14, W + 1, 31, "east", 2, "jungle")
    put(c, 15, W + 1, 30, S("cluttered:book_open", facing="east", waterlogged=False))
    # pórtico de alimentação e plataforma sul
    fill(c, tx - 2, W, 53, tx + 4, W, 56, PLANK)
    for (x, z) in ((tx - 2, 53), (tx + 4, 53), (tx - 2, 56), (tx + 4, 56)):
        fill(c, x, g + 1, z, x, W - 1, z, S(TIMBER, axis="y"))
    for x in range(tx - 2, tx + 5):
        put(c, x, W + 1, 56, S("minecraft:jungle_fence"))
    feeding_gantry(c, tx + 3, 55, W + 1, W + 4, g + 4, rng, "west", 6)
    put(c, tx + 1, W + 1, 54, S("minecraft:barrel", facing="up", open=True))
    loot_at(c, tx - 1, W + 1, 55, "p12_genesis_aviary", facing="east", barrel=True)
    for _ in range(14):
        x, z = rng.randint(tx - 8, tx + 6), rng.randint(46, 56)
        if get(c, x, g, z) in SOILS and is_air(c, x, g + 1, z):
            put(c, x, g + 1, z, rng.choice([S(BONE, axis="x"), "minecraft:bone_block", "minecraft:white_carpet",
                                             S("minecraft:skeleton_skull", rotation=str(rng.randint(0, 15)))]))
    # escada de serviço no poste noroeste: com a passarela desabada, é o único acesso à plataforma
    for yy in range(g + 1, W + 1):
        put(c, tx - 1, yy, 53, S("minecraft:ladder", facing="east", waterlogged=False))
    # --- eclusa dupla e posto dos tratadores (leste)
    for (x, y, z) in shell:
        if 55 <= x <= 61 and 30 <= z <= 36 and y <= g + 6:
            put(c, x, y, z, AIR)
    fill(c, 55, g, 30, 61, g, 36, RTILES)
    walls(c, 55, g + 1, 30, 61, g + 5, 36, RSTONE)
    fill(c, 56, g + 1, 31, 60, g + 4, 35, AIR)
    fill(c, 55, g + 6, 30, 61, g + 6, 36, slab(STEEL_SLAB))
    for z in (32, 33, 34):
        fill(c, 55, g + 1, z, 55, g + 3, z, AIR)
    fill(c, 58, g + 1, 31, 58, g + 4, 35, STEEL_BLOCK)
    fill(c, 58, g + 1, 33, 58, g + 2, 33, AIR)
    door(c, 58, g + 1, 33, JR + "security_door", "west")                  # porta do meio, ainda de pé
    for (x, z) in ((56, 31), (57, 35), (56, 34)):                          # restos da porta interna arrombada
        put(c, x, g + 1, z, slab(STEEL_SLAB))
    put(c, 55, g + 4, 33, AIR)
    claw_marks(c, 59, g + 2, 30, "x", length=3)
    for (x, z) in ((57, 32), (59, 34), (60, 32)):
        put(c, x, g + 4, z, RED_LAMP)
    put(c, 60, g + 1, 31, S("minecraft:lever", face="wall", facing="south", powered=False))
    st = Building(c, 61, 22, 76, 44, g, 2, 5, PAVILION, rng)
    st.shell()
    st.windows(sides=("north", "south", "east"), pattern="pairs")
    st.curtain_wall("west", 24, 30, floors=[1])
    st.curtain_wall("west", 36, 42, floors=[1])
    st.entrance("south", 68, 2)
    fill(c, 61, g + 1, 33, 62, g + 2, 33, AIR)
    door(c, 61, g + 1, 33, JR + "security_door", "east")
    protect(c, (62, g + 1, 33), (62, g + 2, 33))
    core = st.stair_core(69, 23, "x")
    rooms_floor(c, st, 0, ["office", "storage", "kitchen", "locker", "clinic"], core,
                loot_rooms=["p12_genesis_armory", "p12_genesis_vet"])
    y1 = st.fy(1) + 1
    monitor_wall(c, 63, 67, 23, y1, "south", rng, h=2)
    console_row(c, 64, 67, 26, y1, "north", rng)
    wall_map(c, 75, y1, 34, 40, rng, plane="z", h=3)
    for _ in range(6):
        x, z = rng.randint(64, 74), rng.randint(34, 42)
        if is_air(c, x, y1, z):
            put(c, x, y1, z, rng.choice(["minecraft:white_carpet", S("cluttered:book_open", facing="north",
                                                                          waterlogged=False)]))
    loot_at(c, 74, y1, 42, "p12_genesis_aviary", facing="west")
    hip_low(c, 60, 21, 77, 45, st.top + 1)
    ny = max(y for y in range(c.sy) if not is_air(c, 72, y, 32))
    nest(c, 72, 32, ny, rng, 2)                                             # um casal fez ninho no telhado
    for x in (64, 72):
        fill(c, x, g + 1, 47, x, g + 9, 47, S(TIMBER, axis="y"))
    emblem(c, 65, g + 3, 47, "x", bg=PLANK)
    fill(c, 64, g + 10, 47, 72, g + 10, 47, slab(PLANK_SLAB))
    # --- entorno: trilha, placa, jipe capotado, tochas
    lay_path(c, 67, 45, 69, 65, g)
    signboard(c, 64, g, 50, "east", 3)
    jeep(c, 72, g, 55, "north", rng, overturned=True)
    for z in (49, 55, 61):
        tiki(c, 66, g, z)
        tiki(c, 70, g, z, lit=False)
    footprints(c, 60, 24, g, "north", 3, rng, big=False)
    flora(c, 0, 0, 77, 65, g, rng, 0.3)
    trees(c, g, rng, [(30, 10), (40, 14), (22, 44), (44, 46), (26, 52), (46, 22), (3, 3), (74, 4), (3, 62), (60, 62),
                      (74, 16), (2, 30)])
    weather(c, rng, 0.45, climate="tropical", glass_loss=0.04, roof_holes=False)
    protect_water(c)
    return done(c)


def rock_stack(c, cx, cz, g, r, top, rng, flat=False):
    """Torre de rocha afunilada (chaminé de nidificação) de g+1 até `top`, com escorridos e trepadeiras.
    Devolve as células do topo."""
    tops = []
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if d > r + 0.3:
                continue
            if flat:
                yt = top
            else:
                yt = top - int(max(0.0, d - r * 0.45) * 1.6) - rng.randint(0, 1)
            if yt <= g:
                continue
            rock_column(c, x, z, g + 1, yt, rng, top="minecraft:moss_block" if flat else None)
            tops.append((x, yt, z))
            if d > r - 1 and rng.random() < 0.25:
                for (dx, dz, side) in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
                    vx, vz = x + dx, z + dz
                    if math.hypot(vx - cx, vz - cz) > r + 0.3:
                        for y in range(yt - rng.randint(2, 6), yt + 1):
                            if is_air(c, vx, y, vz):
                                put(c, vx, y, vz, S("minecraft:vine", **{side: True}))
                        break
    return tops


def build_genesis_aviary_dome_b() -> StructureCanvas:
    """Tenda das Asas (86x36x50). Viveiro de malha de aço tensionada sobre mastros, cobrindo um vale com riacho
    e chaminés de rocha onde os voadores faziam ninho. A oeste, posto dos tratadores sobre palafitas; dele sai a
    passarela da copa, que entra na tenda por uma eclusa de portões, passa pelo mirante da rocha grande e
    cruza o riacho até o pórtico de alimentação. História: o mastro central cedeu numa tempestade, caiu atravessado
    sobre o riacho e rasgou a malha; os voadores saíram pelo rasgo. A ponte perdeu o vão do meio e os tratadores
    barricaram o portão de serviço pelo lado de dentro antes de abandonar o posto."""
    rng = random.Random(1204042)
    g = 3
    c = canvas(86, 36, 50, g)
    mottle(c, g, rng, p=0.2)
    tcx, tcz, ta, tb = 50.5, 24.5, 32.5, 21.5
    edge_h = g + 11
    W = g + 7

    def fshape(x, z):
        return ((x - tcx) / ta) ** 4 + ((z - tcz) / tb) ** 4

    inside = {(x, z) for x in range(c.sx) for z in range(c.sz) if fshape(x, z) <= 1}
    # --- riacho com nascente a oeste e poço a leste (água explícita, toda dentro da peça)
    def zc(x):
        return 31 + 3.5 * math.sin((x - 18) / 8)

    river = set()
    for x in range(21, 81):
        for z in range(18, 44):
            dz = abs(z - zc(x))
            pond = ((x - 24) / 4) ** 2 + ((z - zc(24)) / 4.5) ** 2 <= 1 or ((x - 77) / 4.5) ** 2 + ((z - zc(77)) / 5) ** 2 <= 1
            if dz <= 2.2 or pond:
                fill(c, x, g, z, x, g + 3, z, AIR)
                put(c, x, g - 1, z, "minecraft:water")
                put(c, x, g - 2, z, "minecraft:water" if dz <= 1.2 or pond else "minecraft:gravel")
                put(c, x, g - 3, z, "minecraft:clay" if rng.random() < 0.4 else "minecraft:gravel")
                river.add((x, z))
                if rng.random() < 0.04:
                    put(c, x, g, z, "minecraft:lily_pad")
            elif dz <= 3.6 and (x, z) not in river:
                fill(c, x, g, z, x, g + 2, z, AIR)
                put(c, x, g - 1, z, rng.choice(["minecraft:gravel", "minecraft:mud", "minecraft:coarse_dirt",
                                                "minecraft:mud", "minecraft:moss_block"]))
    # --- chaminés de rocha (a grande vira mirante no nível da passarela)
    s1 = rock_stack(c, 42, 21, g, 4.5, W, rng, flat=True)
    nest_tops = []
    for (sx_, sz_, r_, top) in ((64, 31, 3.5, g + 15), (75, 14, 3.0, g + 17), (30, 39, 2.5, g + 11)):
        tops = rock_stack(c, sx_, sz_, g, r_, top, rng)
        nest_tops.append((sx_, sz_, max(t[1] for t in tops)))
    # --- mastros e lona de malha
    masts = [(34, 21, g + 26), (68, 19, g + 26), (76, 35, g + 22), (24, 33, g + 19)]
    fallen = (52, 30, g + 28)
    perim = []
    for k in range(14):
        ang = 2 * math.pi * k / 14
        px = round(tcx + ta * 0.985 * math.copysign(abs(math.cos(ang)) ** 0.5, math.cos(ang)))
        pz = round(tcz + tb * 0.985 * math.copysign(abs(math.sin(ang)) ** 0.5, math.sin(ang)))
        perim.append((px, pz, edge_h + 2))
    hmap = {}
    for (x, z) in inside:
        cone = max([edge_h] + [H - 0.62 * math.hypot(x - mx, z - mz) for mx, mz, H in masts] +
                   [edge_h - 2 - 0.3 * math.hypot(x - fallen[0], z - fallen[1])])
        t = min(1.0, (1 - fshape(x, z)) * 2.6)
        hmap[x, z] = int(round(edge_h + (cone - edge_h) * t))
    tear = {(x, z) for (x, z) in inside if math.hypot(x - fallen[0], z - fallen[1]) <= 6.5 + rng.random() * 2.5}
    for (x, z), h in hmap.items():
        if (x, z) in tear:
            if rng.random() < 0.18:                                   # malha rasgada pendurada na borda do rasgo
                fill(c, x, h - rng.randint(1, 4), z, x, h, z, S(STEEL_BARS))
            continue
        lo = min(hmap.get((x + dx, z + dz), h) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        fill(c, x, min(lo + 1, h), z, x, h, z, S(STEEL_BARS))
    # chapéus de lona branca no topo dos mastros e cabos radiais de aço até os mastros do contorno
    for (mx, mz, H) in masts:
        for (x, z), h in hmap.items():
            if (x, z) in tear:
                continue
            d = math.hypot(x - mx, z - mz)
            if d <= 4.5:
                put(c, x, h, z, "minecraft:white_concrete" if d > 1.2 else STEEL_BLOCK)
        for (px, pz, _) in perim:
            L = math.hypot(px - mx, pz - mz)
            if L > 34:
                continue
            for k in range(int(L * 2)):
                x, z = round(mx + (px - mx) * k / (L * 2)), round(mz + (pz - mz) * k / (L * 2))
                if (x, z) in hmap and (x, z) not in tear and math.hypot(x - mx, z - mz) > 4.5:
                    put(c, x, hmap[x, z], z, STEEL_BLOCK)
    # parede de malha no contorno, sobre sapata de pedra (grade de ferro onde passa a água)
    edge_cells = [(x, z) for (x, z) in inside if any((x + dx, z + dz) not in inside
                                                      for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for (x, z) in edge_cells:
        put(c, x, g + 1, z, RSTONE)
        fill(c, x, g + 2, z, x, hmap[x, z], z, S(STEEL_BARS))
    for (mx, mz, H) in masts + perim:
        fill(c, mx - 1, g + 1, mz - 1, mx + 1, g + 1, mz + 1, RSTONE)
        fill(c, mx, g + 1, mz, mx, H, mz, STEEL_BLOCK)
        put(c, mx, H + 1, mz, WARN_LAMP)
        if H > edge_h + 4:
            for (dx, dz, ax) in ((1, 0, "x"), (-1, 0, "x"), (0, 1, "z"), (0, -1, "z")):
                put(c, mx + dx, H - 2, mz + dz, S("minecraft:chain", axis=ax, waterlogged=False))
    # mastro caído atravessando o riacho, base rachada
    fx, fz, _ = fallen
    fill(c, fx - 1, g + 1, fz - 1, fx + 1, g + 1, fz + 1, "minecraft:cracked_stone_bricks")
    put(c, fx, g + 2, fz, STEEL_BLOCK)
    ang = math.radians(205)
    for k in range(2, 24):
        x, z = round(fx + math.cos(ang) * k), round(fz + math.sin(ang) * k)
        if not inb(c, x, g, z) or k in (11, 12):
            continue
        y = g if (x, z) in river else g + 1
        while y > 1 and is_air(c, x, y - 1, z) and (x, z) not in river:
            y -= 1
        put(c, x, y, z, STEEL_BLOCK)
        if k == 23:
            put(c, x, y + 1, z, WARN_LAMP)
    debris_below(c, fx - 8, fz - 8, fx + 8, fz + 8, rng, 16,
                 items=[S(STEEL_BARS), slab(STEEL_SLAB), S("minecraft:chain", axis="x", waterlogged=False)])
    # ninho de um casal no meio dos destroços, e ninhos no alto das chaminés
    nest(c, fx + 4, fz - 5, g, rng, 2)
    for (sx_, sz_, yt) in nest_tops:
        nest(c, sx_, sz_, yt, rng, 2)
    # --- posto dos tratadores sobre palafitas (oeste)
    st = Building(c, 2, 8, 15, 22, W, 1, 5, PAVILION, rng)
    st.shell()
    st.windows(sides=("north", "west", "south"), pattern="pairs")
    st.curtain_wall("east", 10, 13, floors=[0])
    st.curtain_wall("east", 17, 20, floors=[0])
    for x in range(2, 16, 4):
        for z in (8, 22):
            fill(c, x, g + 1, z, x, W - 1, z, S(TIMBER, axis="y"))
    for z in range(8, 23, 7):
        for x in (2, 15):
            fill(c, x, g + 1, z, x, W - 1, z, S(TIMBER, axis="y"))
    for x in range(3, 15):
        if x % 4 == 2:
            continue
        put(c, x, W - 1, 8, S("minecraft:jungle_fence"))
        put(c, x, W - 1, 22, S("minecraft:jungle_fence"))
    rooms_floor(c, st, 0, ["office", "locker", "clinic", "kitchen"],
                loot_rooms=["p12_genesis_aviary", "p12_genesis_armory", "p12_genesis_vet"])
    hip_roof(c, 1, 7, 16, 23, st.top, max_k=4, top=THATCH_BLOCK)
    # escada externa e patamar ao sul
    stair_run(c, 4, g + 1, 30, "north", W - g, PLANK_STAIRS, width=2, support=None)
    deck(c, 3, 23, 6, 24, W, PLANK, posts=True, g=g, gaps={(4, 24), (5, 24), (4, 23), (5, 23)})
    fill(c, 4, W + 1, 21, 5, W + 2, 22, AIR)
    door(c, 4, W + 1, 21, PAVILION.door, "south", "left")
    door(c, 5, W + 1, 21, PAVILION.door, "south", "right")
    protect(c, (4, W + 1, 22), (5, W + 1, 22), (4, W + 2, 22), (5, W + 2, 22))
    claw_marks(c, 15, W + 2, 11, "z", length=3)
    # --- passarela da copa: posto → eclusa → mirante → ponte → pórtico
    fill(c, 14, W + 1, 15, 15, W + 2, 15, AIR)
    door(c, 14, W + 1, 15, PAVILION.door, "east")
    protect(c, (15, W + 1, 15), (15, W + 2, 15))
    canopy_walk(c, 15, 14, 60, 14, W, rng)
    # eclusa de portões na parede da tenda (o portão externo ficou aberto)
    wall_x = min(x for (x, z) in edge_cells if z == 15)
    for gx, open_ in ((wall_x, True), (wall_x + 4, False)):
        for z in (14, 15, 16):
            fill(c, gx, W + 1, z, gx, W + 3, z, AIR)
        put(c, gx, W + 1, 14, S(STEEL_BARS))
        put(c, gx, W + 1, 16, S(STEEL_BARS))
        put(c, gx, W + 1, 15, S("immersiveengineering:steel_fence_gate", facing="east", in_wall=False, open=open_))
        fill(c, gx, W + 4, 14, gx, W + 4, 16, STEEL_BLOCK)
    for x in range(wall_x, wall_x + 5):
        for z in (14, 16):
            fill(c, x, W + 2, z, x, W + 3, z, S(STEEL_BARS))
        fill(c, x, W + 4, 14, x, W + 4, 16, S(STEEL_BARS))
    placard(c, wall_x - 1, W + 3, 13, "west", "orange")
    # mirante no topo da rocha grande
    for (x, y, z) in s1:
        if math.hypot(x - 42, z - 21) > 3.6 and z > 16:
            put(c, x, y + 1, z, S("minecraft:jungle_fence"))
    bench(c, 41, W + 1, 22, "south", 3, "jungle")
    signboard(c, 44, W - 1, 24, "north", 2, ("cyan", "orange"), posts=False, h=1)
    # ponte sobre o riacho, sem o vão do meio
    zr = int(zc(59))
    canopy_walk(c, 58, 17, 58, 41, W, rng, gap=(zr - 1, zr + 1))
    fill(c, 55, W, 42, 62, W, 45, PLANK)
    for x in range(55, 63):
        put(c, x, W + 1, 45, S("minecraft:jungle_fence"))
    for z in range(42, 46):
        put(c, 55, W + 1, z, S("minecraft:jungle_fence"))
        put(c, 62, W + 1, z, S("minecraft:jungle_fence"))
    for (x, z) in ((55, 42), (62, 42), (55, 45), (62, 45)):
        fill(c, x, g + 1, z, x, W - 1, z, S(TIMBER, axis="y"))
    feeding_gantry(c, 60, 43, W + 1, W + 3, g + 3, rng, "west", 7)
    fill(c, 55, g + 1, 43, 55, W - 1, 43, S(TIMBER, axis="y"))          # escada de mão de serviço
    for y in range(g + 1, W + 1):
        put(c, 54, y, 43, S("minecraft:ladder", facing="west", waterlogged=False))
    put(c, 55, W + 1, 43, AIR)
    protect(c, (54, W + 1, 43), (55, W + 1, 43))
    loot_at(c, 56, W + 1, 44, "p12_genesis_aviary", facing="east", barrel=True)
    put(c, 57, W + 1, 44, S("minecraft:barrel", facing="up", open=True))
    # --- portão de serviço ao sul, barricado por dentro
    gz = max(z for (x, z) in edge_cells if x == 46)
    for x in range(45, 48):
        for zz in range(gz - 1, gz + 1):
            fill(c, x, g + 1, zz, x, g + 4, zz, AIR)
    for x in range(44, 49):
        put(c, x, g + 5, gz, STEEL_BLOCK)
    barricade(c, 43, gz - 3, 49, gz - 3, g, rng)
    lay_path(c, 45, gz, 47, 49, g)
    jeep(c, 52, g, 47, "east", rng, overturned=True)
    # --- chão do vale: ossos de peixe, poças e mata
    for _ in range(16):
        x, z = rng.randint(54, 74), rng.randint(24, 40)
        if get(c, x, g, z) in SOILS and is_air(c, x, g + 1, z):
            put(c, x, g + 1, z, rng.choice([S(BONE, axis="z"), "minecraft:white_carpet",
                                             S("minecraft:skeleton_skull", rotation=str(rng.randint(0, 15)))]))
    footprints(c, 30, 26, g, "east", 4, rng, big=False)
    puddles(c, 22, 6, 80, 44, g, rng, 0.03)
    flora(c, 0, 0, 85, 49, g, rng, 0.32)
    trees(c, g, rng, [(36, 30), (48, 13), (70, 40), (28, 12), (60, 10), (80, 26)], kinds=("jungle", "palm", "ginkgo"))
    edge_jungle(c, g, rng, 3, 10, keep=[(0, 6, 17, 30), (43, 44, 55, 49)])
    weather(c, rng, 0.45, climate="tropical", glass_loss=0.05, roof_holes=False)
    protect_water(c)
    return done(c)


# =============================================================================
# === SPECS ===
# =============================================================================

from .loot import _bonus_pool, _pool  # noqa: E402  (só leitura: formato das tabelas)

EXTRA_LOOT: dict[str, dict] = {
    "p12_genesis_armory": {"type": "minecraft:chest", "pools": [
        _pool(3, 5, [("jurassicreborn:dart_tranquilizer", 24, 4, 12), ("jurassicreborn:tracker_dart", 12, 1, 3),
                     ("jurassicreborn:fine_net", 10, 1, 2), ("jurassicreborn:plaster_and_bandage", 16, 2, 5),
                     ("minecraft:bread", 14, 2, 5), ("minecraft:spyglass", 4, 1, 1)]),
        _bonus_pool([("jurassicreborn:dart_gun", 30), (None, 70)]),
    ]},
    "p12_genesis_canteen": {"type": "minecraft:chest", "pools": [
        _pool(3, 6, [("jurassicreborn:fun_fries", 16, 1, 4), ("jurassicreborn:oiled_potato_strips", 14, 1, 4),
                     ("jurassicreborn:wild_potato_cooked", 18, 2, 6), ("minecraft:bread", 18, 2, 6),
                     ("minecraft:cooked_chicken", 12, 1, 4), ("minecraft:melon_slice", 12, 2, 8),
                     ("jurassicreborn:lunch_box", 4, 1, 1)]),
    ]},
    "p12_genesis_workshop": {"type": "minecraft:chest", "pools": [
        _pool(3, 5, [("jurassicreborn:car_tire", 8, 1, 2), ("jurassicreborn:iron_rod", 14, 2, 6),
                     ("jurassicreborn:steel_nugget", 18, 4, 12), ("jurassicreborn:steel_ingot", 10, 1, 3),
                     ("jurassicreborn:corrugated_steel", 14, 4, 10), ("minecraft:iron_ingot", 14, 2, 6),
                     ("minecraft:chain", 12, 2, 6), ("minecraft:redstone", 10, 3, 8)]),
        _bonus_pool([("jurassicreborn:basic_circuit", 20), (None, 80)]),
    ]},
    "p12_genesis_vet": {"type": "minecraft:chest", "pools": [
        _pool(3, 5, [("jurassicreborn:plaster_and_bandage", 20, 2, 6), ("jurassicreborn:empty_syringe", 18, 2, 5),
                     ("jurassicreborn:empty_test_tube", 14, 2, 4), ("minecraft:wheat", 16, 6, 16),
                     ("minecraft:hay_block", 10, 1, 3), ("jurassicreborn:rhamnus_salicifolius_berries", 10, 2, 6),
                     ("jurassicreborn:field_guide", 6, 1, 1)]),
        _bonus_pool([("minecraft:golden_carrot", 25), ("jurassicreborn:amber", 15), (None, 60)]),
    ]},
    "p12_genesis_fossil": {"type": "minecraft:chest", "pools": [
        _pool(2, 4, [("jurassicreborn:amber", 18, 1, 2), ("jurassicreborn:amber_mosquito", 8, 1, 1),
                     ("jurassicreborn:amber_aphid", 8, 1, 1), ("jurassicreborn:plant_fossil", 18, 1, 3),
                     ("jurassicreborn:plaster_and_bandage", 16, 2, 4), ("jurassicreborn:field_guide", 8, 1, 1)]),
        _bonus_pool([("jurassicreborn:bones/triceratops_horn", 14), ("jurassicreborn:bones/velociraptor_claw", 12),
                     ("jurassicreborn:bones/parasaurolophus_skull", 12), ("jurassicreborn:bones/gallimimus_leg_bones", 12),
                     ("jurassicreborn:bones/dilophosaurus_skull", 10), ("jurassicreborn:bones/compsognathus_skull", 12),
                     (None, 28)]),
    ]},
}

COMPLEX_TABLES = ["p12_genesis_genetics", "p12_genesis_visitor", "p12_genesis_armory", "p12_genesis_canteen",
                  "p12_genesis_workshop", "p12_genesis_vet", "p12_genesis_fossil"]

VISITOR_TABLES = ["p12_genesis_canteen", "p12_genesis_fossil", "p12_genesis_genetics", "p12_genesis_armory"]

AVIARY_TABLES = ["p12_genesis_armory", "p12_genesis_vet"]

GENESIS_SPECS: list[dict] = [
    {
        "id": "genesis_island_complex",
        "category": "genesis",
        "title": "Complexo Insular Gênese (centro de operações, estradas e alas)",
        "biomes": GENESIS_TROPICAL_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -(GJ + 1),
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 3,
        "max_distance_from_center": 116,
        "ignore_waterlogging": False,
        "spacing": 80,
        "separation": 36,
        "salt": 120401,
        "loot_table": "ascension:chests/p12_genesis_ops",
        "additional_loot_tables": [f"ascension:chests/{t}" for t in COMPLEX_TABLES],
        "elements": [("genesis_ops_hub", 1, build_genesis_ops_hub)],
        "extra_pools": {
            "genesis_roads": {"fallback": "minecraft:empty", "elements": [
                ("genesis_road_fenced", 3, build_genesis_road_fenced),
                ("genesis_road_breach", 3, build_genesis_road_breach),
                ("genesis_road_culvert", 2, build_genesis_road_culvert)]},
            "genesis_junctions": {"fallback": "minecraft:empty", "elements": [
                ("genesis_junction_a", 1, build_genesis_junction_a),
                ("genesis_junction_b", 1, build_genesis_junction_b)]},
            "genesis_wings": {"fallback": "minecraft:empty", "elements": [
                ("genesis_wing_genetics", 3, build_genesis_wing_genetics),
                ("genesis_wing_herbivore", 3, build_genesis_wing_herbivore),
                ("genesis_wing_vet", 3, build_genesis_wing_vet),
                ("genesis_wing_maintenance", 2, build_genesis_wing_maintenance),
                ("genesis_wing_bunker", 2, build_genesis_wing_bunker)]},
            "genesis_terminators": {"fallback": "minecraft:empty", "elements": [
                ("genesis_term_gate", 2, build_genesis_term_gate),
                ("genesis_term_washout", 2, build_genesis_term_washout),
                ("genesis_term_overlook", 2, build_genesis_term_overlook)]},
        },
    },
    {
        "id": "genesis_visitor_center",
        "category": "genesis",
        "title": "Centro de Visitantes Gênese (rotunda da amonite ou salão do tempo profundo)",
        "biomes": GENESIS_TROPICAL_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -3,
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 72,
        "separation": 32,
        "salt": 120402,
        "loot_table": "ascension:chests/p12_genesis_visitor",
        "additional_loot_tables": [f"ascension:chests/{t}" for t in VISITOR_TABLES],
        "elements": [("genesis_visitor_center_a", 3, build_genesis_visitor_a),
                     ("genesis_visitor_center_b", 2, build_genesis_visitor_b)],
    },
    {
        "id": "genesis_aviary_dome",
        "category": "genesis",
        "title": "Viveiro Gênese (cúpula geodésica do céu ou tenda de malha das asas)",
        "biomes": GENESIS_TROPICAL_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": -4,  # as duas variantes têm o chão na camada g = 3
        "terrain_adaptation": "beard_thin",
        "jigsaw_size": 1,
        "max_distance_from_center": 64,
        "ignore_waterlogging": False,
        "spacing": 70,
        "separation": 30,
        "salt": 120403,
        "loot_table": "ascension:chests/p12_genesis_aviary",
        "additional_loot_tables": [f"ascension:chests/{t}" for t in AVIARY_TABLES],
        "elements": [("genesis_aviary_dome_a", 1, build_genesis_aviary_dome_a),
                     ("genesis_aviary_dome_b", 1, build_genesis_aviary_dome_b)],
    },
]


def lagoon(arena):
    """A última alimentação. Jaula içada, ossada no fundo e posto de mergulho evacuado."""
    from .campus import wing
    g, r = 7, random.Random(4040+arena)
    c = canvas(61,26,51,g)
    mottle(c,g,r)
    wing(c,r,(2,3,21,23),g,PARK_LAB,["pump locker lab storage","office control archive lab"]
         if not arena else ["clinic locker storage control"],"p12_genesis_lagoon")
    lay_path(c,4,25,23,29,g)
    lay_path(c,10,29,14,50,g)
    for x in range(22,60):
        for z in range(1,49):
            d = math.hypot((x-40)/17,(z-24)/(15 if arena else 20))
            if d<1.08:
                fill(c,x,0,z,x,g,z,RSTONE if d>.94 else "minecraft:prismarine")
            if d<.94:
                fill(c,x,1,z,x,g-1,z,"minecraft:water")
                put(c,x,g,z,AIR)
                if r.random()<.08:
                    put(c,x,0,z,r.choice(["minecraft:sea_lantern","minecraft:clay","minecraft:gravel"]))
            if .99<d<1.08 and z not in range(21,28):
                put(c,x,g+1,z,STEEL_BARS)
    for z in range(12,21):
        x = 41 + round(3*math.sin(z/3))
        put(c,x,1,z,"minecraft:bone_block")
        if z%2:
            for dx in (-2,-1,1,2):
                put(c,x+dx,1+abs(dx)//2,z,"minecraft:bone_block")
    # Crane and suspended specimen cage.
    fill(c,53,g+1,24,54,g+10,25,STEEL)
    fill(c,45,g+10,24,56,g+10,25,ORANGE)
    for x in (45,48):
        for z in (23,26):
            fill(c,x,g+4,z,x,g+9,z,"minecraft:chain")
            put(c,x,g+10,z,STEEL)
    walls(c,45,g+1,23,48,g+3,26,STEEL_BARS)
    fill(c,45,g,23,48,g,26,STEEL)
    if arena:
        for i in range(6):
            for x in range(27,54):
                z = 40+i+min(3,(x-40)**2//48)*-1
                fill(c,x,g,z,x,g+i,z,RBRICK)
                put(c,x,g+i+1,z,stair(PLANK_STAIRS,"south") if abs(x-40)>1 else stair(STEEL_STAIRS,"south"))
        fill(c,28,g+6,46,52,g+6,47,PLANK)
        for x in (28,34,46,52):
            fill(c,x,g+1,46,x,g+10,46,TIMBER)
            put(c,x,g+9,45,lantern(True))
        hip_roof(c,26,39,54,48,g+11)
        loot(c,29,g+7,47,"p12_genesis_visitor",barrel=True)
        deck(c,21,22,36,26,g,g=g-6)
    else:
        # Dry inspection gallery below the pool. Stairwells stay outside the wet envelope.
        fill(c,21,0,22,59,5,26,GLASS_BLOCK)
        for x in range(23,59,4):
            fill(c,x,0,22,x,5,26,STEEL)
            put(c,x,5,24,"minecraft:sea_lantern")
        fill(c,21,1,23,59,4,25,AIR)
        fill(c,21,0,23,59,0,25,RTILES)
        fill(c,14,1,23,22,9,25,AIR)
        for i in range(7):
            fill(c,20-i,1,23,20-i,i+1,25,stair(STEEL_STAIRS,"west"))
        loot(c,58,1,24,"p12_genesis_lagoon",facing="west")
    jeep(c,7,g,37,"south",r,overturned=True)
    signboard(c,17,g,32,"south")
    edge_jungle(c,g,r,n=13)
    protect_water(c)
    weather(c,r,.22,box=(1,g+1,1,20,24,47))
    return done(c)


def quarantine(transfer):
    """Convoi interrompido. Um portão cedeu, há pegadas na pista e um jipe tombado."""
    from .campus import wing
    g,r = 2,random.Random(4050+transfer)
    c = canvas(63,26,51,g)
    mottle(c,g,r)
    road_surface(c,0,24,62,30,g,r,axis="x")
    wing(c,r,(3,3,23,21),g,PARK_LAB,["locker clinic cell lab"] if transfer else
         ["cell clinic cell ward","lab archive control locker"],"p12_genesis_quarantine")
    wing(c,r,(38,3,59,21),g,OPS,["lobby storage shop office","control server office dorm"]
         if transfer else ["pump workshop garage storage"],"p12_genesis_workshop")
    for x in (13,48):
        lay_path(c,x-2,21,x+2,23,g)
    for x in (26,35):
        efence(c,x,3,x,21,g,rng=r)
    efence(c,26,3,35,3,g,rng=r)
    nest(c,30,11,g,r)
    footprints(c,30,15,g,"south",5,r)
    jeep(c,23,g,27,"east",r,overturned=True)
    # Elevated monorail. A short train has stopped with the rear doors still open.
    y = g+7
    for x in range(3,63,8):
        fill(c,x,g+1,42,x+1,y-1,43,RTILES)
        fill(c,x-1,y-2,40,x+2,y-1,45,STEEL)
    fill(c,0,y-1,42,62,y-1,43,STEEL)
    fill(c,0,y,42,62,y,43,TEAL)
    a,b = (10,53) if transfer else (23,46)
    fill(c,a,y+1,35,b,y+1,40,GPANEL)
    for x in range(a,b+1,6):
        fill(c,x,g+1,36,x,y+5,36,TIMBER)
        put(c,x,y+5,38,lantern(True))
        fill(c,x,y+1,40,min(x+3,b),y+1,40,ORANGE)
    gable_low(c,a-1,34,b+1,41,y+6)
    for x in (a+3,b-5):
        stair_run(c,x,g+1,27,"south",8,STEEL_STAIRS,width=3,support=RTILES)
        bench(c,x+1,y+2,37,"south")
    for x in ([16,29,42] if transfer else [28]):
        fill(c,x,y+1,41,x+11,y+5,44,GYPSUM)
        walls(c,x,y+2,41,x+11,y+2,44,TEAL)
        walls(c,x,y+3,41,x+11,y+3,44,GLASS_BLOCK)
        fill(c,x+1,y+2,42,x+10,y+4,43,AIR)
        fill(c,x+4,y+2,41,x+5,y+4,41,AIR)
        for u in (x+2,x+8):
            bench(c,u,y+2,43,"north")
            put(c,u,y+5,42,"minecraft:sea_lantern")
        put(c,x+1,y+2,43,stair(STEEL_STAIRS,"east"))
    loot(c,30 if not transfer else 17,y+2,42,"p12_genesis_quarantine",facing="east",barrel=True)
    edge_jungle(c,g,r,n=12)
    weather(c,r,.26)
    return done(c)


for _id,_title,_biomes,_salt,_table,_fn in [
    ("genesis_aquatic_lagoon","Lagoa de répteis aquáticos",GENESIS_LAGOON_BIOMES,120404,"lagoon",lagoon),
    ("genesis_monorail_quarantine","Monotrilho e quarentena",GENESIS_TROPICAL_BIOMES,120405,"quarantine",quarantine),
]:
    _wet = _fn is lagoon
    GENESIS_SPECS.append(dict(id=_id,category="genesis",title=_title,biomes=_biomes,heightmap="WORLD_SURFACE_WG",
        start_y=-8 if _wet else -3,terrain_adaptation="beard_thin",jigsaw_size=1,max_distance_from_center=64,
        ignore_waterlogging=_wet,spacing=70 if _wet else 74,separation=30 if _wet else 32,salt=_salt,
        loot_table="ascension:chests/p12_genesis_"+_table,
        additional_loot_tables=["ascension:chests/p12_genesis_"+("visitor" if _wet else "workshop")],
        elements=[(_id+"_"+v,1,lambda f=_fn,i=i:f(i)) for i,v in enumerate("ab")]))


def predator_isle(v):
    """Dois refúgios oceânicos. A trilha sai do ninho, atravessa a brecha e termina no cais vazio."""
    from .campus import wing
    g=23
    c=StructureCanvas(81,49,75)
    rng=random.Random(120406+v)
    # Only displace the submerged rock mass. No cuboid of air or water outside the coast.
    for x in range(81):
        for z in range(75):
            theta=math.atan2(z-36,x-40)
            d=math.hypot((x-40)/36,(z-36)/32)+.052*math.sin(5*theta+v)+.029*math.cos(9*theta)
            if d>1.18:
                continue
            top=g-max(0,round((d-.9)*54))
            fill(c,x,0,z,x,top-1,z,"minecraft:stone" if d<.91 else "minecraft:sandstone")
            put(c,x,top,z,"minecraft:grass_block" if d<.87 else "minecraft:sandstone")
            if d<.86 and rng.random()<.22:
                plant(c,x,g+1,z,rng.choice(["minecraft:fern","minecraft:short_grass"]))
    a,b = (15,43) if not v else (45,13)
    fill(c,a,g-6,21,a+20,g,44,RSTONE)
    fill(c,b,g-7,18,b+23,g,48,"minecraft:dirt")
    fill(c,b,g,18,b+23,g,48,"minecraft:grass_block")
    fill(c,a,g+1,21,a+20,g+15,44,AIR)
    wing(c,rng,(a,21,a+20,41),g,PARK_LAB if v else OPS,
         ["lab clinic cell storage","archive server lab dorm"] if v else ["locker workshop control dorm"],
         "p12_genesis_genetics" if v else "p12_genesis_ops")
    for x in (b,b+23):
        efence(c,x,18,x,48,g,6,rng=rng)
    efence(c,b,18,b+23,18,g,6,rng=rng)
    efence(c,b,48,b+23,48,g,6,breach=(b+9,b+15),rng=rng)
    if v:
        efence(c,b,32,b+23,32,g,5,breach=(b+11,b+14),rng=rng)
        nest(c,b+6,24,g,rng)
    else:
        for i in range(5):
            fill(c,b+4+i,g+1+i,22+i,b+18-i,g+1+i,30,"minecraft:mossy_cobblestone")
    nest(c,b+12,38,g,rng)
    for x,z in ((b+4,40),(b+19,26),(b+17,34),(b+6,28),(39,16),(36,13),(46,14),(25,49),(56,51)):
        if get(c,x,g,z)=="minecraft:grass_block":
            tree(c,x,g+1,z,"jungle",rng)
    fill(c,37,g-4,44,42,g,58,RTILES)
    lay_path(c,a+8,41,a+12,46,g)
    lay_path(c,min(39,a+10),44,max(41,a+10),46,g)
    deck(c,36,56,43,74,g,g=g-13)
    fill(c,38,g+1,74,41,g+2,74,AIR)
    fill(c,38,g-1,74,41,g-1,74,PLANK)
    for z in (59,65,71):
        fill(c,37,g+1,z,42,g+2,z,AIR)
        put(c,37,g+1,z,lantern())
    fill(c,38,g+1,55,41,g+2,57,AIR)
    footprints(c,b+12,41,g,"south",5,rng)
    jeep(c,40,g,51,"south",rng,overturned=True)
    crate_stack(c,38,g+1,69,rng)
    loot(c,42,g+1,70,"p12_genesis_workshop",barrel=True)
    # Observation bridge with a stair tower on the protected side of the fence.
    fill(c,37,g+9,30,42,g+9,37,PLANK)
    for x in (37,42):
        for z in (30,37):
            fill(c,x,g+1,z,x,g+13,z,TIMBER)
    spiral_tower(c,39,33,g+1,g+9,rng,cage=False)
    # Escada de inspeção externa no pilar sudeste.
    from .common import ladder_column
    ladder_column(c,42,g+1,g+9,38,0,-1,"south",TIMBER)
    fill(c,41,g+9,37,41,g+9,38,PLANK)
    hip_roof(c,35,28,44,39,g+14)
    bench(c,39,g+10,36,"north")
    loot(c,41,g+10,31,"p12_genesis_armory",barrel=True)
    weather(c,rng,.22,box=(a,g+1,21,a+20,g+15,41))
    return done(c)


GENESIS_SPECS.append(dict(id="genesis_predator_isles",category="genesis",
    title="Ilhas Gênese · Rochedo da Vigia e Atol da Quarentena",
    biomes=["minecraft:warm_ocean","minecraft:lukewarm_ocean"],heightmap="WORLD_SURFACE_WG",
    start_y=-22,terrain_adaptation="none",jigsaw_size=1,max_distance_from_center=80,
    ignore_waterlogging=True,spacing=92,separation=42,salt=120406,
    loot_table="ascension:chests/p12_genesis_workshop",
    additional_loot_tables=["ascension:chests/p12_genesis_"+s for s in ("genetics","ops","armory")],
    elements=[("genesis_predator_rock",1,lambda:predator_isle(0)),
              ("genesis_predator_atoll",1,lambda:predator_isle(1))]))
