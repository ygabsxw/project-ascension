"""Núcleo das plantas equipadas da fase 19: tela, tubulação conectada, galpão, cerca e manual.

x é o afastamento do eixo central e a entrada fica ao norte. Aqui a simetria é opcional, ao contrário
dos veículos. O manual sai com as coordenadas finais do NBT recortado.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from structures_p12 import kit as k
from structures_p19 import base as b
from structures_p19.base import AIR, SPECS, canvas, plan, st
from structures_p19.veiculos_nucleo import Fam, V, connected, items

SECTIONS = ("Implantação", "Insumos", "Conexões", "Partida", "Controle", "Segurança", "Manutenção", "Limitações")
DIRS = {"east": (1, 0, 0), "west": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0), "south": (0, 0, 1), "north": (0, 0, -1)}
BACK = {"east": "west", "west": "east", "up": "down", "down": "up", "south": "north", "north": "south"}
RAILING = "createdeco:industrial_iron_catwalk_railing"
CATWALK = ("createdeco:industrial_iron_catwalk", {"bottom": "false"})
LIGHT = "minecraft:sea_lantern"
GLASS = "minecraft:glass_pane"


def conc(color=""):
    """Concreto do TFMG: 16 cores, com escada e laje."""
    n = f"tfmg:{color + '_' if color else ''}concrete"
    return Fam(n, n + "_stairs", n + "_slab")


QUARTZ = Fam("minecraft:smooth_quartz", "minecraft:smooth_quartz_stairs", "minecraft:smooth_quartz_slab")
BASE = conc("light_gray")


class P(V):
    """Planta em construção. put, fill e eq não espelham, salvo sym=True."""

    def __init__(self, hw, sy, sz):
        super().__init__(hw, sy, sz)
        self.net, self.posts = {}, {}

    def put(self, x, y, z, state, sym=False, keep=False):
        super().put(x, y, z, state, sym, keep)

    def fill(self, x1, y1, z1, x2, y2, z2, state, sym=False, keep=False):
        super().fill(x1, y1, z1, x2, y2, z2, state, sym, keep)

    def clear(self, x1, y1, z1, x2, y2, z2, sym=False):
        self.fill(x1, y1, z1, x2, y2, z2, AIR, sym)

    # ------------------------------------------------------------ redes
    def run(self, block, *pts, ends=(True, True), props=None):
        """Tubo ou cabo por pontos em esquadro. Conexões calculadas; ends liga a ponta ao vizinho seguinte."""
        cells = [pts[0]]
        for a, c in zip(pts, pts[1:]):
            assert sum(p != q for p, q in zip(a, c)) == 1, (a, c)
            i = next(i for i in range(3) if a[i] != c[i])
            s = 1 if c[i] > a[i] else -1
            for t in range(a[i] + s, c[i] + s, s):
                cells.append(tuple(t if j == i else a[j] for j in range(3)))
        name = {v: d for d, v in DIRS.items()}
        step = lambda p, q: name[tuple(n - m for m, n in zip(p, q))]
        for i, p in enumerate(cells):
            links = self.net.setdefault(p, (block, set(), props or {}))[1]
            if i:
                links.add(step(p, cells[i - 1]))
            if i + 1 < len(cells):
                links.add(step(p, cells[i + 1]))
        if len(cells) > 1:
            if ends[0]:
                self.net[cells[0]][1].add(BACK[step(cells[0], cells[1])])
            if ends[1]:
                self.net[cells[-1]][1].add(BACK[step(cells[-1], cells[-2])])

    def flush(self):
        known = b.states()
        for (x, y, z), (block, links, props) in self.net.items():
            p = {d: str(d in links).lower() for d in DIRS if d in known[block]}
            self.put(x, y, z, st(block, **p, **props))
        self.net, self.posts = {}, {}

    # ------------------------------------------------------------ obra civil
    def rail(self, x1, y, z1, x2, z2, block=RAILING):
        """Guarda-corpo com o painel voltado para fora, conforme o lado da passarela."""
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                side = {"west": x == x1 and x1 != x2, "east": x == x2 and x1 != x2, "north": z == z1 and z1 != z2, "south": z == z2 and z1 != z2}
                if any(side.values()) and self.get(x, y, z) == AIR:
                    self.put(x, y, z, st(block, **{d: str(s).lower() for d, s in side.items()}))

    def fence(self, x1, z1, x2, z2, y, gates=(), block="mcwfences:mesh_metal_fence", post="minecraft:polished_andesite"):
        """Cerca de perímetro com mourões e portão de dois blocos."""
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x not in (x1, x2) and z not in (z1, z2) or (x, z) in gates or self.get(x, y, z) != AIR:
                    continue
                corner = x in (x1, x2) and z in (z1, z2) or (x + z) % 7 == 0
                self.put(x, y, z, post if corner else block), self.put(x, y + 1, z, post if corner else block)

    def hall(self, x1, z1, x2, z2, y, h, wall, pil, foot, roof, *, step=4, kind="gable", glass=GLASS, floor="tfmg:concrete", sill=2, skylight=True):
        """Galpão com pilares salientes, janelas recuadas, cornija e telhado de laje em meia altura."""
        f = lambda m: m.full if isinstance(m, Fam) else m
        self.fill(x1, y - 1, z1, x2, y - 1, z2, floor), self.clear(x1 + 1, y, z1 + 1, x2 - 1, y + h, z2 - 1)
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x not in (x1, x2) and z not in (z1, z2):
                    continue
                along = z - z1 if x in (x1, x2) else x - x1
                n = (z2 - z1) if x in (x1, x2) else (x2 - x1)
                post = along % step == 0 or along == n
                for i in range(h):
                    win = not post and sill <= i < h - 1 and n - along > 0
                    self.put(x, y + i, z, glass if win else foot if i == 0 else f(wall))
                if post:
                    for dx, dz in ((-1 if x == x1 else 1 if x == x2 else 0, 0), (0, -1 if z == z1 else 1 if z == z2 else 0)):
                        if dx or dz:
                            self.fill(x + dx, y - 1, z + dz, x + dx, y + h - 1, z + dz, f(pil))
                            self.posts[(x + dx, z + dz)] = (y, y + h - 1)
        r = roof
        for x in range(x1 - 1, x2 + 2):
            for z in (z1 - 1, z2 + 1):
                self.put(x, y + h, z, r.sl())
        for z in range(z1 - 1, z2 + 2):
            for x in (x1 - 1, x2 + 1):
                self.put(x, y + h, z, r.sl())
        if kind == "flat":
            self.fill(x1, y + h, z1, x2, y + h, z2, r.full)
            for x in range(x1, x2 + 1):
                self.put(x, y + h + 1, z1, r.sl()), self.put(x, y + h + 1, z2, r.sl())
            for z in range(z1, z2 + 1):
                self.put(x1, y + h + 1, z, r.sl()), self.put(x2, y + h + 1, z, r.sl())
            return
        long_z = z2 - z1 >= x2 - x1                               # cumeeira no eixo maior
        a1, a2, b1, b2 = (x1, x2, z1, z2) if long_z else (z1, z2, x1, x2)
        for a in range(a1, a2 + 1):
            i = min(a - a1, a2 - a) + 1
            yy, half = y + h + i // 2, "top" if i % 2 else "bottom"
            for c in range(b1 - 1, b2 + 2):
                x, z = (a, c) if long_z else (c, a)
                ridge = i > (a2 - a1) // 2 - 1 and skylight and (c - b1) % step not in (0, step - 1) and b1 < c < b2
                self.put(x, yy, z, "minecraft:glass" if ridge else r.sl(half))
                if c in (b1, b2):
                    for w in range(y + h, yy + (half == "top" and 0)):
                        self.put(x, w, z, f(wall))

    def beam(self, x1, x2, y, z, block="create:metal_girder"):
        self.fill(x1, y, z, x2, y, z, block)

    def ladder(self, x, y1, y2, z, facing, block="tfmg:steel_ladder"):
        self.fill(x, y1, z, x, y2, z, st(block, facing=facing, waterlogged=False))

    def silo(self, x, z, r, y1, y2, mat, cap=True, band=None, every=4):
        """Vaso vertical cilíndrico com tampa abaulada."""
        def f(X, Y, Z):
            top = y2 + 1 - (np.clip(np.hypot(X - x, Z - z - .5) / r, 0, 1) ** 3) * (1.2 if cap else 0)
            return (np.hypot(X - x, Z - z - .5) <= r) & (Y >= y1) & (Y <= top)
        n = int(np.ceil(r))
        cx = self.cx
        self.cx = cx + x                                           # desloca o eixo da forma
        self.loft(lambda X, Y, Z: f(X + x, Y, Z), (n, y1, y2, z - n, z + n), lambda a, y, c: band if band and (y - y1) % every == every - 1 else mat, stair_cost=30)
        self.cx = cx

    def shape(self, x, inside, box, mat, **kw):
        """loft com centro em x. inside recebe X já relativo a esse centro."""
        cx, self.cx = self.cx, self.cx + x
        self.loft(inside, box, mat, **kw)
        self.cx = cx

    # ------------------------------------------------------------ fim
    def free_doors(self):
        """Tira o pilar que cair bem na frente de uma porta."""
        for (cx, cy, z), v in [(p, (v[0], dict(v[1] or {}))) for p, v in self.c.blocks.items()]:
            if v[0].endswith("_door") and v[1].get("half") == "lower":
                dx, dz = (0, 1) if v[1]["facing"] in ("north", "south") else (1, 0)
                for s in (-1, 1):
                    q = (cx - self.cx + s * dx, z + s * dz)
                    if q in self.posts and self.posts[q][0] <= cy <= self.posts[q][1]:
                        self.fill(q[0], self.posts[q][0], q[1], q[0], self.posts[q][1], q[1], AIR)

    def done(self, slug, meta):
        self.free_doors(), self.flush()
        c = self.c
        for p in [p for p, v in c.blocks.items() if v[0] == AIR]:
            del c.blocks[p]
        lo = [min(p[i] for p in c.blocks) for i in range(3)]
        hi = [max(p[i] for p in c.blocks) for i in range(3)]
        out = canvas(*(q - p + 1 for p, q in zip(lo, hi)))
        out.equipment = c.equipment
        out.blocks = {tuple(a - o for a, o in zip(p, lo)): v for p, v in sorted(c.blocks.items())}
        loose = connected(out.blocks)
        if loose:
            print(f"      {slug}: {len(loose)} grupos sem contato: {loose[:6]}")
        shift = lambda p: ",".join(str(a - o) for a, o in zip(p, lo))
        lines = [f"Orientação · Entrada ao norte (-Z). Tamanho {out.sx}×{out.sy}×{out.sz}. Coordenadas x,y,z a partir do canto noroeste inferior da planta."]
        for t in SECTIONS:
            assert self.text.get(t), f"{slug}: falta a seção {t}"
            lines.append(f"{t} · {self.text[t]}")
        gear = Counter(v[0] for v in out.blocks.values() if v[0] in out.equipment)
        lines.append("Equipamento impresso · " + ", ".join(f"{n} ×{q}" for n, q in sorted(gear.items())) + ". Tudo vazio e desligado.")
        lines += self.notes
        for x, y, z, item, n, how, why in self.parts:
            assert item in b.states() or item in items(), f"{slug}: ID fora do índice {item}"
            lines.append(f"Peça manual · {shift((x, y, z))} · {item} · {n} · {how or 'sem orientação'}{' · ' + why if why else ''} · custo a conferir no JEI")
        meta["manual"] = lines
        meta["floors"] = [[n, a - lo[1], t - lo[1], u - lo[1]] for n, a, t, u in self.floors]
        return out


def power(slug, *, title, function, era, organization="Helios Energy", category="energia", validation="pendente", **kw):
    """Registra planta equipada. O construtor devolve um P com text preenchido."""
    def deco(fn):
        def build():
            return fn().done(slug, SPECS[slug].meta)
        build.__module__ = fn.__module__
        plan(slug, title=title, category=category, function=function, era=era, organization=organization, manual=["Gerado com o modelo."], validation=validation,
             compatibility="Core · planta estática · partida e operação pendentes no servidor",
             recovery="Construção com materiais próprios. Desligar, drenar e descarregar antes de desmontar.", **kw)(build)
        return fn
    return deco
