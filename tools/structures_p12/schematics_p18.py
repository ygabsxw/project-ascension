"""Fase 18: schematics de petróleo, ciência e do fim da campanha narrativa.

Tubos, bombas e tanques seguem os encaixes do Create: a bomba mecânica precisa de rotação na engrenagem
externa, e cada tanque multibloco usa os estados bottom/top/shape que o próprio bloco grava ao se juntar.
"""
from __future__ import annotations

from nbt_lib import StructureCanvas

CONCRETE = "minecraft:light_gray_concrete"
STEEL = "minecraft:gray_concrete"
SAFETY = "minecraft:yellow_concrete"
GLASS = "minecraft:glass"
LAMP = "minecraft:sea_lantern"
PIPE = "create:fluid_pipe"
GIRDER = {"bottom": "true", "top": "true", "x": "false", "z": "false"}


def _pad(sx, sy, sz, floor=CONCRETE):
    c = StructureCanvas(sx, sy, sz)
    c.fill(0, 0, 0, sx - 1, 0, sz - 1, floor)
    for x in range(sx):
        c.set(x, 0, 0, SAFETY)
        c.set(x, 0, sz - 1, SAFETY)
    for z in range(sz):
        c.set(0, 0, z, SAFETY)
        c.set(sx - 1, 0, z, SAFETY)
    return c


def _pipe(c, path, block=PIPE):
    """Tubo contínuo: cada peça abre as faces das vizinhas do caminho."""
    names = {(1, 0, 0): "east", (-1, 0, 0): "west", (0, 1, 0): "up", (0, -1, 0): "down", (0, 0, 1): "south", (0, 0, -1): "north"}
    for i, (x, y, z) in enumerate(path):
        props = dict.fromkeys(names.values(), "false")
        for j in (i - 1, i + 1):
            if 0 <= j < len(path):
                props[names[tuple(b - a for a, b in zip((x, y, z), path[j]))]] = "true"
        if len(path) > 1 and i in (0, len(path) - 1):
            # Ponta aberta em linha reta com o tubo.
            a, b = (path[1], path[0]) if i == 0 else (path[-2], path[-1])
            props[names[tuple(q - p for p, q in zip(a, b))]] = "true"
        c.set(x, y, z, block, props)


def _tank(c, x, y, z, w, h, block="create:fluid_tank"):
    for dy in range(h):
        c.fill(x, y + dy, z, x + w - 1, y + dy, z + w - 1, block,
               {"bottom": str(dy == 0).lower(), "top": str(dy == h - 1).lower(), "shape": "plain"})


def _light(c, x, z, height=4):
    c.fill(x, 1, z, x, height, z, "create:metal_girder", GIRDER)
    c.set(x, height + 1, z, LAMP)


