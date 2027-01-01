"""Acertos pontuais de acesso, aplicados ao molde pronto, depois de equipamento, placas e desgaste.

Ficam no fim de propósito: mexer nos construtores muda os sorteios seguintes e reembaralha plantas, máquinas e placas.
As quatro orbitais nasceram com o casco fechado; duas peças antigas tinham um objeto em frente à porta do baú;
em Vênus o bioma punha lava e colunas no caminho do baú de cima.
"""
from __future__ import annotations

AIR, STRIPE, LIGHT, FLOOR = "minecraft:air", "minecraft:orange_concrete", "simplylight:illuminant_block_on", "ad_astra:steel_factory_block"
SENTIDO = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}

# molde: (x, y, z da folha de baixo, sentido de quem entra, porta de ascension_portas.json, com patamar?)
ENTRADAS = {
    "asteroid_mining_rig": (8, 11, 10, "east", "mcwdoors:metal_warning_door", True),
    "deep_space_observatory": (9, 5, 19, "north", "mcwdoors:metal_windowed_door", True),
    "orbital_relay_satellite": (11, 4, 6, "south", "mcwdoors:metal_reinforced_door", True),
    "orbital_shipyard_berth": (9, 6, 12, "west", "mcwdoors:metal_windowed_door", False),  # a passarela já serve de patamar
}


def escada(face):
    return "minecraft:ladder", {"facing": face, "waterlogged": "false"}


# molde: (posição, bloco esperado, bloco novo)
TROCAS = {
    # Garagens abertas. Alcançar os rolos sem fechar o vão para o pátio.
    # A sede perde duas camadas de aterro depois deste passo. As alas não.
    "genesis_ops_hub": [
        ((16, 3, 31), AIR, "minecraft:polished_andesite"),
        *(((18, y, z), AIR, escada(face)) for z, face in ((30, "south"), (32, "north")) for y in (3, 4)),
    ],
    # Passarela suspensa com dois apoios laterais, três colunas de passagem por baixo.
    "genesis_wing_maintenance": [
        *(((10, 5, z), AIR, "jurassicreborn:corrugated_steel") for z in range(13, 18)),
        *(((10, y, z), AIR, "jurassicreborn:corrugated_steel") for z in (13, 17) for y in (3, 4)),
        *(((9, y, 13), AIR, escada("west")) for y in (3, 4, 5)),
    ],
    # Deixar livres os pés e a cabeça em frente ao baú da torre de alimentação.
    "genesis_wing_herbivore": [
        ((24, 9, 17), "minecraft:moss_carpet", AIR),
    ],
    "coastal_lighthouse_drydock_b": [((9, 12, 23), "minecraft:chain", None)],
    "city_dt_gallery": [((10, 5, 5), "refurbished_furniture:recycle_bin", AIR)],
    # O vão na escada deixava a enfermaria ao alcance apenas pela fachada.
    "city_mx_clinic_b": [
        ((6, 3, 4), AIR, ("minecraft:smooth_quartz_stairs", dict(facing="east", half="bottom", shape="straight", waterlogged="false"))),
    ],
    # Completa o patamar e recua a cama para liberar a porta dupla do posto dos tratadores.
    "genesis_aviary_dome_b": [
        ((4, 10, 22), AIR, "jurassicreborn:araucaria_planks"),
        ((5, 10, 22), AIR, "jurassicreborn:araucaria_planks"),
        ((4, 11, 19), "minecraft:white_bed", AIR),
        ((4, 11, 20), "minecraft:white_bed", AIR),
        ((4, 11, 17), AIR, ("minecraft:white_bed", dict(facing="south", occupied="false", part="foot"))),
        ((4, 11, 18), AIR, ("minecraft:white_bed", dict(facing="south", occupied="false", part="head"))),
    ],
}
# molde: trechos (de, até) do piso no caminho dos baús, em tijolo do Nether.
# No bioma infernal de Vênus, minecraft:delta troca piso por lava e ad_astra:infernal_spire_column ergue colunas dentro da base, em lugares
# sorteados. O código dos dois deixa em paz o tijolo do Nether e o ar em cima dele. Escada de mão e porta também não são ocupadas.
TRILHAS = {
    "venus_atmospheric_lab_f19a": [((26, 8, 13), (26, 8, 17)), ((26, 8, 19), (26, 8, 21)), ((26, 8, 23), (26, 8, 23)),
                                   ((25, 1, 23), (27, 1, 23)), ((25, 1, 24), (25, 1, 24)), ((27, 1, 24), (27, 1, 24)), ((41, 1, 54), (41, 1, 55))],
    "venus_atmospheric_lab_f19b": [((39, 8, 40), (41, 8, 40)), ((39, 8, 37), (39, 8, 39)), ((31, 8, 37), (38, 8, 37)), ((31, 8, 24), (31, 8, 36)),
                                   ((31, 8, 20), (31, 8, 22)), ((32, 8, 20), (33, 8, 20)), ((35, 8, 20), (38, 8, 20)),
                                   ((35, 8, 19), (38, 8, 19)), ((37, 8, 18), (37, 8, 18)),
                                   ((30, 1, 48), (30, 1, 52)), ((30, 1, 44), (30, 1, 46)), ((30, 1, 38), (30, 1, 42)), ((29, 1, 38), (29, 1, 38)), ((23, 1, 38), (27, 1, 38)),
                                   ((20, 1, 38), (21, 1, 38)), ((20, 1, 39), (20, 1, 41))],
}
# molde: degrau em tijolo do Nether no lugar de um bloco que o caminho já pisava (posição, lado alto)
DEGRAUS = {"venus_atmospheric_lab_f19a": ((41, 2, 53), None), "venus_atmospheric_lab_f19b": ((22, 2, 38), "west")}

