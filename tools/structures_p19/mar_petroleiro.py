"""Petroleiro partido em duas partes no fundo do mar: tanques, casa de bombas, máquinas e castelo de popa."""
from structures_p19.mar_comum import *

SLUG = "p19_sea_tanker_wreck"
HULL_BLACK = "minecraft:black_terracotta"
OXIDE = "minecraft:red_terracotta"
DECK = "minecraft:green_terracotta"
RUST = ("minecraft:brown_terracotta", "minecraft:orange_terracotta", "minecraft:brown_concrete")
WHITE = "minecraft:white_terracotta"
CREAM = "minecraft:white_concrete"
OCEANS = ["minecraft:ocean", "minecraft:deep_ocean", "minecraft:cold_ocean", "minecraft:deep_cold_ocean", "minecraft:lukewarm_ocean", "minecraft:deep_lukewarm_ocean"]
L, B, D, CX = 80, 19, 11, 15
LOOT = {
    SLUG: table((3, [("coal", 4), ("iron_nugget", 5), ("copper_ingot", 3), ("leather", 2), ("glass_bottle", 3)]),
                (1, [("compass", 2), ("map", 2), ("bucket", 3), ("create:copper_valve_handle", 2)])),
    SLUG + "_tech": table((2, [("create:andesite_alloy", 4), ("iron_ingot", 3), ("create:fluid_pipe", 3), ("immersiveengineering:component_iron", 2)]),
                          (1, [("create:brass_ingot", 2), ("create:precision_mechanism", 1), ("copper_block", 2)]))}


def paint(seed):
    """Pintura preta e vermelha com ferrugem em manchas que descem do convés."""
    def f(x, y, z):
        n = noise(seed, x + z, y * .45, 4)
        if n > .7:
            return RUST[int(noise(seed + 1, z, y + x, 2) * 2.99)]
        return OXIDE if y <= 4 else "minecraft:light_gray_terracotta" if y == 5 else HULL_BLACK
    return f


def ship():
    """Navio inteiro em coordenadas próprias. Proa em z=0."""
    s = canvas(31, 40, L + 2)
    rng = random.Random(77)
    hull = Hull(L, B, D, rake=6, bow=17, stern=13, counter=5, bilge=.25, sheer=3)
    core = skin(s, (0, 0, 0, 30, D + 3, L - 1), hull.pred(CX, 0, 0), paint(3))
    for x in range(31):  # convés e borda-falsa
        for z in range(L):
            t = hull.top(z)
            if hull.half(z, t) >= abs(x - CX):
                k.put(s, x, t, z, DECK if noise(9, x, z, 4) < .68 else RUST[(x + z) % 3])
                if hull.half(z, t) - abs(x - CX) < 1 and z < 17:
                    k.put(s, x, t + 1, z, HULL_BLACK)
                elif hull.half(z, t) - abs(x - CX) < 1 and (z % 6):
                    k.put(s, x, t + 1, z, RAIL)
    inside = {(x, z) for x, y, z in core if y == 6}
    for x, y, z in core:  # anteparas transversais, longitudinal e duplo fundo
        if y == 1:
            k.put(s, x, y, z, STEEL)
        elif z in (13, 24, 35, 47, 53, 71):
            k.put(s, x, y, z, STEEL if noise(4, x, y, 3) < .75 else RUST[(x + y) % 3])
        elif x == CX and z < 47:
            k.put(s, x, y, z, STEEL)
        elif z < 47 and z % 11 == 7 and y in (4, 8) and abs(x - CX) % 4:
            pass
        elif z < 47 and (z - 13) % 4 == 2 and abs(x - CX) >= hull.half(z, y) - 2.2:
            k.put(s, x, y, z, S("immersiveengineering:steel_scaffolding_standard", waterlogged=False))
    forepeak(s, inside)
    cargo_deck(s, hull)
    pumps(s, inside)
    engine(s, inside, rng)
    castle(s, rng)
    # Leme, hélice e túnel do eixo
    for i, (dx, dy) in enumerate([(a, b_) for a in range(-2, 3) for b_ in range(-2, 3) if abs(a) == abs(b_) or 0 in (a, b_) and abs(a + b_) < 2]):
        k.put(s, CX + dx, 4 + dy, L - 5, "minecraft:waxed_oxidized_copper" if dx or dy else "create:industrial_iron_block")
    k.fill(s, CX, 4, L - 9, CX, 4, L - 6, "create:industrial_iron_block")
    k.fill(s, CX, 1, L - 3, CX, 8, L - 2, OXIDE)
    return s, hull


