"""Centro de incubação Genesis: linha atual do Jurassic Reborn em ordem, com rotunda de incubadoras."""
from structures_p19.genesis_comum import *

WHITE = "minecraft:white_concrete"
QUARTZ = "minecraft:smooth_quartz"
TEALP = "minecraft:cyan_terracotta"


def sawtooth(c, x1, x2, z1, z2, y, w=6):
    """Cobertura em dentes: água suave de laje de aço e clarabóia vertical voltada para o leste."""
    for x in range(x1, x2 + 1):
        i = (x - x1) % w
        v, kd = y + i // 2, "bottom" if i % 2 == 0 else "top"
        for z in range(z1, z2 + 1):
            k.put(c, x, v, z, flat(STEEL_SLAB, kd))
            if i == w - 1 or x == x2:
                for u in range(y, v):
                    k.put(c, x, u, z, GLASS_BLOCK if (z - z1) % 4 else POST)
            elif z in (z1 + 1, z2 - 1):
                for u in range(y, v):
                    k.put(c, x, u, z, WHITE)


def station(c, x, y, z, name, rng, side="south"):
    """Módulo da linha: máquina real, bancada ao lado e luz de tarefa."""
    eqf(c, x, y, z, JR + name, side)
    k.put(c, x, y + 3, z, "minecraft:sea_lantern")
    k.put(c, x, y + 2, z, "factory_blocks:small_pipes", keep=True)


@plan("p19_genesis_plan_incubation", title="Centro de incubação Genesis", category="Genesis", function="linha completa do fóssil ao filhote",
      era=5, organization="Genesis Corporation",
      manual=["As máquinas estão na ordem de uso, de oeste para leste. No Jurassic Reborn 1.4.2 elas não têm entrada de energia.",
              "1. fossil_cleaner: ponha água no tanque esquerdo e o fóssil incrustado. O tanque direito recebe ácido acético, que é opcional.",
              "2. fossil_grinder: moa o fóssil limpo para obter tecido mole.",
              "3. dna_digitizer: âmbar, carne ou organismo na coluna esquerda, tecido mole na segunda e discos vazios no centro.",
              "4. dna_assembler: junte discos da mesma espécie até 100 por cento.",
              "5. dna_processor: disco completo, enzima e empty_vial geram o dna_vial.",
              "6. dna_storage: guarde os frascos aqui. Fora dele o frasco estraga com o tempo.",
              "7. egg_processor: dna_vial de 100 por cento, empty_syringe e ovo de galinha. Para plantas, retire o ovo.",
              "8. incubator: há seis na rotunda. A tela tem um controle de temperatura para cada ovo.",
              "Mamíferos usam o cultivador. Troque as duas lãs azuis do nicho por um jurassicreborn:cultivator de qualquer cor.",
              "Os blocos dna_extractor, dna_sequencer, dna_synthesizer e embryonic_machine são kits antigos e não processam nada. Não os use.",
              "Prepare o recinto antes de chocar o ovo. O capacitor e o cubo de energia da sala sudoeste estão vazios e sem cabo."],
      recovery="As máquinas do Jurassic Reborn saem com picareta e mantêm a função. Esvazie os tanques antes.",
      floors=[("Laboratório, salão e rotunda", 2, 8, 5)], loot={}, validation="visual")
