"""Núcleo dos veículos da fase 19: casco por fórmula, simetria, gabaritos de peças e manual.

Convenções de todos os veículos: a frente aponta para o norte (-Z), o piloto olha para o norte e a
simetria é em torno do eixo central. Em V, x é o afastamento do eixo (0 = quilha, leste positivo).
As funções de forma recebem coordenadas de aresta em Y e Z (célula n ocupa n..n+1) e X centrado.
O manual é montado na geração, com as coordenadas finais do NBT já recortado.
"""
from __future__ import annotations

from collections import deque
from itertools import product
import math
import re

import numpy as np

from structures_p12 import kit as k
from structures_p19 import base as b
from structures_p19.base import AIR, OPP, SPECS, VEC, canvas, plan, st

H4 = ("north", "east", "south", "west")
CW, CCW = k.CW, k.CCW
FLIP = {"east": "west", "west": "east"}
FLIP_SHAPE = {"inner_left": "inner_right", "inner_right": "inner_left", "outer_left": "outer_right", "outer_right": "outer_left"}


class Fam:
    """Material com bloco cheio, escada e laje. Sem escada ou laje, o ajuste usa só o cheio."""

    def __init__(self, full, stair=None, slab=None):
        self.full, self.stair, self.slab = full, stair, slab

    def st(self, facing, half="bottom", shape="straight"):
        return k.stair(self.stair, facing, half, shape)

    def sl(self, kind="bottom"):
        return k.slab(self.slab, kind)


def painted(color):
    """Tábua pintada: leve no Sable, 16 cores, obtida com madeira e corante."""
    n = f"regions_unexplored:{color}_painted_"
    return Fam(n + "planks", n + "stairs", n + "slab")


def plastic(color):
    n = f"mekanismadditions:{color}_plastic"
    return Fam(n, n + "_stairs", n + "_slab")


def wood(kind):
    return Fam(f"minecraft:{kind}_planks", f"minecraft:{kind}_stairs", f"minecraft:{kind}_slab")


STEEL = Fam("ad_astra:steel_plating", "ad_astra:steel_plating_stairs", "ad_astra:steel_plating_slab")
IRON = Fam("ad_astra:iron_plating", "ad_astra:iron_plating_stairs", "ad_astra:iron_plating_slab")
COPPER = Fam("create:copper_shingles", "create:copper_shingle_stairs", "create:copper_shingle_slab")
CUT_COPPER = Fam("minecraft:waxed_cut_copper", "minecraft:waxed_cut_copper_stairs", "minecraft:waxed_cut_copper_slab")
TIRE = painted("black")


def _patterns():
    """Formas possíveis de uma célula em 4×4×4 amostras, na ordem x, y, z."""
    g = np.arange(4)
    x, y, z = np.meshgrid(g, g, g, indexing="ij")
    out = [("full", None, np.ones((4, 4, 4), bool)), ("slab", "bottom", y < 2), ("slab", "top", y > 1)]
    side = {"north": z < 2, "south": z > 1, "east": x > 1, "west": x < 2}
    for f in H4:
        back, left, right = side[f], side[CCW[f]], side[CW[f]]
        shapes = {"straight": back, "outer_left": back & left, "outer_right": back & right,
                  "inner_left": back | left, "inner_right": back | right}
        for half, base in (("bottom", y < 2), ("top", y > 1)):
            for shape, up in shapes.items():
                out.append(("stair", (f, half, shape), base | up))
    return out


PATTERNS = _patterns()
PAT = np.array([p[2].reshape(64) for p in PATTERNS])
COST = np.array([0 if p[0] == "full" else 2 if p[0] == "slab" else 4 if p[1][2] == "straight" else 7 for p in PATTERNS])


def mirror(state):
    name, props = k.as_state(state)
    props = dict(props)
    for a in ("facing", "heading"):
        if a in props:
            props[a] = FLIP.get(props[a], props[a])
    if "shape" in props:
        props["shape"] = FLIP_SHAPE.get(props["shape"], props["shape"])
    if "hinge" in props:
        props["hinge"] = {"left": "right", "right": "left"}[props["hinge"]]
    return name, props