def forepeak(s, inside):
    """Paiol da proa em dois níveis, com molinete e âncoras."""
    for x, z in inside:
        if 5 <= z < 13:
            k.put(s, x, 7, z, "minecraft:spruce_planks")
    k.fill(s, CX, 2, 5, CX, 10, 12, WATER)
    ladder(s, CX + 1, 2, 12, 12, "north")
    k.clear(s, CX + 1, 13, 12, CX + 1, 15, 12)
    for y in range(D, D + 4):
        if k.get(s, CX + 1, y, 12) != "minecraft:ladder":
            k.put(s, CX + 1, y, 12, AIR)
    k.fill(s, CX, 2, 13, CX, 3, 13, AIR)
    for x, z in ((CX - 2, 9), (CX - 3, 11), (CX + 3, 10)):
        k.put(s, x, 8, z, S("minecraft:barrel", facing="up", open=False))
        k.put(s, x, 9, z, S("supplementaries:sack", open=False))
    chest(s, CX - 1, 8, 11, SLUG, "south", waterlogged=True)
    t = D + 2
    for x in (CX - 2, CX + 2):
        k.fill(s, x, t + 1, 7, x, t + 2, 7, "create:industrial_iron_block")
    k.fill(s, CX - 1, t + 2, 7, CX + 1, t + 2, 7, st("create:shaft", axis="x"))
    for side in (-1, 1):
        k.fill(s, CX + side * 6, 6, 9, CX + side * 6, 13, 9, S("minecraft:chain", axis="y", waterlogged=False))
        for a, b_ in ((0, 5), (-1, 5), (1, 5), (0, 6)):
            k.put(s, CX + side * 6, b_, 9 + a, "minecraft:gray_concrete")


def cargo_deck(s, hull):
    """Tubulação de carga, coletor central, passarela, escotilhas e guindastes de mangote."""
    y = D + 1
    for z in range(15, 54):
        for dx in (-2, -1, 1, 2):
            if z % 6 == 0:
                k.put(s, CX + dx, y, z, "create:industrial_iron_block")
            k.put(s, CX + dx, y + (1 if z % 6 == 0 else 1), z, "factory_blocks:large_pipes" if abs(dx) == 1 else "minecraft:exposed_copper")
        k.put(s, CX, y + 2, z, GRATE)
        for dx in (-1, 1):
            if z % 5:
                k.put(s, CX + dx, y + 3, z, RAIL, keep=True)
    for z in (30, 32, 50):  # coletor transversal
        for x in range(CX - 7, CX + 8):
            k.put(s, x, y + 1, z, "factory_blocks:large_pipes")
        for x in (CX - 7, CX + 7):
            k.put(s, x, y, z, "create:industrial_iron_block")
            k.put(s, x, y + 2, z, st("create:copper_valve_handle", facing="up", waterlogged=True))
    for z in (18, 28, 40, 45):
        for side in (-1, 1):
            x = CX + side * 5
            k.fill(s, x - 1, y, z - 1, x + 1, y, z + 1, "createdeco:industrial_iron_hull" if "createdeco:industrial_iron_hull" in states() else STEEL)
            k.fill(s, x, D, z, x, y, z, AIR)
            k.put(s, x + side, y + 1, z, S("minecraft:iron_trapdoor", facing="west" if side > 0 else "east", half="bottom", open=True, powered=False, waterlogged=False))
            k.fill(s, x, 2, z - 1, x, D - 1, z - 1, S("minecraft:ladder", facing="south", waterlogged=False))
            for v in range(2, D):
                k.put(s, x, v, z - 2, STEEL, keep=False) if v % 3 == 0 else None
    for side in (-1, 1):  # postes de carga
        x = CX + side * 4
        k.fill(s, x, y, 33, x, y + 10, 33, "immersiveengineering:sheetmetal_colored_yellow")
        line(s, (x, y + 9, 33), (x + side * 3, y + 5, 26), S("immersiveengineering:steel_scaffolding_standard"))