def _office(c, x, z):
    c.hollow_box(x, 1, z, x + 5, 4, z + 5, "minecraft:white_concrete")
    c.fill(x + 1, 2, z, x + 4, 3, z, GLASS)
    c.set(x + 2, 1, z + 5, "minecraft:air")
    c.set(x + 2, 2, z + 5, "minecraft:air")
    c.set(x + 1, 1, z + 1, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})
    c.set(x + 4, 1, z + 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(x + 3, 4, z + 3, LAMP)


def _oil_well():
    """Base do poço: furo central livre até o chão, tanque coletor, bomba e sala de controle."""
    c = _pad(17, 9, 17)
    c.set(8, 0, 8, "createdieselgenerators:pumpjack_hole", {"east": "false", "west": "false", "north": "false", "south": "true"})
    _pipe(c, [(8, 0, 9), (8, 0, 10), (8, 0, 11)])
    c.set(8, 0, 12, "create:mechanical_pump", {"facing": "south"})
    c.set(9, 0, 12, "create:cogwheel", {"axis": "z"})
    c.set(8, 0, 13, PIPE, {"north": "true", "up": "true", "south": "false", "east": "false", "west": "false", "down": "false"})
    _tank(c, 7, 1, 12, 3, 4)
    # Torre de apoio da viga: o jogador monta cabeça, rolamentos, manivela e cola conforme o Ponder.
    for x in (6, 10):
        c.fill(x, 1, 5, x, 5, 5, "create:metal_girder", GIRDER)
    c.fill(6, 6, 5, 10, 6, 5, "create:industrial_iron_block")
    _office(c, 10, 10)
    for x, z in ((2, 2), (14, 2), (2, 14)):
        _light(c, x, z)
    return c


def _refinery():
    """Refinaria modular: duas torres com espaço para o Distillation Controller, forno embaixo e coleta por andar."""
    c = _pad(23, 14, 17)
    for x in (4, 12):
        for bx in range(x, x + 3):
            for bz in range(5, 8):
                c.set(bx, 1, bz, "create:blaze_burner")
        _tank(c, x, 2, 5, 3, 6)
        for level in (3, 5, 7):
            _pipe(c, [(x + 1, level, 8), (x + 1, level, 9), (x + 1, level, 10), (x + 1, level, 11)])
            c.set(x + 1, level, 12, "minecraft:cauldron")
            c.set(x + 1, level - 1, 12, STEEL)
        for lx in (x - 1, x + 3):
            c.fill(lx, 1, 8, lx, 9, 8, "create:metal_girder", GIRDER)
        c.fill(x - 1, 10, 4, x + 3, 10, 8, STEEL)
    for i, x in enumerate((3, 8, 13)):
        _tank(c, x, 1, 13, 2, 3)
    _pipe(c, [(x, 1, 2) for x in range(2, 14)])
    _office(c, 16, 9)
    for x, z in ((1, 1), (21, 1), (1, 15), (21, 15)):
        _light(c, x, z, 5)
    return c


def _tank_farm():
    """Parque de tanques com contenção: quatro tanques, manifold único e válvula por tanque."""
    c = _pad(25, 10, 25)
    for x, z in ((4, 4), (15, 4), (4, 15), (15, 15)):
        c.hollow_box(x - 2, 1, z - 2, x + 7, 1, z + 7, "minecraft:stone_bricks", None)
        for ix in range(x - 1, x + 7):
            for iz in range(z - 1, z + 7):
                if (ix, 1, iz) in c.blocks:
                    c.clear(ix, 1, iz)
        _tank(c, x + 1, 1, z + 1, 3, 6)
    # Manifold central em solo, com ligação para cada par de tanques.
    _pipe(c, [(12, 1, z) for z in range(2, 23)])
    for z in (6, 17):
        for x, facing in ((11, "west"), (13, "east")):
            c.set(x, 1, z, "create:fluid_valve", {"facing": facing, "enabled": "false", "axis_along_first": "false", "waterlogged": "false"})
        c.set(12, 1, z, PIPE, dict.fromkeys(("north", "south", "east", "west"), "true") | {"up": "false", "down": "false"})
    for x, z in ((1, 12), (23, 12)):
        _light(c, x, z, 6)
    return c


def _rail_terminal():
    """Terminal de vagões-tanque: plataforma alta, cais de carga e espaço livre para a via do jogador."""
    c = _pad(27, 10, 17)
    c.fill(1, 0, 10, 25, 0, 14, "minecraft:gravel")
    c.fill(1, 1, 5, 25, 1, 8, "minecraft:smooth_stone")
    c.fill(1, 1, 8, 25, 1, 8, SAFETY)
    for x in (4, 12, 20):
        _tank(c, x, 1, 3, 2, 5)
        _pipe(c, [(x, 6, 4), (x, 6, 5), (x, 6, 6), (x, 6, 7), (x, 6, 8), (x, 6, 9)])
        c.set(x, 6, 10, "create:portable_fluid_interface", {"facing": "south"})
        c.fill(x + 2, 2, 7, x + 2, 7, 7, "create:metal_girder", GIRDER)
    c.fill(1, 8, 4, 25, 8, 9, STEEL)
    for x in range(3, 25, 5):
        c.set(x, 7, 6, LAMP)
        c.set(x, 8, 6, STEEL)
    for x in (1, 25):
        c.fill(x, 2, 4, x, 7, 4, "create:metal_girder", GIRDER)
        c.fill(x, 2, 8, x, 7, 8, "create:metal_girder", GIRDER)
    return c


def _tanker():
    """Casco de navio-tanque: porões separados, tanques encaixados e vão de motor na popa."""
    c = StructureCanvas(13, 15, 39)
    for z in range(39):
        inset = max(0, 6 - z) if z < 6 else max(0, z - 35)
        for y in range(0, 6):
            side = min(6, inset + max(0, 2 - y))
            below = min(6, inset + max(0, 3 - y))
            x1, x2 = side, 12 - side
            if x1 > x2:
                continue
            edge = y == 0 or z in (0, 1, 2, 3, 37, 38) or inset > 0
            if 0 < y < 3 and not edge:
                c.fill(x1, y, z, min(below, 6), y, z, STEEL)
                c.fill(max(12 - below, 6), y, z, x2, y, z, STEEL)
            if edge:
                c.fill(x1, y, z, x2, y, z, STEEL)
            else:
                c.set(x1, y, z, STEEL if y < 3 else "minecraft:red_concrete")
                c.set(x2, y, z, STEEL if y < 3 else "minecraft:red_concrete")
        x1, x2 = inset, 12 - inset
        if x1 <= x2:
            c.fill(x1, 6, z, x2, 6, z, "minecraft:smooth_stone")
    for z in (8, 14, 20):
        c.fill(2, 1, z - 1, 10, 5, z - 1, STEEL)
        _tank(c, 5, 1, z, 3, 5)
        c.set(6, 6, z + 1, PIPE, {"down": "true", "up": "true", "north": "false", "south": "false", "east": "false", "west": "false"})
    c.fill(2, 1, 25, 10, 5, 25, STEEL)
    _pipe(c, [(6, 7, z) for z in range(8, 24)])
    # Ponte e casa de máquinas.
    c.hollow_box(3, 7, 27, 9, 13, 34, "minecraft:white_concrete")
    c.fill(4, 11, 27, 8, 12, 27, GLASS)
    c.fill(4, 10, 28, 8, 10, 33, "minecraft:smooth_stone")
    c.fill(6, 7, 34, 6, 8, 34, "minecraft:air")
    c.fill(5, 6, 29, 7, 6, 31, "minecraft:air")
    c.set(6, 9, 30, LAMP)
    c.set(6, 13, 30, LAMP)
    return c


def _chem_lab():
    c = _pad(15, 7, 13, "minecraft:white_concrete")
    c.hollow_box(1, 1, 1, 13, 5, 11, "minecraft:white_concrete")
    c.fill(3, 2, 1, 11, 4, 1, GLASS)
    c.fill(3, 2, 11, 5, 4, 11, GLASS)
    c.fill(7, 1, 11, 7, 2, 11, "minecraft:air")
    for x in (3, 6, 9):
        c.set(x, 1, 3, "create:basin")
        c.set(x, 1, 4, "minecraft:smooth_stone")
        c.set(x + 1, 1, 3, "minecraft:cauldron")
    _tank(c, 11, 1, 3, 2, 3)
    _pipe(c, [(11, 1, 5), (11, 1, 6), (11, 1, 7), (11, 1, 8)])
    c.set(3, 1, 9, "minecraft:lectern", {"facing": "north", "has_book": "false", "powered": "false"})
    c.set(4, 1, 9, "minecraft:brewing_stand", {"has_bottle_0": "false", "has_bottle_1": "false", "has_bottle_2": "false"})
    for x in (4, 7, 10):
        c.set(x, 5, 6, LAMP)
    return c


def _substation():
    """Pátio elétrico: barramento alto, baias numeradas e sala de proteção. O jogador escolhe os cabos."""
    c = _pad(21, 9, 15, "minecraft:gravel")
    for x in (3, 9, 15):
        for z in (3, 9):
            c.fill(x, 1, z, x, 6, z, "create:metal_girder", GIRDER)
            c.set(x, 7, z, "minecraft:lightning_rod", {"facing": "up", "powered": "false", "waterlogged": "false"})
        c.fill(x, 6, 4, x, 6, 8, "minecraft:waxed_copper_block")
        c.fill(x + 1, 0, 4, x + 3, 0, 8, "minecraft:smooth_stone")
    c.fill(3, 6, 6, 15, 6, 6, "minecraft:waxed_copper_block")
    c.hollow_box(16, 1, 9, 20, 4, 13, "minecraft:bricks")
    c.fill(16, 1, 11, 16, 2, 11, "minecraft:air")
    c.set(18, 4, 11, LAMP)
    c.fill(1, 1, 13, 14, 1, 13, "minecraft:iron_bars",
           {"east": "true", "west": "true", "north": "false", "south": "false", "waterlogged": "false"})
    return c


def _convergence():
    """Câmara da Convergência: sete nichos em volta de um núcleo vazio, para o fim da campanha narrativa."""
    c = StructureCanvas(25, 13, 25)
    centre = 12
    for x in range(25):
        for z in range(25):
            d = ((x - centre) ** 2 + (z - centre) ** 2) ** .5
            if d <= 12:
                c.set(x, 0, z, "minecraft:polished_deepslate" if int(d) % 3 else "minecraft:smooth_quartz")
                for y in range(1, 13):
                    r = (d * d + y * y) ** .5
                    if 10.8 < r <= 12.3:
                        c.set(x, y, z, "minecraft:deepslate_tiles" if y < 7 else "minecraft:tinted_glass")
    for i, (dx, dz) in enumerate(((0, -9), (7, -6), (9, 2), (4, 8), (-4, 8), (-9, 2), (-7, -6))):
        x, z = centre + dx, centre + dz
        c.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, "minecraft:polished_blackstone")
        c.set(x, 2, z, "minecraft:lectern", {"facing": "south" if dz < 0 else "north", "has_book": "false", "powered": "false"})
        c.set(x, 1, z, "minecraft:amethyst_block")
    c.fill(centre - 2, 1, centre - 2, centre + 2, 1, centre + 2, "minecraft:smooth_quartz")
    c.fill(centre - 1, 2, centre - 1, centre + 1, 2, centre + 1, "minecraft:crying_obsidian")
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        c.fill(centre + x, 2, centre + z, centre + x, 5, centre + z, "minecraft:end_rod", {"facing": "up"})
    for y in (1, 2, 3):
        for x in range(centre - 1, centre + 2):
            for z in range(22, 25):
                if (x, y, z) in c.blocks:
                    c.clear(x, y, z)
    return c


