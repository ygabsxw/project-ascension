"""Bairro das Acácias. A avenida sorteada traz o cenário central e duas travessas.

As três ruas usam a gravidade do jigsaw. Cada lote liga diretamente na calçada
e ganha a cota da própria soleira. Não há junção de duas construções rígidas.
"""
from functools import partial
from random import Random

from nbt_lib import StructureCanvas, nbt_string
from . import city, urban
from .kit import AIR, bench, car, door, fill, finish, loot, put, ring, street_lamp, tree
from .terreno import DIRS, NATURAL, _encaixe, vegetacao

ID = "residential_suburb"
PREFIXO = f"ascension:{ID}/"
FRACO = "p12_suburb_despensa"
G = 5
PISO = "minecraft:stone_bricks"
PASSEIO = "mcwpaths:andesite_running_bond"
VAZIO = "minecraft:empty"


def saida(c, x, z, lado, grupo):
    _encaixe(c, (x, 1, z), lado, VAZIO, PREFIXO + "entrada", PREFIXO + grupo)


def entrada(c, x, y, z, lado):
    _encaixe(c, (x, y, z), lado, PREFIXO + "entrada", VAZIO, VAZIO)


def rua(tipo):
    """As faixas de pedestre desembocam nas calçadas das duas travessas."""
    avenida = tipo in ("a", "b", "c")
    n = 121 if avenida else 55 if tipo in ("longa", "alameda") else 39
    largura = 11 if avenida else 9
    m = largura // 2
    c = StructureCanvas(n, 6, largura) if avenida else StructureCanvas(largura, 6, n)
    rng = Random(120102 + n)
    for i in range(n):
        ponta = min(i, n - i - 1) if avenida else n - i - 1
        for j in range(largura):
            x, z = (i, j) if avenida else (j, i)
            centro = abs(j - m)
            cruz = avenida and min(abs(i - 30), abs(i - 90)) <= 4
            calcada = centro >= m - 1 and not (cruz and j > m and abs(i - 60) in range(28, 33))
            piso = PASSEIO if calcada else "minecraft:gray_concrete"
            if not calcada and centro == 0 and i % 7 < 3 and not cruz:
                piso = "minecraft:yellow_terracotta"
            if (avenida and abs(i - 60) in (24, 36) and j % 2 and centro < 4
                    or not avenida and i in (1, 2) and j in (2, 4, 6)):
                piso = "minecraft:white_concrete"
            if rng.random() < .055:
                piso = "minecraft:andesite" if calcada else "minecraft:gray_terracotta"
            if ponta < 9 and rng.random() > (ponta + 1) / 10:
                if rng.random() < .55:
                    continue
                piso = rng.choice(("minecraft:coarse_dirt", "minecraft:gravel", "minecraft:grass_block"))
            put(c, x, 0, z, piso)
            fill(c, x, 1, z, x, 3, z, AIR)
    if avenida:
        _encaixe(c, (60, 0, 5), "up", "ascension:centro", VAZIO, VAZIO)
        # Orientação vertical do pivô de rotação.
        _, _, tag = c.blocks[60, 0, 5]
        c.set(60, 0, 5, "minecraft:jigsaw", {"orientation": "up_north"}, tag)
        for x, z in ((14, 1), (42, 9), (72, 1), (101, 9)):
            street_lamp(c, x, 0, z, False)
        for x, grupo in ((18, "sobrados"), (60, "centro_" + tipo), (102, "casas")):
            saida(c, x, 0, "north", grupo)
        for x, grupo in ((12, "vagas"), (30, "alameda"), (60, dict(a="lago", b="posto", c="parque")[tipo]),
                         (90, "travessa"), (108, "loja")):
            saida(c, x, 10, "south", grupo)
    else:
        entrada(c, 4, 1, 0, "north")
        for i in (7, 21, n - 8):
            street_lamp(c, 1 if i == 21 else 7, 0, i, False)
        saida(c, 0, 28, "west", "casas")
        saida(c, 8, 28, "east", "sobrados")
        if tipo == "alameda":
            saida(c, 0, 45, "west", "baldio")
            saida(c, 8, 45, "east", "verde")
        elif tipo == "longa":
            saida(c, 0, 45, "west", "parque")
            saida(c, 8, 45, "east", "baldio")
    c.identidade_pronta = True
    return c


