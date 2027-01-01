"""Bairros do Overworld. A avenida escolhe o cenário e a travessa sorteia os anexos."""
from functools import partial
from random import Random

from nbt_lib import StructureCanvas
from . import talude, urban
from .bairro import FRACO, PASSEIO, VAZIO, entrada, patamar, saida
from .kit import AIR, car, bench, door, fill, finish, loot, put, ring, street_lamp, tree
from .terreno import _encaixe

ESPORTE = "p19_city_sports_ground"
MANGUE = "p19_city_mangrove_clinic"
RESGATE = "p19_city_rescue_hq"
METRO = "metro_station_ruin"
SHOP = "shopping_arcade"
HOSP = "abandoned_hospital"
# Norte, sul, travessa. A ordem dos lotes segue o sentido oeste-leste.
BAIRROS = {
    MANGUE: (("pesca", "lavanderia"), ("alojamento", "viveiro", "feira_peixe", "ancoradouro"),
             ("mirante", "redes")),
    ESPORTE: (("bilheteria", "vestiario"), ("suco", "quadra", "piscina", "medalhas"),
              ("exercicio", "piquenique")),
    RESGATE: (("torre", "hangar"), ("heliporto", "socorro", "treino", "viaturas"),
              ("abrigo", "bosque_fechado")),
    METRO: (("banca", "bilheteria"), ("taxi", "espera", "cafe", "bicicletas"),
            ("manutencao", "jardim")),
    SHOP: (("livraria", "padaria"), ("estacionamento", "feira", "comida", "doca"),
           ("floricultura", "quiosque")),
    HOSP: (("farmacia", "clinica"), ("ambulancias", "jardim", "campanha", "apoio"),
           ("capela", "visitas")),
}
CORES = {"farmacia": "green", "clinica": "red", "apoio": "blue", "capela": "purple"}


