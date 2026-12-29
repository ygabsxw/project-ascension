#!/usr/bin/env python3
"""Room planning and furnishing for Phase 12 buildings.

plan_corridor() splits a floor into rooms along a corridor and cuts the doors.
furnish(room, kind) fills a room by function: bedroom, living, kitchen, bathroom,
office, classroom, ward, lab, server, control, storage, shop, cafe, workshop,
lobby, archive, dorm, locker, clinic, pharmacy, garage, generator, pump, cell.
Furniture comes from Macaw's, MrCrayfish Refurbished, Handcrafted, Another Furniture,
Supplementaries, Beautify, Cluttered, Factory Blocks and Immersive Engineering.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from .kit import (AIR, H4, protected, OPP, CW, CCW, VEC, S, bench, door, fill, get, is_air, lantern, loot, protect, put,
                  slab, stair, trapdoor, full_block)

COLORS = ["white", "light_gray", "gray", "black", "brown", "red", "orange", "yellow", "lime", "green", "cyan",
          "light_blue", "blue", "purple", "magenta", "pink"]


@dataclass
class Room:
    c: object
    x1: int
    z1: int
    x2: int
    z2: int
    y: int                  # feet level (floor block at y - 1)
    h: int = 3              # free layers
    doors: list = field(default_factory=list)   # door cells (x, z) in the surrounding walls
    kind: str = "storage"
    rng: random.Random = field(default_factory=lambda: random.Random(7))
    wood: str = "oak"
    color: str = "light_gray"
    used: set = field(default_factory=set)
    abandoned: float = 0.5

    @property
    def w(self):
        return self.x2 - self.x1 + 1

    @property
    def d(self):
        return self.z2 - self.z1 + 1

    def inside(self, x, z):
        return self.x1 <= x <= self.x2 and self.z1 <= z <= self.z2

    def clearance(self):
        """Cells just inside each door plus one more step stay free."""
        out = set()
        for dx_, dz_ in self.doors:
            for d in H4:
                vx, vz = VEC[d]
                for k in (1, 2):
                    p = (dx_ + vx * k, dz_ + vz * k)
                    if self.inside(*p):
                        out.add(p)
        return out

    def free(self, x, z, dy=0):
        return (self.inside(x, z) and (x, z) not in self.used and (x, z) not in self.clearance()
                and (x, self.y + dy, z) not in protected(self.c) and is_air(self.c, x, self.y + dy, z))

    def wall_run(self, side):
        """Cells along an inner wall, with the direction that faces into the room."""
        if side == "north":
            cells = [(x, self.z1) for x in range(self.x1, self.x2 + 1)]
        elif side == "south":
            cells = [(x, self.z2) for x in range(self.x1, self.x2 + 1)]
        elif side == "west":
            cells = [(self.x1, z) for z in range(self.z1, self.z2 + 1)]
        else:
            cells = [(self.x2, z) for z in range(self.z1, self.z2 + 1)]
        return cells, OPP[side]

    def wall_of(self, side, x, z):
        dx, dz = VEC[side]
        return x + dx, z + dz

    def place(self, x, z, state, dy=0, nbt=None):
        put(self.c, x, self.y + dy, z, state, nbt)
        if dy == 0:
            self.used.add((x, z))

    def sides_by_length(self):
        return sorted(H4, key=lambda s: -(self.w if s in ("north", "south") else self.d))

    def door_sides(self):
        out = set()
        for (dx_, dz_) in self.doors:
            if dz_ < self.z1:
                out.add("north")
            elif dz_ > self.z2:
                out.add("south")
            elif dx_ < self.x1:
                out.add("west")
            elif dx_ > self.x2:
                out.add("east")
        return out

    def quiet_sides(self):
        ds = self.door_sides()
        return [s for s in self.sides_by_length() if s not in ds] or self.sides_by_length()


# ----------------------------------------------------------------------------- placement helpers

def run(room: Room, side, makers, start=0, step=1, dy=0, skip_prob=0.0):
    """Place makers (callables facing -> state or list of states stacked) along a wall."""
    cells, facing = room.wall_run(side)
    placed = []
    i = 0
    for idx in range(start, len(cells), step):
        if i >= len(makers):
            break
        x, z = cells[idx]
        if not room.free(x, z, dy):
            continue
        maker = makers[i]
        i += 1
        if maker is None or room.rng.random() < skip_prob:
            room.used.add((x, z))
            continue
        states = maker(facing)
        if not isinstance(states, list):
            states = [states]
        for k, st in enumerate(states):
            if st is not None:
                put(room.c, x, room.y + dy + k, z, st)
        room.used.add((x, z))
        placed.append((x, z, facing))
    return placed


def wall_decor(room: Room, side, makers, dy=1, spacing=3):
    """Hang items on the wall face (one block in from the wall, at height dy)."""
    cells, facing = room.wall_run(side)
    k = 0
    for idx in range(1, len(cells) - 1, spacing):
        if k >= len(makers):
            break
        x, z = cells[idx]
        if (x, z) in room.clearance():
            continue
        if is_air(room.c, x, room.y + dy, z):
            put(room.c, x, room.y + dy, z, makers[k](facing))
            k += 1


def ceiling_lights(room: Room, light, spacing=4):
    y = room.y + room.h - 1
    xs = list(range(room.x1 + spacing // 2 - (1 if room.w < spacing else 0), room.x2 + 1, spacing)) or [(room.x1 + room.x2) // 2]
    zs = list(range(room.z1 + spacing // 2 - (1 if room.d < spacing else 0), room.z2 + 1, spacing)) or [(room.z1 + room.z2) // 2]
    if room.w < spacing:
        xs = [(room.x1 + room.x2) // 2]
    if room.d < spacing:
        zs = [(room.z1 + room.z2) // 2]
    for x in xs:
        for z in zs:
            if is_air(room.c, x, y, z):
                put(room.c, x, y, z, light)


def rug(room: Room, color=None, margin=1):
    color = color or room.color
    for x in range(room.x1 + margin, room.x2 - margin + 1):
        for z in range(room.z1 + margin, room.z2 - margin + 1):
            if is_air(room.c, x, room.y, z) and (x, z) not in room.used:
                put(room.c, x, room.y, z, f"minecraft:{color}_carpet")


def clutter(room: Room, n=3, items=None):
    items = items or [S("cluttered:book_open", facing="north", waterlogged=False), "supplementaries:book_pile",
                      S("cluttered:briefcase_blank", facing="east", waterlogged=False), "minecraft:white_carpet",
                      S("handcrafted:stackable_book", books="2", facing="south", seed="7")]
    for _ in range(n):
        x, z = room.rng.randint(room.x1, room.x2), room.rng.randint(room.z1, room.z2)
        if room.free(x, z):
            st = room.rng.choice(items)
            put(room.c, x, room.y, z, st)


# ----------------------------------------------------------------------------- furniture makers

def M(name, **props):
    return lambda facing: S(name, facing=facing, **props) if "facing" not in props else S(name, **props)


def wardrobe(wood):
    return lambda f: [S(f"mcwfurnitures:{wood}_wardrobe", facing=f, hinge="left", connection="bottom"),
                      S(f"mcwfurnitures:{wood}_wardrobe", facing=f, hinge="left", connection="top")]


def bookshelf_tall(wood):
    return lambda f: [S(f"mcwfurnitures:{wood}_bookshelf", facing=f, connection="bottom"),
                      S(f"mcwfurnitures:{wood}_bookshelf", facing=f, connection="top")]


def fridge(dark=False):
    t = "dark" if dark else "light"
    return lambda f: [S(f"refurbished_furniture:{t}_fridge", facing=f, open=False),
                      S(f"refurbished_furniture:{t}_freezer", facing=f, open=False)]


def nightstand(wood, color="none"):
    return lambda f: [S(f"handcrafted:{wood}_nightstand", facing=f, color=color, waterlogged=False),
                      S("another_furniture:white_lamp", base=True, facing="up", lit=False)]


def desk_with_pc(wood, pc=True):
    return lambda f: [S(f"mcwfurnitures:{wood}_modern_desk", facing="north" if f in ("north", "south") else "east",
                        connection="single"),
                      S("refurbished_furniture:computer", facing=f, powered=False) if pc else
                      S("cluttered:book_open", facing=f, waterlogged=False)]


def potted(rng=None):
    rng = rng or random.Random(3)
    return lambda f: rng.choice(["minecraft:potted_fern", "minecraft:potted_azalea_bush", "minecraft:potted_dead_bush",
                                    "minecraft:potted_bamboo", "minecraft:potted_oxeye_daisy"])


def server_rack():
    return lambda f: ["factory_blocks:megacell", "factory_blocks:circuit", S("factory_blocks:fan", facing=f, on=False)]


def counter(wood):
    return lambda f: S(f"mcwfurnitures:{wood}_counter", facing=f)


def drawer(wood):
    return lambda f: S(f"mcwfurnitures:{wood}_drawer", facing=f, connection="single")


def chair_toward(room: Room, x, z, facing, wood):
    if room.free(x, z):
        room.place(x, z, S(f"refurbished_furniture:{wood}_chair", facing=facing, tucked=False))


def table_group(room: Room, cx, cz, wood, chairs=4, table="refurbished"):
    """2x1 or 1x1 table with chairs on free sides."""
    if not room.free(cx, cz):
        return False
    if table == "refurbished":
        room.place(cx, cz, S(f"refurbished_furniture:{wood}_table", north=False, south=False, east=False, west=False))
    else:
        room.place(cx, cz, S(f"mcwfurnitures:{wood}_table", north=False, south=False, east=False, west=False))
    if room.rng.random() < 0.6:
        put(room.c, cx, room.y + 1, cz, room.rng.choice(["refurbished_furniture:plate", S("handcrafted:white_cup", facing="north", pieces="2", waterlogged=False),
                                                        "minecraft:potted_azalea_bush", AIR]))
    for d in list(H4)[:chairs]:
        dx, dz = VEC[d]
        if room.rng.random() < 0.85:
            chair_toward(room, cx + dx, cz + dz, OPP[d], wood)
    return True


def bed(room: Room, x, z, facing, color="white", fancy=False):
    """facing = direction from foot to head. Head goes against the wall."""
    dx, dz = VEC[facing]
    if not (room.free(x, z) and room.free(x + dx, z + dz)):
        return False
    if fancy:
        name = f"handcrafted:{room.wood}_fancy_bed"
        props = dict(color=color, occupied=False, waterlogged=False)
        room.place(x, z, S(name, facing=facing, part="foot", **props))
        room.place(x + dx, z + dz, S(name, facing=facing, part="head", **props))
    else:
        name = f"minecraft:{color}_bed"
        room.place(x, z, S(name, facing=facing, part="foot", occupied=False))
        room.place(x + dx, z + dz, S(name, facing=facing, part="head", occupied=False))
    protect(room.c, (x, room.y, z), (x + dx, room.y, z + dz))
    return True


def beds_along(room: Room, side, color="white", spacing=2, fancy=False, stands=True):
    cells, facing_in = room.wall_run(side)
    head_dir = OPP[facing_in]          # head toward the wall
    n = 0
    for idx in range(0, len(cells), spacing):
        x, z = cells[idx]
        fx, fz = x + VEC[facing_in][0], z + VEC[facing_in][1]
        if bed(room, fx, fz, head_dir, color, fancy) if False else _bed_at_wall(room, x, z, facing_in, color, fancy):
            n += 1
            if stands and idx + 1 < len(cells):
                sx, sz = cells[idx + 1]
                if room.free(sx, sz):
                    room.place(sx, sz, S(f"handcrafted:{room.wood}_nightstand", facing=facing_in, color="none", waterlogged=False))
                    if room.rng.random() < 0.6:
                        put(room.c, sx, room.y + 1, sz, room.rng.choice([S("another_furniture:white_lamp", base=True, facing="up", lit=False),
                                                                      "supplementaries:book_pile", S("minecraft:candle", candles="1", lit=False, waterlogged=False)]))
    return n


def _bed_at_wall(room, x, z, facing_in, color, fancy):
    """Head on the wall cell (x, z), foot one step into the room."""
    fx, fz = x + VEC[facing_in][0], z + VEC[facing_in][1]
    head_dir = OPP[facing_in]
    if not (room.free(x, z) and room.free(fx, fz)):
        return False
    name = f"handcrafted:{room.wood}_fancy_bed" if fancy else f"minecraft:{color}_bed"
    extra = dict(color=color, occupied=False, waterlogged=False) if fancy else dict(occupied=False)
    room.place(fx, fz, S(name, facing=head_dir, part="foot", **extra))
    room.place(x, z, S(name, facing=head_dir, part="head", **extra))
    protect(room.c, (x, room.y, z), (fx, room.y, fz))
    return True


# ----------------------------------------------------------------------------- room kinds

def _bedroom(r: Room, light):
    sides = r.quiet_sides()
    _bed_at_wall_center(r, sides[0])
    run(r, sides[1 % len(sides)], [wardrobe(r.wood), drawer(r.wood), None, potted(r.rng)], start=0)
    if len(sides) > 2:
        run(r, sides[2], [desk_with_pc(r.wood, pc=r.rng.random() < 0.4)])
    wall_decor(r, sides[0], [lambda f: S(f"beautify:{r.wood}_picture_frame", facing=f, frame_motive=str(r.rng.randint(0, 12)))], dy=2, spacing=99)
    rug(r, r.color, 1)


def _bed_at_wall_center(r: Room, side):
    cells, facing_in = r.wall_run(side)
    mid = len(cells) // 2
    for idx in (mid, mid - 1, mid + 1, 1, len(cells) - 2):
        if 0 <= idx < len(cells):
            x, z = cells[idx]
            if _bed_at_wall(r, x, z, facing_in, r.color, fancy=r.rng.random() < 0.5):
                for side_idx in (idx - 1, idx + 1):
                    if 0 <= side_idx < len(cells):
                        sx, sz = cells[side_idx]
                        if r.free(sx, sz):
                            r.place(sx, sz, S(f"handcrafted:{r.wood}_nightstand", facing=facing_in, color="none", waterlogged=False))
                            put(r.c, sx, r.y + 1, sz, S("another_furniture:white_lamp", base=True, facing="up", lit=False))
                return True
    return False


def _living(r: Room, light):
    sides = r.quiet_sides()
    a = sides[0]
    cells, f = r.wall_run(a)
    mid = len(cells) // 2
    color = r.rng.choice(["gray", "brown", "green", "blue", "red", "white"])
    sofa = [(mid - 1, "left"), (mid, "middle"), (mid + 1, "right")]
    for idx, kind in sofa:
        if 0 <= idx < len(cells) and r.free(*cells[idx]):
            r.place(*cells[idx], S(f"another_furniture:{color}_sofa", facing=f, type=kind))
    # coffee table one step in, TV on the opposite wall
    tx, tz = cells[mid][0] + VEC[f][0] * 2, cells[mid][1] + VEC[f][1] * 2
    if r.free(tx, tz):
        r.place(tx, tz, S(f"mcwfurnitures:{r.wood}_coffee_table", connection="with_leg"))
    opp = OPP[a]
    if opp not in r.door_sides():
        oc, of = r.wall_run(opp)
        m2 = len(oc) // 2
        if r.free(*oc[m2]):
            r.place(*oc[m2], S(f"mcwfurnitures:{r.wood}_drawer", facing=of, connection="single"))
            put(r.c, oc[m2][0], r.y + 1, oc[m2][1], S("refurbished_furniture:television", facing=of, powered=False))
        run(r, opp, [bookshelf_tall(r.wood), potted(r.rng)], start=0)
    if len(sides) > 1:
        run(r, sides[1], [potted(r.rng), bookshelf_tall(r.wood), None, lambda f: S("another_furniture:white_lamp", base=True, facing="up", lit=False)])
    rug(r, r.color, 1)


def _kitchen(r: Room, light):
    side = r.quiet_sides()[0]
    t = "light" if r.rng.random() < 0.6 else "dark"
    cab = r.rng.choice(["white", "light_gray", "gray", "oak", "spruce", "birch"])
    makers = [fridge(t == "dark"),
              lambda f: S(f"refurbished_furniture:{cab}_kitchen_drawer", facing=f, open=False),
              lambda f: S(f"refurbished_furniture:{cab}_kitchen_sink", facing=f),
              lambda f: S(f"refurbished_furniture:{cab}_kitchen_drawer", facing=f, open=r.rng.random() < 0.4),
              lambda f: S(f"refurbished_furniture:{t}_stove", facing=f, open=False),
              lambda f: [S(f"refurbished_furniture:{cab}_kitchen_cabinetry", facing=f, shape="default"),
                         S(f"refurbished_furniture:{t}_microwave", facing=f, open=False)],
              lambda f: [S(f"refurbished_furniture:{cab}_kitchen_cabinetry", facing=f, shape="default"),
                         S(f"refurbished_furniture:{r.wood}_cutting_board", facing=f)]]
    placed = run(r, side, makers)
    for x, z, f in placed:
        if get(r.c, x, r.y, z).endswith("_stove"):
            put(r.c, x, r.y + 2, z, S(f"refurbished_furniture:{t}_range_hood", facing=f, powered=False))
    cx, cz = (r.x1 + r.x2) // 2, (r.z1 + r.z2) // 2
    if r.w >= 4 and r.d >= 4:
        table_group(r, cx, cz + (1 if side == "north" else -1 if side == "south" else 0), r.wood)


def _bathroom(r: Room, light):
    side = r.quiet_sides()[0]
    color = r.rng.choice(["white", "light_gray", "light_blue"])
    run(r, side, [lambda f: S(f"refurbished_furniture:{color}_toilet", facing=f),
                  lambda f: S(f"refurbished_furniture:{color}_basin", facing=f), None])
    sides = r.quiet_sides()
    if len(sides) > 1:
        cells, f = r.wall_run(sides[1])
        if len(cells) >= 3:
            a, b = cells[1], cells[2]
            if r.free(*a) and r.free(*b):
                axis_dir = "east" if b[0] > a[0] else "west" if b[0] < a[0] else "south" if b[1] > a[1] else "north"
                r.place(*a, S(f"refurbished_furniture:{color}_bath", facing=axis_dir, type="bottom"))
                r.place(*b, S(f"refurbished_furniture:{color}_bath", facing=axis_dir, type="head"))
    for x in range(r.x1, r.x2 + 1):
        for z in range(r.z1, r.z2 + 1):
            if is_air(r.c, x, r.y - 1, z) is False and (x, z) not in r.used:
                pass


def _office(r: Room, light, pc=True):
    # desk islands every 3 cells facing a chair
    for z in range(r.z1 + 1, r.z2, 3):
        for x in range(r.x1 + 1, r.x2, 3):
            if r.free(x, z) and r.free(x, z + 1):
                r.place(x, z, S(f"mcwfurnitures:{r.wood}_modern_desk", facing="north", connection="single"))
                if r.rng.random() < 0.8:
                    put(r.c, x, r.y + 1, z, S("refurbished_furniture:computer", facing="south", powered=False)
                        if pc and r.rng.random() < 0.7 else r.rng.choice(["supplementaries:book_pile",
                                                                           S("cluttered:book_open", facing="south", waterlogged=False)]))
                if r.rng.random() < 0.85:
                    r.place(x, z + 1, S(f"refurbished_furniture:{r.wood}_chair", facing="north", tucked=False))
    side = r.quiet_sides()[0]
    run(r, side, [lambda f: S(f"mcwfurnitures:{r.wood}_double_drawer", facing=f, connection="single"),
                  bookshelf_tall(r.wood), lambda f: S("cluttered:card_index", facing=f, part="1", waterlogged=False),
                  potted(r.rng), lambda f: S(f"refurbished_furniture:{r.wood}_storage_cabinet", facing=f, hinge="left", open=False)])
    wall_decor(r, side, [lambda f: S("supplementaries:notice_board", facing=f, has_book=False),
                         lambda f: S("supplementaries:clock_block", facing=f, two_faced=False)], dy=2, spacing=4)
    clutter(r, 2)


def _classroom(r: Room, light):
    front = r.quiet_sides()[0]
    cells, f = r.wall_run(front)
    mid = len(cells) // 2
    for idx in range(max(0, mid - 2), min(len(cells), mid + 3)):
        x, z = cells[idx]
        if r.free(x, z) or True:
            put(r.c, x, r.y + 1, z, S("supplementaries:blackboard", facing=f))
    tx, tz = cells[mid][0] + VEC[f][0], cells[mid][1] + VEC[f][1]
    if r.free(tx, tz):
        r.place(tx, tz, S(f"handcrafted:{r.wood}_desk", facing=f, color="none", waterlogged=False))
        put(r.c, tx, r.y + 1, tz, S("supplementaries:globe", facing=f))
    # rows of student seats facing the board
    look = OPP[f]
    for depth in range(3, 30, 2):
        for idx in range(1, len(cells) - 1, 2):
            x, z = cells[idx][0] + VEC[f][0] * depth, cells[idx][1] + VEC[f][1] * depth
            bx, bz = x + VEC[look][0], z + VEC[look][1]
            if r.inside(x, z) and r.inside(bx, bz) and r.free(x, z) and r.free(bx, bz):
                r.place(bx, bz, S(f"mcwfurnitures:{r.wood}_table", north=False, south=False, east=False, west=False))
                r.place(x, z, S(f"refurbished_furniture:{r.wood}_chair", facing=look, tucked=False))
    back = OPP[front]
    if back not in r.door_sides():
        run(r, back, [bookshelf_tall(r.wood), bookshelf_tall(r.wood), potted(r.rng), bookshelf_tall(r.wood)])


def _ward(r: Room, light):
    for side in r.quiet_sides()[:2]:
        beds_along(r, side, color=r.rng.choice(["white", "light_blue"]), spacing=3, stands=True)
    for x, z, f in run(r, r.quiet_sides()[-1], [lambda f: S("refurbished_furniture:white_basin", facing=f),
                                                lambda f: S("refurbished_furniture:white_storage_cabinet", facing=f, hinge="left", open=False)
                                                if False else S("refurbished_furniture:birch_storage_cabinet", facing=f, hinge="left", open=False)]):
        pass
    # IV stands
    for _ in range(2):
        x, z = r.rng.randint(r.x1, r.x2), r.rng.randint(r.z1, r.z2)
        if r.free(x, z):
            r.place(x, z, S("minecraft:iron_bars"))
            put(r.c, x, r.y + 1, z, S("minecraft:chain", axis="y", waterlogged=False))
            put(r.c, x, r.y + 2, z, S("minecraft:lantern", hanging=True, waterlogged=False) if False else
                S("supplementaries:jar"))


def _lab(r: Room, light):
    sides = r.quiet_sides()
    makers = [lambda f: S("minecraft:smooth_quartz"), lambda f: ["minecraft:smooth_quartz", "minecraft:brewing_stand"],
              lambda f: [S(f"refurbished_furniture:white_kitchen_sink", facing=f)],
              lambda f: ["minecraft:smooth_quartz", S("cluttered:assorted_glass_jars", facing=f, waterlogged=False)],
              lambda f: ["minecraft:smooth_quartz", "supplementaries:jar"],
              lambda f: [S("mcwfurnitures:birch_modern_desk", facing="north" if f in ("north", "south") else "east", connection="single"),
                         S("refurbished_furniture:computer", facing=f, powered=False)]]
    placed = run(r, sides[0], makers)
    for x, z, f in placed[:3]:
        put(r.c, x, r.y + 2, z, S("handcrafted:kitchen_hood", facing=f))
    if len(sides) > 1:
        run(r, sides[1], [lambda f: "minecraft:cauldron", lambda f: ["minecraft:glass", "minecraft:glass"],
                          lambda f: S("refurbished_furniture:light_fridge", facing=f, open=False),
                          lambda f: S("beautify:botanist_workbench", facing=f)])
    # central bench island
    cx, cz = (r.x1 + r.x2) // 2, (r.z1 + r.z2) // 2
    for dx in (-1, 0, 1):
        if r.free(cx + dx, cz) and r.w >= 5 and r.d >= 5:
            r.place(cx + dx, cz, "minecraft:white_concrete" if dx else "minecraft:smooth_quartz")
            put(r.c, cx + dx, r.y + 1, cz, r.rng.choice(["supplementaries:jar", S("cluttered:book_open", facing="north", waterlogged=False),
                                                       "minecraft:brewing_stand", AIR]))


def _server(r: Room, light):
    for x in range(r.x1 + 1, r.x2, 2):
        for z in range(r.z1 + 1, r.z2):
            if r.free(x, z) and (z - r.z1) % 4 != 0:
                r.place(x, z, "factory_blocks:megacell")
                put(r.c, x, r.y + 1, z, r.rng.choice(["factory_blocks:circuit", "factory_blocks:gcircuit", "factory_blocks:bcircuit"]))
                if r.h > 2:
                    put(r.c, x, r.y + 2, z, "factory_blocks:cables")
    run(r, r.quiet_sides()[0], [lambda f: S("factory_blocks:fan", facing=f, on=False)] * 4, step=2)


def _control(r: Room, light):
    front = r.quiet_sides()[0]
    cells, f = r.wall_run(front)
    for x, z in cells:
        if r.free(x, z):
            r.place(x, z, "factory_blocks:pgcircuit" if r.rng.random() < 0.5 else "factory_blocks:wireframe")
            put(r.c, x, r.y + 1, z, S("refurbished_furniture:television", facing=f, powered=False)
                if r.rng.random() < 0.5 else "factory_blocks:circuit")
            if r.h >= 3:
                put(r.c, x, r.y + 2, z, "factory_blocks:bwireframe")
    for idx in range(1, len(cells) - 1, 2):
        x, z = cells[idx][0] + VEC[f][0] * 2, cells[idx][1] + VEC[f][1] * 2
        if r.free(x, z):
            r.place(x, z, S("mcwfurnitures:gray_chaise" if False else f"refurbished_furniture:{r.wood}_chair", facing=OPP[f], tucked=False))
    cx, cz = (r.x1 + r.x2) // 2 + VEC[f][0] * 4, (r.z1 + r.z2) // 2 + VEC[f][1] * 4
    if r.inside(cx, cz) and r.free(cx, cz):
        r.place(cx, cz, "factory_blocks:metalbox")
        put(r.c, cx, r.y + 1, cz, S("ad_astra:earth_globe", facing=f) if False else S("supplementaries:globe", facing=f))


def _storage(r: Room, light):
    for side in r.quiet_sides()[:3]:
        cells, f = r.wall_run(side)
        for idx, (x, z) in enumerate(cells):
            if not r.free(x, z):
                continue
            roll = r.rng.random()
            if roll < 0.35:
                r.place(x, z, S(f"another_furniture:{r.wood}_shelf", facing=f, horizontal="single"))
                put(r.c, x, r.y + 1, z, S("minecraft:barrel", facing="up", open=False))
            elif roll < 0.6:
                r.place(x, z, S("minecraft:barrel", facing="up", open=False))
                if r.rng.random() < 0.5:
                    put(r.c, x, r.y + 1, z, S("cluttered:cardboard_box_open", facing=f, open_state="closed", waterlogged=False))
            elif roll < 0.75:
                r.place(x, z, S("supplementaries:sack", open=False))
            elif roll < 0.9:
                r.place(x, z, S("refurbished_furniture:oak_crate", open=False))
                put(r.c, x, r.y + 1, z, S("refurbished_furniture:oak_crate", open=False))
    if r.w >= 6 and r.d >= 6:
        cx, cz = (r.x1 + r.x2) // 2, (r.z1 + r.z2) // 2
        for dx in (-1, 0):
            for dz in (-1, 0):
                if r.free(cx + dx, cz + dz):
                    r.place(cx + dx, cz + dz, "minecraft:spruce_slab" if False else slab("minecraft:spruce_slab"))
                    put(r.c, cx + dx, r.y + 1, cz + dz, S("minecraft:barrel", facing="up", open=False) if r.rng.random() < 0.5 else
                        S("cluttered:cardboard_box_open", facing="north", open_state="full", waterlogged=False))


def _shop(r: Room, light):
    sides = r.quiet_sides()
    cells, f = r.wall_run(sides[0])
    for idx, (x, z) in enumerate(cells):
        if r.free(x, z):
            r.place(x, z, S(f"mcwfurnitures:{r.wood}_counter", facing=f))
            if idx == len(cells) // 2:
                put(r.c, x, r.y + 1, z, "another_furniture:service_bell")
            elif r.rng.random() < 0.3:
                put(r.c, x, r.y + 1, z, S("refurbished_furniture:computer", facing=f, powered=False))
    for side in sides[1:3]:
        run(r, side, [lambda f: [S(f"another_furniture:{r.wood}_shelf", facing=f, horizontal="single"),
                                 S(f"another_furniture:{r.wood}_shelf", facing=f, horizontal="single")]] * 12)
    # display racks in the middle
    for x in range(r.x1 + 2, r.x2 - 1, 3):
        for z in range(r.z1 + 3, r.z2 - 1):
            if r.free(x, z):
                r.place(x, z, S(f"mcwfurnitures:{r.wood}_glass_table", north=False, south=False, east=False, west=False)
                        if r.rng.random() < 0.3 else S("supplementaries:item_shelf", facing="east") if False else
                        S(f"refurbished_furniture:{r.wood}_crate", open=r.rng.random() < 0.5))


def _cafe(r: Room, light):
    side = r.quiet_sides()[0]
    run(r, side, [counter(r.wood), counter(r.wood), lambda f: S("refurbished_furniture:light_stove", facing=f, open=False),
                  counter(r.wood), fridge()])
    for x in range(r.x1 + 2, r.x2 - 1, 3):
        for z in range(r.z1 + 3, r.z2 - 1, 3):
            table_group(r, x, z, r.wood, chairs=4)
    rug(r, None, 99)


def _workshop(r: Room, light):
    side = r.quiet_sides()[0]
    run(r, side, [lambda f: S("refurbished_furniture:workbench", facing=f, powered=False), lambda f: S("minecraft:anvil", facing=CW[f]),
                  lambda f: S("minecraft:grindstone", face="floor", facing=f), lambda f: "minecraft:smithing_table",
                  lambda f: S("minecraft:barrel", facing="up", open=False), lambda f: "minecraft:crafting_table"])
    if len(r.quiet_sides()) > 1:
        run(r, r.quiet_sides()[1], [lambda f: S(f"another_furniture:{r.wood}_shelf", facing=f, horizontal="single"),
                                    lambda f: S("immersiveengineering:wooden_barrel"), lambda f: S("supplementaries:sack", open=False),
                                    lambda f: "minecraft:cartography_table"])
    clutter(r, 3, [S("minecraft:chain", axis="x", waterlogged=False), "minecraft:iron_trapdoor" if False else slab("minecraft:smooth_stone_slab"),
                   S("cluttered:cardboard_box_open", facing="west", open_state="empty", waterlogged=False)])


def _lobby(r: Room, light):
    side = r.quiet_sides()[0]
    cells, f = r.wall_run(side)
    mid = len(cells) // 2
    for idx in range(max(0, mid - 2), min(len(cells), mid + 3)):
        x, z = cells[idx][0] + VEC[f][0] * 2, cells[idx][1] + VEC[f][1] * 2
        if r.free(x, z):
            r.place(x, z, S(f"mcwfurnitures:{r.wood}_counter", facing=OPP[f]))
            if idx == mid:
                put(r.c, x, r.y + 1, z, "another_furniture:service_bell")
            elif idx == mid + 1:
                put(r.c, x, r.y + 1, z, S("refurbished_furniture:computer", facing=OPP[f], powered=False))
    wall_decor(r, side, [lambda f: S("supplementaries:clock_block", facing=f, two_faced=False)], dy=2, spacing=99)
    for other in r.quiet_sides()[1:3]:
        cs, ff = r.wall_run(other)
        color = r.rng.choice(["gray", "blue", "green", "brown"])
        for k, idx in enumerate(range(1, min(len(cs) - 1, 5))):
            if r.free(*cs[idx]):
                r.place(*cs[idx], S(f"another_furniture:{color}_sofa", facing=ff, type="left" if k == 0 else "middle"))
        run(r, other, [potted(r.rng)] * 2, start=max(0, len(cs) - 2))
    rug(r, r.color, 2)


def _archive(r: Room, light):
    for x in range(r.x1 + 1, r.x2, 2):
        for z in range(r.z1 + 1, r.z2):
            if r.free(x, z) and (z - r.z1) % 5 != 0:
                r.place(x, z, "minecraft:bookshelf" if r.rng.random() < 0.8 else "minecraft:chiseled_bookshelf" if False else "minecraft:bookshelf")
                if r.h >= 3:
                    put(r.c, x, r.y + 1, z, "minecraft:bookshelf" if r.rng.random() < 0.75 else AIR)
    for side in r.quiet_sides()[:1]:
        run(r, side, [lambda f: S("cluttered:card_index", facing=f, part="1", waterlogged=False),
                      lambda f: S("cluttered:card_index", facing=f, part="2", waterlogged=False),
                      lambda f: S(f"mcwfurnitures:{r.wood}_desk", facing="north" if f in ("north", "south") else "east", connection="single")])
    clutter(r, 4)


def _dorm(r: Room, light):
    for side in r.quiet_sides()[:2]:
        beds_along(r, side, color=r.rng.choice(["gray", "light_gray", "green", "brown"]), spacing=2, stands=False)
    run(r, r.quiet_sides()[-1], [wardrobe(r.wood)] * 6)


def _locker(r: Room, light):
    for side in r.quiet_sides()[:2]:
        run(r, side, [wardrobe("spruce")] * 12)
    cx, cz = (r.x1 + r.x2) // 2, (r.z1 + r.z2) // 2
    for dz in range(-2, 3):
        if r.free(cx, cz + dz):
            r.place(cx, cz + dz, stair("minecraft:spruce_stairs", "east"))


def _clinic(r: Room, light):
    side = r.quiet_sides()[0]
    beds_along(r, side, color="white", spacing=99, stands=False)
    run(r, r.quiet_sides()[1 % len(r.quiet_sides())], [lambda f: S("refurbished_furniture:white_basin", facing=f),
                                                        lambda f: S("refurbished_furniture:birch_storage_cabinet", facing=f, hinge="left", open=False),
                                                        desk_with_pc("birch")])


def _pharmacy(r: Room, light):
    for side in r.quiet_sides()[:2]:
        run(r, side, [lambda f: [S("refurbished_furniture:birch_storage_cabinet", facing=f, hinge="left", open=r.rng.random() < 0.4),
                                 S("cluttered:assorted_glass_jars", facing=f, waterlogged=False)]] * 10)
    _shop_counter(r)


def _shop_counter(r):
    side = r.quiet_sides()[-1]
    cells, f = r.wall_run(side)
    for x, z in cells[1:-1]:
        fx, fz = x + VEC[f][0], z + VEC[f][1]
        if r.free(fx, fz):
            r.place(fx, fz, S(f"mcwfurnitures:{r.wood}_counter", facing=OPP[f]))


def _garage(r: Room, light):
    side = r.quiet_sides()[0]
    run(r, side, [lambda f: S("refurbished_furniture:workbench", facing=f, powered=False), lambda f: S("minecraft:barrel", facing="up", open=False),
                  lambda f: S("immersiveengineering:wooden_barrel"), lambda f: "minecraft:anvil" if False else S("minecraft:anvil", facing=CW[f]),
                  lambda f: S("minecraft:barrel", facing="up", open=False)])
    for x in range(r.x1, r.x2 + 1):
        for z in range(r.z1, r.z2 + 1):
            if r.rng.random() < 0.05 and r.free(x, z):
                put(r.c, x, r.y, z, "minecraft:black_carpet")


def _generator(r: Room, light):
    """Scenic machinery hall: blocks only, nothing that drops a working machine."""
    for x in range(r.x1 + 1, r.x2, 4):
        for z in range(r.z1 + 1, r.z2 - 1, 4):
            if all(r.free(x + dx, z + dz) for dx in (0, 1) for dz in (0, 1)):
                for dx in (0, 1):
                    for dz in (0, 1):
                        r.place(x + dx, z + dz, "create:industrial_iron_block")
                        put(r.c, x + dx, r.y + 1, z + dz, "factory_blocks:large_plating" if (dx + dz) % 2 else "factory_blocks:gears")
                put(r.c, x, r.y + 2, z, S("factory_blocks:fan", facing="south", on=False))
                put(r.c, x + 1, r.y + 2, z + 1, "factory_blocks:exhaust")
    run(r, r.quiet_sides()[0], [lambda f: "factory_blocks:metalbox", lambda f: ["factory_blocks:wireframe", "factory_blocks:circuit"]] * 4)


def _pump(r: Room, light):
    for x in range(r.x1 + 1, r.x2, 3):
        if r.free(x, (r.z1 + r.z2) // 2):
            cz = (r.z1 + r.z2) // 2
            r.place(x, cz, "factory_blocks:large_pipes")
            put(r.c, x, r.y + 1, cz, "factory_blocks:piping")
            for z in range(r.z1, r.z2 + 1):
                if is_air(r.c, x, r.y + r.h - 1, z):
                    put(r.c, x, r.y + r.h - 1, z, "factory_blocks:small_pipes")


def _cell(r: Room, light):
    side = r.quiet_sides()[0]
    _bed_at_wall_center(r, side)
    run(r, r.quiet_sides()[-1], [lambda f: S("refurbished_furniture:white_toilet", facing=f)])


FURNISHERS = dict(bedroom=_bedroom, living=_living, kitchen=_kitchen, bathroom=_bathroom, office=_office,
                  classroom=_classroom, ward=_ward, lab=_lab, server=_server, control=_control, storage=_storage,
                  shop=_shop, cafe=_cafe, workshop=_workshop, lobby=_lobby, archive=_archive, dorm=_dorm,
                  locker=_locker, clinic=_clinic, pharmacy=_pharmacy, garage=_garage, generator=_generator,
                  pump=_pump, cell=_cell)


def furnish(r: Room, light=None, lights=True):
    FURNISHERS[r.kind](r, light)
    if lights and light is not None:
        ceiling_lights(r, light, 4 if r.kind not in ("server", "generator") else 3)
    return r


# ----------------------------------------------------------------------------- floor planning

def wall_fill(c, x1, y1, z1, x2, y2, z2, state):
    """Partition wall that leaves protected cells (entrances, stairs) open."""
    prot = protected(c)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                if (x, y, z) not in prot:
                    put(c, x, y, z, state)


def plan_corridor(c, x1, z1, x2, z2, y, h, axis, cw, room_len, wall, door_block, rng, kinds, skip=frozenset(),
                  light=None, wood="oak", color="light_gray", abandoned=0.5, both_sides=True, loot_rooms=None,
                  furnish_rooms=True):
    """Split the interior rectangle x1..x2 / z1..z2 (feet level y, h free layers) with a
    corridor of width cw along `axis` ('x' or 'z'). Rooms of about room_len cells line
    both sides; kinds cycles through room functions.

    Columns that hold a stair core (`skip` cells) stay open to the corridor. Protected
    cells at feet level inside a band (building entrances) become 1-wide passages
    walled on both sides, so every entrance reaches the corridor.
    Returns (rooms, corridor rect)."""
    prot = protected(c)
    if axis == "x":
        u1, u2, v1, v2 = x1, x2, z1, z2
        xz = lambda u, v: (u, v)  # noqa: E731
    else:
        u1, u2, v1, v2 = z1, z2, x1, x2
        xz = lambda u, v: (v, u)  # noqa: E731
    mid = (v1 + v2) // 2
    cv1 = mid - cw // 2
    cv2 = cv1 + cw - 1
    bands = [("lo", v1, cv1 - 2, cv1 - 1)]
    if both_sides:
        bands.append(("hi", cv2 + 2, v2, cv2 + 1))
    cx1, cz1 = xz(u1, cv1)
    cx2, cz2 = xz(u2, cv2)
    corridor = (min(cx1, cx2), min(cz1, cz2), max(cx1, cx2), max(cz1, cz2))
    rooms = []

    def wfill(ua, va, ub, vb):
        xa, za = xz(ua, va)
        xb, zb = xz(ub, vb)
        wall_fill(c, xa, y, za, xb, y + h - 1, zb, wall)

    def clear_col(u, v):
        x, z = xz(u, v)
        fill(c, x, y, z, x, y + h - 1, z, AIR)

    for name, a, b, wv in bands:
        if b < a:
            continue
        wfill(u1, wv, u2, wv)
        core = {u for u in range(u1, u2 + 1) if any(xz(u, v) in skip for v in range(a, b + 1))}
        passages = {u for u in range(u1, u2 + 1) if any((*xz(u, v)[:1], y, xz(u, v)[1]) in prot
                                                       for v in range(a, b + 1)) and u not in core}
        blocked = set(core)
        for pu in passages:
            blocked |= {pu - 1, pu, pu + 1}
        for u in core:
            clear_col(u, wv)
        for pu in passages:
            clear_col(pu, wv)
            for v in range(a, b + 1):
                x, z = xz(pu, v)
                if (x, y, z) not in prot:
                    fill(c, x, y, z, x, y + h - 1, z, AIR)
            for side_u in (pu - 1, pu + 1):
                if u1 <= side_u <= u2 and side_u not in core:
                    wfill(side_u, a, side_u, b)
        # free segments between blocked columns
        segs, cur = [], []
        for u in range(u1, u2 + 1):
            if u in blocked:
                if cur:
                    segs.append(cur)
                cur = []
            else:
                cur.append(u)
        if cur:
            segs.append(cur)
        for seg in segs:
            s0, s1 = seg[0], seg[-1]
            # close the segment against open core columns
            if s0 - 1 in core:
                wfill(s0, a, s0, b)
                s0 += 1
            if s1 + 1 in core:
                wfill(s1, a, s1, b)
                s1 -= 1
            start = s0
            while start <= s1:
                end = min(s1, start + room_len - 1)
                if s1 - end < 3:
                    end = s1
                if end - start < 1:
                    break
                du = (start + end) // 2
                dx_, dz_ = xz(du, wv)
                fill(c, dx_, y, dz_, dx_, y + 1, dz_, AIR)
                if axis == "x":
                    facing = "north" if name == "lo" else "south"
                else:
                    facing = "west" if name == "lo" else "east"
                door(c, dx_, y, dz_, door_block, facing)
                rx1, rz1 = xz(start, a)
                rx2, rz2 = xz(end, b)
                r = Room(c, min(rx1, rx2), min(rz1, rz2), max(rx1, rx2), max(rz1, rz2), y, h, doors=[(dx_, dz_)],
                         kind=kinds[len(rooms) % len(kinds)], rng=random.Random(rng.random()), wood=wood, color=color,
                         abandoned=abandoned)
                rooms.append(r)
                if end < s1:
                    wfill(end + 1, a, end + 1, b)
                start = end + 2
    if furnish_rooms:
        for r in rooms:
            furnish(r, light)
    if loot_rooms:
        step = max(1, len(rooms) // max(1, len(loot_rooms)))
        for r, table in zip(rooms[::step], loot_rooms):
            place_room_loot(r, table)
    return rooms, corridor


def place_room_loot(r: Room, table, barrel=False):
    """Loot container in a free wall slot of the room (never in the door path)."""
    for side in r.quiet_sides():
        cells, f = r.wall_run(side)
        for x, z in cells[1:-1] + cells:
            if r.free(x, z) and is_air(r.c, x, r.y + 1, z):
                loot(r.c, x, r.y, z, table, facing=f, barrel=barrel)
                r.used.add((x, z))
                return (x, r.y, z)
    for x in range(r.x1, r.x2 + 1):
        for z in range(r.z1, r.z2 + 1):
            if r.free(x, z) and is_air(r.c, x, r.y + 1, z):
                loot(r.c, x, r.y, z, table, facing="north", barrel=barrel)
                r.used.add((x, z))
                return (x, r.y, z)
    return None


def corridor_dressing(c, rect, y, h, rng, light, wall_items=True):
    x1, z1, x2, z2 = rect
    room = Room(c, x1, z1, x2, z2, y, h, rng=rng)
    ceiling_lights(room, light, 5)
    if wall_items:
        for _ in range(max(1, (x2 - x1 + z2 - z1) // 6)):
            x, z = rng.randint(x1, x2), rng.randint(z1, z2)
            edge = x in (x1, x2) or z in (z1, z2)
            if edge and is_air(c, x, y, z) and is_air(c, x, y + 1, z):
                put(c, x, y, z, rng.choice(["minecraft:potted_fern", S("refurbished_furniture:recycle_bin", facing="north", open=False),
                                            S("supplementaries:sack", open=False), "minecraft:white_carpet"]))