def pumps(s, inside):
    """Casa de bombas entre os tanques e a praça de máquinas."""
    for i, x in enumerate((CX - 4, CX, CX + 4)):
        k.put(s, x, 2, 50, "create:industrial_iron_block")
        eq(s, x, 3, 50, "create:mechanical_pump", facing="up")
        k.fill(s, x, 4, 50, x, 9, 50, "factory_blocks:large_pipes")
        k.put(s, x + 1, 2, 51, "factory_blocks:metalbox")
    for x, z in inside:
        if 47 < z < 53 and abs(x - CX) in (6, 7):
            k.put(s, x, 6, z, GRATE)
    chest(s, CX - 3, 2, 52, SLUG + "_tech", "north", waterlogged=True)
    k.fill(s, CX + 2, 2, 47, CX + 2, 4, 47, AIR)
    k.fill(s, CX + 2, 2, 53, CX + 2, 4, 53, AIR)


def engine(s, inside, rng):
    """Praça de máquinas: diesel de dois tempos, caldeiras, geradores, gradeado e escada."""
    for z in range(56, 66):
        for x in range(CX - 1, CX + 2):
            k.fill(s, x, 2, z, x, 4, z, "create:industrial_iron_block" if z % 2 else "minecraft:gray_terracotta")
            k.put(s, x, 5, z, "minecraft:lime_terracotta" if abs(x - CX) else "factory_blocks:large_plating")
        if z % 2:
            k.put(s, CX, 6, z, "minecraft:cut_copper")
            k.put(s, CX, 7, z, "factory_blocks:exhaust")
    k.fill(s, CX, 3, 66, CX, 3, 70, "create:industrial_iron_block")
    for side in (-1, 1):
        for z in (57, 58, 61, 62):
            eq(s, CX + side * 5, 3, z, "create:fluid_tank", shape="plain", top=z % 2 == 0, bottom=z % 2 == 0)
            k.put(s, CX + side * 5, 2, z, "create:industrial_iron_block")
        eq(s, CX + side * 5, 3, 65, "createaddition:alternator", facing="north")
        k.put(s, CX + side * 5, 2, 65, "create:industrial_iron_block")
        eqs = "immersiveengineering:capacitor_lv"
        eq(s, CX + side * 4, 2, 68, eqs)
    for x, z in inside:
        if 53 < z < 71 and (abs(x - CX) >= 6 or z in (54, 55, 69, 70)) and not (x == CX + 6 and z in (66, 67)):
            k.put(s, x, 7, z, GRATE)
        if 53 < z < 71 and abs(x - CX) == 5 and 55 < z < 69 and z % 3:
            k.put(s, x, 8, z, RAIL, keep=True)
    ladder(s, CX + 6, 2, 7, 67, "north")
    k.fill(s, CX + 6, 2, 68, CX + 6, 6, 68, STEEL)
    ladder(s, CX - 6, 8, D, 69, "north")
    k.fill(s, CX - 6, 8, 70, CX - 6, D - 1, 70, STEEL)
    chest(s, CX + 6, 8, 60, SLUG + "_tech", "west", waterlogged=True)