def via(sid, variante, transversal=False):
    prefixo = f"ascension:{sid}/"
    norte, sul, fundos = BAIRROS[sid]
    eixo = 56 if sid == ESPORTE else 50
    n, largura = (41, 7) if transversal else (101, 9)
    if sid == MANGUE:
        largura = 5
    meio = largura // 2
    # Caixa alta só para a missão na subida; o molde não ganha blocos.
    c = StructureCanvas(largura, 24, n) if transversal else StructureCanvas(n, 24, largura)
    rng = Random(1912 + len(sid) + n)
    for i in range(n):
        fim = n-i-1 if transversal else min(i, n-i-1)
        for j in range(largura):
            x, z = (j, i) if transversal else (i, j)
            calcada = abs(j-meio) >= meio-1
            b = PASSEIO if calcada else "minecraft:gray_concrete"
            if j == meio and i % 6 < 3:
                b = "minecraft:yellow_terracotta"
            if not transversal and abs(i-eixo) <= 2 and j > meio:
                b = "minecraft:gray_concrete"
            if not calcada and j % 2 and i in ((1, 2) if transversal else (eixo-6, eixo-5, eixo+5, eixo+6)):
                b = "minecraft:white_concrete"
            if sid == MANGUE:
                b = "minecraft:stripped_mangrove_wood" if i%5 == 0 else "minecraft:spruce_planks"
                if i in (2, n-3):
                    b = PASSEIO
                if j in (0, largura-1) and i % 5 == 0 and i not in (10, 50, 90):
                    put(c, x, 1, z, "minecraft:mangrove_log")
                    if i % 15 == 0:
                        put(c, x, 2, z, "minecraft:lantern")
                    put(c, x, 0, z, b)
                    continue
            elif fim < 7 and rng.randrange(8) > fim:
                if rng.random() < .45:
                    continue
                b = rng.choice(("minecraft:gravel", "minecraft:grass_block", "minecraft:coarse_dirt"))
            if sid == ESPORTE:
                if calcada:
                    b = "minecraft:orange_terracotta" if j in (0, largura-1) else "minecraft:white_terracotta"
                elif b == "minecraft:yellow_terracotta":
                    b = "minecraft:cyan_concrete"
            if sid == RESGATE:
                if calcada:
                    b = "minecraft:gravel" if rng.random() < .6 else "minecraft:coarse_dirt"
                elif b == "minecraft:yellow_terracotta":
                    b = "minecraft:red_terracotta"
            if sid == METRO and b == "minecraft:gray_concrete":
                b = "minecraft:polished_andesite" if j % 2 else "minecraft:cobblestone"
            if sid == SHOP and b == PASSEIO:
                b = "minecraft:bricks" if (i+j) % 5 else "minecraft:polished_granite"
            put(c, x, 0, z, b)
            fill(c, x, 1, z, x, 3, z, AIR)
    if transversal:
        entrada(c, meio, 1, 0, "north", prefixo)
        for x, lado, lote in zip((0, largura-1), ("west", "east"), fundos):
            saida(c, x, 31 if sid == ESPORTE else 28, lado, lote, prefixo)
        if sid != MANGUE:
            street_lamp(c, 1, 0, 10, False)
    else:
        _encaixe(c, (50, 0, meio), "up", "ascension:centro", VAZIO, VAZIO)
        c.set(50, 0, meio, "minecraft:jigsaw", {"orientation": "up_north"}, c.blocks[50, 0, meio][2])
        for x, lote in zip((10, 50, 90), (norte[0], "centro_" + variante, norte[1])):
            saida(c, x, 0, "north", lote, prefixo)
        sul_x = (8, 33, eixo, 71, 91) if sid == ESPORTE else (12, 32, eixo, 68, 88)
        if sid == MANGUE:
            sul_x = (14, 32, eixo, 68, 88)
        for x, lote in zip(sul_x, (*sul[:2], "travessa", *sul[2:])):
            saida(c, x, largura-1, "south", lote, prefixo)
        for x in (() if sid == MANGUE else (18, 38, 62, 82)):
            street_lamp(c, x, 0, 1 if x in (18, 62) else 7, False)
    if sid == MANGUE and not transversal:
        c = recorte(c, 4, 0, 96, 4)
        for x in (0, 92):
            fill(c, x, 0, 0, x, 0, 4, PASSEIO)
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


def shopping(v):
    if v == "a":
        c = urban.build_shopping_arcade_a()
        # A antiga folha de portão só tinha o topo. Usar uma verga fixa.
        for z in (11, 16):
            fill(c, 48, 8, z, 48, 8, z + 2, "minecraft:gray_concrete")
        # Manter o caminhão. A primeira baia sai pela lateral em z=14.
        for z, fim in ((11, 14), (16, 18)):
            fill(c, 49, 6, z, 49, 7, fim, AIR)
        return recorte(c, 0, 0, 51, 41), 25
    c = urban.build_shopping_arcade_b()
    # A cozinha muda para a praça em frente. Os suprimentos ficam dentro da galeria.
    transferir(c, (32, 6, 58), (23, 6, 46))
    transferir(c, (13, 6, 57), (28, 6, 46))
    # Corredor de serviço atrás do balcão e passagem diante da tela.
    put(c, 14, 6, 26, AIR)
    fill(c, 33, 2, 4, 34, 2, 4, AIR)
    return recorte(c, 10, 0, 41, 48), 15


