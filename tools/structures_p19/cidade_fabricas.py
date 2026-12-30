"""Plantas de fábrica: serraria, vidraria de cone e montadora de baterias."""
from structures_p19.cidade_kit import *

DOCK = "mcwdoors:metal_windowed_door"
BASE = dict(category="indústria", era=4, validation="visual")
LV = "immersiveengineering:connector_lv"


def conv(c, x, y, z, f):
    k.put(c, x, y, z, st("immersiveengineering:conveyor_basic", facing=f, waterlogged=False))


def pal(c, x1, y, z1, x2, z2, h, state):
    """Pilha paletizada."""
    k.fill(c, x1, y, z1, x2, y, z2, k.slab("minecraft:spruce_slab"))
    k.fill(c, x1, y + 1, z1, x2, y + h, z2, state)


@plan("p19_fab_sawmill", title="Serraria de três lâminas", function="Toras a pranchas secas e aplainadas", organization="Ascension Industries",
      floors=[("Desdobro e secagem", 1, 5, 3), ("Escritório alto", 6, 10, 8)],
      manual=["Insumos principais: tábuas e toras descascadas de abeto, lajes de ardósia, pedra lavrada, chapa de aço, esteiras. Lista exata na mesa do Schematicannon.",
              "Orientação: toras entram pelo norte, tábuas saem pelo leste. Deixar 6 blocos livres ao norte para o caminhão.",
              "Fluxo: esteiras de (16, 22 e 28, y=2) levam a tora à serra em z=12; a esteira de z=17 junta as tábuas e corre para o cofre de itens em (37,2,17).",
              "Energia: createaddition:electric_motor em (12,2,12), eixo contínuo até a última serra. Ligar o fio no conector LV em (11,2,12) e regular a rotação no motor.",
              "Partida: conferir o eixo, girar o motor em baixa rotação, passar uma tora por vez em cada lâmina.",
              "Exaustão: o silo de serragem é estrutura. Filtro e coleta automática ficam a critério do jogador.",
              "Limitações: transferência entre esteira e serra ainda não testada no jogo."],
      compatibility="Create + Immersive Engineering + Create Crafts & Additions · operação pendente", **BASE)