def cabins(s, y):
    """Mobília do castelo: refeitório e cozinha, quatro camarotes, rádio e camarote do capitão."""
    F_ = "refurbished_furniture:"
    put = lambda x, v, z, b_, **kw: k.put(s, CX + x, v, z, S(b_, **kw) if kw else b_, keep=True)

    def bunk(x, v, z, color, facing="south"):
        dz = 1 if facing == "south" else -1
        for part, zz in (("foot", z), ("head", z + dz)):
            k.put(s, CX + x, v, zz, S(f"minecraft:{color}_bed", facing=facing, part=part, occupied=False))
    # Convés principal: paiol à frente, refeitório a bombordo e cozinha a boreste
    for x, b_ in ((-6, "minecraft:barrel"), (-5, "minecraft:barrel"), (-4, WHITE), (4, "minecraft:barrel"), (5, "factory_blocks:metalbox")):
        put(x, y, 58, b_)
    put(-6, y + 1, 58, "minecraft:barrel")
    for z in (64, 68, 71):
        for x in (-4, -3):
            put(x, y, z, F_ + "spruce_table")
        put(-5, y, z, F_ + "spruce_chair", facing="east", tucked=False)
        put(-2, y, z, F_ + "spruce_chair", facing="west", tucked=False)
    for z in range(62, 72):
        b_ = {62: (F_ + "light_fridge", {}), 63: (F_ + "light_fridge", {}), 65: (F_ + "light_stove", dict(facing="west", open=False)), 68: ("minecraft:cauldron", {})}.get(z)
        if z in (62, 63):
            put(6, y, z, "minecraft:white_concrete")
            put(6, y + 1, z, "minecraft:iron_block")
        elif b_:
            put(6, y, z, b_[0], **b_[1])
        else:
            put(6, y, z, "minecraft:smooth_stone")
        if z % 3 == 0 and z > 63:
            put(6, y + 2, z, "minecraft:spruce_planks")
    for z in range(67, 71):
        put(4, y, z, "minecraft:smooth_stone_slab", type="top", waterlogged=False)
    # Segundo andar: dois camarotes por bordo e lavanderia a ré
    v = y + 4
    for z in (66, 69):
        for x in (-5, -4, -3, 4, 5):
            for h in range(3):
                put(x, v + h, z, CREAM)
    for (z, a, b_) in ((63, "blue", "red"), (67, "gray", "blue")):
        bunk(-5, v, z, a)
        bunk(5, v, z, b_)
        put(-3 if z > 63 else -4, v, z + 1, "minecraft:barrel" if z == 67 else F_ + "spruce_drawer", **({} if z == 67 else dict(facing="east", open=False)))
        put(4, v, z, "minecraft:spruce_slab", type="top", waterlogged=False)
    for x, b_ in ((-5, "minecraft:cauldron"), (-4, "minecraft:cauldron"), (4, "minecraft:barrel"), (5, "minecraft:barrel")):
        put(x, v, 71, b_)
    put(5, v + 1, 71, "minecraft:white_wool")
    for x in (-4, -3, 3, 4):
        put(x, v, 59, F_ + "spruce_table" if abs(x) == 4 else "minecraft:bookshelf")
    put(-4, v, 60, F_ + "spruce_chair", facing="north", tucked=False)
    # Terceiro andar: rádio à frente, camarote do capitão a ré
    v = y + 8
    for x in (-4, -3, 2, 3, 4):
        put(x, v, 59, "factory_blocks:metalbox" if x % 2 else "factory_blocks:circuit")
        put(x, v + 1, 59, "factory_blocks:circuit" if x % 2 else "factory_blocks:wireframe")
    put(-3, v, 60, F_ + "spruce_chair", facing="north", tucked=False)
    bunk(-4, v, 66, "green")
    put(-4, v, 65, "minecraft:bookshelf")
    put(-4, v + 1, 65, "minecraft:bookshelf")
    for x in (3, 4):
        put(x, v, 66, F_ + "spruce_table")
    put(3, v, 67, F_ + "spruce_chair", facing="north", tucked=False)
    put(4, v, 68, "minecraft:barrel")