WOODEN = re.compile(r"painted_|:(stripped_)?(oak|spruce|birch|jungle|acacia|dark_oak|mangrove|cherry|bamboo)_")
LIGHT25 = re.compile(r"_wool$|_envelope$|_door$|trapdoor$|_pane$|_bars$|_carpet$|ladder$|_fence$|:chain$|:lantern$|railing$|"
                     r"_handle$|_nameplate$|symmetric_wing|copycat_wing(_8)?$|propulsion:wing$|sail$")


def mass(name):
    """Massa aproximada pelas classes do Sable 2.0.7. O jogo continua sendo a medida final."""
    if LIGHT25.search(name) or WOODEN.search(name) and name.endswith(("_slab", "_stairs")):
        return .25
    if WOODEN.search(name) or name.endswith(("_slab", "_stairs", ":barrel", ":chest", "_planks", "_log", "steering_wheel", "_seat", ":shaft", "cogwheel", "encased_shaft", ":track")):
        return .5
    if name.endswith(("wheel_mount", "thruster")) or re.search(r"minecraft:(.*stone|.*deepslate|basalt|blackstone)$", name):
        return 2
    if re.search(r":(iron|copper|gold|coal)_block$|^tfmg:.*_block$", name):
        return 4
    return 20 if name.endswith(":anchor") else 1


