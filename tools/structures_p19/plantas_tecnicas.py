"""Duas plantas técnicas do jogador: data center (AE2 e Refined Storage) e planta química (Mekanism)."""
from structures_p19.terra_util import *

STEEL, BARS = "immersiveengineering:sheetmetal_steel", "minecraft:iron_bars"
STRIP = S("simplylight:illuminant_panel", facing="down")
WHITE, DARK, LIGHT = "minecraft:white_concrete", "minecraft:gray_concrete", "minecraft:light_gray_concrete"
UCABLE, LV = "mekanism:advanced_universal_cable", "immersiveengineering:connector_lv"


SCENERY = ("sheetmetal", "scaffolding", "radiator", "casing", "illuminant_panel", "structural_glass", "dynamic_tank", "encased_fan", "accelerator", "_cable", ":cable", "_pipe", "_tube")


def declare(c):
    """Declara as máquinas já postas, sem eq(): posição e estado ficam como estão. A ficha aceita 64 unidades; entram antes os aparelhos em menor número."""
    mods, count, total = ("ae2", "refinedstorage", "computercraft", "mekanism", "immersiveengineering"), {}, 0
    for b, *_ in c.blocks.values():
        if b.split(":")[0] in mods and not any(w in b for w in SCENERY):
            count[b] = count.get(b, 0) + 1
    for b in sorted(count, key=lambda b: (count[b], b)):
        if total + count[b] <= 64:
            c.equipment.add(b)
            total += count[b]


def run(c, pts, block):
    """Linha contínua de cabo ou tubo sem propriedade de ligação: o próprio bloco se conecta ao vizinho."""
    for a, b in zip(pts, pts[1:]):
        line(c, a, b, st(block))


# ---------------------------------------------------------------- 1. data center

@plan("p19_plan_data_center", title="Data center Duas Naves", category="tecnologia", function="Armazenamento em rede AE2 e Refined Storage com energia, refrigeração e operação", era=6, organization="Nexus Technologies",
      validation="visual",
      floors=[("Cabos sob o piso elevado", 0, 2, 1), ("Naves, energia e operação", 2, 7, 5), ("Galeria da operação e vigas", 8, 12, 9), ("Abóbadas e torres de exaustão", 13, 22, 15)],
      manual=["Insumos principais: concreto, chapa de aço, vidro, cabo universal avançado, cubos de energia, controladores, drives, células de energia e unidades de crafting. Lista exata na mesa do Schematicannon.",
              "Orientação: frente ao sul, tambor de operação no centro. Nave AE2 a oeste, nave Refined Storage a leste. Deixe 4 blocos livres ao norte para as torres.",
              "Energia: a entrada é o conector LV em (4,4,30). O cabo de y=4 alimenta por cima quatro cubos, que têm a saída virada para baixo. O tronco sob o piso (y=1) sobe no aceitador AE2 em (14,3,10) e no controlador RS em (42,3,11). Confira no cubo: saída embaixo, entrada em cima.",
              "AE2: coluna de controlador em (14,3 a 5,11), com três fileiras de até seis aparelhos por lado, abaixo do limite de oito canais por face. A ponte de células de energia no teto leva a rede à CPU de crafting e aos seis pattern providers: sete canais previstos.",
              "Terminais AE2 são peças de cabo e não acompanham a planta. Ponha cabo fluix e terminal na face norte da célula (14,4,16).",
              "Refined Storage: cabo contínuo atrás dos drives (z=10), por cima do corredor (y=6) e atrás dos grids (z=17).",
              "Partida: ligue a energia, espere os cubos encherem, confira os dois controladores e só então ponha discos e células nos drives, que vêm vazios.",
              "Os capacitores HV da sala de energia são reserva e não estão ligados.", "Operação: computadores avançados e monitores estão encostados, sem programa. Se o painel não virar uma tela só, quebre e recoloque os monitores.",
              "Expansão: a baia leste tem trilhas no piso e duas esperas de cabo em (42,2,30) e (47,2,30).",
              "Limitações: a refrigeração é cena e não altera o jogo. Consumo, canais e a passagem de rede pelas células de energia não foram medidos; se a ponte não passar canal, troque-a por cabo denso."],
      compatibility="Applied Energistics 2 + Refined Storage + Mekanism + CC:Tweaked + Immersive Engineering · operação pendente")