def castle(s, rng):
    """Castelo de popa em quatro andares recuados, passadiço com asas, chaminé e baleeiras."""
    y = D + 1
    tiers = [(CX - 7, 57, CX + 7, 73, 4), (CX - 6, 58, CX + 6, 72, 4), (CX - 5, 58, CX + 5, 69, 4), (CX - 5, 57, CX + 5, 65, 4)]
    v = y
    for i, (x1, z1, x2, z2, h) in enumerate(tiers):
        house(s, x1, z1, x2, z2, v, h - 1, CREAM, WHITE if i else "minecraft:light_gray_terracotta", glass="minecraft:gray_stained_glass_pane", cut=2 if i > 1 else 1,
              step=3 if i < 3 else 6, win=(1,) if i < 3 else (1, 2), deck=DECK if i < 3 else CREAM)
        for x in range(x1 - 1, x2 + 2):  # abas de convés
            for z in range(z1 - 1, z2 + 2):
                if k.is_air(s, x, v + h - 1, z):
                    k.put(s, x, v + h - 1, z, DECK if noise(6, x, z, 3) < .7 else RUST[(x * z) % 3])
                    if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                        k.put(s, x, v + h, z, RAIL) if noise(8, x, z, 3) < .7 else None
        v += h
    for i, (x1, z1, x2, z2, h) in enumerate(tiers):  # piso interno de cada andar, diferente do convés
        for x in range(x1 + 1, x2):
            for z in range(z1 + 1, z2):
                if k.is_air(s, x, y + i * 4, z):
                    k.put(s, x, y - 1 + i * 4, z, ("minecraft:light_gray_terracotta", "minecraft:spruce_planks", "minecraft:spruce_planks", "minecraft:light_gray_concrete")[i])
    for i in range(3):  # escada interna em ziguezague e portas
        b_ = y + i * 4
        x = CX + 1 if i % 2 == 0 else CX + 2
        for j in range(4):
            zz = 62 + j if i % 2 == 0 else 65 - j
            k.put(s, x, b_ + j, zz, k.stair("minecraft:stone_brick_stairs", "south" if i % 2 == 0 else "north"))
            k.fill(s, x, b_ + j + 1, zz, x, b_ + j + 3, zz, AIR)
        k.fill(s, CX, b_, 60, CX, b_ + 2, 67, AIR)
        k.fill(s, tiers[i][0] + 1, b_, 61 + i, CX - 1, b_ + 2, 61 + i, CREAM)
        k.door(s, CX - 2, b_, 61 + i, "mcwdoors:metal_reinforced_door", "north")
    for zz in (57, 73):
        k.door(s, CX - 1, y, zz, "mcwdoors:metal_reinforced_door", "north" if zz == 73 else "south")
    k.fill(s, CX - 6, D, 68, CX - 6, D + 2, 69, AIR)
    ladder(s, CX - 6, D, D, 69, "north")
    # Camarotes, refeitório e passadiço
    cabins(s, y)
    p = y + 12
    for x in range(CX - 3, CX + 4):
        k.put(s, x, p, 59, "factory_blocks:pgcircuit" if x % 2 else "factory_blocks:metalbox")
    eq(s, CX - 2, p + 1, 59, "computercraft:monitor_normal", facing="south")
    eq(s, CX + 2, p + 1, 59, "computercraft:computer_normal", facing="south")
    k.put(s, CX, p, 60, "minecraft:cartography_table")
    chest(s, CX - 4, p, 63, SLUG, "east", waterlogged=True)
    for side in (-1, 1):  # asas do passadiço e baleeiras
        for a in range(6, 10):
            k.put(s, CX + side * a, p - 1, 59, CREAM)
            k.put(s, CX + side * a, p - 1, 60, CREAM)
            k.put(s, CX + side * a, p, 58, RAIL)
        k.put(s, CX + side * 9, p, 59, CREAM)
        for i in range(6):
            w = 0 if i in (0, 5) else 1
            for a in range(-w, w + 1):
                k.put(s, CX + side * 9 + a, y + 5, 62 + i, "minecraft:orange_concrete")
                if w:
                    k.put(s, CX + side * 9 + a, y + 6, 62 + i, "minecraft:orange_terracotta" if a else "minecraft:orange_concrete")
        for z in (63, 66):
            k.fill(s, CX + side * 7, y + 7, z, CX + side * 9, y + 7, z, STEEL)
    for z in range(67, 72):  # chaminé inclinada com faixa
        for x in range(CX - 2, CX + 3):
            if abs(x - CX) == 2 and z in (67, 71):
                continue
            for h in range(12):
                zz = z + h // 4
                hollow = abs(x - CX) < 2 and 67 < z < 71
                k.put(s, x, y + 8 + h, zz, AIR if hollow and h > 9 else "minecraft:black_concrete" if h > 9 else "minecraft:yellow_terracotta" if h in (5, 6, 7) else HULL_BLACK if hollow else OXIDE)
    radar(s, CX, p + 4, 62, 6, CREAM)