class V:
    """Veículo em construção sobre uma tela folgada; done() recorta e escreve o manual."""

    def __init__(self, hw, sy, sz):
        self.c, self.cx = canvas(2 * hw + 1, sy, sz), hw
        self.parts, self.marks, self.text, self.floors, self.notes = [], set(), {}, [], []
        self.loose_ok = False

    # ---------------------------------------------------------------- blocos
    def put(self, x, y, z, state, sym=True, keep=False):
        state = state.full if isinstance(state, Fam) else state
        if not k.put(self.c, self.cx + x, y, z, state, keep=keep) and not k.inb(self.c, self.cx + x, y, z):
            raise IndexError((x, y, z, state))
        if sym and x:
            k.put(self.c, self.cx - x, y, z, mirror(state), keep=keep)

    def fill(self, x1, y1, z1, x2, y2, z2, state, sym=True, keep=False):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.put(x, y, z, state, sym, keep)

    def clear(self, x1, y1, z1, x2, y2, z2, sym=True):
        self.fill(x1, y1, z1, x2, y2, z2, AIR, sym)

    def get(self, x, y, z):
        return k.get(self.c, self.cx + x, y, z)

    def swap(self, x1, y1, z1, x2, y2, z2, state, sym=True):
        """Troca só o que já é sólido na caixa (vidro, faixa, grade)."""
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1):
                    for sx in {x, -x} if sym else {x}:
                        if self.get(sx, y, z) != AIR:
                            self.put(sx, y, z, state, False)

    def eq(self, x, y, z, block, sym=False, **props):
        for i, sx in enumerate({x, -x} if sym else (x,)):
            p = dict(props)
            if sym and sx != x:
                p = mirror((block, p))[1]
            b.eq(self.c, self.cx + sx, y, z, block, **p)

    def mount(self, x, y, z, sym=False, back="create:industrial_iron_block"):
        """Estribo: escada de mão do chão até a soleira y da porta que fica no bordo x."""
        for j in range(1, y):
            if self.get(x, j, z) == AIR or not str(self.get(x, j, z)[0]).endswith(("planks", "plastic", "block", "casing")):
                self.put(x, j, z, back, sym)
            self.put(x + 1, j, z, st("create:andesite_ladder", facing="east"), sym)

    def door(self, x, y, z, block, facing, hinge="left", sym=False):
        for sx in {x, -x} if sym else {x}:
            f = FLIP.get(facing, facing) if sx != x else facing
            h = {"left": "right", "right": "left"}[hinge] if sx != x else hinge
            k.door(self.c, self.cx + sx, y, z, block, f, h)

    def seat(self, x, y, z, color="black", sym=False):
        self.put(x, y, z, f"create:{color}_seat", sym)

    # ---------------------------------------------------------------- formas
    def loft(self, inside, box, mat, hollow=True, tight=False, smooth=True, keep=False, stair_cost=0):
        """Ajusta cheio, laje ou escada à forma contínua inside(X, Y, Z) -> bool, em box=(hw, y1, y2, z1, z2).
        mat é Fam ou função (x, y, z) -> Fam. tight mantém uma pele de blocos cheios atrás dos recortes."""
        hw, y1, y2, z1, z2 = box
        nx, ny, nz = 2 * hw + 1, y2 - y1 + 1, z2 - z1 + 1
        s = (np.arange(4) + .5) / 4
        X = (np.arange(-hw, hw + 1)[:, None] - .5 + s).reshape(-1)
        Y = (np.arange(y1, y2 + 1)[:, None] + s).reshape(-1)
        Z = (np.arange(z1, z2 + 1)[:, None] + s).reshape(-1)
        occ = np.broadcast_to(inside(X[:, None, None], Y[None, :, None], Z[None, None, :]), (nx * 4, ny * 4, nz * 4))
        occ = occ.reshape(nx, 4, ny, 4, nz, 4).transpose(0, 2, 4, 1, 3, 5).reshape(nx, ny, nz, 64)
        n = occ.sum(-1)
        best = np.full((nx, ny, nz), -1)
        cost = COST + stair_cost * np.array([p[0] == "stair" for p in PATTERNS])
        for i, j, l in zip(*np.nonzero(n)):
            if n[i, j, l] == 64:
                best[i, j, l] = 0
                continue
            miss = (PAT != occ[i, j, l]).sum(1) + cost if smooth else np.array([64 - n[i, j, l]])
            q = int(miss.argmin())
            best[i, j, l] = q if miss[q] < n[i, j, l] else -1
        pad = np.pad(best, 1, constant_values=-1)
        ok = pad == 0 if tight else pad >= 0
        inner = best == 0
        steps = [d for d in product((-1, 0, 1), repeat=3) if any(d) and (tight or sum(map(abs, d)) == 1)]
        for a, c_, d in steps:
            inner &= ok[1 + a:nx + 1 + a, 1 + c_:ny + 1 + c_, 1 + d:nz + 1 + d]
        for i, j, l in zip(*np.nonzero(best >= 0)):
            x, y, z = int(i) - hw, y1 + int(j), z1 + int(l)
            if hollow and inner[i, j, l]:
                self.put(x, y, z, AIR, False)
                continue
            f = mat(x, y, z) if callable(mat) else mat
            f = Fam(f) if isinstance(f, str) else f
            kind, arg, _ = PATTERNS[best[i, j, l]]
            if kind == "stair" and f.stair:
                state = f.st(*arg)
            elif kind == "slab" and f.slab:
                state = f.sl(arg)
            else:
                state = f.full
            self.put(x, y, z, state, False, keep)
        return inner

    def body(self, poly, hw, mat, y2=None, **kw):
        """Corpo pelo perfil lateral: poly em (z, y) de aresta; hw constante ou função (Y, Z) -> meia largura."""
        zs, ys = [p[0] for p in poly], [p[1] for p in poly]
        wide = hw if not callable(hw) else kw.pop("max_hw")

        def inside(X, Y, Z):
            y, z = np.broadcast_arrays(Y, Z)
            return poly_in(poly, z, y) & (np.abs(X) <= (hw(Y, Z) if callable(hw) else hw))
        return self.loft(inside, (math.ceil(wide - .5), math.floor(min(ys)), math.ceil(max(ys)) - 1,
                                  math.floor(min(zs)), math.ceil(max(zs)) - 1), mat, **kw)

    # ---------------------------------------------------------------- peças de veículo
    def wheel(self, x, y, z, size="large_tire", hub="minecraft:light_gray_concrete", sym=True, facing="east"):
        """wheel_mount em x com gabarito de pneu em x+1. O gabarito sai antes de encaixar o pneu real."""
        r = {"small_tire": .85, "tire": 1.12, "large_tire": 1.38, "monstrous_tire": 2.3}[size]
        for s in (1, -1) if sym else (1 if x > 0 else -1,):
            self.eq(s * abs(x), y, z, "offroad:wheel_mount", facing="east" if s > 0 else "west")
            tx = s * (abs(x) + 1)
            n = math.ceil(r)
            before = set(self.c.blocks)

            def disc(X, Y, Z):
                return (np.abs(X - tx) <= .5) & (np.hypot(Y - y - .5, Z - z - .5) <= r)
            self.loft(disc, (abs(tx), y - n, y + n, z - n, z + n), TIRE, hollow=False, keep=True)
            self.put(tx, y, z, hub, False)
            self.marks |= {p for p in set(self.c.blocks) - before if self.c.blocks[p][0] != AIR}
            self.part(tx, y, z, f"offroad:{size}", 1, f"encaixar na face {'leste' if s > 0 else 'oeste'} do wheel_mount",
                      "no lugar do gabarito preto")

    def mark(self, x, y, z, item, n=1, how="", why="", sym=False, state="minecraft:yellow_concrete"):
        """Marcador amarelo no lugar de uma peça que não entra no NBT."""
        for sx in sorted({x, -x}) if sym else (x,):
            self.put(sx, y, z, state, False)
            self.marks.add((self.cx + sx, y, z))
            self.part(sx, y, z, item, n, how, why)

    def part(self, x, y, z, item, n=1, how="", why=""):
        self.parts.append((self.cx + x, y, z, item, n, how, why))

    def headlight(self, x, y, z, facing="north", sym=True):
        self.put(x, y, z, st("bellsandwhistles:headlight", face="wall", facing=facing), sym)

    # ---------------------------------------------------------------- acabamento
    def done(self, slug, meta):
        c = self.c
        for p in [p for p, v in c.blocks.items() if v[0] == AIR]:
            del c.blocks[p]
        lo = [min(p[i] for p in c.blocks) for i in range(3)]
        hi = [max(p[i] for p in c.blocks) for i in range(3)]
        out = canvas(*(q - p + 1 for p, q in zip(lo, hi)))
        out.equipment = c.equipment
        out.blocks = {tuple(a - o for a, o in zip(p, lo)): v for p, v in sorted(c.blocks.items())}
        shift = lambda p: ",".join(str(a - o) for a, o in zip(p, lo))
        loose = connected(out.blocks)
        if loose and not self.loose_ok:
            print(f"      {slug}: {len(loose)} grupos sem face nem aresta com o corpo: {loose[:6]}")
        marks = {tuple(a - o for a, o in zip(p, lo)) for p in self.marks}
        w = {p: mass(v[0]) for p, v in out.blocks.items() if p not in marks}
        total = sum(w.values())
        com = [sum((p[i] + .5) * m for p, m in w.items()) / total for i in range(3)]
        size = f"{out.sx}×{out.sy}×{out.sz}"
        lines = [f"Orientação · Frente ao norte (-Z), piloto olhando para o norte. Tamanho {size}. Coordenadas x,y,z a partir "
                 f"do canto noroeste inferior da planta."]
        order = ("Montagem", "Massa/equilíbrio", "Propulsão", "Controle", "Combustível/energia", "Segurança", "Desmontagem", "Pendências")
        self.text.setdefault("Massa/equilíbrio", "")
        self.text["Massa/equilíbrio"] = (f"Estimativa vazia de {total:.0f} unidades de massa pelas classes do Sable, com centro perto de "
                                         f"x {com[0]:.1f}, y {com[1]:.1f}, z {com[2]:.1f}, sem os marcadores e as peças manuais. "
                                         + self.text["Massa/equilíbrio"]).strip()
        for t in order:
            assert self.text.get(t), f"{slug}: falta a seção {t}"
            lines.append(f"{t} · {self.text[t]}")
        lines += self.notes
        for x, y, z, item, n, how, why in self.parts:
            known = item in b.states() or item in items()
            assert known, f"{slug}: ID fora do índice {item}"
            lines.append(f"Peça manual · {shift((x, y, z))} · {item} · {n} · {how or 'sem orientação'}{' · ' + why if why else ''} · custo a conferir no JEI")
        meta["manual"] = lines
        meta["floors"] = [[n, a - lo[1], t - lo[1], u - lo[1]] for n, a, t, u in self.floors]
        self.mass, self.com = total, com
        return out