P18_SCHEMATICS = [
    ("ascension_oil_well", "Poço de Petróleo", "Base com furo, tubo coletor, bomba, tanque e sala de controle. Monte a cabeça e a viga conforme o Ponder.", "industry", _oil_well),
    ("ascension_oil_refinery", "Refinaria Modular", "Duas torres de tanque com queimadores embaixo e saídas em três alturas. Aplique o Distillation Controller à mão.", "industry", _refinery),
    ("ascension_tank_farm", "Parque de Tanques", "Quatro tanques em bacias de contenção, com um tubo central e uma válvula por tanque.", "industry", _tank_farm),
    ("ascension_fuel_rail_terminal", "Terminal de Vagões-Tanque", "Plataforma coberta com três braços de carga. Assente os trilhos sobre o lastro.", "industry", _rail_terminal),
    ("ascension_oil_tanker", "Navio-Tanque", "Casco estático com três tanques, tubo de convés e ponte. Falta instalar leme, motor e lastro.", "vehicle_shell", _tanker),
    ("ascension_chemistry_lab", "Laboratório de Química", "Bancadas com bacias, tanque e tubo de serviço para uma linha pequena.", "science", _chem_lab),
    ("ascension_power_substation", "Subestação Elétrica", "Pátio com barramento, baias livres e sala de proteção. Escolha os cabos e transformadores.", "science", _substation),
    ("ascension_convergence_chamber", "Câmara da Convergência", "Salão circular com sete púlpitos e um núcleo vazio.", "science", _convergence),
]