def incubation():
    """Pavilhão linear com telhado em dentes, galeria de visita envidraçada e rotunda de incubação."""
    rng, g = random.Random(1913), 2
    c = canvas(51, 22, 33)
    y = g + 1
    ground(c, g, "minecraft:grass_block", seed=31, margin=4, patch=("minecraft:podzol", .7))
    x1, x2, z1, z2, cx, cz, R = 4, 29, 8, 23, 37, 15, 8
    # Cascas: base de pedra, painéis brancos e montantes de madeira
    k.fill(c, x1, g, z1, x2, g, z2, RSTONE)
    k.fill(c, x1 + 1, y, z1 + 1, x2 - 1, y + 9, z2 - 1, AIR)
    sawtooth(c, x1 - 1, x2 + 1, z1 - 1, z2 + 1, y + 6)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x not in (x1, x2) and z not in (z1, z2):
                continue
            along = z in (z1, z2)
            i = x - x1 if along else z - z1
            post = i % 5 == 0 or (x, z) == (x2, z2)
            k.put(c, x, y, z, RSTONE)
            k.fill(c, x, y + 1, z, x, y + 5, z, WHITE)
            k.put(c, x, y + 5, z, TEALP)
            if post:
                ox, oz = (0, -1 if z == z1 else 1) if along else (-1 if x == x1 else 1, 0)
                k.fill(c, x, y, z, x, y + 5, z, POST)
                k.fill(c, x + ox, g, z + oz, x + ox, y + 6, z + oz, POST)
                k.put(c, x + ox, y - 1, z + oz, RSTONE)
            elif along:
                k.fill(c, x, y + 2, z, x, y + 3, z, GLASS)
                k.put(c, x, y + 4, z + (-1 if z == z1 else 1), k.slab(PLANK_SLAB, "top"))
    # Rotunda com cúpula de vidro
    base_disc = PARK_LAB.floor
    disc(c, cx, g, cz, R, RSTONE)
    for v in range(y, y + 6):
        disc(c, cx, v, cz, R - 1, AIR)
        disc(c, cx, v, cz, R, RSTONE if v == y else TEALP if v == y + 5 else GLASS_BLOCK if v in (y + 1, y + 2, y + 3) else WHITE, R - .65)
    for i in range(12):
        a = i / 12 * math.tau
        x, z = cx + round((R + .6) * math.cos(a)), cz + round((R + .6) * math.sin(a))
        k.fill(c, x, g, z, x, y + 6, z, POST)
    disc(c, cx, y + 6, cz, R + 1.4, flat(RSTONE_SLAB), R - 1)
    dome(c, cx, y + 6, cz, R - 1, 6, GLASS_BLOCK, rib=WHITE, ribs=8)
    disc(c, cx, y + 12, cz, 1, TEALP)
    disc(c, cx, y + 13, cz, 1.6, flat(STEEL_SLAB))
    disc(c, cx, g, cz, R - 1, base_disc)
    disc(c, cx, g, cz, 5, TEALP, 4.3)
    # Pisos internos
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            k.put(c, x, g, z, GTILES if z in (16, 17) else QUARTZ if (x + z) % 2 else "minecraft:light_gray_concrete")
    # Galeria: vidro para a linha ao norte, salas de apoio ao sul
    for x in range(x1 + 1, x2):
        k.put(c, x, y, 15, RSTONE)
        k.fill(c, x, y + 1, 15, x, y + 3, 15, GLASS)
        k.fill(c, x, y + 4, 15, x, y + 5, 15, WHITE)
        k.fill(c, x, y, 18, x, y + 5, 18, WHITE)
        for z in range(z1 + 1, z2):  # forro técnico das salas de apoio
            if z > 18:
                k.put(c, x, y + 4, z, QUARTZ)
    for x in (12, 20):  # biombos da linha, com passagem
        for z in range(z1 + 1, 15):
            if z not in (12, 13):
                k.put(c, x, y, z, RSTONE)
                k.fill(c, x, y + 1, z, x, y + 3, z, GLASS)
            k.fill(c, x, y + 4, z, x, y + 5, z, WHITE)
        k.fill(c, x, y, 19, x, y + 3, 22, WHITE)
    for x in (8, 24):
        k.fill(c, x, y, 15, x, y + 2, 15, AIR)
        k.door(c, x, y, 15, "mcwdoors:metal_windowed_door", "north")
        k.put(c, x, y + 2, 15, TEALP)
    for x in (8, 16, 24):
        k.door(c, x, y, 18, "mcwdoors:metal_windowed_door", "south")
        k.put(c, x, y + 2, 18, TEALP)
    # Entradas e ligação com a rotunda
    for z in (16, 17):
        for x in (x1, x2, x2 + 1):
            k.fill(c, x, y, z, x, y + 2, z, AIR)
            k.put(c, x, g, z, GTILES)
        k.door(c, x1, y, z, "mcwdoors:metal_windowed_door", "east", "right" if z == 17 else "left")
    for x in range(x2, x2 + 3):
        k.fill(c, x, y, 14, x, y + 3, 14, WHITE, keep=True)
        k.fill(c, x, y, 15, x, y + 2, 15, AIR)
        k.put(c, x, g, 15, GTILES)
        for z in (16, 17):
            k.fill(c, x, y, z, x, y + 2, z, AIR)
            k.put(c, x, g, z, GTILES)
            k.put(c, x, y + 3, z, WHITE)
    k.fill(c, x2, y, 15, x2, y + 3, 15, WHITE)
    # Linha de processo encostada na parede norte
    names = GENE_LINE[:7]
    for x, n in zip((6, 10, 14, 18, 22, 25, 28), names):
        station(c, x, y, 9, n, rng)
    for x in range(5, 29):
        if k.is_air(c, x, y, 9) and x not in (12, 20):
            k.put(c, x, y, 9, QUARTZ)
            top = {7: "minecraft:cauldron", 9: S("minecraft:barrel", facing="up", open=False), 13: S("refurbished_furniture:computer", facing="south", powered=False),
                   16: S("cluttered:assorted_glass_jars", facing="south", waterlogged=False), 19: "supplementaries:jar", 21: "minecraft:brewing_stand",
                   24: "supplementaries:jar", 27: S("cluttered:assorted_glass_jars", facing="south", waterlogged=False)}.get(x)
            if top:
                k.put(c, x, y + (0 if x in (7, 9) else 1), 9, top)
    for x in range(5, 29):
        if x not in (12, 20):
            k.put(c, x, y + 4, 9, "factory_blocks:large_pipes")
    eq(c, 5, y, 10, "mekanism:basic_fluid_tank")
    for x in (15, 16, 17):
        k.put(c, x, y, 12, QUARTZ)
    eqf(c, 16, y + 1, 12, "computercraft:monitor_normal", "south")
    k.put(c, 15, y + 1, 12, "minecraft:brewing_stand")
    k.put(c, 16, y, 11, S("refurbished_furniture:jungle_chair", facing="south", tucked=False))
    for x in (7, 8, 23, 24):
        k.put(c, x, y, 12, QUARTZ)
    k.put(c, 7, y + 1, 12, S("cluttered:book_open", facing="south", waterlogged=False))
    k.put(c, 24, y + 1, 12, "supplementaries:jar")
    # Apoio: força, triagem com escritório, frio e insumos
    eqf(c, 5, y, 22, "immersiveengineering:capacitor_lv")
    eq(c, 5, y + 1, 22, "immersiveengineering:connector_lv", facing="down")
    eqf(c, 7, y, 22, "mekanism:basic_energy_cube", "north")
    eqf(c, 9, y, 22, "immersiveengineering:fluid_pump") if False else k.put(c, 9, y, 22, "factory_blocks:large_pipes")
    k.fill(c, 9, y + 1, 22, 9, y + 3, 22, "factory_blocks:small_pipes")
    k.put(c, 11, y, 22, "factory_blocks:metalbox")
    k.put(c, 11, y + 1, 22, "factory_blocks:circuit")
    furnish(Room(c, 13, 19, 19, 22, y, 4, [(16, 18)], "office", rng, "birch", "cyan"), CEIL)
    for x, b_ in ((21, "refurbished_furniture:light_fridge"), (22, "refurbished_furniture:light_freezer"), (23, "refurbished_furniture:light_freezer")):
        eqf(c, x, y, 22, b_, "north")
    for x in (25, 26, 27, 28):
        k.put(c, x, y, 22, BARREL if x % 2 else S("refurbished_furniture:birch_storage_cabinet", facing="north", hinge="left", open=False))
        k.put(c, x, y + 1, 22, BARREL if x == 27 else S("cluttered:assorted_glass_jars", facing="north", waterlogged=False))
    for x, z in ((8, 20), (24, 20)):
        k.put(c, x, y + 3, z, CEIL)
    for x in (6, 14, 18, 26):
        hang(c, x, y + 4, 16, S("minecraft:sea_lantern")) if False else k.put(c, x, y + 3, 17, S("createdeco:yellow_industrial_iron_lamp", facing="north", inverted=False, lit=True, waterlogged=False))
    for x in (6, 11, 19, 27):
        k.put(c, x, y, 17, "minecraft:potted_fern")
    for x in (13, 21):
        k.put(c, x, y, 17, st(JR + "park_bench", facing="north", part="left"))
        k.put(c, x + 1, y, 17, st(JR + "park_bench", facing="north", part="right"))
    # Incubadoras em anel, berço central aquecido e nicho do cultivador
    for i, (dx, dz, f) in enumerate(((-3, -5, "south"), (0, -5, "south"), (3, -5, "south"), (-3, 5, "north"), (0, 5, "north"), (3, 5, "north"))):
        eqf(c, cx + dx, y, cz + dz, JR + "incubator", f)
        for s in (-1, 1):
            if k.is_air(c, cx + dx + s, y, cz + dz):
                k.put(c, cx + dx + s, y, cz + dz, flat("minecraft:smooth_quartz_slab", "top"))
        k.put(c, cx + dx + 1, y + 1, cz + dz, "supplementaries:jar" if i % 2 else S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False), keep=True)
    disc(c, cx, y, cz, 2, flat("minecraft:smooth_quartz_slab"), 1.4)
    disc(c, cx, y, cz, 1, S("minecraft:hay_block", axis="y"))
    k.put(c, cx, y, cz, "minecraft:moss_block")
    for dx, dz in ((0, 0), (1, 0), (0, -1)):
        k.put(c, cx + dx, y + 1, cz + dz, S("minecraft:white_candle", candles=str(1 + abs(dx) + abs(dz)), lit=False, waterlogged=False))
    hang(c, cx, y + 5, cz, gn.HEAT_LAMP)
    for dx in (-1, 1):
        hang(c, cx + dx, y + 6, cz, gn.HEAT_LAMP)
    k.put(c, cx + 6, g, cz, YELLOW)
    marker(c, cx + 6, y, cz, "light_blue")
    marker(c, cx + 6, y + 1, cz, "light_blue")
    for dz in (-1, 1):
        k.fill(c, cx + 6, y, cz + dz, cx + 6, y + 2, cz + dz, STEEL_BLOCK)
    eq(c, cx - 2, y + 5, cz - 6, JR + "white_security_camera", facing="south")
    # Praça de entrada, emblema e jardim
    paving(c, 0, 14, x1 - 1, 19, g)
    for z in (13, 20):
        k.fill(c, 1, g, z, 1, y + 4, z, POST)
        k.fill(c, 3, g, z, 3, y + 4, z, POST)
    for x in range(0, x1 + 1):
        for z in range(12, 22):
            k.put(c, x, y + 5, z, flat(STEEL_SLAB, "bottom" if (z in (12, 13, 20, 21)) else "top"))
    k.fill(c, x1, y + 5, 12, x1, y + 5, 21, TEALP)
    gn.placard(c, x1 - 1, y + 3, 14, "west", "orange")
    gn.placard(c, x1 - 1, y + 3, 19, "west", "cyan")
    k.fill(c, 8, g, 4, 16, g + 5, 4, WHITE)
    for x in (8, 16):
        k.fill(c, x, g, 4, x, g + 8, 4, POST)
    k.fill(c, 8, y, 4, 16, y, 4, RSTONE)
    k.fill(c, 8, g + 6, 4, 16, g + 8, 4, WHITE)
    gn.emblem(c, 9, g + 2, 3, "x")
    for x in range(7, 18):
        k.put(c, x, g + 9, 4, flat(STEEL_SLAB))
    for x, z, kd in ((22, 3, "palm"), (46, 27, "palm"), (12, 28, "araucaria"), (27, 28, "palm"), (45, 4, "ginkgo")):
        k.tree(c, x, g + 1, z, kd, rng)
    for x in range(51):
        for z in range(33):
            if (x1 - 1 <= x <= x2 + 1 and z1 - 1 <= z <= z2 + 1) or math.hypot(x - cx, z - cz) < R + 1.8:
                k.protect(c, (x, g + 1, z))
    gn.flora(c, 0, 0, 50, 32, g, rng, .5, .3)
    return done(c)