_items = None


def items():
    global _items
    if _items is None:
        import json
        _items = set(json.loads((b.OUT / "registry.json").read_text(encoding="utf-8"))["minecraft:item"])
    return _items


def connected(blocks):
    """Grupos que não tocam o corpo por face ou aresta. A Super Glue precisa desse contato."""
    near = [d for d in product((-1, 0, 1), repeat=3) if 0 < sum(map(abs, d)) < 3]
    left, groups = set(blocks), []
    while left:
        start = left.pop()
        group, queue = [start], deque([start])
        while queue:
            x, y, z = queue.popleft()
            for dx, dy, dz in near:
                p = (x + dx, y + dy, z + dz)
                if p in left:
                    left.discard(p)
                    group.append(p)
                    queue.append(p)
        groups.append(group)
    groups.sort(key=len, reverse=True)
    return [(min(g), len(g), blocks[min(g)][0]) for g in groups[1:]]


def poly_in(poly, z, y):
    """Ponto no polígono, vetorizado."""
    hit = np.zeros(np.broadcast(z, y).shape, bool)
    for (z1, y1), (z2, y2) in zip(poly, poly[1:] + poly[:1]):
        if y1 != y2:
            hit ^= ((y1 > y) != (y2 > y)) & (z < (z2 - z1) * (y - y1) / (y2 - y1) + z1)
    return hit


