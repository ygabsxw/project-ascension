"""Bairros do Overworld. A avenida escolhe o cenário e a travessa sorteia os anexos."""
from functools import partial
from random import Random

from nbt_lib import StructureCanvas
from . import urban
from .bairro import FRACO, PASSEIO, VAZIO, entrada, patamar, saida
from .kit import AIR, bench, door, fill, finish, loot, put, ring, street_lamp, tree
from .terreno import _encaixe

HOSP = "abandoned_hospital"
# Norte, sul, travessa. A ordem dos lotes segue o sentido oeste-leste.
BAIRROS = {
    HOSP: (("farmacia", "clinica"), ("ambulancias", "jardim", "campanha", "apoio"),
           ("capela", "visitas")),
}
CORES = {"farmacia": "green", "clinica": "red", "apoio": "blue", "capela": "purple"}


def via(sid, variante, transversal=False):
    prefixo = f"ascension:{sid}/"
    norte, sul, fundos = BAIRROS[sid]
    n, largura = (41, 7) if transversal else (101, 9)
    meio = largura // 2
    c = StructureCanvas(largura, 6, n) if transversal else StructureCanvas(n, 6, largura)
    rng = Random(1912 + len(sid) + n)
    for i in range(n):
        fim = n-i-1 if transversal else min(i, n-i-1)
        for j in range(largura):
            x, z = (j, i) if transversal else (i, j)
            calcada = abs(j-meio) >= meio-1
            b = PASSEIO if calcada else "minecraft:gray_concrete"
            if j == meio and i % 6 < 3:
                b = "minecraft:yellow_terracotta"
            if not transversal and abs(i-50) <= 2 and j > meio:
                b = "minecraft:gray_concrete"
            if not calcada and j % 2 and i in ((1, 2) if transversal else (44, 45, 55, 56)):
                b = "minecraft:white_concrete"
            if fim < 7 and rng.randrange(8) > fim:
                if rng.random() < .45:
                    continue
                b = rng.choice(("minecraft:gravel", "minecraft:grass_block", "minecraft:coarse_dirt"))
            put(c, x, 0, z, b)
            fill(c, x, 1, z, x, 3, z, AIR)
    if transversal:
        entrada(c, meio, 1, 0, "north", prefixo)
        for x, lado, lote in zip((0, largura-1), ("west", "east"), fundos):
            saida(c, x, 28, lado, lote, prefixo)
        street_lamp(c, 1, 0, 10, False)
    else:
        _encaixe(c, (50, 0, meio), "up", "ascension:centro", VAZIO, VAZIO)
        c.set(50, 0, meio, "minecraft:jigsaw", {"orientation": "up_north"}, c.blocks[50, 0, meio][2])
        for x, lote in zip((10, 50, 90), (norte[0], "centro_" + variante, norte[1])):
            saida(c, x, 0, "north", lote, prefixo)
        for x, lote in zip((12, 32, 50, 68, 88), (*sul[:2], "travessa", *sul[2:])):
            saida(c, x, 8, "south", lote, prefixo)
        for x in (18, 38, 62, 82):
            street_lamp(c, x, 0, 1 if x in (18, 62) else 7, False)
    c.identidade_pronta = True
    return c


def recorte(c, x1, z1, x2, z2, teto=None):
    novo = StructureCanvas(x2-x1+1, teto or c.sy, z2-z1+1)
    novo.blocks = {(x-x1, y, z-z1): v for (x, y, z), v in c.blocks.items()
                   if x1 <= x <= x2 and z1 <= z <= z2 and y < novo.sy}
    return novo


def transferir(c, de, para):
    b, p, tag = c.blocks[de]
    assert tag and "LootTable" in tag and c.blocks[para][0] == AIR
    c.blocks[para] = b, p, tag
    put(c, *de, AIR)


def hospital(v):
    if v == "a":
        c = urban.build_abandoned_hospital_a()
        # O corredor da triagem e o poço do elevador ficam no mesmo corpo.
        # O estacionamento lateral e as tendas saem para seus próprios patamares.
        c = recorte(c, 0, 0, 49, 42)
        for x in range(c.sx):
            for z in range(24, 43):
                if x < 15 or x >= 39:
                    for y in range(c.sy):
                        c.blocks.pop((x, y, z), None)
        # Duas macas fechavam as portas, dois balcões cercavam os baús.
        for x in (24, 39):
            fill(c, x, 10, 13, x+1, 10, 13, AIR)
        put(c, 16, 6, 9, AIR)
        put(c, 32, 14, 19, AIR)
        return c, 25
    c = urban.build_abandoned_hospital_b()
    # Trazer os dois suprimentos do acampamento para o saguão sob a marquise.
    transferir(c, (36, 6, 17), (18, 6, 25))
    transferir(c, (29, 6, 34), (11, 6, 25))
    fill(c, 15, 14, 9, 15, 15, 9, AIR)
    return recorte(c, 0, 0, 26, 30), 14