def data_center():
    c = canvas(57, 23, 43)
    TILE, GLASS, CYAN, F = "minecraft:polished_diorite", "minecraft:light_blue_stained_glass", "minecraft:cyan_concrete", 2
    ox, oz = 28, 30                                      # centre of the operations drum
    halls = ((3, 6, 25, 20), (31, 6, 53, 20))
    inside = set()

    def zone(x1, z1, x2, z2):
        inside.update((x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1))
    for h in halls:
        zone(*h)
    zone(3, 20, 53, 25), zone(26, 6, 30, 20), zone(4, 25, 16, 36), zone(40, 25, 52, 36)
    inside.update((x, z) for x in range(57) for z in range(43) if math.hypot(x - ox, z - oz) <= 10.4)
    for x, z in inside:                                  # slab, plenum on pedestals, raised tiles
        k.put(c, x, 0, z, LIGHT), k.put(c, x, 1, z, STEEL if x % 4 == 0 and z % 4 == 0 else AIR), k.put(c, x, F, z, TILE)
        for y in range(3, 13):
            k.put(c, x, y, z, AIR)
    rim = {p for p in inside if any((p[0] + a, p[1] + b) not in inside for a in (-1, 0, 1) for b in (-1, 0, 1))}
    for x, z in rim:
        drum = math.hypot(x - ox, z - oz) > 8.6 and z > 25
        for y in range(1, 9):
            k.put(c, x, y, z, DARK if y < 3 else WHITE)
        if drum:                                         # double height glass between fins
            fin = round(math.degrees(math.atan2(z - oz, x - ox))) % 30 < 7
            for y in range(3, 13):
                k.put(c, x, y, z, STEEL if fin or y == 7 else GLASS if y < 12 else CYAN)
        elif z in (6,):
            for y in (5, 6):
                k.put(c, x, y, z, WHITE if x % 6 in (0, 1, 2) else "minecraft:tinted_glass")
        elif x in (3, 53) and z < 20 or z == 36 or x in (4, 52) and z > 25:
            for y in (4, 5, 6):
                k.put(c, x, y, z, GLASS if (x + z) % 4 in (1, 2) else WHITE)
    # walls between rooms
    for x in (25, 31):
        k.fill(c, x, 3, 7, x, 8, 19, WHITE), k.fill(c, x, 4, 9, x, 6, 17, "minecraft:tinted_glass")
    for x1, x2 in ((4, 24), (32, 52)):
        k.fill(c, x1, 3, 20, x2, 8, 20, WHITE), k.fill(c, x1 + 2, 4, 20, x2 - 2, 6, 20, "minecraft:tinted_glass")
        for x in range(x1 + 2, x2 - 1, 5):
            k.fill(c, x, 4, 20, x, 6, 20, STEEL)
    k.fill(c, 5, 3, 25, 15, 8, 25, WHITE), k.fill(c, 41, 3, 25, 51, 8, 25, WHITE), k.fill(c, 43, 3, 25, 49, 6, 25, AIR), k.fill(c, 42, 7, 25, 50, 7, 25, "minecraft:yellow_concrete")
    k.fill(c, 26, 3, 20, 30, 8, 20, WHITE)
    for x in (14, 42):
        k.fill(c, x - 1, 3, 20, x + 2, 6, 20, STEEL)
        for dx in (0, 1):
            opening(c, x + dx, 3, 20, "minecraft:iron_door", "north", "left" if dx == 0 else "right")
        for z, f in ((21, "south"), (19, "north")):
            k.put(c, x - 1, 4, z, S("minecraft:stone_button", face="wall", facing=f, powered=False)), k.put(c, x + 2, 4, z, S("minecraft:stone_button", face="wall", facing=f, powered=False))
    opening(c, 10, 3, 25, "minecraft:birch_door", "north"), opening(c, 28, 3, 20, "minecraft:birch_door", "north")
    # flat roofs of the link, power and bay; each one pitched to the outside
    for x, z in inside:
        if math.hypot(x - ox, z - oz) <= 10.4 or z < 20:
            continue
        k.put(c, x, 8, z, LIGHT)
        if z > 24:
            t = (abs(x - 28) - 12) // 3
            k.fill(c, x, 9, z, x, 8 + t, z, WHITE if (x, z) in rim or t > 2 else STEEL) if t > 0 else None
            k.put(c, x, 9 + t, z, k.slab("minecraft:polished_deepslate_slab"))
        else:
            k.put(c, x, 9, z, k.slab("minecraft:polished_deepslate_slab"))
    for x in range(26, 31):
        for z in range(6, 21):
            k.put(c, x, 8, z, LIGHT)
    # barrel vaults with cyan ribs, glass crown
    for x1, z1, x2, z2 in halls:
        vault(c, x1, z1, x2, z2, 9, "x", WHITE, 6, CYAN, 6, ends=GLASS)
        for x in range(x1, x2 + 1):
            for z in (z1, z2):
                k.put(c, x, 8, z, STEEL)
            for z in (12, 13, 14):
                if (x - x1) % 6 and x1 < x < x2:
                    for y in (14, 15):
                        if k.get(c, x, y, z) == WHITE:
                            k.put(c, x, y, z, GLASS)
        for x in range(x1 + 3, x2, 6):
            k.fill(c, x, 9, z1 + 1, x, 9, z2 - 1, STEEL), k.put(c, x, 8, 9, STRIP), k.put(c, x, 8, 13, STRIP), k.put(c, x, 8, 18, STRIP)
    # --- AE2 hall: every block of a run touches the next one
    FACE = dict(facing="south", spin=0)
    drive = st("ae2:drive", **FACE)
    for y in (3, 4, 5):
        k.put(c, 14, y, 11, st("ae2:controller", state="offline", type="block"))
        for x in list(range(8, 14)) + list(range(15, 21)):
            k.put(c, x, y, 11, drive)
    k.put(c, 8, 3, 11, st("ae2:io_port", powered=False, **FACE)), k.put(c, 20, 3, 11, st("ae2:chest", lights_on=False, **FACE))
    k.put(c, 14, 3, 10, "ae2:energy_acceptor")
    CELL = st("ae2:energy_cell", fullness=0)
    for y in (4, 5):
        k.put(c, 14, y, 10, st("ae2:dense_energy_cell", fullness=0))
    for z in range(11, 17):
        k.put(c, 14, 6, z, CELL)
    k.fill(c, 14, 3, 16, 14, 5, 16, CELL)
    for x in (7, 21):                                    # rack ends and plinth trims
        k.fill(c, x, 3, 10, x, 6, 11, DARK)
    k.fill(c, 8, 6, 11, 13, 6, 11, DARK), k.fill(c, 15, 6, 11, 20, 6, 11, DARK)
    for x in (8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20):
        k.put(c, x, 3, 10, BARS), k.put(c, x, 5, 10, BARS), k.put(c, x, 4, 10, BARS)
    for x in range(11, 14):                              # crafting CPU 3 x 3 x 2
        for y in (3, 4, 5):
            for z in (16, 17):
                b = "ae2:16k_crafting_storage" if z == 17 and y < 5 else "ae2:crafting_accelerator" if z == 17 or x == 11 else "ae2:crafting_unit"
                k.put(c, x, y, z, st(b, formed=False, powered=False))
    k.put(c, 12, 4, 16, st("ae2:crafting_monitor", facing="north", spin=0, formed=False, powered=False))
    for x in range(15, 21):                              # providers and assemblers in a checkerboard
        for y in (3, 4):
            k.put(c, x, y, 16, st("ae2:pattern_provider", push_direction="all") if (x + y) % 2 else st("ae2:molecular_assembler", powered=False))
        k.put(c, x, 5, 16, k.slab("minecraft:polished_deepslate_slab"))
    k.fill(c, 6, 3, 16, 9, 3, 16, STEEL), k.put(c, 6, 4, 16, st("ae2:cell_workbench", facing="up", spin=0)), k.put(c, 8, 4, 16, st("ae2:charger", facing="north", spin=0))
    k.put(c, 22, 3, 16, st("ae2:inscriber", facing="north", spin=0, waterlogged=False)), k.put(c, 23, 3, 16, st("ae2:inscriber", facing="north", spin=0, waterlogged=False))
    # --- Refined Storage hall
    RC = st("refinedstorage:cable", waterlogged=False)
    k.put(c, 42, 3, 11, st("refinedstorage:controller", energy_type="off"))
    for x in list(range(36, 42)) + list(range(43, 49)):
        for y in (3, 4, 5):
            k.put(c, x, y, 11, st("refinedstorage:disk_drive", direction="south"))
    k.put(c, 42, 4, 11, RC), k.put(c, 42, 5, 11, RC)
    for y in (3, 4, 5):
        run(c, [(36, y, 10), (48, y, 10)], "refinedstorage:cable")
    k.fill(c, 42, 3, 10, 42, 6, 10, RC), run(c, [(42, 6, 10), (42, 6, 17)], "refinedstorage:cable"), k.fill(c, 42, 3, 17, 42, 6, 17, RC)
    for y in (3, 4):
        run(c, [(36, y, 17), (48, y, 17)], "refinedstorage:cable")
    k.fill(c, 35, 3, 10, 35, 6, 11, DARK), k.fill(c, 49, 3, 10, 49, 6, 11, DARK), k.fill(c, 36, 6, 11, 41, 6, 11, DARK), k.fill(c, 43, 6, 11, 48, 6, 11, DARK)
    for x, b in ((38, "grid"), (39, "crafting_grid"), (40, "pattern_grid"), (44, "autocrafter_manager"), (45, "autocrafting_monitor"), (46, "grid")):
        k.put(c, x, 4, 16, st("refinedstorage:" + b, active=False, direction="north")), k.put(c, x, 3, 16, "refinedstorage:machine_casing"), k.put(c, x, 5, 16, k.slab("minecraft:polished_deepslate_slab"))
    for x in (36, 37, 47, 48):
        for y in (3, 4):
            k.put(c, x, y, 16, st("refinedstorage:autocrafter", active=False, direction="north"))
    for x in (41, 42, 43):
        k.put(c, x, 3, 16, "refinedstorage:64k_storage_block"), k.put(c, x, 4, 16, "refinedstorage:16k_storage_block" if x != 42 else RC)
    k.put(c, 42, 5, 16, RC)
    # --- power room: LV inlet, cubes discharging into the underfloor trunk
    run(c, [(5, 4, 30), (14, 4, 30)], UCABLE)
    k.put(c, 4, 4, 30, st(LV, facing="east"))
    for x in (8, 10, 12, 14):
        k.put(c, x, 3, 30, st("mekanism:advanced_energy_cube", facing="down", fluid_logged="empty")), k.put(c, x, F, 30, st(UCABLE))
        k.put(c, x - 1, 3, 30, STEEL)
    run(c, [(8, 1, 30), (14, 1, 30), (14, 1, 10)], UCABLE), k.put(c, 14, 2, 10, st(UCABLE)), run(c, [(14, 1, 22), (42, 1, 22), (42, 1, 11)], UCABLE), k.put(c, 42, 2, 11, st(UCABLE))
    for x, z in ((14, 24), (14, 27), (20, 22), (24, 22), (32, 22), (36, 22), (42, 14), (14, 14), (14, 18)):
        k.put(c, x, F, z, "minecraft:glass")             # inspection tiles above the trunk
    run(c, [(42, 1, 22), (42, 1, 30), (47, 1, 30)], UCABLE)
    for x in (42, 47):
        k.put(c, x, F, 30, st(UCABLE))
    for z in (33, 34):                                   # battery cabinets and breaker desk
        for x in range(6, 15, 2):
            k.fill(c, x, 3, z, x, 4, z, "immersiveengineering:capacitor_hv")
    k.fill(c, 6, 3, 26, 8, 3, 26, STEEL), k.put(c, 7, 4, 26, st("computercraft:computer_normal", facing="south", state="off")), k.put(c, 12, 3, 27, BARS), k.fill(c, 6, 3, 28, 12, 3, 28, BARS), k.fill(c, 14, 3, 28, 15, 3, 28, BARS)
    for x, z in ((8, 28), (13, 33), (10, 32)):
        k.put(c, x, 7, z, STRIP)
    k.fill(c, 5, 3, 32, 15, 3, 32, AIR)
    # --- operations drum: tiered desks, video wall, gallery ring
    for x in range(ox - 9, ox + 10):
        for z in range(oz - 9, oz + 10):
            d = math.hypot(x - ox, z - oz)
            if d <= 8.7:
                k.put(c, x, F, z, "minecraft:gray_concrete" if 5.5 < d < 6.6 else TILE)
                if z > oz - 6 and d > 6.3:               # gallery, open to the wall
                    k.put(c, x, 7, z, STEEL)
                    if d <= 7.3:
                        k.put(c, x, 8, z, BARS)
    k.fill(c, 19, 3, 24, 37, 11, 24, WHITE), k.fill(c, 19, 3, 25, 20, 6, 25, AIR), k.fill(c, 24, 4, 24, 32, 9, 24, DARK)
    for x in range(24, 33):                              # nine by four monitors, computers touching below
        for y in range(5, 9):
            k.put(c, x, y, 25, st("computercraft:monitor_advanced", facing="south", orientation="north", state="none"))
    for x in (25, 28, 31):
        k.put(c, x, 4, 25, st("computercraft:computer_advanced", facing="south", state="off")), k.put(c, x, 3, 25, STEEL)
    for x in (24, 26, 27, 29, 30, 32):
        k.fill(c, x, 3, 25, x, 4, 25, DARK)
    k.put(c, 26, 4, 25, st("computercraft:speaker", facing="south")), k.put(c, 30, 4, 25, st("computercraft:redstone_relay", facing="south"))
    for x in (21, 22, 34, 35):                           # doors from the link into the drum
        k.fill(c, x, 3, 24, x, 5, 24, AIR)
    for x in (23, 33):
        k.fill(c, x, 3, 25, x, 9, 25, STEEL)
    for z, xs in ((29, (24, 25, 27, 28, 29, 31, 32)), (32, (23, 24, 26, 27, 29, 30, 32, 33))):
        for i, x in enumerate(xs):
            k.put(c, x, 3, z, k.slab("minecraft:smooth_quartz_slab", "top"))
            if i % 2 == 0:
                k.put(c, x, 4, z, st("computercraft:computer_advanced", facing="south", state="off")), k.put(c, x, 3, z + 1, k.stair("minecraft:birch_stairs", "south"))
    k.put(c, 28, 4, 29, st("computercraft:wireless_modem_advanced", facing="down", on=False)), k.put(c, 27, 4, 32, st("computercraft:printer", facing="south", top=False, bottom=False))
    k.fill(c, 27, 3, 39, 29, 5, 41, AIR), k.fill(c, 26, 3, 40, 30, 6, 40, CYAN)                # porch
    for x in (27, 29):
        opening(c, x, 3, 40, "minecraft:birch_door", "north", "left" if x == 27 else "right")
    k.fill(c, 28, 3, 40, 28, 5, 40, GLASS), k.fill(c, 25, 7, 39, 31, 7, 42, CYAN), k.fill(c, 26, 0, 41, 30, 0, 42, LIGHT), k.fill(c, 26, 1, 41, 30, 2, 41, LIGHT), k.fill(c, 26, 1, 42, 30, 1, 42, k.stair("minecraft:stone_brick_stairs", "north")), k.fill(c, 27, 6, 38, 29, 6, 39, AIR)
    flight(c, 21, 3, 31, "south", 5, "minecraft:polished_andesite_stairs", 1, None, STEEL)
    for y, r, b in ((13, 11.6, WHITE), (14, 9, LIGHT), (15, 5, GLASS)):          # disc roof, wide eave
        disc(c, ox, y, oz, r, b)
    disc(c, ox, 13, oz, 11.6, CYAN, 11), disc(c, ox, 13, oz, 4, AIR), disc(c, ox, 14, oz, 4, AIR), disc(c, ox, 15, oz, 5, STEEL, 4.4)
    for dx, dz in ((-5, 0), (5, 0), (0, 5)):
        k.put(c, ox + dx, 12, oz + dz, STRIP)
    # --- cooling spine: cold corridor, plate exchangers, three pairs of stacks
    for z in (8, 11, 14):
        for x in (27, 29):
            k.fill(c, x, 3, z, x, 5, z + 1, "immersiveengineering:radiator")
        for x in (26, 30):
            cylinder(c, x, 9, 19, z, 1.3, WHITE if z != 11 else LIGHT, AIR), disc(c, x, 20, z, 1.3, CYAN), k.put(c, x, 19, z, st("create:encased_fan", facing="up")), k.put(c, x, 20, z, BARS), k.put(c, x, 9, z, STEEL)
    k.fill(c, 28, 7, 7, 28, 7, 19, st("mekanism:basic_mechanical_pipe"))
    k.put(c, 28, 3, 7, st("mekanism:electric_pump", active=False, facing="south", fluid_logged="empty")), k.fill(c, 28, 4, 7, 28, 6, 7, st("mekanism:basic_mechanical_pipe"))
    k.put(c, 27, 6, 18, STRIP), k.fill(c, 27, 7, 18, 27, 7, 18, STEEL), k.put(c, 26, 3, 18, st("mekanism:basic_fluid_tank", active=False, fluid_logged="empty")), k.fill(c, 26, 4, 18, 26, 7, 18, st("mekanism:basic_mechanical_pipe")), k.fill(c, 26, 7, 18, 28, 7, 18, st("mekanism:basic_mechanical_pipe")), k.put(c, 27, 6, 18, AIR)
    for z in (9, 16):
        k.put(c, 29, 7, z, STRIP)
    # --- expansion bay: rails on the floor, one bare rack, wide opening
    for z in (28, 32):
        k.fill(c, 42, F, z, 50, F, z, "minecraft:yellow_concrete")
    for x in (44, 50):
        k.fill(c, x, 3, 30, x, 6, 30, STEEL)
    k.fill(c, 45, 6, 30, 49, 6, 30, STEEL), k.fill(c, 50, 3, 34, 51, 4, 34, S("minecraft:barrel", facing="up", open=False)), k.put(c, 45, 7, 33, STRIP), k.put(c, 45, 7, 27, STRIP)
    k.fill(c, 5, 7, 22, 51, 7, 22, STEEL)
    for x in range(8, 52, 8):
        k.put(c, x, 6, 22, STRIP)
    declare(c)
    return c