def mercado(c, nome, rng):
    if nome == "estacionamento":
        fill(c, 1, 0, 1, 13, 0, 14, "minecraft:gray_concrete")
        for x in (1, 5, 9, 13):
            fill(c, x, 0, 2, x, 0, 9, "minecraft:white_concrete")
        car(c, 3, 0, 6, "south", "red", rng)
        car(c, 11, 0, 6, "north", "black", rng)
        street_lamp(c, 1, 0, 12, False)
    elif nome == "doca":
        fill(c, 0, 0, 2, 14, 0, 13, "minecraft:polished_andesite")
        urban.truck(c, 5, 0, 7, "south", "blue", rng)
        for x in (10, 12):
            fill(c, x, 1, 4, x+1, 2 if x == 10 else 3, 6, "minecraft:spruce_planks")
        loot(c, 11, 1, 8, FRACO, barrel=True)
    elif nome in ("livraria", "padaria"):
        cor = "orange" if nome == "padaria" else "cyan"
        for y in range(1, 6):
            ring(c, 1, y, 2, 13, 10, "minecraft:bricks")
        fill(c, 1, 0, 2, 13, 0, 10, "minecraft:birch_planks")
        fill(c, 0, 6, 1, 14, 6, 11, "minecraft:dark_oak_planks")
        ring(c, 1, 7, 2, 13, 10, "minecraft:bricks")
        for x in (2, 9):
            fill(c, x, 1, 10, x+3, 4, 10, "minecraft:glass")
            fill(c, x, 1, 3, x+3, 3, 3, "minecraft:bookshelf" if cor == "cyan" else "minecraft:bricks")
        door(c, 7, 1, 10, "minecraft:oak_door", "north")
        for x in range(1, 14):
            fill(c, x, 4, 11, x, 4, 12, "minecraft:white_wool" if x%2 else f"minecraft:{cor}_wool")
        fill(c, 3, 1, 7, 6, 1, 7, "minecraft:spruce_planks")
        loot(c, 4, 1, 6, FRACO, barrel=True)
        if cor == "orange":
            fill(c, 10, 7, 3, 11, 9, 4, "minecraft:bricks")
            for x in (3, 5):
                put(c, x, 2, 7, "minecraft:cake")
        else:
            fill(c, 10, 1, 5, 10, 2, 8, "minecraft:bookshelf")
        fill(c, 6, 0, 11, 8, 0, 14, PASSEIO)
    else:
        fill(c, 1, 0, 1, 13, 0, 13, "minecraft:polished_granite")
        cor, item = {"feira": ("yellow", "melon"), "floricultura": ("pink", "flower_pot"),
                     "comida": ("red", "cake"), "quiosque": ("lime", "bookshelf")}[nome]
        for x in ((2, 9) if nome != "quiosque" else (5,)):
            for a in (x, x+4):
                fill(c, a, 1, 4, a, 3, 4, "minecraft:spruce_fence")
            for a in range(x, x+5):
                fill(c, a, 4, 3, a, 4, 8, "minecraft:white_wool" if a%2 else f"minecraft:{cor}_wool")
            fill(c, x, 1, 7, x+4, 1, 7, "minecraft:spruce_planks")
            for a in (x+1, x+3):
                put(c, a, 2, 7, "minecraft:"+item)
        if nome == "floricultura":
            for x in (3, 10):
                fill(c, x, 1, 10, x+2, 1, 11, "minecraft:moss_block")
                for a in range(x, x+3):
                    put(c, a, 2, 10, "minecraft:poppy")
        else:
            bench(c, 3, 1, 11, "north", 3)
            bench(c, 9, 1, 11, "north", 3)