# molde: blocos soltos em tijolo do Nether (posição, bloco de antes). Virando lava, cada um derramava no caminho de um baú: a lava cai pelo que
# derruba (luminária, planta, frasco) e anda três blocos. É o menor conjunto que mantém todos os baús com rota em percurso.py --delta.
CELULAS = {
    "mercury_solar_observatory_f19a": [((39, 7, 21), "minecraft:smooth_quartz"), ((40, 7, 38), "minecraft:smooth_quartz"), ((40, 7, 40), "minecraft:smooth_quartz")],
    "mercury_solar_observatory_f19b": [((38, 7, 18), "minecraft:smooth_quartz"), ((38, 7, 40), "minecraft:smooth_quartz"), ((52, 6, 28), "ad_astra:mercury_stone"),
                                       *(((x, 6, z), "minecraft:polished_diorite") for x, z in ((40, 24), (40, 34), *((42, z) for z in range(24, 35, 2))))],
    "venus_atmospheric_lab_f19a": [((23, 10, 15), "cluttered:assorted_glass_jars")],
    "venus_atmospheric_lab_f19b": [((25, 8, 37), "ad_astra:venus_stone_bricks"), ((31, 8, 40), "ad_astra:polished_venus_stone"), ((34, 8, 40), "ad_astra:venus_stone_bricks")],
}


def acertar(loc, c):
    if loc == "genesis_wing_herbivore":
        # Mesma placa e mesmo suporte, um bloco acima da cabeça.
        de, para = (24, 10, 17), (24, 11, 17)
        if c.blocks[de][0] != "minecraft:jungle_wall_sign" or c.blocks[para][0] != AIR:
            raise ValueError(f"{loc}: placa da torre ou vão alterado")
        c.blocks[de], c.blocks[para] = c.blocks[para], c.blocks[de]
    if loc in ENTRADAS:
        entrada(c, *ENTRADAS[loc])
    for pos, velho, novo in TROCAS.get(loc, ()):
        if c.blocks[pos][0] != velho or c.blocks[pos][2]:
            raise ValueError(f"{loc}: esperava {velho} em {pos}, há {c.blocks[pos][0]}")
        if isinstance(novo, tuple):
            c.set(*pos, *novo)
        elif novo:
            c.set(*pos, novo)
        else:
            del c.blocks[pos]
    for de, ate in TRILHAS.get(loc, ()):
        for x in range(de[0], ate[0] + 1):
            for z in range(de[2], ate[2] + 1):
                if c.blocks[x, de[1], z][2] or c.blocks.get((x, de[1] + 1, z), (AIR,))[0] != AIR:
                    raise ValueError(f"{loc}: {(x, de[1], z)} não é piso livre")
                c.set(x, de[1], z, "minecraft:nether_bricks")
    for pos, velho in CELULAS.get(loc, ()):
        if c.blocks[pos][0] != velho:
            raise ValueError(f"{loc}: esperava {velho} em {pos}, há {c.blocks[pos][0]}")
        c.set(*pos, "minecraft:nether_bricks")
    if loc in DEGRAUS:
        pos, lado = DEGRAUS[loc]
        estado = dict(c.blocks[pos][1]) if not lado else {"facing": lado, "half": "bottom", "shape": "straight", "waterlogged": "false"}
        c.set(*pos, "minecraft:nether_brick_stairs", estado)
    if loc == "venus_atmospheric_lab_f19b":  # a escada passa dois blocos do terraço: nada nasce em cima dela
        nome, estado, _ = c.blocks[42, 8, 40]
        for y in (9, 10):
            c.set(42, y, 40, nome, dict(estado))
            c.set(43, y, 40, c.blocks[43, 8, 40][0])


def entrada(c, x, y, z, sentido, porta, patamar):
    """Porta que abre na mão, moldura laranja, luz em cima e patamar 3×3 do lado de fora."""
    dx, dz = SENTIDO[sentido]
    for h, half in enumerate(("lower", "upper")):
        c.set(x, y + h, z, porta, {"facing": sentido, "half": half, "hinge": "left", "open": "false", "powered": "false"})
        for s in (-1, 1):
            c.set(x + dz * s, y + h, z + dx * s, STRIPE)
    c.set(x, y + 2, z, LIGHT)
    for fora in (1, 2, 3) if patamar else ():
        for s in (-1, 0, 1):
            c.set(x - dx * fora + dz * s, y - 1, z - dz * fora + dx * s, STRIPE if fora == 3 else FLOOR)