# ---------------------------------------------------------------- 2. chemical plant

TUBE, WPIPE = "mekanism:advanced_pressurized_tube", "mekanism:advanced_mechanical_pipe"


@plan("p19_fab_chemical_plant", title="Planta química Coluna Leste", category="indústria", function="Ácido sulfúrico: de água e enxofre ao tanque e à doca", era=6, organization="Ascension Industries",
      validation="visual",
      floors=[("Processo, bacia e doca", 0, 5, 3), ("Sala de controle, pórtico de tubos e plataformas", 6, 12, 8), ("Colunas e silo", 13, 28, 16)],
      manual=["Insumos principais: concreto, chapa de aço e de cobre, tanque dinâmico, tubos pressurizados, canos e cabo universal avançados e as máquinas Mekanism citadas abaixo. Lista exata na mesa do Schematicannon.",
              "Orientação: processo de oeste para leste, com água ao norte e doca ao sul. Deixe 6 blocos livres ao sul para o caminhão.",
              "Processo: o separador eletrolítico (12,2,14) tira oxigênio e hidrogênio da água. O oxidador (24,2,14) queima enxofre. O infusor (18,2,14) junta os dois em trióxido. O condensador rotativo (38,2,14) faz vapor de água e o infusor (32,2,14) fecha o ácido sulfúrico.",
              "Insumos do processo: água na bacia noroeste, que vem vazia, e enxofre no barril sob o silo, em (24,4,14).",
              "Tubos: cada gás tem linha própria e nenhuma encosta na outra. O ácido sobe em (32,2,20), corre no pórtico em y=8, salta as linhas coloridas em y=9 e entra pelo topo dos dois tanques dinâmicos. O hidrogênio segue a oeste até o tanque em (5,2,14).",
              "Energia: ligue o fio no conector LV em (46,3,14). Os dois cubos descarregam para baixo, no cabo de y=1 que passa sob todas as máquinas. A bomba recebe o ramal de x=9 pelas costas, a leste: não gire o bloco.",
              "O jogador configura: lados de entrada e saída de cada máquina, ejeção automática, modo do condensador (líquido para gás), modo das válvulas dos tanques (entrada no topo, saída a leste) e a saída da bomba.",
              "Partida: encha a bacia, ligue a bomba, depois separador e condensador. Só ponha enxofre quando houver oxigênio. Confira o primeiro infusor antes de abrir o segundo.",
              "Segurança: esvazie ou use o hidrogênio, porque o tanque cheio para o separador. A bacia de contenção é só concreto.",
              "Limitações: colunas, tocha, silo e as linhas coloridas do pórtico são casca, sem função. Vazão, consumo e proporção dos gases não foram medidos."],
      compatibility="Mekanism + Immersive Engineering + CC:Tweaked · operação pendente")
