"""Vila alpina em duas plantas: pousada, resgate de montanha, casas de guia e teleférico parado."""
from structures_p19.terra_util import *

STONES = (("minecraft:cobblestone", 3), ("minecraft:stone_bricks", 3), ("minecraft:andesite", 2), "minecraft:stone")
CONC, STEEL, RED = "immersiveengineering:concrete", "immersiveengineering:sheetmetal_steel", "minecraft:red_concrete"
FENCE, BARS = "minecraft:dark_oak_fence", "minecraft:iron_bars"
CHAIN = "minecraft:chain"
FH = 5


def snowcap(c, x, y, z, seed=5, low=3):
    """Camada de neve sobre bloco cheio, com altura ondulada."""
    n = low + int(noise(seed, x, z, 4) * 3.5)
    k.put(c, x, y, z, S("minecraft:snow", layers=max(1, min(8, n))))


class Chalet:
    """Chalé de empena frontal: térreo de pedra, andares de toras, sacada e telhado largo nevado."""

    def __init__(self, c, x1, z1, x2, z2, y, floors, front, seed=1, shutter="spruce", stone=1, loft=True):
        self.c, self.box, self.y, self.floors, self.front = c, (x1, z1, x2, z2), y, floors, front
        self.ns = front in ("north", "south")
        self.U, self.W = (x2 - x1, z2 - z1) if self.ns else (z2 - z1, x2 - x1)
        assert self.U % 2 == 0, "vão ímpar"
        self.back, self.du = OPP[front], "east" if self.ns else "south"
        self.rng, self.shutter, self.stone, self.loft = random.Random(seed), shutter, stone, loft
        self.build()

    def P(self, u, w):
        x1, z1, x2, z2 = self.box
        return {"south": (x1 + u, z2 - w), "north": (x1 + u, z1 + w), "east": (x2 - w, z1 + u), "west": (x1 + w, z1 + u)}[self.front]

    def put(self, u, y, w, s, keep=False):
        x, z = self.P(u, w)
        k.put(self.c, x, y, z, s, keep=keep)

    def fill(self, u1, y1, w1, u2, y2, w2, s):
        for u in range(min(u1, u2), max(u1, u2) + 1):
            for w in range(min(w1, w2), max(w1, w2) + 1):
                for y in range(y1, y2 + 1):
                    self.put(u, y, w, s)

    def log(self, name, along):                  # along: "u", "w" or "y"
        axis = "y" if along == "y" else ("x" if (along == "u") == self.ns else "z")
        return S("minecraft:" + name, axis=axis)

    def level(self, f):
        return self.y + f * FH

    def window(self, a, y, wall, wide=2):
        """Janela com folhas abertas. wall: front, back, left, right; a é a posição ao longo da parede."""
        side = {"front": (None, 0), "back": (None, self.W), "left": (0, None), "right": (self.U, None)}[wall]
        out = {"front": self.front, "back": self.back, "left": OPP[self.du], "right": self.du}[wall]
        for i in range(-1, wide + 1):
            u, w = (a + i, side[1]) if side[0] is None else (side[0], a + i)
            du, dw = {"front": (0, -1), "back": (0, 1), "left": (-1, 0), "right": (1, 0)}[wall]
            for v in (0, 1):
                if 0 <= i < wide:
                    self.put(u, y + v, w, "minecraft:glass_pane")
                else:
                    self.put(u + du, y + v, w + dw, k.trapdoor(f"minecraft:{self.shutter}_trapdoor", out, "bottom", True), keep=True)
            if 0 <= i < wide and self.rng.random() < .8:
                self.put(u + du, y - 1, w + dw, k.trapdoor("minecraft:dark_oak_trapdoor", out, "top", False), keep=True)

    def build(self):
        U, W, y, top = self.U, self.W, self.y, self.level(self.floors)
        self.fill(0, y - 1, 0, U, y - 1, W, "minecraft:cobblestone")
        self.fill(0, y, 0, U, y, W, "minecraft:spruce_planks")
        for f in range(self.floors):
            Y = self.level(f)
            stone = f < self.stone
            for v in range(Y + (0 if f == 0 else 1), Y + FH):
                for u in range(U + 1):
                    for w in (0, W):
                        self.put(u, v, w, pick(self.rng, *STONES) if stone else self.log("stripped_spruce_log", "u"))
                for w in range(W + 1):
                    for u in (0, U):
                        self.put(u, v, w, pick(self.rng, *STONES) if stone else self.log("stripped_spruce_log", "w"))
                for u in (0, U):
                    for w in (0, W):
                        self.put(u, v, w, "minecraft:stone_bricks" if stone else self.log("spruce_log", "y"))
            self.fill(1, Y + 1, 1, U - 1, Y + FH - 1, W - 1, AIR)
            self.fill(0, Y + FH, 0, U, Y + FH, W, "minecraft:spruce_planks")
            for u in range(0, U + 1, 4):         # beam ends under the balcony
                for w in range(-2, 0):
                    self.put(u, Y + FH - 1, w, self.log("dark_oak_log", "w")) if f + 1 < self.floors else None
            if f:                                # balcony on the gable front
                self.fill(-1, Y, -2, U + 1, Y, -1, "minecraft:dark_oak_planks")
                self.fill(-1, Y + 1, -2, U + 1, Y + 1, -2, FENCE)
                self.fill(-1, Y + 1, -1, -1, Y + 1, -1, FENCE), self.fill(U + 1, Y + 1, -1, U + 1, Y + 1, -1, FENCE)
                self.fill(0, Y + 1, -1, U, Y + 3, -1, AIR)
        for u in (0, U):                         # porch posts
            if self.floors > 1:
                self.fill(u, y, -2, u, y + FH - 1, -2, self.log("dark_oak_log", "y"))
        # Roof: shallow, half a block each step, deck in dark oak, snow on top, bare verge boards.
        eave, r1, r2 = 2, -3, W + 2
        for u in range(-eave, U + eave + 1):
            e = min(u + eave, U + eave - u)
            Y = top - 1 + e // 2
            for w in range(r1, r2 + 1):
                verge = w in (r1, r2)
                self.put(u, Y, w, self.log("stripped_dark_oak_log", "u") if verge else "minecraft:dark_oak_planks")
                if 0 < w < W and 0 < u < U:
                    self.fill(u, top + 1, w, u, Y - 1, w, AIR)
                x, z = self.P(u, w)
                if not verge or e % 2:
                    if e % 2 or not verge:
                        k.put(self.c, x, Y + 1, z, S("minecraft:snow", layers=6 if e % 2 else 2))
            if 0 <= u <= U:                      # gable boards
                for w in (0, W):
                    for v in range(top, Y):
                        self.put(u, v, w, self.log("stripped_spruce_log", "y") if (u - U // 2) % 4 else self.log("spruce_log", "y"))
        ridge = top - 1 + (U // 2 + eave) // 2
        self.ridge = ridge
        for w in range(r1, r2 + 1):
            self.put(U // 2, ridge + 1, w, S("minecraft:snow", layers=5)) if r1 < w < r2 else None
        if ridge - top >= 3:
            for w in (0, W):
                self.fill(U // 2 - 1, top + 1, w, U // 2 + 1, top + 2, w, "minecraft:glass_pane")
        for w in (-2, W + 1):                    # purlin brackets in the gables
            for u in (0, U // 2, U):
                e = min(u + eave, U + eave - u)
                self.put(u, top - 2 + e // 2, w, self.log("dark_oak_log", "w"))

    def stairs(self, u, w, f, n=FH):
        x, z = self.P(u, w)
        flight(self.c, x, self.level(f) + 1, z, self.back, n, "minecraft:spruce_stairs")

    def wall(self, u1, w1, u2, w2, f, block="minecraft:spruce_planks"):
        self.fill(u1, self.level(f) + 1, w1, u2, self.level(f) + FH - 1, w2, block)

    def door(self, u, w, f, facing, block="minecraft:spruce_door"):
        x, z = self.P(u, w)
        opening(self.c, x, self.level(f) + 1, z, block, facing)

    def room(self, u1, w1, u2, w2, f, kind, doors, loot=None, color="red", wood="spruce", barrel=False, light=True):
        (ax, az), (bx, bz) = self.P(u1, w1), self.P(u2, w2)
        return room(self.c, min(ax, bx), min(az, bz), max(ax, bx), max(az, bz), self.level(f) + 1, FH - 1, kind,
                    k.lantern(True) if light else None, [self.P(*d) for d in doors], u1 * 7 + w1 + f * 31, wood, color, loot, barrel)

    def chimney(self, u, w, base=None):
        self.fill(u, base or self.y + 1, w, u, self.ridge + 2, w, "minecraft:stone_bricks")
        self.put(u, self.ridge + 3, w, k.slab("minecraft:stone_brick_slab"))


def inn(c, x1, z1, x2, z2, y, front, seed, loot):
    """Pousada de três andares, 17 × 19: salão e cozinha embaixo, dez quartos, sótão de depósito."""
    h = Chalet(c, x1, z1, x2, z2, y, 3, front, seed)
    U, W = h.U, h.W
    L, R = 6, 10
    h.wall(1, 9, U - 1, 9, 0), h.wall(L, 10, L, W - 1, 0), h.wall(R, 10, R, W - 1, 0)
    h.fill(7, y + 1, 9, 9, y + 3, 9, AIR)
    for u in (7, 8, 9):
        x, z = h.P(u, 9)
        k.protect(c, (x, y + 1, z), (x, y + 2, z))
    for u in (2, 5, 11, 14):                     # fronts, clear of doors and partitions
        for f in range(3):
            h.window(u, h.level(f) + 2, "front") if f == 0 and u in (2, 13) or f else None
    h.window(2, y + 2, "front"), h.window(13, y + 2, "front")
    for f in range(3):
        for w in ((3, 7, 11, 15) if f == 0 else (2, 8, 14)):
            h.window(w, h.level(f) + 2, "left"), h.window(w, h.level(f) + 2, "right")
        if f:
            for u in (3, 12):
                h.window(u, h.level(f) + 2, "back")
    x, z = h.P(8, 0)
    dx, dz = VEC[h.du]
    wide_door(c, x, y + 1, z, "minecraft:spruce_door", h.back, dx, dz)
    h.door(L, 11, 0, OPP[h.du])
    h.door(R, 16, 0, h.du)
    h.stairs(7, 12, 0)
    # Hearth on the left wall of the hall, chimney straight up between the rooms.
    h.fill(1, y + 1, 4, 1, y + 4, 6, "minecraft:stone_bricks")
    h.put(1, y + 1, 5, S("minecraft:campfire", facing=h.front, lit=False, signal_fire=False, waterlogged=False)), h.put(1, y + 2, 5, AIR)
    h.fill(2, y, 4, 2, y, 6, "minecraft:stone_bricks")
    h.room(1, 1, U - 1, 8, 0, "cafe", [(8, 0), (9, 0), (7, 9), (8, 9), (9, 9), (2, 5)])
    h.room(1, 10, L - 1, W - 1, 0, "kitchen", [(L, 11)], loot + "_inn")
    h.room(R + 1, 10, U - 1, W - 1, 0, "storage", [(R, 16)], loot + "_inn", barrel=True)
    for f in (1, 2):
        h.wall(L, 1, L, W - 1, f), h.wall(R, 1, R, W - 1, f)
        for w in (6, 12):
            h.wall(1, w, L - 1, w, f), h.wall(R + 1, w, U - 1, w, f)
        for u, s in ((L, OPP[h.du]), (R, h.du)):
            for w in (3, 9, 16):
                h.door(u, w, f, s)
        kinds = iter(("bedroom", "bedroom", "bathroom", "bedroom", "bedroom", "bedroom") if f == 1 else ("bedroom", "living", "bedroom", "bedroom", "bathroom", "dorm"))
        for u1, u2, du in ((1, L - 1, L), (R + 1, U - 1, R)):
            for w1, wd in ((1, 3), (7, 9), (13, 16)):
                h.room(u1, w1, u2, w1 + 4, f, next(kinds), [(du, wd)], loot + "_inn" if (f, u1, w1) == (2, 1, 7) else None, "red" if f == 1 else "blue")
        x, z = h.P(8, 0)
        opening(c, x, h.level(f) + 1, z, "minecraft:spruce_door", h.back)
        x, z = h.P(8, 5)
        k.put(c, x, h.level(f) + 4, z, k.lantern(True))
    h.stairs(9, 12, 1)
    x, z = h.P(7, W - 1)                          # ladder to the loft
    ladder(c, x, h.level(2) + 1, h.level(3), z, h.front)
    h.chimney(1, 5, y + FH + 1)
    for u, w in ((4, 4), (4, 12), (12, 10), (12, 4), (8, 14)):
        h.put(u, h.level(3) + 1, w, BARREL if u != 8 else "minecraft:spruce_planks", keep=True)
    return h


def cottage(c, x1, z1, x2, z2, y, front, seed, loot, shutter="dark_oak"):
    """Casa de guia, 11 × 11, dois andares."""
    h = Chalet(c, x1, z1, x2, z2, y, 2, front, seed, shutter)
    U, W = h.U, h.W
    for f in (0, 1):
        for w in (2, 7):
            h.window(w, h.level(f) + 2, "left")
        h.window(7 if f == 0 else 8, h.level(f) + 2, "right") if f == 0 else h.window(1, h.level(f) + 2, "right")
        h.window(4, h.level(f) + 2, "back")
        h.window(1, h.level(f) + 2, "front")
    h.window(7, h.level(1) + 2, "front", 1)
    h.door(5, 0, 0, h.back)
    h.stairs(U - 1, 2, 0)
    h.wall(1, 6, U - 3, 6, 0)
    h.fill(6, y + 1, 6, 7, y + 3, 6, AIR)
    for u in (6, 7):
        x, z = h.P(u, 6)
        k.protect(c, (x, y + 1, z), (x, y + 2, z))
    h.room(1, 1, U - 2, 5, 0, "living", [(5, 0), (6, 6), (7, 6)], color="green")
    h.room(1, 7, U - 2, W - 1, 0, "kitchen", [(6, 6), (7, 6)], loot + "_home")
    h.wall(7, 1, 7, W - 1, 1)
    h.door(7, 8, 1, OPP[h.du])
    h.door(5, 0, 1, h.back)
    h.room(1, 1, 6, W - 1, 1, "bedroom", [(7, 8), (5, 0)], color="green")
    h.put(8, h.level(1) + 1, 1, BARREL)
    h.chimney(1, W - 1, h.level(1) + 5)
    k.fill(c, *(lambda a: (a[0], y + 1, a[1], a[0], y + 1, a[1]))(h.P(2, W + 1)), S("minecraft:spruce_log", axis="x"))
    return h


def cabin(c, x, y, z):
    """Cabine de teleférico, 3 × 4 × 5, pendurada: y é o piso, cabo em y + 5."""
    k.fill(c, x - 1, y, z - 2, x + 1, y, z + 2, STEEL)
    k.walls(c, x - 1, y + 1, z - 2, x + 1, y + 1, z + 2, RED)
    k.walls(c, x - 1, y + 2, z - 2, x + 1, y + 2, z + 2, "minecraft:light_blue_stained_glass")
    k.fill(c, x, y + 1, z - 1, x, y + 2, z + 1, AIR)
    for dx in (-1, 1):
        for dz in (-2, 2):
            k.put(c, x + dx, y + 2, z + dz, RED)
    k.fill(c, x - 1, y + 3, z - 2, x + 1, y + 3, z + 2, "minecraft:white_concrete")
    k.put(c, x, y + 1, z - 1, k.stair("minecraft:spruce_stairs", "north"))
    k.put(c, x, y + 4, z, "create:industrial_iron_block"), k.put(c, x, y + 5, z, "create:industrial_iron_block")


def pylon(c, x, z, y, h, arm=4, axis="x"):
    """Torre de cabo: fuste treliçado, travessa com roldanas e escada."""
    k.fill(c, x - 1, y - 1, z - 1, x + 1, y, z + 1, CONC)
    k.fill(c, x, y + 1, z, x, y + h, z, STEEL)
    for v in range(1, h, 2):
        for dx, dz in ((1, 0), (-1, 0)) if v % 4 == 1 else ((0, 1), (0, -1)):
            k.put(c, x + dx, y + v, z + dz, BARS)
    for v in range(1, h):
        k.put(c, x, y + v, z + 1, S("minecraft:ladder", facing="south", waterlogged=False))
    for a in range(-arm, arm + 1):
        k.put(c, x + a, y + h + 1, z, STEEL)
    for a in (-arm + 1, arm - 1):
        for b in (-1, 1):
            k.put(c, x + a, y + h, z + b, "create:industrial_iron_block")
    return y + h


def lift_station(c, x, z, y, cable, loot):
    """Estação inferior, 15 × 13, boca para o norte: roda motriz, plataforma, cabine de comando e abrigo da fila."""
    x1, x2, z1, z2 = x - 7, x + 7, z, z + 12
    k.fill(c, x1, y - 4, z1, x2, y - 1, z2, "minecraft:stone_bricks")
    k.fill(c, x1, y, z1, x2, y, z2, CONC)
    k.fill(c, x1, y + 1, z1, x2, y + 11, z2, AIR)
    for X in (x1, x2):                           # concrete cheeks with a timber screen above
        for Z in range(z1, z2 + 1):
            for v in range(1, 10):
                h = 7 + (z2 - Z) // 4
                if v <= h:
                    k.put(c, X, y + v, Z, CONC if v < 4 else S("minecraft:stripped_spruce_log", axis="y") if Z % 2 else S("minecraft:dark_oak_log", axis="y"))
            if Z % 5 == 0:
                k.fill(c, X, y + 1, Z, X, y + 6, Z, CONC)
        k.fill(c, X, y + 2, z1 + 4, X, y + 3, z1 + 8, "minecraft:light_blue_stained_glass")
    for X in range(x1, x2 + 1):                  # south wall and entry
        for v in range(1, 8):
            k.put(c, X, y + v, z2, CONC if v in (1, 7) or (X - x1) % 7 == 0 else S("minecraft:stripped_spruce_log", axis="y") if v > 3 else "minecraft:light_blue_stained_glass")
    k.fill(c, x - 2, y + 1, z2, x + 2, y + 3, z2, AIR)
    k.fill(c, x - 2, y + 4, z2, x + 2, y + 4, z2, RED)
    for X in range(x1 - 1, x2 + 2):              # roof opens toward the mountain
        for Z in range(z1 - 2, z2 + 2):
            h = y + 8 + (z2 - Z) // 4
            k.put(c, X, h, Z, "minecraft:dark_oak_planks" if (X - x) % 7 else CONC)
            snowcap(c, X, h + 1, Z, 9) if X not in (x1 - 1, x2 + 1) and Z not in (z1 - 2, z2 + 1) else None
    # Bullwheel, motor on the gantry, pit under the cabin.
    wz = z1 + 7
    disc(c, x, cable, wz, 3, "create:industrial_iron_block", 2.3)
    k.fill(c, x - 3, cable, wz, x + 3, cable, wz, STEEL), k.fill(c, x, cable, wz - 3, x, cable, wz + 3, STEEL)
    k.fill(c, x, y + 1, wz, x, cable - 1, wz, STEEL)
    k.fill(c, x - 1, y + 1, wz - 1, x + 1, y + 2, wz + 1, "minecraft:yellow_concrete"), k.fill(c, x, cable + 1, wz, x, y + 8 + (z2 - wz) // 4, wz, STEEL)
    eq(c, x, y + 3, wz + 1, "create:gearbox", axis="y")
    k.put(c, x, y + 3, wz - 1, st("create:large_cogwheel", axis="z"))
    k.fill(c, x - 4, y, z1, x - 2, y, z1 + 5, AIR), k.fill(c, x - 4, y - 1, z1, x - 2, y - 1, z1 + 5, STEEL)
    for Z in range(z1, z1 + 6):
        k.put(c, x - 5, y, Z, "minecraft:yellow_concrete"), k.put(c, x - 1, y, Z, "minecraft:yellow_concrete")
    k.fill(c, x + 1, y + 1, z1, x2 - 1, y + 1, z1, BARS)
    # Control booth in the south-east corner.
    k.walls(c, x + 3, y + 1, z2 - 4, x2, y + 4, z2, "minecraft:spruce_planks")
    k.fill(c, x + 4, y + 1, z2 - 3, x2 - 1, y + 4, z2 - 1, AIR)
    k.fill(c, x + 3, y + 5, z2 - 4, x2, y + 5, z2, "minecraft:spruce_planks")
    k.fill(c, x + 4, y + 2, z2 - 4, x2 - 1, y + 3, z2 - 4, "minecraft:glass_pane")
    opening(c, x + 3, y + 1, z2 - 2, "mcwdoors:metal_windowed_door", "east")
    for X in range(x + 5, x2):
        k.put(c, X, y + 1, z2 - 3, st("mcwfurnitures:spruce_modern_desk", facing="north", connection="single"))
    eq(c, x + 5, y + 2, z2 - 3, "computercraft:computer_normal", facing="south", state="off")
    k.put(c, x + 6, y + 2, z2 - 3, S("minecraft:lever", face="floor", facing="north", powered=False))
    k.put(c, x + 5, y + 1, z2 - 2, st("refurbished_furniture:spruce_chair", facing="north", tucked=False))
    chest(c, x2 - 1, y + 1, z2 - 1, loot + "_lift", "west")
    for i, X in enumerate(range(x1 + 1, x1 + 4)):
        k.put(c, X, y + 1, z2 - 1, k.stair("minecraft:spruce_stairs", "south"))
    k.put(c, x1 + 1, y + 1, z2 - 3, st("supplementaries:sack", open=False))
    for X in (x - 4, x + 4):
        k.put(c, X, y + 8 + (z2 - z1 - 9) // 4 - 1, z1 + 9, k.lantern(True))
    cabin(c, x - 3, cable - 5, z1 + 2)
    for dx in (-3, 3):
        k.fill(c, x + dx, cable, 0, x + dx, cable, wz - 1, S(CHAIN, axis="z", waterlogged=False), keep=True)


def rescue(c, x1, z1, y, loot, front="south"):
    """Posto de resgate em A, 15 × 15: casca de ardósia até o chão, frente envidraçada, mezanino e antena."""
    x2, z2, cx = x1 + 14, z1 + 14, x1 + 7
    k.fill(c, x1, y - 1, z1, x2, y, z2, CONC)
    for i in range(8):
        for v in range(2):
            Y = y + 1 + i * 2 + v
            for z in range(z1 - 1, z2 + 3):
                s = "minecraft:deepslate_tiles" if (z - z1) % 5 else RED
                k.put(c, x1 + i, Y, z, s), k.put(c, x2 - i, Y, z, s)
            if i < 7:
                k.fill(c, x1 + i + 1, Y, z1, x2 - i - 1, Y, z2, AIR)
            for z in (z1, z2 - 1):
                for x in range(x1 + i + 1, x2 - i):
                    bar = (x - cx) % 3 == 0 or Y == y + 6
                    k.put(c, x, Y, z, "minecraft:spruce_planks" if z == z1 else S("minecraft:stripped_spruce_log", axis="y") if bar else "minecraft:light_blue_stained_glass")
    k.fill(c, cx, y + 17, z1 - 1, cx, y + 17, z2 + 2, RED)
    wide_door(c, cx, y + 1, z2 - 1, "mcwdoors:metal_windowed_door", "north", 1, 0)
    k.fill(c, cx, y + 3, z2 - 1, cx + 1, y + 3, z2 - 1, "minecraft:spruce_planks")
    k.fill(c, x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 2, "minecraft:spruce_planks")
    # Mezzanine over the back half, treatment room under it.
    k.fill(c, x1 + 3, y + 6, z1 + 1, x2 - 3, y + 6, z1 + 7, "minecraft:spruce_planks")
    k.fill(c, x1 + 4, y + 7, z1 + 7, x2 - 4, y + 7, z1 + 7, FENCE)
    k.fill(c, x1 + 1, y + 1, z1 + 7, x2 - 1, y + 5, z1 + 7, "minecraft:spruce_planks", keep=False)
    k.fill(c, x1, y + 1, z1 + 7, x1, y + 2, z1 + 7, "minecraft:deepslate_tiles"), k.fill(c, x2, y + 1, z1 + 7, x2, y + 2, z1 + 7, "minecraft:deepslate_tiles")
    opening(c, cx, y + 1, z1 + 7, "mcwdoors:metal_windowed_door", "north")
    room(c, x1 + 3, z1 + 1, x2 - 3, z1 + 6, y + 1, 5, "ward", k.lantern(True), [(cx, z1 + 7)], 12, "spruce", "red", loot=loot + "_rescue")
    # Hall: radio desk, gear wall, sleds.
    for x in range(x1 + 2, x1 + 6):
        k.put(c, x, y + 1, z1 + 8, st("mcwfurnitures:spruce_modern_desk", facing="north", connection="single"))
    eq(c, x1 + 3, y + 2, z1 + 8, "computercraft:computer_normal", facing="south", state="off")
    eq(c, x1 + 5, y + 2, z1 + 8, "computercraft:speaker", facing="south")
    k.put(c, x1 + 4, y + 1, z1 + 9, st("refurbished_furniture:spruce_chair", facing="north", tucked=False))
    for x in (x2 - 2, x2 - 3, x2 - 4):
        k.put(c, x, y + 1, z1 + 8, BARREL), k.put(c, x, y + 2, z1 + 8, st("supplementaries:sack", open=False) if x % 2 else S("minecraft:lantern", hanging=False, waterlogged=False))
    chest(c, x2 - 1, y + 1, z1 + 10, loot + "_rescue", "west")
    for z in (z1 + 10, z1 + 11):
        k.put(c, x1 + 1, y + 1, z, k.stair("minecraft:spruce_stairs", "west"))
    ladder(c, x2 - 5, y + 1, y + 7, z1 + 8, "south")
    k.fill(c, x2 - 5, y + 7, z1 + 7, x2 - 5, y + 8, z1 + 7, AIR)
    k.put(c, x2 - 5, y + 6, z1 + 7, "minecraft:spruce_planks")
    for x in (x1 + 5, x1 + 7):
        k.put(c, x, y + 7, z1 + 2, S("minecraft:red_bed", facing="north", part="foot", occupied=False)), k.put(c, x, y + 7, z1 + 1, S("minecraft:red_bed", facing="north", part="head", occupied=False))
    k.put(c, x1 + 6, y + 7, z1 + 1, BARREL)
    k.put(c, cx, y + 14, z1 + 4, k.lantern(True)), k.put(c, cx, y + 14, z1 + 10, k.lantern(True))
    mast(c, cx, y + 18, y + 23, z1 + 1)
    for d in (1, 2):
        k.put(c, cx - d, y + 21, z1 + 1, BARS), k.put(c, cx + d, y + 22, z1 + 1, BARS)


def snowcat(c, x, y, z):
    """Trator de neve, 5 × 4 × 8, lâmina para o sul."""
    for s in (-2, 2):
        k.fill(c, x + s, y, z - 3, x + s, y + 1, z + 3, "minecraft:black_concrete")
        k.put(c, x + s, y + 1, z - 3, k.slab("minecraft:blackstone_slab")), k.put(c, x + s, y + 1, z + 3, k.slab("minecraft:blackstone_slab"))
    k.fill(c, x - 1, y + 1, z - 3, x + 1, y + 1, z + 3, RED)
    k.fill(c, x - 1, y + 2, z, x + 1, y + 2, z + 2, "minecraft:light_blue_stained_glass"), k.put(c, x, y + 2, z + 1, k.stair("minecraft:spruce_stairs", "north"))
    k.fill(c, x - 1, y + 3, z, x + 1, y + 3, z + 2, k.slab("minecraft:smooth_stone_slab"))
    k.fill(c, x - 1, y + 2, z - 2, x + 1, y + 2, z - 1, RED), k.put(c, x + 1, y + 3, z - 2, BARS)
    k.fill(c, x - 3, y, z + 5, x + 3, y + 1, z + 5, "minecraft:yellow_concrete"), k.fill(c, x - 1, y, z + 4, x + 1, y, z + 4, STEEL)


def lamp(c, x, y, z):
    k.fill(c, x, y + 1, z, x, y + 3, z, FENCE)
    k.put(c, x, y + 4, z, S("minecraft:lantern", hanging=False, waterlogged=False))


def steps(c, x, y, z, n, facing="north", width=3):
    """Escadaria externa de pedra com guarda baixa."""
    flight(c, x, y, z, facing, n, "minecraft:stone_brick_stairs", width, None, "minecraft:cobblestone")
    dx, dz = VEC[facing]
    px, pz = VEC[CW[facing]]
    for i in range(n):
        for w in (-1, width):
            a, b = x + dx * i + px * w, z + dz * i + pz * w
            k.fill(c, a, y - 1, b, a, y + i, b, pick(random.Random(i), *STONES))
            k.put(c, a, y + i + 1, b, "minecraft:cobblestone_wall")


def finish_snow(c, rng, box=None):
    """Neve do chão, depois das conexões. Telhados já têm a sua."""
    wash(c, rng, .2)
    tidy(c)
    k.finish(c)
    snow(c, 8, depth=3, chance=.88)
    for (x, y, z), v in list(c.blocks.items()):  # swept paving, and no layer over a hole
        if v[0] == "minecraft:snow":
            below = k.get(c, x, y - 1, z)
            swept = below in ("minecraft:cobblestone", "minecraft:gravel", "minecraft:andesite", "minecraft:stone_bricks") and noise(12, x, z, 3) > .42
            if swept or not (k.full_block(below) or below.endswith(("_leaves", "grass_block", "snow_block"))):
                k.put(c, x, y, z, AIR)
    c.finished = True


def skin(x, h, z):
    n = noise(21, x, z, 4)
    return "minecraft:snow_block" if n < .5 else "minecraft:grass_block" if n < .85 else "minecraft:stone"


VILLAGE_LOOT = {
    "p19_terra_alpine_inn": table((3, [("bread", 5), ("sweet_berries", 3), ("cooked_mutton", 2), ("potato", 3), ("honey_bottle", 1), ("coal", 3)]), (1, [("white_wool", 3), ("candle", 3), ("clock", 1)])),
    "p19_terra_alpine_home": table((2, [("leather", 3), ("string", 3), ("stick", 3), ("lantern", 2), ("map", 1)]), (1, [("leather_boots", 1), ("compass", 2), ("flint_and_steel", 2)])),
    "p19_terra_alpine_rescue": table((2, [("lead", 3), ("torch", 4), ("leather", 3), ("honey_bottle", 2), ("bread", 3)]), (1, [("leather_chestplate", 1), ("spyglass", 1), ("powder_snow_bucket", 1), ("goat_horn", 1)])),
    "p19_terra_alpine_lift": table((2, [("iron_ingot", 4), ("chain", 3), ("create:cogwheel", 2), ("create:andesite_alloy", 3)]), (1, [("create:shaft", 3), ("create:iron_sheet", 2), ("redstone", 2)]))}
SNOWY = ["minecraft:snowy_slopes", "minecraft:grove", "minecraft:snowy_taiga", "minecraft:snowy_plains", "biomesoplenty:snowy_coniferous_forest",
         "biomesoplenty:snowy_fir_clearing", "biomesoplenty:snowy_maple_woods"]
MANUAL = ["O teleférico é cenário: roda, cabos e cabine não se movem. A caixa de engrenagens é real e está sem rotação.",
          "No posto de resgate, a escada leva ao mezanino com duas camas."]
RECOVERY = "Computadores, caixa de falante e engrenagem saem com picareta. Cabine, cabos e torres são de material comum."


@natural("p19_terra_alpine_village", title="Vila alpina", category="vila", function="Pousada, resgate de montanha e estação de teleférico", era=3,
         biomes=SNOWY, placement=place("land", 6, 64, 1, 64), loot=VILLAGE_LOOT, pool=[("p19_terra_alpine_village", 1), ("p19_terra_alpine_village_b", 1)], validation="pendente",
         floors=[("Praça, salão e resgate", 6, 10, 7), ("Patamar alto e primeiro andar", 11, 15, 12), ("Quartos e roda motriz", 16, 20, 17), ("Sótão", 21, 28, 22)],
         manual=MANUAL, recovery=RECOVERY)
def village_a():
    rng = random.Random(1787)
    c = canvas(63, 42, 61)
    g = 6
    hi = 5
    def height(x, z):
        ends = min(1, max(0, (min(x, 62 - x) - 1) / 8), max(0, (z + 3) / 8))
        t = max(0, min(1, (31.5 + 2.5 * math.sin(x / 7) - z) / 6))
        if 24 <= x <= 42 and 5 <= z <= 24 or 45 <= x <= 57 and 8 <= z <= 24:
            return hi
        if z > 25 and (5 <= x <= 25 and z < 50 or 26 <= x <= 58 and z > 29):
            return 0
        return hi * t * ends + (noise(19, x, z, 5) - .4) * 2 * (1 - abs(2 * t - 1) * .5) * (1 if z < 48 else .4)
    tops = relief(c, g, height, skin, "minecraft:dirt", "minecraft:stone", 1787, 6)
    G = g + hi
    for x in range(63):                          # square, lane and forecourts
        for z in range(61):
            y = tops.get((x, z))
            if y is None:
                continue
            n = noise(4, x, z, 3)
            plaza = math.hypot((x - 35) / 1.25, z - 42) < 9.5 and z > 29
            lane = abs(x - 34 - 3 * math.sin(z / 6)) < 2.2 + n and z > 48
            top = abs(z - 26 - n * 2) < 2 and 24 < x < 56 or 42 < x < 46 and 14 < z < 27
            if plaza or lane or top and y >= G - 1:
                k.put(c, x, y, z, pick(rng, ("minecraft:cobblestone", 3), ("minecraft:stone_bricks", 2), "minecraft:gravel", ("minecraft:andesite", 2)))
    for x in range(26, 59):                      # retaining wall between the two levels
        for z in (28, 29):
            if z == 28 or x % 6 == 0:
                k.fill(c, x, g - 1, z, x, G if z == 28 else G - 2, z, pick(rng, *STONES))
        k.put(c, x, G + 1, 28, "minecraft:cobblestone_wall") if not 32 <= x <= 36 else None
        for z in range(26, 28):
            k.fill(c, x, g, z, x, G - 1, z, "minecraft:dirt"), k.put(c, x, G, z, pick(rng, ("minecraft:cobblestone", 3), "minecraft:gravel", "minecraft:andesite"))
    inn(c, 5, 27, 21, 45, g, "south", 3, "p19_terra_alpine")
    lift_station(c, 33, 10, G, G + 7, "p19_terra_alpine")
    pylon(c, 33, 4, tops.get((33, 4), G), G + 7 - tops.get((33, 4), G), 4)
    cottage(c, 46, 9, 56, 19, G, "south", 5, "p19_terra_alpine")
    rescue(c, 44, 32, g, "p19_terra_alpine")
    steps(c, 33, g + 1, 33, hi, "north", 3)
    k.fill(c, 32, G, 28, 36, G, 28, "minecraft:stone_bricks")
    k.fill(c, 33, G + 1, 28, 35, G + 3, 28, AIR)
    k.fill(c, 32, G + 1, 28, 32, G + 1, 28, "minecraft:cobblestone_wall"), k.put(c, 36, G + 1, 28, "minecraft:cobblestone_wall")
    # Square: stone trough with ice, benches, a firewood rack, sled at the inn.
    disc(c, 35, g, 42, 2.6, "minecraft:stone_bricks"), disc(c, 35, g + 1, 42, 2.6, "minecraft:stone_bricks", 1.6), disc(c, 35, g + 1, 42, 1.4, "minecraft:ice")
    k.fill(c, 35, g + 1, 42, 35, g + 3, 42, "minecraft:cobblestone_wall"), k.put(c, 35, g + 4, 42, S("minecraft:lantern", hanging=False, waterlogged=False))
    for x, z, f in ((30, 45, "north"), (38, 46, "north"), (29, 38, "south")):
        k.bench(c, x, g + 1, z, f, 2, "spruce")
    snowcat(c, 52, g + 1, 51)
    for x in (24, 25):
        for v in (1, 2):
            k.fill(c, x, g + v, 33, x, g + v, 37, S("minecraft:spruce_log", axis="x"))
        k.put(c, x, g + 3, 35, k.slab("minecraft:spruce_slab"))
    for x, z in ((27, 46), (42, 45), (36, 55)):
        lamp(c, x, tops.get((x, z), g), z)
    lamp(c, 43, G, 22), lamp(c, 25, G, 25)
    for x, z, h in ((4, 20, 9), (9, 14, 11), (15, 19, 10), (19, 9, 12), (12, 6, 9), (59, 28, 9), (45, 4, 11), (52, 5, 9), (6, 53, 9), (14, 56, 10), (45, 56, 9), (20, 52, 8)):
        if (x, z) in tops:
            k.tree(c, x, tops[x, z] + 1, z, "spruce", rng, h)
    finish_snow(c, rng)
    return c


@piece("p19_terra_alpine_village_b", title="Vila alpina, planta B", category="vila", function="Pousada junto ao lago gelado, capela, resgate e teleférico", era=3, biomes=(), loot={},
       floors=[("Lago, capela e resgate", 6, 10, 7), ("Patamar da pousada", 11, 15, 12), ("Quartos e campanário", 16, 20, 17), ("Sótão", 21, 28, 22)], validation="pendente",
       manual=MANUAL + ["O lago congelado cobre um fundo de pedra. O gelo é comum e derrete perto de luz forte."], recovery=RECOVERY)
def village_b():
    rng = random.Random(1788)
    c = canvas(63, 42, 61)
    g, hi = 6, 4
    G = g + hi
    def lake(x, z):
        return math.hypot((x - 30) / 1.5, (z - 41) * 1.05) + (noise(31, x, z, 5) - .5) * 2.5
    def height(x, z):
        ends = min(1, max(0, (min(x, 62 - x) - 1) / 8), max(0, (z + 4) / 8))
        t = max(0, min(1, (29 + 3 * math.sin(x / 9 + 1) - z) / 5))
        if 3 <= x <= 34 and 5 <= z <= 27 or 36 <= x <= 58 and 3 <= z <= 22:
            return hi
        return hi * t * ends + (noise(29, x, z, 5) - .4) * 1.6 * (.3 if z > 26 else 1)
    tops = relief(c, g, height, skin, "minecraft:dirt", "minecraft:stone", 1788, 6)
    for (x, z), y in tops.items():
        d = lake(x, z)
        if d < 8.6 and z > 30:
            for v in range(g, y + 1):
                k.put(c, x, v, z, AIR)
            k.put(c, x, g, z, "minecraft:ice" if d < 7.4 else "minecraft:gravel" if d < 8.1 else "minecraft:snow_block"), k.put(c, x, g - 1, z, "minecraft:packed_ice" if d < 6 else "minecraft:gravel"), k.put(c, x, g - 2, z, "minecraft:stone")
    def pave(x, z, w):
        for a in range(-w, w + 1):
            for b in range(-w, w + 1):
                y = tops.get((x + a, z + b))
                if y and math.hypot(a, b) <= w + .2 and lake(x + a, z + b) > 8.4:
                    k.put(c, x + a, y, z + b, pick(rng, ("minecraft:cobblestone", 3), "minecraft:gravel", ("minecraft:andesite", 2), "minecraft:stone_bricks"))
    for pts in (((30, 60), (40, 54), (46, 44), (46, 33), (40, 28)), ((46, 38), (52, 36)), ((40, 54), (20, 55), (12, 47), (13, 40)), ((36, 24), (18, 27)), ((37, 22), (47, 22))):
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            m = max(abs(bx - ax), abs(bz - az))
            for i in range(m + 1):
                pave(round(ax + (bx - ax) * i / m), round(az + (bz - az) * i / m), 1)
    # Inn on the upper bench, ridge along X, balcony over the lake side.
    inn(c, 13, 8, 31, 24, G, "east", 9, "p19_terra_alpine")
    for x in range(8, 38):                       # terrace edge
        z = 27
        k.fill(c, x, g - 1, z, x, G, z, pick(rng, *STONES)), k.put(c, x, G + 1, z, "minecraft:cobblestone_wall")
        k.fill(c, x, g + 1, 28, x, g + 2, 28, AIR)
    k.fill(c, 34, G, 14, 37, G, 26, "minecraft:cobblestone")
    # Lift at the north-east, rescue below it, chapel by the lake.
    lift_station(c, 48, 9, G, G + 7, "p19_terra_alpine")
    pylon(c, 48, 3, tops.get((48, 3), G), G + 7 - tops.get((48, 3), G), 4)
    rescue(c, 46, 28, g, "p19_terra_alpine")
    k.fill(c, 41, G, 22, 55, G, 24, "minecraft:cobblestone"), k.fill(c, 41, g, 22, 55, G - 1, 24, "minecraft:stone")
    k.fill(c, 38, G, 22, 41, G, 26, "minecraft:cobblestone"), k.fill(c, 38, g, 22, 41, G - 1, 26, "minecraft:stone"), k.fill(c, 38, G + 1, 22, 41, G + 4, 26, AIR)
    steps(c, 39, g + 1, 30, hi, "north", 2)
    k.fill(c, 38, g, 31, 41, g, 33, "minecraft:cobblestone"), k.fill(c, 38, g + 1, 31, 41, g + 4, 33, AIR)
    chapel(c, 4, 33, g, rng)
    # Lake: jetty, skate benches, boat laid up for the winter.
    for z in range(33, 39):
        for x in (24, 25):
            k.put(c, x, g + 1, z, k.slab("minecraft:spruce_slab"))
        if z % 3 == 0:
            k.put(c, 23, g, z, S("minecraft:spruce_log", axis="y")), k.put(c, 23, g + 1, z, FENCE)
    for x, z, f in ((33, 51, "north"), (26, 51, "north")):
        k.bench(c, x, tops.get((x, z), g) + 1, z, f, 2, "spruce")
    snowcat(c, 53, g + 1, 48)
    for x, z in ((43, 50), (22, 52), (16, 44), (44, 31)):
        lamp(c, x, tops.get((x, z), g), z)
    lamp(c, 37, G, 13), lamp(c, 11, G, 25)
    for x, z, h in ((6, 9, 11), (8, 17, 9), (5, 25, 9), (22, 4, 9), (34, 5, 11), (58, 26, 9), (6, 55, 10), (25, 57, 9), (47, 57, 10), (57, 56, 9), (39, 8, 10), (3, 48, 8)):
        if (x, z) in tops:
            k.tree(c, x, tops[x, z] + 1, z, "spruce", rng, h)
    finish_snow(c, rng)
    return c


def chapel(c, x1, z1, y, rng):
    """Capela de pedra, 9 × 13, com torre sineira de telhado de madeira."""
    h = Chalet(c, x1, z1, x1 + 8, z1 + 12, y, 1, "south", 77, stone=1)
    for w in (2, 6, 10):
        for side in ("left", "right"):
            u = 0 if side == "left" else 8
            h.fill(u, y + 2, w, u, y + 3, w, "minecraft:light_blue_stained_glass_pane")
    h.fill(1, y + 5, 1, 7, y + 5, 11, AIR)
    for w in (3, 6, 9):
        h.fill(0, y + 5, w, 8, y + 5, w, h.log("dark_oak_log", "u"))
    wide = h.P(4, 0)
    opening(c, wide[0], y + 1, wide[1], "minecraft:spruce_door", "north")
    for w in (3, 5, 7):                          # pews
        for u in (1, 2, 6, 7):
            h.put(u, y + 1, w, k.stair("minecraft:spruce_stairs", "south"))
    h.fill(3, y + 1, 11, 5, y + 1, 11, "minecraft:polished_andesite"), h.put(4, y + 2, 11, S("minecraft:candle", candles=3, lit=False, waterlogged=False))
    h.put(3, y + 2, 11, "minecraft:potted_fern")
    h.fill(4, y, 1, 4, y, 10, "minecraft:red_wool")
    h.put(4, y + 4, 6, k.lantern(True)), h.put(4, y + 4, 3, k.lantern(True))
    tx, tz = x1 + 9, z1 + 7                      # tower beside the nave
    for v in range(-1, 15):
        k.walls(c, tx, y + v, tz, tx + 4, y + v, tz + 4, "minecraft:stone_bricks" if v % 6 == 0 else pick(rng, *STONES))
        for X in range(tx, tx + 5):
            for Z in range(tz, tz + 5):
                if X in (tx, tx + 4) or Z in (tz, tz + 4):
                    k.put(c, X, y + v, Z, "minecraft:stone_bricks" if v % 7 == 0 or (X in (tx, tx + 4) and Z in (tz, tz + 4)) else pick(rng, *STONES))
        k.fill(c, tx + 1, y + v, tz + 1, tx + 3, y + v, tz + 3, AIR if v > 0 else "minecraft:stone_bricks")
    k.fill(c, tx + 1, y + 10, tz + 1, tx + 3, y + 10, tz + 3, "minecraft:spruce_planks")
    for d in H4:
        dx, dz = VEC[d]
        for s in (-1, 0, 1):
            X, Z = tx + 2 + dx * 2 + (s if dz else 0), tz + 2 + dz * 2 + (s if dx else 0)
            k.fill(c, X, y + 11, Z, X, y + 13, Z, AIR)
            k.put(c, X, y + 11, Z, "minecraft:cobblestone_wall")
    k.put(c, tx + 2, y + 13, tz + 2, S("minecraft:bell", attachment="ceiling", facing="north", powered=False))
    k.fill(c, tx, y + 14, tz, tx + 4, y + 14, tz + 4, "minecraft:dark_oak_planks")
    for i, (r, n) in enumerate(((3, 1), (2, 2), (1, 3), (0, 3))):
        base = y + 14 + (0, 1, 3, 6)[i]
        k.fill(c, tx + 2 - r, base, tz + 2 - r, tx + 2 + r, base + n - 1, tz + 2 + r, "minecraft:dark_oak_planks")
    ladder(c, tx + 1, y + 1, y + 10, tz + 1, "south")
    opening(c, tx + 2, y + 1, tz + 4, "minecraft:spruce_door", "north")
    k.put(c, tx + 3, y + 1, tz + 1, BARREL)
    chest(c, tx + 3, y + 11, tz + 3, "p19_terra_alpine_home", "north")