def curve(*pts):
    """Interpolação suave (cosseno) entre pontos (z, valor)."""
    zs, vs = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)

    def f(z):
        z = np.asarray(z, float)
        i = np.clip(np.searchsorted(zs, z, "right") - 1, 0, len(zs) - 2)
        t = np.clip((z - zs[i]) / (zs[i + 1] - zs[i]), 0, 1)
        t = t * t * (3 - 2 * t)
        return vs[i] * (1 - t) + vs[i + 1] * t
    return f


def linear(*pts):
    zs, vs = [p[0] for p in pts], [p[1] for p in pts]
    return lambda z: np.interp(z, zs, vs)


def tube(w, top, bottom, n=2.0, x0=0.0):
    """Fuselagem superelíptica: meia largura, topo e base em função de Z."""
    def inside(X, Y, Z):
        t, q = top(Z), bottom(Z)
        h, m = np.maximum((t - q) / 2, 1e-3), (t + q) / 2
        return np.abs((X - x0) / np.maximum(w(Z), 1e-3)) ** n + np.abs((Y - m) / h) ** n <= 1
    return inside


def vehicle(slug, *, title, function, era, category="veículo", validation="pendente", organization="", **kw):
    """Registra a planta. O construtor devolve um V já com text preenchido."""
    def deco(fn):
        def build():
            v = fn()
            return v.done(slug, SPECS[slug].meta)
        build.__module__ = fn.__module__
        plan(slug, title=title, category=category, function=function, era=era, organization=organization,
             manual=["Gerado com o modelo."], validation=validation,
             compatibility=kw.pop("compatibility", "Core · planta estática · montagem, física e operação pendentes"),
             recovery="Construção com materiais próprios. Desmontar o veículo antes de recolher os blocos.", **kw)(build)
        return fn
    return deco