def chemical_plant():
    c = canvas(57, 30, 49)
    M = dict(active=False, fluid_logged="empty")
    YEL, ORA, CU, GRATE = "minecraft:yellow_concrete", "minecraft:orange_concrete", "immersiveengineering:sheetmetal_copper", "immersiveengineering:steel_scaffolding_grate_top"
    ALU = "immersiveengineering:sheetmetal_aluminum"
    # Yard: one slab with cut corners, drains and lanes.
    for x in range(1, 56):
        for z in range(2, 48):
            if x + z < 9 or (55 - x) + (z - 2) < 14 or x + (47 - z) < 6 or z > 41 and x < 20 or z < 6 and x > 32:
                continue
            k.put(c, x, 0, z, DARK if 42 <= z else LIGHT if (x % 9 and z % 9) else "minecraft:smooth_stone")
    k.fill(c, 24, 0, 44, 54, 0, 44, YEL)
    # --- process line on one plinth, power cable inside it
    k.fill(c, 11, 1, 13, 44, 1, 15, LIGHT), run(c, [(9, 1, 14), (43, 1, 14)], UCABLE)
    for x in range(11, 45):
        for z in (13, 15):
            if x % 6 == 5:
                k.put(c, x, 1, z, YEL)
    mach = lambda x, z, b, f="south": k.put(c, x, 2, z, st("mekanism:" + b, facing=f, **M))
    mach(12, 14, "electrolytic_separator"), mach(18, 14, "chemical_infuser"), mach(24, 14, "chemical_oxidizer"), mach(32, 14, "chemical_infuser"), mach(38, 14, "rotary_condensentrator")
    run(c, [(13, 2, 14), (17, 2, 14)], TUBE), run(c, [(19, 2, 14), (23, 2, 14)], TUBE)                       # oxygen, sulfur dioxide
    run(c, [(18, 2, 15), (18, 2, 17), (30, 2, 17), (30, 2, 14), (31, 2, 14)], TUBE)                          # trioxide
    run(c, [(33, 2, 14), (37, 2, 14)], TUBE)                                                                 # water vapour
    run(c, [(11, 2, 14), (6, 2, 14)], TUBE), k.put(c, 5, 2, 14, st("mekanism:advanced_chemical_tank", facing="south", fluid_logged="empty")), k.put(c, 5, 1, 14, LIGHT)
    run(c, [(32, 2, 15), (32, 2, 20), (32, 8, 20), (45, 8, 20), (45, 9, 20), (45, 9, 26), (45, 8, 26), (45, 8, 37)], TUBE)                          # acid
    for x, z in ((21, 17), (26, 17)):
        k.put(c, x, 1, z, STEEL)
    for z in (17, 19):
        k.put(c, 32, 1, z, STEEL)
    k.fill(c, 7, 1, 14, 8, 1, 14, STEEL)
    # canopy ribs over the machines, open on every side
    for x in (10, 16, 28, 35, 40):
        k.fill(c, x, 1, 11, x, 6, 11, STEEL), k.fill(c, x, 7, 10, x, 7, 14, STEEL)
    for x in list(range(9, 21)) + list(range(28, 42)):
        for z, y, h in ((10, 8, "bottom"), (11, 7, "top"), (12, 7, "top"), (13, 8, "bottom"), (14, 8, "bottom"), (15, 8, "top"), (16, 8, "top")):
            k.put(c, x, y, z, k.slab("minecraft:smooth_quartz_slab", h))
    for x in (12, 18, 32, 38):
        k.put(c, x, 6, 13, STEEL), k.put(c, x, 7, 13, STEEL), k.put(c, x, 5, 13, STRIP)
    # --- water: basin, pump, header along the north, buffer tanks
    k.fill(c, 3, 0, 5, 9, 2, 10, LIGHT), k.fill(c, 4, 1, 6, 8, 2, 9, "minecraft:cyan_terracotta"), k.fill(c, 4, 1, 6, 8, 2, 9, AIR), k.fill(c, 4, 0, 6, 8, 0, 9, "minecraft:prismarine_bricks")
    k.fill(c, 6, 3, 5, 6, 3, 10, GRATE), k.put(c, 6, 3, 8, st("mekanism:electric_pump", facing="west", **M))
    run(c, [(6, 4, 8), (11, 4, 8), (11, 2, 8), (38, 2, 8)], WPIPE)
    run(c, [(12, 2, 8), (12, 2, 13)], WPIPE), run(c, [(38, 2, 8), (38, 2, 13)], WPIPE)
    run(c, [(9, 1, 14), (9, 1, 11), (9, 3, 11), (7, 3, 11), (7, 3, 8)], UCABLE)
    k.put(c, 6, 3, 9, GRATE)
    for x in (18, 21, 24, 27):
        k.put(c, x, 1, 7, STEEL), k.put(c, x, 2, 7, st("mekanism:advanced_fluid_tank", active=False, fluid_logged="empty")), k.put(c, x, 1, 8, STEEL)
    for x in (13, 16, 31, 34, 37):
        k.put(c, x, 1, 8, STEEL)
    # --- sulfur silo feeds the oxidiser through a hopper
    k.put(c, 24, 3, 14, S("minecraft:hopper", facing="down", enabled=True)), k.put(c, 24, 4, 14, S("minecraft:barrel", facing="south", open=False))
    for x in (21, 27):
        for z in (10, 18):
            leg(c, x, z)
    disc(c, 24, 8, 14, 1.4, STEEL), disc(c, 24, 9, 14, 2.4, STEEL), k.fill(c, 24, 5, 14, 24, 8, 14, BARS)
    cylinder(c, 24, 10, 18, 14, 3.1, YEL, AIR, STEEL, 4)
    for i, r in enumerate((3.3, 2.2, 1.1)):
        disc(c, 24, 19 + i, 14, r, STEEL)
    k.fill(c, 21, 9, 10, 27, 9, 10, STEEL), k.fill(c, 21, 9, 18, 27, 9, 18, STEEL), k.fill(c, 21, 9, 10, 21, 9, 18, STEEL), k.fill(c, 27, 9, 10, 27, 9, 18, STEEL)
    # --- power: LV inlet above, cubes empty into the plinth cable
    for x in (41, 43):
        k.put(c, x, 2, 14, st("mekanism:advanced_energy_cube", facing="down", fluid_logged="empty"))
    run(c, [(41, 3, 14), (45, 3, 14)], UCABLE), k.put(c, 46, 3, 14, st(LV, facing="west"))
    k.fill(c, 45, 1, 14, 45, 2, 14, STEEL)
    for z in (11, 17):
        k.fill(c, 41, 1, z, 47, 3, z, BARS) if z == 11 else None
    for x in (48, 50):
        k.fill(c, x, 1, 12, x, 3, 13, "immersiveengineering:capacitor_hv"), k.fill(c, x, 1, 15, x, 2, 16, "immersiveengineering:radiator")
    k.fill(c, 47, 0, 11, 51, 0, 17, YEL), k.fill(c, 48, 0, 12, 50, 0, 16, LIGHT)
    # --- pipe rack: two tiers, coloured dummy lines well clear of the acid tube
    for x in range(5, 54, 6):
        for z in (19, 25):
            k.fill(c, x, 1, z, x, 12, z, STEEL)
        k.fill(c, x, 7, 19, x, 7, 25, STEEL), k.fill(c, x, 11, 19, x, 11, 25, STEEL)
    for z in (19, 25):
        for y in (7, 11):
            for x in range(5, 54):
                if k.is_air(c, x, y, z):
                    k.put(c, x, y, z, STEEL)
    for z, b, y in ((22, CU, 8), (24, "minecraft:green_concrete", 8), (20, YEL, 12), (22, ALU, 12), (24, ORA, 12)):
        k.fill(c, 4, y, z, 54, y, z, b)
    for x in range(8, 50, 6):
        k.put(c, x, 10, 23, STRIP), k.put(c, x, 11, 23, STEEL), k.fill(c, x, 11, 20, x, 11, 24, STEEL)
    # --- columns: shells on skirts with platforms every seven blocks
    for x, r, h, b in ((13, 2.4, 25, ALU), (21, 1.6, 20, CU), (30, 2.9, 16, ALU)):
        z = 31
        disc(c, x, 0, z, r + 1.4, LIGHT), cylinder(c, x, 1, h, z, r, b, AIR, STEEL, 5), dome(c, x, h + 1, z, r, 2, b, None, 8, AIR), k.fill(c, x, h + 3, z, x, h + 4, z, STEEL)
        for y in range(6, h, 7):
            disc(c, x, y, z, r + 1.8, GRATE, r + .35, keep=True), disc(c, x, y + 1, z, r + 1.8, BARS, r + 1.1, keep=True)
        lz = round(z + r + 1)
        for y in range(1, h + 1):
            k.put(c, x, y, lz, S("minecraft:ladder", facing="south", waterlogged=False))
        for y in range(6, h, 7):
            k.put(c, x + 1, y, lz, GRATE), k.put(c, x, y + 1, lz + 1, BARS)
        line(c, (x, 12 if h > 16 else 8, 24), (x, 12 if h > 16 else 8, round(z - r)), {13: ORA, 21: ORA, 30: "minecraft:green_concrete"}[x])
    line(c, (13, 25, 31), (13, 25, 34), ALU, keep=True)
    line(c, (16, 18, 31), (19, 18, 31), ORA, keep=True)
    line(c, (23, 14, 31), (27, 14, 31), CU, keep=True)
    # --- flare, slender lattice with a dead tip
    k.fill(c, 2, 0, 24, 4, 0, 26, LIGHT), k.fill(c, 3, 1, 25, 3, 26, 25, ALU), k.fill(c, 3, 27, 25, 3, 27, 25, ORA), k.put(c, 3, 28, 25, BARS)
    for y in range(1, 20):
        for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            k.put(c, 3 + dx, y, 25 + dz, STEEL if y % 6 else ORA) if (3 + dx, y, 25 + dz) not in c.blocks or k.is_air(c, 3 + dx, y, 25 + dz) else None
        if y % 6 == 0:
            k.walls(c, 2, y, 24, 4, y, 26, STEEL)
    # --- containment basin with two dynamic tanks
    k.fill(c, 40, 0, 27, 53, 0, 41, "minecraft:polished_andesite"), k.walls(c, 40, 1, 27, 53, 2, 41, LIGHT)
    for x in range(40, 54):
        for z in (27, 41):
            k.put(c, x, 2, z, YEL if x % 3 == 0 else LIGHT)
    for z1 in (29, 35):
        for x in range(43, 48):
            for y in range(1, 8):
                for z in range(z1, z1 + 5):
                    e = (x in (43, 47)) + (y in (1, 7)) + (z in (z1, z1 + 4))
                    k.put(c, x, y, z, AIR if not e else "mekanism:structural_glass" if e == 1 and y not in (1, 7) and x in (45,) else "mekanism:dynamic_tank")
        k.put(c, 45, 7, z1 + 2, "mekanism:dynamic_valve"), k.put(c, 47, 2, z1 + 2, "mekanism:dynamic_valve")
        run(c, [(48, 2, z1 + 2), (50, 2, z1 + 2)], TUBE)
        for y in range(1, 9):
            k.put(c, 42, y, z1 + 2, S("minecraft:ladder", facing="west", waterlogged=False))
    run(c, [(50, 2, 31), (50, 2, 43), (50, 7, 43), (44, 7, 43), (44, 4, 43)], TUBE)
    k.fill(c, 43, 8, 33, 47, 8, 33, GRATE), k.fill(c, 43, 8, 34, 44, 8, 34, GRATE), k.fill(c, 46, 8, 34, 47, 8, 34, GRATE), k.put(c, 45, 8, 33, st(TUBE)), k.put(c, 45, 8, 34, st(TUBE))
    for x in (39, 54):                                   # stiles over the bund
        k.fill(c, x, 1, 34, x, 1, 35, k.stair("minecraft:stone_brick_stairs", "east" if x == 39 else "west")) if (x, 0, 34) in c.blocks else None
    k.fill(c, 41, 1, 34, 41, 1, 35, k.stair("minecraft:stone_brick_stairs", "west")), k.fill(c, 40, 2, 34, 40, 2, 35, k.slab("minecraft:smooth_stone_slab"))
    # --- loading dock: platform, arm and a gull-wing canopy
    k.fill(c, 34, 1, 42, 52, 2, 43, LIGHT), k.fill(c, 34, 2, 43, 52, 2, 43, YEL), k.put(c, 44, 3, 43, st("mekanism:advanced_chemical_tank", facing="south", fluid_logged="empty")), k.put(c, 50, 2, 42, st(TUBE)), k.put(c, 50, 2, 43, st(TUBE))
    k.fill(c, 33, 1, 42, 33, 1, 43, k.stair("minecraft:stone_brick_stairs", "east")), k.fill(c, 34, 2, 42, 34, 2, 43, k.stair("minecraft:stone_brick_stairs", "east"))
    for x in (36, 42, 48):
        k.fill(c, x, 3, 42, x, 10, 42, STEEL)
        for z in range(42, 49):
            k.put(c, x, 9 + (z - 41) // 3, z, STEEL)
    for x in range(33, 54):
        for z in range(40, 49):
            t = abs(z - 42) + 1
            k.put(c, x, 10 + t // 2, z, (YEL if z in (40, 48) else "minecraft:smooth_quartz") if t % 2 else k.slab("minecraft:smooth_quartz_slab")) if not (x == 45 and z < 41) else None
    for x in (39, 45, 51):
        k.put(c, x, 10, 43, STRIP) if k.is_air(c, x, 10, 43) else None
    for x, z in ((36, 43), (38, 43), (47, 42)):
        k.put(c, x, 3, z, S("minecraft:barrel", facing="up", open=False))
    # --- control pod: octagon on a stalk, stair and bridge to the columns
    px, pz = 9, 40
    def octo(x, z):
        a, b = abs(x - px), abs(z - pz)
        return max(a, b, (a + b) * .72)
    for x in range(px - 7, px + 8):
        for z in range(pz - 7, pz + 8):
            q = octo(x, z)
            if q <= 2.5:
                k.fill(c, x, 0, z, x, 5, z, LIGHT if q > 1.5 else AIR)
            if q <= 4:
                k.put(c, x, 5, z, DARK)
            if q <= 6:
                k.put(c, x, 6, z, "minecraft:polished_diorite" if q <= 5 else DARK), k.fill(c, x, 7, z, x, 10, z, AIR), k.put(c, x, 11, z, "minecraft:smooth_quartz")
                if q > 5:
                    fin = abs(x - px) == abs(z - pz) or min(abs(x - px), abs(z - pz)) == 0
                    for y in range(7, 11):
                        k.put(c, x, y, z, STEEL if fin else DARK if y == 7 else "minecraft:light_blue_stained_glass")
            if 6 < q <= 7:
                k.put(c, x, 11, z, ORA)
            if q <= 3:
                k.put(c, x, 12, z, STEEL)
    for x in (6, 8, 10, 12):                             # desk faces the plant
        k.put(c, x, 7, 36, k.slab("minecraft:smooth_quartz_slab", "top")), k.put(c, x, 8, 36, st("computercraft:computer_advanced", facing="south", state="off")), k.put(c, x, 7, 37, k.stair("minecraft:birch_stairs", "south"))
    for x in (7, 11):
        k.put(c, x, 7, 36, k.slab("minecraft:smooth_quartz_slab", "top"))
    k.put(c, 11, 8, 36, st("computercraft:wireless_modem_advanced", facing="down", on=False))
    for x in range(7, 12):
        k.put(c, x, 7, 44, STEEL if x % 2 else "minecraft:bookshelf"), k.put(c, x, 8, 44, st("computercraft:monitor_advanced", facing="north", orientation="north", state="none")) if x % 2 else None
    k.fill(c, 7, 7, 40, 10, 7, 41, k.slab("minecraft:birch_slab", "top")), k.put(c, 8, 8, 40, "minecraft:potted_fern"), k.put(c, 13, 7, 42, S("minecraft:water_cauldron", level=2))
    k.put(c, 9, 10, 38, STRIP), k.put(c, 9, 10, 42, STRIP)
    for x in range(14, 17):                              # door and landing east, stair down to the yard
        for z in (39, 40, 41):
            k.put(c, x, 6, z, GRATE)
    opening(c, 15, 7, 40, "minecraft:birch_door", "west"), k.fill(c, 16, 6, 39, 17, 6, 41, GRATE), k.fill(c, 16, 7, 41, 17, 7, 41, BARS)
    flight(c, 23, 1, 40, "west", 6, "minecraft:polished_andesite_stairs", 1, None, None)
    for x in range(18, 24):
        for z in (39, 41):
            k.put(c, x, 24 - x + 1, z, BARS)
    k.fill(c, 18, 1, 39, 18, 5, 39, STEEL), k.fill(c, 18, 1, 41, 18, 5, 41, STEEL)
    k.fill(c, 16, 6, 35, 17, 6, 38, GRATE), k.fill(c, 13, 6, 35, 17, 6, 35, GRATE)      # catwalk to the first column
    for z in range(36, 39):
        k.put(c, 18, 6, z, STEEL), k.put(c, 18, 7, z, BARS)
    k.fill(c, 13, 7, 35, 13, 7, 35, AIR), k.fill(c, 14, 7, 34, 17, 7, 35, AIR), k.fill(c, 14, 6, 34, 17, 6, 34, GRATE)
    for x in range(18, 34):                              # bridge along the other two columns
        for z in (34, 35):
            k.put(c, x, 6, z, GRATE, keep=True), k.put(c, x, 7, z, AIR) if k.get(c, x, 7, z) == BARS else None
        k.put(c, x, 7, 36, BARS), k.put(c, x, 6, 36, STEEL)
    k.fill(c, 34, 7, 34, 34, 7, 36, BARS), k.fill(c, 34, 6, 34, 34, 6, 36, STEEL)
    for x in (26, 34):
        k.fill(c, x, 1, 36, x, 5, 36, STEEL)
    tidy(c)
    declare(c)
    return c


def leg(c, x, z):
    k.fill(c, x, 1, z, x, 9, z, STEEL)