def sawmill():
    rng = random.Random(501)
    c = canvas(47, 23, 38)
    LOG, PL, SL = "minecraft:stripped_spruce_log", "minecraft:spruce_planks", "minecraft:deepslate_tile_slab"
    STO = "minecraft:cobblestone"
    fp = rect(9, 7, 39, 20) | rect(12, 2, 32, 7, 1)
    for x, z in grow(fp):
        k.put(c, x, 0, z, STO)
        k.put(c, x, 1, z, "minecraft:polished_andesite" if (x, z) in fp else STO)
    # Timber frame: posts, knee braces and tie beams on a 5 block grid.
    X = list(range(9, 40, 5))
    def ry(z):
        return 13 - (z - 14) if z >= 14 else 13 - (14 - z) // 2
    for x in X + [39]:
        for z in (7, 14, 20):
            k.fill(c, x, 2, z, x, ry(z) - 1, z, S(LOG, axis="y"))
        for z in range(7, 21):
            k.put(c, x, 7, z, S(LOG, axis="z"), keep=True)
        for z, s in ((8, "north"), (13, "south"), (15, "north"), (19, "south")):
            k.put(c, x, 6, z, k.stair("minecraft:spruce_stairs", s, "top"))
        if x < 34:
            k.fill(c, x, 2, 3, x, ry(3) - 1, 3, S(LOG, axis="y"))
    for z in (7, 14, 20):
        k.fill(c, 9, 7, z, 39, 7, z, S(LOG, axis="x"), keep=True)
    # Long north slope over the infeed, steep south slope, raised ridge vent.
    for x in range(8, 41):
        for z in range(1 if x < 34 else 5, 23):
            y = ry(z)
            if z >= 14:
                k.put(c, x, y, z, k.stair("minecraft:deepslate_tile_stairs", "north"))
            else:
                k.put(c, x, y, z, k.slab(SL, "top" if (14 - z) % 2 == 0 else "bottom"))
        k.put(c, x, 14, 14, k.slab(SL))
        if 12 <= x <= 36:
            for z in (12, 13, 14, 15):
                k.put(c, x, 14, z, AIR if z in (13, 14) else S("minecraft:spruce_fence") if x % 3 else S(LOG, axis="y"))
            for z in range(11, 17):
                k.put(c, x, 15, z, k.slab("minecraft:spruce_slab", "top" if z in (13, 14) else "bottom"))
    # Board-and-batten walls: south closed, gables closed above, north open to the log deck.
    for x in range(9, 40):
        if (x - 9) % 5:
            k.fill(c, x, 2, 20, x, 2, 20, STO)
            k.fill(c, x, 3, 20, x, 6, 20, PL if x % 2 else "minecraft:spruce_wood")
    for x in (9, 39):
        for z in range(8, 20):
            for y in range(2, ry(z)):
                if z != 14 and k.is_air(c, x, y, z):
                    k.put(c, x, y, z, STO if y == 2 else PL if z % 2 else "minecraft:spruce_wood")
    for x in range(11, 38, 5):
        k.fill(c, x, 4, 20, x + 1, 5, 20, "minecraft:glass_pane")
        k.fill(c, x, 3, 21, x + 1, 3, 21, k.stair("minecraft:spruce_stairs", "north", "top"))
    for z in (10, 17):
        k.fill(c, 9, 4, z, 9, 5, z + 1, "minecraft:glass_pane")
    # Three lanes: infeed, saw, outfeed, collector.
    for x in (16, 22, 28):
        for z in range(4, 12):
            conv(c, x, 2, z, "south")
            if z % 3 == 1:
                for a in (-1, 1):
                    k.put(c, x + a, 2, z, S("minecraft:spruce_fence"))
        eq(c, x, 2, 12, "create:mechanical_saw", facing="up", axis_along_first=True, flipped=False)
        for z in range(13, 17):
            conv(c, x, 2, z, "south")
        for a in (-1, 1):
            k.put(c, x + a, 3, 12, "minecraft:iron_bars")
        k.put(c, x, 6, 12, S("createdeco:yellow_industrial_iron_lamp", facing="down", inverted=False, lit=False, waterlogged=False))
    k.fill(c, 15, 7, 12, 33, 7, 12, S(LOG, axis="x"), keep=True)
    eq(c, 12, 2, 12, "createaddition:electric_motor", facing="east")
    eq(c, 11, 2, 12, LV, facing="east")
    for x in range(13, 28):
        if x not in (16, 22):
            k.put(c, x, 2, 12, S("create:shaft", axis="x", waterlogged=False))
    for x in range(16, 36):
        conv(c, x, 2, 17, "east")
    for x in (36, 37):
        k.put(c, x, 2, 17, st("create:item_vault", axis="x", large=False))
    c.equipment.add("create:item_vault")
    # Step-over bridges across the drive shaft.
    for x in (19, 25):
        k.put(c, x, 2, 11, k.stair("minecraft:spruce_stairs", "south"))
        k.put(c, x, 3, 12, k.slab("minecraft:spruce_slab", "bottom"))
        k.put(c, x, 2, 13, k.stair("minecraft:spruce_stairs", "north"))
    # Sharpening and joinery corner, west end; hand tools along the south wall.
    for x, b in ((12, S("minecraft:grindstone", face="floor", facing="north")), (13, "minecraft:smithing_table"), (14, S("minecraft:stonecutter", facing="north")),
                 (17, S("refurbished_furniture:workbench", facing="north", powered=False)), (18, "minecraft:crafting_table"), (21, BARREL), (23, "minecraft:fletching_table")):
        k.put(c, x, 2, 19, b)
    pal(c, 26, 2, 19, 29, 19, 1, S(LOG, axis="x"))
    k.fill(c, 34, 2, 9, 37, 2, 11, k.slab("minecraft:spruce_slab"))
    k.fill(c, 34, 3, 9, 37, 4, 11, PL)
    k.door(c, 39, 2, 15, "mcwdoors:spruce_barn_door", "west")
    k.door(c, 39, 2, 16, "mcwdoors:spruce_barn_door", "west", "right")
    k.put(c, 39, 4, 15, S(LOG, axis="z")), k.put(c, 39, 4, 16, S(LOG, axis="z"))
    # Log deck: raised skids and piled trunks.
    for x, z, n in ((36, 2, 4), (4, 4, 3)):
        k.fill(c, x - 1, 0, z - 2, x + n, 0, z + 3, STO)
        for r in range(n):
            for i in range(n - r):
                k.fill(c, x + i + (r + 1) // 2, 1 + r, z - 1, x + i + (r + 1) // 2, 1 + r, z + 2 - (r % 2), S("minecraft:spruce_log", axis="z"))
    # Sawdust silo with cyclone and duct.
    for a, b in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.fill(c, 4 + a, 0, 15 + b, 4 + a, 5, 15 + b, STEEL)
    disc(c, 4, 0, 15, 3, STO)
    for i, r in enumerate((.6, 1.6, 2.6)):
        disc(c, 4, 4 + i, 15, r, IRON)
    stack(c, 4, 15, 7, 14, 2.8, 2.8, IRON, STEEL, 4)
    for i, r in enumerate((2.6, 1.6, .8)):
        disc(c, 4, 15 + i, 15, r, STEEL)
    k.fill(c, 4, 18, 15, 4, 19, 15, STEEL)
    k.fill(c, 5, 18, 15, 11, 18, 15, STEEL)
    k.fill(c, 11, 8, 15, 11, 17, 15, STEEL)
    k.fill(c, 11, 8, 15, 28, 8, 15, STEEL)
    for x in (16, 22, 28):
        strut(c, (x, 8, 15), (x, 6, 14), STEEL)
    ladder(c, 7, 0, 14, 15, "east")
    # Cobbled yard linking hall, shed, office and stacks.
    for x in range(10, 47):
        for z in range(9, 26):
            if c.blocks.get((x, 0, z)) is None and (z >= 21 or x > 39) and z + abs(x - 34) * .3 < 30:
                k.put(c, x, 0, z, rng.choice([STO, STO, "minecraft:gravel", "minecraft:mossy_cobblestone"]))
    # Drying shed: raised, louvred, with ventilated ridge.
    d = rect(22, 25, 44, 35)
    for x, z in d:
        k.put(c, x, 0, z, STO)
        k.put(c, x, 1, z, "minecraft:polished_andesite")
    for x in range(22, 45):
        for z in (25, 35):
            post = (x - 22) % 4 == 2 or x in (22, 44)
            for y in range(2, 6):
                k.put(c, x, y, z, S(LOG, axis="y") if post else k.trapdoor("minecraft:spruce_trapdoor", "north" if z == 25 else "south", "top" if y % 2 else "bottom", False))
    for z in range(26, 35):
        for x in (22, 44):
            for y in range(2, 6):
                k.put(c, x, y, z, PL if z % 4 else S(LOG, axis="y"))
    top = low_roof(c, 22, 25, 44, 35, 6, "south", "minecraft:deepslate_tile_slab", PL, 1, True)
    k.fill(c, 25, top + 1, 29, 41, top + 1, 31, k.slab("minecraft:spruce_slab", "top"))
    for x in (28, 38):
        k.fill(c, x, 2, 25, x + 1, 3, 25, AIR)
        k.door(c, x, 2, 25, "mcwdoors:spruce_barn_door", "south")
        k.door(c, x + 1, 2, 25, "mcwdoors:spruce_barn_door", "south", "right")
        k.put(c, x, 1, 24, k.stair("minecraft:cobblestone_stairs", "south")), k.put(c, x + 1, 1, 24, k.stair("minecraft:cobblestone_stairs", "south"))
    for x in (24, 31, 40):  # stickered boards with air gaps
        for z in (28, 31, 33):
            for y in (2, 4):
                k.fill(c, x, y, z, x + 3, y, z, "minecraft:birch_planks" if (x + z) % 3 else "minecraft:oak_planks")
                for q in (0, 3):
                    k.put(c, x + q, y + 1, z, k.slab("minecraft:spruce_slab")) if y == 2 else None
    eq(c, 23, 2, 30, "create:encased_fan", facing="east")
    eq(c, 43, 2, 30, "create:encased_fan", facing="west")
    lights(c, 27, 27, 41, 33, 6, 7)
    # Office on a stone base, upper room looking over the yard.
    o = Vol(c, rect(8, 25, 16, 33), 1, [4, 4], lambda x, y, z: STO if y < 5 else PL, ["minecraft:polished_andesite", PL], PL, corner=S(LOG, axis="y"), band=S(LOG, axis="y"))
    for x, z in rect(8, 25, 16, 33):
        k.put(c, x, 0, z, STO)
    o.windows(0, ("south", "west", "east"), 2, 4, 1, 1, 2, cill="minecraft:cobblestone_stairs")
    o.windows(1, H4, 3, 5, 1, 2, 2, cill="minecraft:spruce_stairs")
    o.outline(5, k.slab("minecraft:spruce_slab", "top"))
    gable(c, 8, 25, 16, 33, 9, "z", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", PL, 1, 1)
    k.fill(c, 9, 9, 26, 15, 9, 32, PL)
    o.door(12, 25, "north", "mcwdoors:spruce_classic_door")
    k.put(c, 12, 1, 24, k.stair("minecraft:cobblestone_stairs", "south"))
    steps(c, 15, 2, 31, "north", 4, "minecraft:spruce_stairs")
    for z in (29, 30, 31):
        k.put(c, 14, 6, z, S("minecraft:spruce_fence"))
    k.put(c, 15, 6, 32, S("minecraft:spruce_fence"))
    room(c, 9, 26, 13, 32, 2, 3, "locker", [(12, 25)], "spruce", seed=3, light=LAMP)
    for z in (26, 27, 31, 32):  # way through to the stairs
        k.fill(c, 13, 2, z, 13, 3, z, AIR)
    room(c, 9, 26, 13, 32, 6, 3, "office", [(15, 28)], "spruce", seed=4, light=LAMP)
    # Yard: finished boards ready for the lorry.
    for x, z in ((41, 10), (44, 10), (41, 15), (44, 15)):
        k.fill(c, x, 0, z, x + 1, 0, z + 3, STO)
        k.fill(c, x, 1, z, x + 1, 1, z + 3, k.slab("minecraft:spruce_slab"))
        k.fill(c, x, 2, z, x + 1, 3 - (z > 12), z + 3, PL)
    return c


@plan("p19_fab_glassworks", title="Vidraria do Cone", function="Areia a vidro soprado, chapas e azulejos", organization="",
      floors=[("Forno, sopro e recozimento", 1, 5, 3), ("Galeria e mostruário", 6, 10, 8)],
      manual=["Insumos principais: tijolos, tijolo refratário (blastbrick), terracota, vidro, telha de ardósia. Lista exata na mesa do Schematicannon.",
              "Orientação: silos de areia ao norte, expedição ao sul, loja a leste. O cone precisa de 31 blocos livres de altura.",
              "Fluxo: silo, misturador em (19,3,5), forno central em anel, bancas de sopro em volta, túnel de recozimento ao sul e bancada de embalagem.",
              "Forno: oito mekanism:energized_smelter no anel do forno, bocas para fora. O abastecimento e a retirada são manuais.",
              "Energia: ligar cabo no conector LV em (19,2,9) e distribuir aos fornos por mekanism:basic_universal_cable, que não acompanha a planta.",
              "Partida: um forno por vez; medir o consumo antes de ligar os oito.",
              "Limitações: o cone é só tiragem e luz, não aquece nada. Consumo e ruído não medidos."],
      compatibility="Mekanism + Create + Farmer's Delight opcional · operação pendente", **BASE)
def glassworks():
    rng = random.Random(502)
    c = canvas(47, 34, 45)
    BR, CLK, AND = "minecraft:bricks", "immersiveengineering:clinker_brick", "minecraft:polished_andesite"
    BS = "minecraft:brick_stairs"
    cx, cz, R = 19, 20, 12
    for x, z in round_(cx, cz, R + 1):
        k.put(c, x, 0, z, "minecraft:stone_bricks")
        k.put(c, x, 1, z, "minecraft:polished_andesite" if math.hypot(x - cx, z - cz) > 5.6 else CLK)
    # Brick cone with a bottle profile.
    prof = lambda y: R if y <= 6 else R - (y - 6) * .62 if y <= 16 else max(2.6, R - 6.2 - (y - 16) * .38)  # noqa: E731
    for y in range(2, 32):
        r, r2 = prof(y), prof(y + 1)
        disc(c, cx, y, cz, r, AIR)
        disc(c, cx, y, cz, r, CLK if y in (6, 16, 31) or y % 7 == 3 and y > 7 else BR, min(r - .85, r2 - .75))
    disc(c, cx, 31, cz, prof(31) + .7, AND, prof(31) - .8)
    for a in range(12):  # buttress piers and arched windows between them
        t = a * math.tau / 12
        u, v = math.cos(t), math.sin(t)
        for d in (R + 1, R + 1.8):
            k.fill(c, round(cx + d * u), 0, round(cz + d * v), round(cx + d * u), 6 if d < R + 1.5 else 4, round(cz + d * v), CLK)
        t += math.tau / 24
        u, v = math.cos(t), math.sin(t)
        for d in (R - .6, R, R + .5):
            k.fill(c, round(cx + d * u), 3, round(cz + d * v), round(cx + d * u), 5, round(cz + d * v), "minecraft:glass")
    for a in range(10):
        t = a * math.tau / 10
        for y in (11, 12):
            for d in (prof(y) - .7, prof(y)):
                k.put(c, round(cx + d * math.cos(t)), y, round(cz + d * math.sin(t)), "minecraft:orange_stained_glass")
    # Central ring furnace with eight mouths and its own hood on pillars.
    disc(c, cx, 1, cz, 5, CLK)
    for y in (2, 3):
        disc(c, cx, y, cz, 3, "immersiveengineering:blastbrick")
    disc(c, cx, 4, cz, 3.2, "immersiveengineering:blastbrick_reinforced")
    disc(c, cx, 5, cz, 2.2, "immersiveengineering:blastbrick")
    stack(c, cx, cz, 6, 13, 1.7, 1.3, "immersiveengineering:blastbrick_reinforced", CLK, 4)
    for a, b, f in ((0, -3, "north"), (0, 3, "south"), (3, 0, "east"), (-3, 0, "west"), (2, -2, "north"), (-2, -2, "north"), (2, 2, "south"), (-2, 2, "south")):
        eq(c, cx + a, 2, cz + b, "mekanism:energized_smelter", facing=f)
        dx, dz = VEC[f]
        k.put(c, cx + a + dx, 2, cz + b + dz, AIR)
        k.put(c, cx + a, 3, cz + b, "minecraft:orange_stained_glass" if abs(a) != 2 else "immersiveengineering:blastbrick")
    # Blowers' benches: seat, marver plate, tool barrel, cooling trough.
    for a in range(6):
        t = a * math.tau / 6 + .5
        u, v = math.cos(t), math.sin(t)
        x, z = round(cx + 8 * u), round(cz + 8 * v)
        if z < 12 or z > 28:
            continue
        f = ("east" if u > 0 else "west") if abs(u) > abs(v) else ("south" if v > 0 else "north")
        k.put(c, x, 2, z, k.stair("minecraft:spruce_stairs", f))
        px, pz = VEC[CW[f]]
        k.put(c, x + px, 2, z + pz, k.slab("minecraft:smooth_stone_slab", "top"))
        k.put(c, x - px, 2, z - pz, BARREL if a % 2 else "minecraft:cauldron")
    for z in range(17, 24, 2):
        k.fill(c, 9, 2, z, 9, 2, z, "minecraft:spruce_planks")
        k.put(c, 9, 3, z, rng.choice(["minecraft:light_blue_stained_glass", "minecraft:lime_stained_glass", "minecraft:magenta_stained_glass"]) if z % 4 == 1 else S("cluttered:assorted_glass_jars", facing="east", waterlogged=False))
    # Sand house to the north: two silos, mixer and lift.
    k.fill(c, 11, 0, 1, 27, 1, 9, "minecraft:stone_bricks")
    n = Vol(c, rect(14, 2, 24, 8), 1, [6], BR, AND, "minecraft:spruce_planks", corner=CLK)
    k.fill(c, 17, 2, 8, 21, 4, 9, AIR)
    n.windows(0, ("north",), 2, 4, 2, 2, 2, cill=BS, lintel="minecraft:brick_slab")
    gable(c, 14, 2, 24, 8, 7, "x", "minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", BR, 1, 1)
    for x, b in ((11, "minecraft:cut_sandstone"), (27, "minecraft:smooth_sandstone")):
        disc(c, x, 0, 5, 3.2, "minecraft:stone_bricks")
        stack(c, x, 5, 1, 11, 2.7, 2.7, b, CLK, 5)
        for i, r in enumerate((2.7, 1.8, .8)):
            disc(c, x, 12 + i, 5, r, "minecraft:deepslate_tiles")
        k.fill(c, x + (3 if x < 19 else -3), 2, 5, x + (3 if x < 19 else -3), 3, 5, AIR)
        k.fill(c, x + (2 if x < 19 else -2), 2, 5, x + (2 if x < 19 else -2), 3, 5, AIR)
        disc(c, x, 4, 5, 1.7, "minecraft:spruce_planks")
        disc(c, x, 5, 5, 1.7, "minecraft:sand")
        disc(c, x, 6, 5, 1.7, "minecraft:sand")
    eq(c, 19, 2, 5, "create:basin", facing="down")
    eq(c, 19, 4, 5, "create:mechanical_mixer")
    k.put(c, 20, 4, 5, S("create:cogwheel", axis="y", waterlogged=False))
    k.fill(c, 20, 5, 5, 20, 6, 5, S("create:shaft", axis="y", waterlogged=False))
    eq(c, 19, 2, 9, LV, facing="down")
    for x in (16, 17, 22):
        k.put(c, x, 2, 3, BARREL)
    k.put(c, 23, 2, 3, "minecraft:cauldron")
    lights(c, 16, 4, 22, 6, 6, 6)
    # Annealing tunnel to the south: long low vaulted kiln with peep holes.
    k.fill(c, 12, 0, 31, 26, 1, 43, "minecraft:stone_bricks")
    s = Vol(c, rect(12, 32, 26, 42), 1, [5], BR, AND, "minecraft:spruce_planks", corner=CLK)
    k.fill(c, 17, 2, 30, 21, 4, 32, AIR)
    k.fill(c, 17, 1, 30, 21, 1, 32, AND)
    for x in (16, 22):
        k.fill(c, x, 2, 31, x, 5, 31, CLK)
    k.fill(c, 16, 5, 31, 22, 5, 31, CLK)
    s.windows(0, ("west", "east"), 2, 4, 1, 2, 2, cill=BS, lintel="minecraft:brick_slab")
    low_roof(c, 12, 32, 26, 42, 6, "east", "minecraft:deepslate_tile_slab", BR, 1, True)
    s.door(18, 42, "south", "mcwdoors:metal_windowed_door", double=(1, 0), canopy="minecraft:brick_slab")
    for z in range(33, 40):
        k.fill(c, 15, 2, z, 15, 3, z, "immersiveengineering:blastbrick" if z % 2 else CLK)
        k.put(c, 15, 4, z, k.slab("minecraft:brick_slab"))
        conv(c, 14, 2, z, "south")
    k.put(c, 15, 2, 34, S("minecraft:iron_trapdoor", facing="east", half="bottom", open=True, powered=False, waterlogged=False))
    k.fill(c, 14, 2, 33, 14, 3, 33, "immersiveengineering:blastbrick")
    for z in (34, 35, 37, 38):
        k.put(c, 24, 2, z, S("mcwfurnitures:spruce_counter", facing="west"))
        k.put(c, 24, 3, z, "minecraft:glass" if z % 2 else "minecraft:light_blue_stained_glass")
    k.put(c, 24, 2, 40, S("refurbished_furniture:spruce_crate", open=False)), k.put(c, 24, 3, 40, S("refurbished_furniture:spruce_crate", open=False))
    lights(c, 18, 35, 22, 40, 5, 4)
    # Shop and tile studio to the east, two floors with a glazed corner.
    for x, z in rect(32, 13, 45, 29):
        k.put(c, x, 0, z, "minecraft:stone_bricks")
    e = Vol(c, rect(32, 14, 44, 28, 1), 1, [5, 5], BR, [AND, "minecraft:spruce_planks"], "minecraft:spruce_planks", corner=CLK, band=CLK)
    k.fill(c, 30, 1, 18, 32, 1, 22, AND)
    k.fill(c, 30, 2, 18, 33, 4, 22, AIR)
    for z in (17, 23):
        k.fill(c, 31, 2, z, 31, 5, z, CLK)
    k.fill(c, 31, 5, 17, 31, 5, 23, CLK)
    e.windows(0, ("north", "south"), 3, 5, 0, 3, 2, "minecraft:glass_pane", None, "minecraft:brick_slab")
    e.windows(0, ("east",), 3, 7, 0, 3, 2, "minecraft:glass_pane", None, "minecraft:brick_slab", skip=lambda x, z: 20 <= z <= 22)
    e.windows(1, H4, 2, 4, 1, 2, 2, "minecraft:glass_pane", BS, None, arch=BS)
    e.outline(6, k.slab("minecraft:brick_slab", "top"))
    e.outline(e.top, lambda q: k.stair(BS, OPP[q], "top"))
    e.hip("minecraft:deepslate_tile_stairs", "minecraft:deepslate_tile_slab", 1, e.top + 1, 4)
    e.door(44, 21, "east", "mcwdoors:spruce_classic_door", canopy="minecraft:brick_slab")
    for x, g_ in ((34, "red"), (35, "yellow"), (36, "lime"), (38, "cyan"), (39, "blue"), (40, "magenta")):
        k.put(c, x, 3, 15, f"minecraft:{g_}_stained_glass" if x % 2 else S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
        k.put(c, x, 3, 27, f"minecraft:{g_}_glazed_terracotta")
        k.put(c, x, 2, 27, "minecraft:spruce_planks"), k.put(c, x, 2, 15, "minecraft:spruce_planks")
    for z in (18, 19, 20):
        k.put(c, 38, 2, z, S("mcwfurnitures:spruce_counter", facing="east"))
    k.put(c, 38, 3, 19, "another_furniture:service_bell")
    lights(c, 36, 17, 42, 25, 5, 4)
    steps(c, 35, 2, 24, "east", 5, "minecraft:spruce_stairs")
    for x in range(35, 39):
        k.put(c, x, 7, 23, S("minecraft:spruce_fence"))
        k.put(c, x, 7, 25, S("minecraft:spruce_fence"))
    k.put(c, 34, 7, 24, S("minecraft:spruce_fence"))
    wall(c, 33, 21, 43, 21, 7, 10, "minecraft:white_terracotta", [(41, 21)], "mcwdoors:spruce_classic_door", "north")
    room(c, 33, 15, 43, 20, 7, 4, "workshop", [(41, 21)], "spruce", seed=7, light=LAMP)
    for x in (36, 38, 40):
        k.put(c, x, 7, 18, "minecraft:spruce_planks")
        k.put(c, x, 8, 18, S("minecraft:decorated_pot", facing="south", cracked=False, waterlogged=False))
    k.put(c, 42, 7, 26, S("handcrafted:spruce_desk", facing="west", color="none", waterlogged=False))
    k.put(c, 41, 7, 26, S("refurbished_furniture:spruce_chair", facing="east", tucked=False))
    k.put(c, 42, 7, 24, "minecraft:bookshelf"), k.put(c, 42, 8, 24, "minecraft:bookshelf")
    lights(c, 41, 25, 41, 25, 10, 4)
    # Cullet bins along the west side.
    for i, g_ in enumerate(("green", "light_blue", "white", "brown")):
        z = 12 + i * 4
        if not 14 <= z <= 26:
            continue
        x0 = 3 if z in (16, 20, 24) else 6
        k.fill(c, x0 - 2, 0, z - 1, x0 + 1, 0, z + 2, "minecraft:stone_bricks")
        k.fill(c, x0 - 2, 1, z - 1, x0 - 2, 2, z + 2, BR), k.fill(c, x0 - 2, 1, z + 2, x0 + 1, 2, z + 2, BR)
        k.fill(c, x0 - 1, 1, z, x0, 1, z + 1, f"minecraft:{g_}_stained_glass")
        k.put(c, x0 - 1, 2, z + 1, f"minecraft:{g_}_stained_glass")
    return c


@plan("p19_fab_battery_plant", title="Montadora de baterias Célula", function="Eletrodo, montagem, formação e expedição de acumuladores", organization="Nexus Technologies",
      floors=[("Linha de produção", 1, 6, 4), ("Escritórios e visita", 6, 11, 9)],
      manual=["Insumos principais: concreto branco, concreto cinza, chapas de aço e alumínio, vidro azul claro, quartzo. Lista exata na mesa do Schematicannon.",
              "Orientação: recebimento a oeste, expedição a leste, fachada envidraçada ao sul. O telhado em dentes capta luz do norte.",
              "Fluxo de oeste para leste: mistura do eletrodo, prensa, sala seca de montagem com três braços, estantes de formação, doca.",
              "Equipamento: prensas create:mechanical_press em (14,4,10) e (17,4,10), braços em (22, 25 e 28, y=2, z=9), estantes de immersiveengineering:capacitor_lv e mv em x=33 a 37.",
              "Energia: painel de entrada no conector LV em (4,2,16). As prensas pedem um eixo vindo do motor em (11,4,10).",
              "Partida: girar as prensas vazias, programar os braços com o alvo na mão antes de imprimir, carregar as estantes por último.",
              "Limitações: braços mecânicos perdem o alvo ao serem impressos e precisam ser reprogramados. A receita dos acumuladores segue o pacote, não a planta."],
      compatibility="Create + Immersive Engineering + Create Crafts & Additions · operação pendente", **{**BASE, "era": 5})
def battery_plant():
    rng = random.Random(503)
    c = canvas(50, 21, 42)
    W, GR, AND = "minecraft:white_concrete", "minecraft:gray_concrete", "minecraft:polished_andesite"
    GL, FL = "minecraft:light_blue_stained_glass_pane", "minecraft:light_gray_concrete"
    hall = rect(6, 4, 41, 21)
    office = rect(12, 22, 33, 32) | round_(34, 26, 6)
    dock = rect(41, 7, 47, 18)
    for x, z in grow(hall | office | dock | rect(1, 10, 6, 18)):
        k.put(c, x, 0, z, "immersiveengineering:concrete")
        k.put(c, x, 1, z, "minecraft:smooth_stone")
    H = Vol(c, hall, 1, [8], lambda x, y, z: GR if y <= 3 else W if (x + z) % 9 else IRON, FL, AIR, corner=GR)
    for x, z in H.inner:
        k.put(c, x, 9, z, AIR)
    # Sawtooth roof, four teeth, glazed vertical faces turned north.
    for i in range(4):
        x0 = 6 + i * 9
        for x in range(x0, x0 + 9):
            d = x - x0
            y = 9 + (d + 1) // 2
            for z in range(3, 23):
                k.put(c, x, y, z, k.slab("immersiveengineering:slab_sheetmetal_aluminum", "bottom" if d % 2 else "top") if d % 2 or d == 0 else k.slab("immersiveengineering:slab_sheetmetal_aluminum", "bottom"))
                if z in (4, 21):
                    k.fill(c, x, 9, z, x, y - 1, z, W) if y > 9 else None
        X = x0 + 8
        for z in range(4, 22):
            k.fill(c, X, 9, z, X, 12, z, GR if z % 5 == 1 else GL)
            k.put(c, X, 13, z, k.slab("immersiveengineering:slab_sheetmetal_aluminum"))
        k.fill(c, X, 9, 5, X, 9, 20, STEEL)
    H.pilasters(GR, 6, sides=("north",), y1=1, y2=9)
    H.windows(0, ("north",), 4, 6, 4, 2, 1, GL)
    H.outline(4, k.slab("minecraft:smooth_quartz_slab", "top"), sides=("north",), corners=False)
    # Inbound bay to the west with canopy and pallets.
    k.fill(c, 6, 2, 11, 6, 5, 16, AIR)
    for z in (10, 17):
        k.fill(c, 5, 2, z, 5, 6, z, "immersiveengineering:sheetmetal_colored_yellow")
    k.fill(c, 2, 6, 9, 5, 6, 18, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"))
    for z in (9, 18):
        k.fill(c, 2, 2, z, 2, 5, z, STEEL)
    pal(c, 2, 2, 12, 3, 13, 1, "minecraft:copper_block"), pal(c, 2, 2, 15, 3, 15, 1, "minecraft:raw_iron_block")
    eq(c, 4, 2, 16, LV, facing="down")
    # 1. Mixing: two tanks and basins on a plinth.
    for z in (6, 18):
        stack(c, 9, z, 2, 6, 1.6, 1.6, "immersiveengineering:sheetmetal_aluminum", STEEL, 3, bottom=STEEL)
        disc(c, 9, 7, z, 1.6, STEEL)
    for z in (9, 14):
        eq(c, 9, 2, z, "create:basin", facing="down")
        eq(c, 9, 4, z, "create:mechanical_mixer")
        k.fill(c, 8, 2, z, 8, 5, z, STEEL), k.fill(c, 8, 5, z, 10, 5, z, STEEL)
    # 2. Coating and pressing line.
    for x in range(11, 32):
        conv(c, x, 2, 11, "east")
    eq(c, 11, 4, 10, "createaddition:electric_motor", facing="east")
    for x in (12, 13, 15, 16):
        k.put(c, x, 4, 10, S("create:shaft", axis="x", waterlogged=False))
    for x in (14, 17):
        eq(c, x, 4, 10, "create:mechanical_press", facing="north")
        eq(c, x, 2, 10, "create:depot")
        k.fill(c, x, 5, 9, x, 5, 10, STEEL), k.fill(c, x, 2, 9, x, 4, 9, STEEL)
    for x in (13, 15, 17):  # foil reels
        k.fill(c, x, 2, 14, x, 3, 15, S("minecraft:quartz_pillar", axis="x") if x != 15 else "minecraft:cut_copper")
        k.put(c, x, 2, 16, STEELSCAF)
    # 3. Dry room: glass enclosure with airlock, three arms over the line.
    for x in range(20, 32):
        for z in (6, 16):
            k.fill(c, x, 2, z, x, 2, z, W), k.fill(c, x, 3, z, x, 5, z, GL if x % 4 else W)
        for z in range(6, 17):
            k.put(c, x, 6, z, W if (x + z) % 4 else S("minecraft:sea_lantern"))
            k.put(c, x, 1, z, "minecraft:smooth_quartz")
    for x in (20, 31):
        for z in range(6, 17):
            k.fill(c, x, 2, z, x, 5, z, W if z % 5 == 1 or z in (6, 16) else GL)
        k.put(c, x, 2, 11, st("immersiveengineering:conveyor_basic", facing="east", waterlogged=False))
        k.put(c, x, 3, 11, AIR)
    wall(c, 20, 14, 20, 14, 2, 5, W, [(20, 14)], "mcwdoors:metal_hospital_door", "west")
    wall(c, 23, 13, 23, 15, 2, 5, W, [(23, 14)], "mcwdoors:metal_hospital_door", "west")
    k.fill(c, 21, 2, 12, 23, 5, 12, GL), k.fill(c, 23, 2, 12, 23, 5, 12, W)
    for x in (22, 25, 28):
        eq(c, x, 2, 9, "create:mechanical_arm", ceiling=False)
        eq(c, x + 1, 2, 9, "create:depot")
        k.put(c, x, 2, 7, S("mcwfurnitures:birch_modern_desk", facing="north", connection="single"))
        k.put(c, x, 3, 7, S("refurbished_furniture:computer", facing="south", powered=False) if x != 25 else S("cluttered:assorted_glass_jars", facing="south", waterlogged=False))
    for x in (26, 28):
        k.put(c, x, 2, 15, "minecraft:smooth_quartz")
        k.put(c, x, 3, 15, S("cluttered:assorted_glass_jars", facing="north", waterlogged=False))
    # 4. Formation racks with isolation aisles.
    for x in (33, 35, 37):
        for z in (6, 7, 8, 9, 13, 14, 15, 16):
            k.put(c, x, 2, z, STEEL)
            if z % 2:
                eq(c, x, 3, z, "immersiveengineering:capacitor_lv" if x < 37 else "immersiveengineering:capacitor_mv")
            else:
                k.put(c, x, 3, z, "factory_blocks:circuit")
            k.put(c, x, 4, z, k.slab("immersiveengineering:slab_sheetmetal_steel"))
    k.fill(c, 32, 2, 11, 39, 2, 11, AIR)
    for x in (33, 35, 37):
        k.fill(c, x, 7, 5, x, 7, 17, "immersiveengineering:sheetmetal_colored_yellow")
        k.put(c, x, 6, 9, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, x, 6, 14, S("minecraft:chain", axis="y", waterlogged=False))
        k.put(c, x, 5, 9, S("minecraft:chain", axis="y", waterlogged=False)), k.put(c, x, 5, 14, S("minecraft:chain", axis="y", waterlogged=False))
    lights(c, 9, 19, 38, 19, 8, 6)
    # 5. Outbound dock: raised doors, bumpers and a lean-to.
    D = Vol(c, dock, 1, [6], W, "minecraft:smooth_stone", "immersiveengineering:sheetmetal_aluminum", corner=GR, band=GR)
    k.fill(c, 41, 2, 9, 41, 5, 16, AIR)
    for z in (9, 14):
        k.fill(c, 47, 2, z, 47, 4, z + 2, "immersiveengineering:sheetmetal_iron")
        k.fill(c, 47, 5, z, 47, 5, z + 2, "immersiveengineering:sheetmetal_colored_yellow")
        k.put(c, 48, 2, z - 1, "minecraft:black_concrete"), k.put(c, 48, 2, z + 3, "minecraft:black_concrete")
        k.fill(c, 48, 5, z - 1, 49, 5, z + 3, k.slab("immersiveengineering:slab_sheetmetal_steel", "top"))
    k.fill(c, 47, 2, 12, 47, 3, 12, AIR), k.door(c, 47, 2, 12, "mcwdoors:metal_door", "west")
    D.flat(GR)
    pal(c, 43, 2, 8, 44, 8, 1, S("createdeco:cyan_shipping_container", axis="x", large=False)), pal(c, 43, 2, 17, 45, 17, 1, "factory_blocks:metalbox")
    lights(c, 44, 11, 44, 15, 6, 4)
    # South wing: two storeys of offices and a round glass foyer.
    O = Vol(c, office, 1, [5, 5], W, ["minecraft:polished_diorite", "minecraft:birch_planks"], W, band=GR)
    for x, z in O.edge:
        if z > 22 and (x, z) not in O.corners():
            around = math.hypot(x - 34, z - 26) > 5
            if x > 32:
                k.fill(c, x, 2, z, x, 5, z, GL), k.fill(c, x, 7, z, x, 10, z, GL)
    O.windows(0, ("south", "west"), 3, 4, 1, 2, 1, GL)
    O.windows(1, ("south", "west"), 3, 4, 1, 2, 1, GL)
    O.outline(6, k.slab("minecraft:smooth_quartz_slab", "top"), sides=("south", "west"))
    O.outline(4, k.slab("minecraft:smooth_quartz_slab", "bottom"), sides=("south", "west"))
    O.outline(9, k.slab("minecraft:smooth_quartz_slab", "bottom"), sides=("south", "west"))
    for y in (4, 6, 9):
        for x in range(38, 43):
            for z in (22, 23):
                if (x, z) not in office and (x, z) not in hall:
                    k.put(c, x, y, z, AIR)
    O.flat(GR, "minecraft:smooth_stone_slab")
    k.fill(c, 33, 2, 32, 35, 4, 32, GL)
    O.door(34, 32, "south", DOCK, double=(1, 0), canopy="minecraft:smooth_quartz_slab")
    k.fill(c, 31, 5, 33, 38, 5, 35, k.slab("minecraft:smooth_quartz_slab", "top"))
    for x in (31, 38):
        k.fill(c, x, 0, 35, x, 4, 35, W)
    k.fill(c, 31, 0, 33, 38, 1, 35, AND)
    # Interiors: canteen, quality lab, stairs in the foyer; offices above with a view of the line.
    I = "minecraft:light_gray_concrete"
    for y, h in ((2, 4), (7, 4)):
        wall(c, 13, 26, 27, 26, y, y + h - 1, I)
        for x in (20,):
            wall(c, x, 27, x, 31, y, y + h - 1, I)
    k.fill(c, 13, 2, 22, 27, 5, 22, W)
    for x in (17, 24):
        k.door(c, x, 2, 26, DOCK, "south"), k.door(c, x, 7, 26, DOCK, "south")
        for y in (2, 7):
            k.protect(c, *[(x, y + v, z) for v in (0, 1) for z in (25, 27)])
    k.fill(c, 14, 8, 22, 26, 9, 22, "minecraft:glass_pane")
    k.fill(c, 28, 2, 22, 28, 3, 22, AIR), k.fill(c, 28, 2, 21, 28, 3, 21, AIR)
    k.door(c, 28, 2, 21, "mcwdoors:metal_warning_door", "north"), k.put(c, 28, 4, 21, W)
    k.protect(c, *[(28, y, z) for y in (2, 3) for z in (19, 20, 22, 23)])
    room(c, 13, 27, 19, 31, 2, 4, "cafe", [(17, 26)], "birch", seed=2, light=k.CEILING_LIGHT_OFF)
    room(c, 21, 27, 26, 31, 2, 4, "lab", [(24, 26)], "birch", seed=3, light=k.CEILING_LIGHT_OFF)
    room(c, 13, 27, 19, 31, 7, 4, "office", [(17, 26)], "birch", seed=4, light=k.CEILING_LIGHT_OFF)
    room(c, 21, 27, 26, 31, 7, 4, "control", [(24, 26)], "birch", seed=5, light=k.CEILING_LIGHT_OFF)
    k.fill(c, 27, 2, 27, 27, 5, 31, I), k.fill(c, 27, 7, 27, 27, 10, 31, I)
    steps(c, 32, 2, 24, "east", 5, "minecraft:smooth_quartz_stairs", 2)
    for x in range(32, 36):
        k.put(c, x, 7, 26, "minecraft:glass_pane"), k.put(c, x, 7, 23, "minecraft:glass_pane")
    k.fill(c, 31, 7, 23, 31, 7, 26, "minecraft:glass_pane")
    for z in (29, 30):
        k.put(c, 30, 2, z, S("mcwfurnitures:birch_counter", facing="east"))
    k.put(c, 30, 3, 29, "another_furniture:service_bell")
    for x in (36, 37):
        k.put(c, x, 2, 29, S("another_furniture:blue_sofa", facing="north", type="left" if x == 37 else "right"))
        k.put(c, x, 7, 29, S("another_furniture:blue_sofa", facing="north", type="left" if x == 37 else "right"))
    lights(c, 30, 24, 38, 28, 10, 4, S("minecraft:sea_lantern")), lights(c, 15, 24, 27, 24, 5, 6, k.CEILING_LIGHT_OFF), lights(c, 15, 24, 27, 24, 10, 6, k.CEILING_LIGHT_OFF)
    # Roof solar field on the office wing.
    for x in range(14, 27, 3):
        for z in (25, 28):
            k.fill(c, x, 12, z, x + 1, 12, z + 1, "immersiveengineering:slab_sheetmetal_colored_blue")
    return c