@natural(SLUG, title="Petroleiro partido", category="Naufrágio", function="casco partido com casa de máquinas alagada", era=4,
         organization="Ascension Industries", biomes=OCEANS,
         manual=["A proa e a popa estão separadas. Entre pela seção rasgada, que fica no nível do leito.",
                 "Leve poção ou tanque de respiração: não há ar em nenhum compartimento.",
                 "Na popa, passe da casa de bombas para a praça de máquinas. A escada de bombordo sobe ao castelo.",
                 "Os tanques estão lavados e vazios. A mancha escura no leito é só resíduo sólido."],
         recovery="As três bombas mecânicas, os tanques, os alternadores e os capacitores saem com chave ou picareta e voltam a funcionar secos.",
         floors=[("Praça de máquinas e leito", 5, 13, 9), ("Refeitório e convés", 15, 19, 18), ("Camarotes", 19, 23, 22), ("Rádio e capitão", 23, 27, 26)],
         placement=place("seabed", 6, 64, 3, 50), loot=LOOT, validation="visual")
def tanker():
    """Duas metades adernadas em lados opostos, rasgo irregular, tubulação derramada e leito revolvido."""
    c = canvas(64, 46, 96)
    s, hull = ship()
    rng = random.Random(78)
    halves = ({}, {})
    for (x, y, z), v in s.blocks.items():
        n = noise(21, x * 1.3 + y * .7, y * 1.1, 2.6) * 6
        if z <= 34 + n - (y > D) * 2:
            halves[0][(x, y, z)] = v
        elif z >= 41 + n * .8 and not (z < 46 and y > D + 4):
            halves[1][(x, y, z)] = v
    for part, kw in ((halves[0], dict(dx=4, dy=5, dz=3, roll=.2, pitch=-.05, yaw=-.12, cx=CX, cz=30)),
                     (halves[1], dict(dx=26, dy=4, dz=14, roll=-.13, pitch=.045, yaw=.1, cx=CX, cz=45))):
        t = canvas(31, 40, L + 2)
        t.blocks, t.equipment = part, s.equipment
        shear(t, c, skip=(), **kw)
    flood(c)
    # Destroços entre as duas metades
    for i in range(26):
        x, z = 14 + rng.randint(0, 30), 36 + rng.randint(0, 22)
        blk = rng.choice([STEEL, HULL_BLACK, OXIDE, "factory_blocks:large_pipes", "minecraft:brown_terracotta", GRATE])
        for j in range(rng.randint(1, 4)):
            k.put(c, x + (j if i % 2 else 0), 7 + (j == 2), z + (0 if i % 2 else j), blk, keep=True)
    apron(c, 6, 17, 8, 4, ("minecraft:sand", "minecraft:gravel", "minecraft:sand", "minecraft:clay"), "minecraft:sandstone",
          spots=[(x, z) for x in range(18, 44) for z in range(38, 58)] + [(x, 46 + round(3 * math.sin(x / 6))) for x in range(20)])
    for x in range(64):
        for z in range(96):
            if k.get(c, x, 6, z) in ("minecraft:sand", "minecraft:gravel") and noise(12, x, z, 6) > .72 and 20 < z < 70:
                k.put(c, x, 6, z, "minecraft:black_concrete_powder" if noise(13, x, z, 2) > .5 else "minecraft:coarse_dirt")
    k.finish(c)
    reef(c, rng, None, .34, CORALS_DEAD + CORALS_WARM[:3], kelp_p=.02, kelp_h=(4, 12), pickle_p=.03, grass_p=.1, coralize_p=.03, lichen_p=.03, top_only=True)
    prune(c, 4)
    soak(c)
    c.finished = True
    return c