def estacao(v, prefixo):
    # As vias, plataformas e galerias têm passagens subterrâneas contínuas.
    # Preservar a abóbada. Retirar o asfalto e a terra acima dos túneis laterais.
    c = urban.build_metro_station_ruin_a() if v == "a" else recorte(urban.build_metro_station_ruin_b(), 0, 0, 55, 46)
    g = urban.MG
    x0 = 32 if v == "a" else 25
    if v == "a":
        # Desobstruir a saída do mezanino e a porta do chefe da estação.
        fill(c, 27, 8, 15, 27, 9, 16, AIR)
        put(c, 12, 15, 25, AIR)
        put(c, 13, 15, 29, AIR)
        put(c, 57, 2, 10, "minecraft:gray_concrete")
        # Manter o vagão afundado e a água fora da cabine. O poço chega ao piso.
        for x in range(52, 62):
            for z in range(5, 12):
                for y in range(3, 6):
                    if c.blocks[x, y, z][0] == "minecraft:water":
                        put(c, x, y, z, "minecraft:glass" if z in (5, 11) or x in (52, 61) else AIR)
        for y in range(3, 6):
            put(c, 58, y, 7, "minecraft:deepslate_bricks")
            c.set(58, y, 8, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
        # O último apoio ficava um bloco abaixo do passeio. A folha em
        # (58,23,7) não sustenta uma escada. Prolongar a faixa de segurança.
        put(c, 58, g+1, 7, "minecraft:yellow_concrete")
        c.set(58, g+1, 8, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
        b, props, tag = c.blocks[60, 3, 8]
        c.set(60, 3, 8, b, dict(props, waterlogged="false"), tag)
    else:
        # A galeria alagada é o único caminho para a escada da cabine oeste.
        # Deixar água nos lados e ligar a escada a uma passarela seca.
        fill(c, 2, 6, 2, 40, 6, 2, "minecraft:stone_bricks")
        for x in (9, 13):
            fill(c, x, 11, 14, x+1, 11, 14, AIR)
        fill(c, 17, 16, 36, 17, 17, 36, AIR)
    for x in range(c.sx):
        for z in range(c.sz):
            if v == "a":
                praca = (x <= 34 and 6 <= z <= 29 or 30 <= x <= 34 and z >= 30
                         or 31 <= x <= 60 and 7 <= z <= 10 or 55 <= x <= 61 and 5 <= z <= 11
                         or 36 <= x <= 42 and 13 <= z <= 18)
                if z >= 30 and praca:
                    fill(c, x, g+1, z, x, g+6, z, AIR)
            else:
                praca = 14 <= x <= 45 and z >= 27 or 21 <= x <= 30 and 20 <= z <= 26
            if not praca:
                for y in range(g, c.sy):
                    c.blocks.pop((x, y, z), None)
            # Só a casca, sem preencher rocha que já existe no mundo.
            for y in range(g-1):
                if (c.blocks.get((x, y, z), (AIR,))[0] in ("minecraft:stone", "minecraft:dirt")
                        and c.blocks.get((x, y+1, z), (AIR,))[0] in ("minecraft:stone", "minecraft:dirt")):
                    c.blocks.pop((x, y, z))
            if not praca and c.blocks.get((x, g-1, z), (AIR,))[0] in ("minecraft:dirt", "minecraft:stone"):
                c.blocks.pop((x, g-1, z))
    for pos, (b, props, tag) in list(c.blocks.items()):
        if b in ("mcwdoors:metal_door", "mcwdoors:metal_windowed_door", "minecraft:iron_door"):
            c.blocks[pos] = "minecraft:dark_oak_door", props, tag
    entrada(c, x0, g+1, c.sz-1, "south", prefixo)
    alta = StructureCanvas(c.sx, max(c.sy, g + talude.ALTURA + 1), c.sz)
    alta.__dict__.update({k: v for k, v in c.__dict__.items() if k not in ("sy", "blocks")})
    alta.blocks = dict(c.blocks)
    talude.interior(alta, g)
    talude.ligar(alta, g, "south")
    return alta


def transporte(c, nome, rng):
    fill(c, 1, 0, 1, 13, 0, 14, "minecraft:polished_andesite")
    if nome == "banca":
        urban._newsstand(c, rng, 4, 4, 0, "south", "green")
        bench(c, 5, 1, 11, "south", 4)
    elif nome == "taxi":
        for x in (4, 10):
            car(c, x, 0, 7, "south", "yellow", rng)
            fill(c, x-1, 3, 7, x+1, 3, 7, "minecraft:black_concrete")
        for x in (1, 7, 13):
            fill(c, x, 0, 1, x, 0, 11, "minecraft:yellow_concrete")
    elif nome == "bicicletas":
        for x in (3, 6, 9, 12):
            fill(c, x, 1, 5, x, 1, 8, "minecraft:iron_bars")
        for x in (1, 13):
            tree(c, x, 1, 2, "birch", rng, 5)
        street_lamp(c, 2, 0, 11, False)
    elif nome == "manutencao":
        for z in (5, 9):
            for x in range(1, 14):
                put(c, x, 0, z, "minecraft:spruce_planks")
                c.set(x, 1, z, "minecraft:rail", {"shape": "east_west", "waterlogged": "false"})
        urban._flatcar(c, rng, 3, 11, 1, 5, "sleepers")
    else:
        cor = {"cafe": "brown", "bilheteria": "blue", "espera": "cyan"}[nome]
        for x in (2, 12):
            for z in (3, 9):
                fill(c, x, 1, z, x, 4, z, "minecraft:polished_andesite")
        fill(c, 1, 5, 2, 13, 5, 10, f"minecraft:{cor}_concrete")
        fill(c, 3, 5, 4, 11, 5, 8, "minecraft:light_blue_stained_glass")
        fill(c, 3, 1, 3, 11, 3, 3, "minecraft:glass_pane")
        if nome == "espera":
            for z in (5, 8):
                bench(c, 4, 1, z, "south", 6)
        else:
            fill(c, 3, 1, 7, 9, 1, 7, "minecraft:smooth_quartz")
            if nome == "bilheteria":
                for x in (3, 6, 9):
                    fill(c, x, 2, 7, x, 4, 7, "minecraft:glass_pane")
            else:
                put(c, 4, 2, 7, "minecraft:cake")
            loot(c, 4, 1, 4, FRACO, barrel=True)


def anexo(nome):
    c = StructureCanvas(15, 12, 15)
    rng = Random(712 + len(nome))
    fill(c, 0, 0, 0, 14, 0, 14, "minecraft:grass_block")
    if nome != "jardim" and any(nome in grupo for grupo in BAIRROS[METRO]):
        transporte(c, nome, rng)
    elif any(nome in grupo for grupo in BAIRROS[SHOP]):
        mercado(c, nome, rng)
    elif nome in CORES:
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
        if sid == METRO:
            return estacao(nome, prefixo)
        c, x = {HOSP: hospital, SHOP: shopping}[sid](nome)
        return patamar(c, 5, "south", x, False, prefixo)
    c = anexo(nome)
    return patamar(c, 0, "south", c.sx//2, True, prefixo, 9,
                   patio=nome in ("ambulancias", "estacionamento", "taxi"))


def configurar(spec):
    sid = spec["id"]
    norte, sul, fundos = BAIRROS[sid]
    grupos = {k: [k] for k in (*norte, *sul, *fundos)}
    grupos[fundos[-1]].append("bosque")
    grupos["travessa"] = ["travessa"]
    variantes = [(loc[-1], w) for loc, w, _ in spec["elements"]]
    for v, _ in variantes:
        grupos["centro_" + v] = [v]
    spec.update(start_y=0, terrain_adaptation="none", jigsaw_size=3, max_distance_from_center=talude.RAIO,
                # Fora do quadrado, spacing.py ainda exige raio > 8 (GRADE_DA_BASE).
                village_exclusion=7 if sid in ("abandoned_hospital", SHOP, METRO) else 8, start_projection="terrain_matching", ignore_waterlogging=True,
                elements=[(sid + "_avenida_" + v, w, partial(via, sid, v)) for v, w in variantes])
    spec["additional_loot_tables"].append("ascension:chests/" + FRACO)
    spec["extra_pools"] = {}
    for grupo, opcoes in grupos.items():
        rua = grupo == "travessa"
        spec["extra_pools"][sid + "/" + grupo] = {
            "fallback": VAZIO, "projection": "terrain_matching" if rua else "rigid",
            "processors": "minecraft:empty" if rua else talude.PROCESSADOR,
            "elements": [(sid + "_" + n, 1, partial(via, sid, n, True) if rua else partial(lote, sid, n))
                         for n in opcoes]}