# Guias de montagem impressos em "Ascension - Plantas.txt" e no manifest.
P18_ASSEMBLY = {
    "ascension_oil_tanker": {
        "montagem": "Cole casco, convés e ponte com Super Glue. Instale leme na popa, âncora no convés e motor no vão da casa de máquinas, conforme o Ponder do High Seas.",
        "massa": "Navegue primeiro com os três tanques vazios. O peso cresce com os blocos e a carga desloca o equilíbrio.",
        "propulsao": "Vela ou Boat Engine do High Seas.",
        "controle": "Leme com acesso pela ponte e âncora ao alcance.",
        "combustivel": "Use a fonte indicada para o motor no JEI. Não ligue o motor ao tanque de carga.",
        "seguranca": "Encha um tanque com pouca água, navegue, desmonte e confira o volume antes de levar combustível. O pack não garante a carga na montagem.",
        "desmontagem": "Atraque em local raso, baixe a âncora, descarregue os tanques e só então desmonte.",
    },
    "ascension_space_starter_rocket": {
        "montagem": "As quatro pernas e o casco já saem ligados por travessas. Aplique Super Glue antes de montar o veículo.",
        "massa": "Confira a massa após encher o tanque.",
        "propulsao": "Rocket Thruster sob a bomba. O RPM da bomba regula o empuxo.",
        "controle": "Sputnik no casco. Ligue uma fonte de rotação à engrenagem ao lado da bomba.",
        "combustivel": "Combustível aceito pela tag rocketnautics:rocket_fuel, no tanque central.",
        "seguranca": "O voo deste projeto ainda não foi testado no jogo. Faça o primeiro teste sem carga e sem tripulante.",
        "desmontagem": "Pouse, pare a rotação da bomba, esvazie o tanque e desmonte.",
    },
    "ascension_space_explorer_rocket": {
        "montagem": "Pernas e boosters saem presos ao casco por duas travessas cada. Aplique Super Glue antes de montar.",
        "massa": "Os quatro boosters pesam na base. Confira o equilíbrio com o tanque cheio.",
        "propulsao": "Steel Engine central e quatro Booster Thrusters, que queimam blocos de carvão e não desligam depois de acesos.",
        "controle": "RCS nas laterais, estabilizador magnético e Sputnik. Ligue rotação à engrenagem da bomba.",
        "combustivel": "Combustível líquido no tanque central; blocos de carvão nos boosters.",
        "seguranca": "O voo deste projeto ainda não foi testado no jogo. Teste a uma distância segura e sem tripulante.",
        "desmontagem": "Espere os boosters apagarem, pare a bomba, esvazie o tanque e desmonte.",
    },
}