def mercearia(c, rng):
    # Balcão, vitrines, toldo listrado e duas caixas de frutas na calçada.
    fill(c, 2, 0, 3, 14, 0, 13, "minecraft:birch_planks")
    for y in range(1, 6):
        ring(c, 2, y, 3, 14, 13, "minecraft:bricks")
    fill(c, 1, 6, 2, 15, 6, 14, "minecraft:deepslate_tiles")
    ring(c, 2, 7, 3, 14, 13, "minecraft:stone_bricks")
    for a in (3, 10):
        fill(c, a, 2, 13, a + 3, 4, 13, "minecraft:light_blue_stained_glass")
        fill(c, a, 2, 3, a + 3, 3, 3, "minecraft:glass_pane")
        fill(c, a, 1, 5, a + 2, 2, 5, "minecraft:bookshelf")
    door(c, 8, 1, 13, "minecraft:oak_door", "north")
    for x in range(2, 15):
        fill(c, x, 4, 14, x, 4, 15, "minecraft:white_wool" if x % 2 else "minecraft:red_wool")
    for x in (2, 14):
        fill(c, x, 1, 15, x, 3, 15, "minecraft:spruce_fence")
    for x in (4, 11):
        fill(c, x, 1, 14, x + 1, 1, 14, "minecraft:spruce_planks")
        put(c, x, 2, 14, "minecraft:melon")
        put(c, x + 1, 2, 14, "minecraft:pumpkin")
        c.set(x, 5, 9, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    fill(c, 4, 1, 9, 7, 1, 9, "minecraft:polished_andesite")
    loot(c, 4, 1, 8, FRACO, barrel=True)
    fill(c, 7, 0, 14, 9, 0, 18, PASSEIO)
    # Entrada de entregas ao fundo, com cobertura e um canteiro.
    fill(c, 4, 3, 2, 12, 3, 2, "minecraft:spruce_planks")
    for x in (4, 12):
        fill(c, x, 1, 2, x, 2, 2, "minecraft:spruce_fence")
    fill(c, 5, 1, 2, 11, 1, 2, "minecraft:moss_block")
    for x in (5, 8, 11):
        put(c, x, 2, 2, "minecraft:poppy")
    tree(c, 1, 1, 16, "birch", rng, 6)


def pracinha(c, rng, lago=False):
    for x in range(1, 16):
        for z in range(2, 18):
            r = (x - 8)**2 + (z - 9)**2
            if 24 <= r <= 46 or (7 <= x <= 9 and z > 12):
                put(c, x, 0, z, "minecraft:bricks")
            if r <= 18:
                put(c, x, 0, z, "minecraft:water" if lago else "minecraft:moss_block")
    if lago:
        urban._rowboat(c, 8, 1, 9, "x")
    else:
        tree(c, 8, 1, 9, "oak", rng, 6)
        for x, z in ((6, 8), (10, 11), (8, 12), (9, 7)):
            put(c, x, 1, z, "minecraft:poppy")
    bench(c, 2, 1, 8, "east", 3)
    bench(c, 14, 1, 8, "west", 3)
    street_lamp(c, 4, 0, 15)
    for x, z, especie in ((3, 3, "oak"), (13, 4, "birch"), (12, 15, "oak")):
        tree(c, x, 1, z, especie, rng, 5 if x == 12 else 7)
    for x in (5, 6, 10, 11):
        put(c, x, 1, 15, "minecraft:azure_bluet")


def anexo(nome):
    if nome in ("res_house_a", "res_house_b", "res_town_a", "res_town_b", "res_playground", "lot_vacant"):
        c = getattr(city, "build_city_" + nome)()
        # Correções locais. A metrópole continua com os seus próprios modelos.
        if nome in ("res_house_a", "res_house_b"):
            x, z = (9, 3) if nome == "res_house_a" else (10, 2)
            assert c.blocks[x, 1, z + 1][0] == "minecraft:barrel" and not c.blocks[x, 1, z + 1][2]
            fill(c, x, 1, z + 1, x, 2, z + 1, AIR)
            fill(c, x, 1, z - 1, x, 2, z - 1, AIR)
            put(c, x, 0, z - 1, PASSEIO)
        if nome == "lot_vacant":
            tree(c, 4, 1, 4, "spruce", Random(461), 6)
        if nome == "res_town_a":
            fill(c, 5, 1, 14, 5, 2, 16, AIR)
            fill(c, 5, 0, 14, 5, 0, 16, PASSEIO)
        if nome == "res_town_b":
            put(c, 14, 9, 11, AIR)
            fill(c, 13, 8, 13, 15, 8, 14, "minecraft:smooth_quartz")
            fill(c, 13, 9, 14, 15, 9, 14, "minecraft:iron_bars")
            for x in (13, 15):
                put(c, x, 9, 13, "minecraft:iron_bars")
        return finish(c)
    c, rng = city._lot(17, 19, 13, 121870)
    if nome == "mercearia":
        mercearia(c, rng)
    elif nome == "vagas":
        fill(c, 1, 0, 2, 15, 0, 16, "minecraft:gray_concrete")
        for x in (2, 6, 10, 14):
            fill(c, x, 0, 3, x, 0, 9, "minecraft:white_concrete")
        car(c, 4, 0, 6, "south", "blue", rng)
        car(c, 12, 0, 6, "north", "yellow", rng)
        put(c, 13, 0, 14, "minecraft:grass_block")
        tree(c, 13, 1, 14, "birch", rng, 5)
        street_lamp(c, 1, 0, 11, False)
    else:
        pracinha(c, rng, nome == "lago")
    return finish(c)


def patamar(c, g, lado, x0, fraco):
    """Recorta a borda livre. A cortina de pedra desce até 14 blocos nas faces
    expostas. O miolo usa laje e pilares, preservando o porão da casa C."""
    fundo = 14
    dz = 1 if lado == "south" else -1
    z0 = c.sz - 1 if dz == 1 else 0
    novo = StructureCanvas(c.sx, c.sy + fundo - g, c.sz)
    ativos = {(x, z) for (x, y, z), (b, _, _) in c.blocks.items()
              if y > g and b not in (AIR, "minecraft:jigsaw") and not vegetacao(b)}
    rng = Random(120102 + c.sx + c.sz)
    piso = set()
    for x in range(c.sx):
        for z in range(c.sz):
            margem = min(x, c.sx - 1 - x, z, c.sz - 1 - z)
            if (margem > rng.randrange(3) or (x, z) in ativos or abs(x - x0) <= 2 and abs(z - z0) < 4
                    or c.blocks.get((x, g, z), (AIR,))[0] not in NATURAL + (AIR,)):
                piso.add((x, z))
    for x, z in sorted(piso):
        borda = any((x + dx, z + dz) not in piso for dx, dz in DIRS.values())
        inicio = 0 if borda or x % 5 == z % 5 == 0 else fundo - 2
        for y in range(inicio, fundo):
            novo.set(x, y, z, "minecraft:cobblestone" if rng.random() < .35 else "minecraft:stone")
        for y in range(-g, c.sy - g):
            v = c.blocks.get((x, y + g, z), (AIR, (), None))
            if y < 0 and v[0] in NATURAL:
                continue
            if v[0] == "minecraft:jigsaw":
                v = (AIR, (), None)
            # Não depender de redstone para chegar ao cofre, à garagem ou à cobertura.
            if v[0] in ("mcwdoors:metal_door", "mcwdoors:metal_reinforced_door"):
                v = ("minecraft:dark_oak_door", v[1], v[2])
            if fraco and v[2] and "LootTable" in v[2]:
                v = (*v[:2], dict(v[2], LootTable=nbt_string("ascension:chests/" + FRACO)))
            novo.blocks[x, fundo + y, z] = v
    entrada(novo, x0, fundo + 1, z0, lado)
    # Escadas laterais no arrimo, ao lado da entrada em nível.
    for x in (x0 - 2, x0 + 2):
        for y in range(fundo - 8, fundo + 1):
            novo.set(x, y, z0, "minecraft:ladder", {"facing": lado, "waterlogged": "false"})
            novo.set(x, y, z0 - dz, PISO)
    novo.identidade_pronta = fraco
    return novo


def lote(nome):
    if nome in ("a", "b", "c", "posto"):
        original = "b" if nome == "posto" else nome
        c = getattr(urban, "build_residential_suburb_" + original)()
        z1, z2 = {"a": (0, 31), "b": (0, 25), "c": (0, 43), "posto": (36, 47)}[nome]
        local = StructureCanvas(c.sx, c.sy, z2 - z1 + 1)
        local.blocks = {(x, y, z - z1): v for (x, y, z), v in c.blocks.items() if z1 <= z <= z2}
        if nome == "a":
            # A escada do sótão original nem sempre era criada. Garantir a reserva
            # de emergência no andar de cima, mantendo o baú da família no lugar.
            q = 5, 11, 18
            b, props, tag = local.blocks[q]
            local.blocks[q] = b, props, dict(tag, LootTable=nbt_string("ascension:chests/" + urban.SUBURB_ATTIC))
        return patamar(local, G, "north" if nome in ("c", "posto") else "south",
                       dict(a=26, b=18, c=18, posto=18)[nome], nome == "posto")
    c = anexo(nome)
    return patamar(c, 0, "south", c.sx // 2, True)


def configurar(spec):
    grupos = {"centro_a": ["a"], "centro_b": ["b"], "centro_c": ["c"],
              "alameda": ["alameda"], "travessa": ["longa", "curta"], "sobrados": ["res_town_a", "res_town_b"],
              "casas": ["res_house_a", "res_house_b"], "loja": ["mercearia"],
              "vagas": ["vagas"], "lago": ["lago"], "posto": ["posto"], "parque": ["res_playground"],
              "baldio": ["lot_vacant"], "verde": ["praca"]}
    spec.update(start_y=0, terrain_adaptation="none", jigsaw_size=3, max_distance_from_center=60,
                # Compensa também a ampliação da zona de vilas (5 → 8 chunks).
                spacing=62, separation=26, village_exclusion=8, start_projection="terrain_matching", ignore_waterlogging=True,
                elements=[(ID + "_avenida_" + v, w, partial(rua, v)) for v, w in zip("abc", (3, 2, 2))])
    spec["additional_loot_tables"].append("ascension:chests/" + FRACO)
    spec["extra_pools"] = {}
    for grupo, opcoes in grupos.items():
        via = grupo in ("travessa", "alameda")
        spec["extra_pools"][ID + "/" + grupo] = {
            "fallback": VAZIO, "projection": "terrain_matching" if via else "rigid",
            "elements": [(ID + "_" + n, 1, partial(rua if via else lote, n)) for n in opcoes]}