def pavilhao(c, nome):
    cor = "minecraft:" + CORES[nome] + "_concrete"
    fill(c, 2, 0, 2, 12, 0, 11, "minecraft:birch_planks")
    for y in range(1, 6):
        ring(c, 2, y, 2, 12, 11, "minecraft:white_terracotta" if y != 5 else cor)
    fill(c, 1, 6, 1, 13, 6, 12, "minecraft:smooth_stone")
    for x in (3, 9):
        fill(c, x, 2, 11, x+2, 4, 11, "minecraft:light_blue_stained_glass")
        fill(c, x, 2, 2, x+2, 3, 2, "minecraft:glass_pane")
    door(c, 7, 1, 11, "minecraft:birch_door", "north")
    fill(c, 5, 4, 12, 9, 4, 13, cor)
    fill(c, 6, 0, 12, 8, 0, 14, PASSEIO)
    put(c, 7, 5, 6, "minecraft:lantern")
    if nome == "capela":
        for y in (7, 8, 9):
            ring(c, 5, y, 3, 9, 7, "minecraft:bricks")
        fill(c, 5, 10, 3, 9, 10, 7, "minecraft:dark_oak_planks")
        for z in (6, 8):
            for x in (4, 9):
                bench(c, x, 1, z, "north", 3)
        fill(c, 6, 1, 3, 8, 1, 3, "minecraft:polished_diorite")
    elif nome == "apoio":
        for x in (3, 10):
            fill(c, x, 1, 4, x+1, 2, 6, "minecraft:spruce_planks")
        fill(c, 4, 1, 8, 6, 1, 8, "minecraft:oak_planks")
        loot(c, 10, 1, 8, FRACO, barrel=True)
    else:
        fill(c, 7, 5, 12, 7, 7, 12, cor)
        fill(c, 6, 6, 12, 8, 6, 12, cor)
        fill(c, 3, 1, 7, 6, 1, 7, "minecraft:polished_diorite")
        loot(c, 4, 1, 5, FRACO, barrel=True)
        if nome == "farmacia":
            for x in (3, 10):
                fill(c, x, 1, 3, x+1, 3, 3, "minecraft:bookshelf")
                fill(c, x, 1, 4, x, 1, 5, "minecraft:birch_planks")
        else:
            for z in (4, 7):
                fill(c, 9, 1, z, 11, 1, z, "minecraft:white_wool")
                put(c, 11, 2, z, "minecraft:light_blue_carpet")
            bench(c, 4, 1, 9, "north", 3)


def anexo(nome):
    c = StructureCanvas(15, 12, 15)
    rng = Random(712 + len(nome))
    fill(c, 0, 0, 0, 14, 0, 14, "minecraft:grass_block")
    if nome in CORES:
        pavilhao(c, nome)
    elif nome == "ambulancias":
        fill(c, 1, 0, 1, 13, 0, 14, "minecraft:gray_concrete")
        for x in (2, 7, 12):
            fill(c, x, 0, 2, x, 0, 11, "minecraft:white_concrete")
        urban._ambulance(c, 5, 0, 7, "south", rng)
        urban._ambulance(c, 10, 0, 6, "north", rng)
    elif nome == "campanha":
        urban._field_tent(c, 2, 3, 12, 0)
        for x in (4, 7, 10):
            urban._bag(c, x, 1, 5, "south", "gray")
        urban._iv_stand(c, 5, 1, 6)
        fill(c, 6, 0, 9, 8, 0, 14, "minecraft:gravel")
    elif nome in ("jardim", "visitas", "bosque"):
        for x in (3, 11):
            tree(c, x, 1, 4, "birch" if nome == "jardim" else "oak", rng, 6)
            bench(c, x-1, 1, 10, "south", 3)
        fill(c, 6, 0, 3, 8, 0, 14, PASSEIO)
        if nome == "visitas":
            fill(c, 1, 4, 8, 13, 4, 11, "minecraft:green_terracotta")
            for x in (2, 12):
                fill(c, x, 1, 8, x, 3, 8, "minecraft:spruce_fence")
        elif nome == "jardim":
            for x in (4, 10):
                fill(c, x, 1, 7, x, 1, 9, "minecraft:poppy")
    else:
        raise ValueError(nome)
    return finish(c)


def lote(sid, nome):
    prefixo = f"ascension:{sid}/"
    if nome in ("a", "b"):
        c, x = hospital(nome)
        return patamar(c, 5, "south", x, False, prefixo)
    c = anexo(nome)
    return patamar(c, 0, "south", c.sx//2, True, prefixo, 9)


def configurar(spec):
    sid = spec["id"]
    norte, sul, fundos = BAIRROS[sid]
    grupos = {k: [k] for k in (*norte, *sul, *fundos)}
    grupos[fundos[-1]].append("bosque")
    grupos["travessa"] = ["travessa"]
    variantes = [(loc[-1], w) for loc, w, _ in spec["elements"]]
    for v, _ in variantes:
        grupos["centro_" + v] = [v]
    spec.update(start_y=0, terrain_adaptation="none", jigsaw_size=3, max_distance_from_center=50,
                village_exclusion=8, start_projection="terrain_matching", ignore_waterlogging=True,
                elements=[(sid + "_avenida_" + v, w, partial(via, sid, v)) for v, w in variantes])
    spec["additional_loot_tables"].append("ascension:chests/" + FRACO)
    spec["extra_pools"] = {}
    for grupo, opcoes in grupos.items():
        rua = grupo == "travessa"
        spec["extra_pools"][sid + "/" + grupo] = {
            "fallback": VAZIO, "projection": "terrain_matching" if rua else "rigid",
            "elements": [(sid + "_" + n, 1, partial(via, sid, n, True) if rua else partial(lote, sid, n))
                         for n in opcoes]}
