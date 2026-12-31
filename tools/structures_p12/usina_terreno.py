"""Usina nuclear A/B sem plataforma: o mesmo canvas de sempre, repartido em peças que seguem o relevo."""
from __future__ import annotations

from functools import lru_cache

from nbt_lib import StructureCanvas, nbt_string

from . import industrial, terreno
from .identity_p18 import apply_identity
from .terreno import AIR, Ligacao, Parte, ruido

G = 2                                  # camada do chão no canvas original
CHAO_PECA = G + terreno.FUNDO          # camada do chão nas peças rígidas
POOL = "abandoned_nuclear_plant"
NOME_A = "abandoned_nuclear_plant_a"
CENTRO_ORIGEM = (61, 53)               # mesma coluna do encaixe de centro publicado: o alcance não muda

# A raiz (contenção) guarda o encaixe de centro. Cada peça ligada por uma faixa de chão ganha a altura
# do terreno no ponto de ligação; ligada direto a outra peça rígida, mantém a altura dela.
RAIZ = "contencao"
PARTES = [
    Parte("contencao", 40, 34, 70, 70),
    Parte("combustivel", 24, 34, 39, 66),
    Parte("faixa_vapor", 71, 34, 72, 66, chao=True),
    Parte("turbina", 73, 33, 125, 66),
    Parte("trilha_rede", 74, 32, 125, 32, chao=True),
    Parte("subestacao", 74, -8, 125, 31),
    Parte("trilha_torres", 8, 32, 72, 33, chao=True),
    Parte("torre_oeste", 8, -8, 42, 31),
    Parte("torre_leste", 43, -8, 73, 31),
    Parte("captacao", -3, 34, 23, 66),
    Parte("rua_bombas", -3, 67, 23, 83, chao=True),
    Parte("rua_portaria", -3, 84, 23, 89, chao=True),
    Parte("rua_centro", 24, 84, 71, 89, chao=True),
    Parte("rua_leste", 72, 84, 125, 89, chao=True),
    Parte("rua_controle", 92, 67, 96, 83, chao=True),
    Parte("entrada", -3, 90, 16, 115, chao=True),
    Parte("guarita", 17, 90, 26, 115),
    Parte("administracao", 27, 90, 51, 115),
    Parte("estacionamento", 52, 90, 94, 115),
    Parte("tanques", 97, 90, 125, 115),
    Parte("descontaminacao", 24, 71, 70, 83),
    Parte("controle", 71, 67, 91, 83),
    Parte("diesel", 97, 67, 125, 83),
]

LIGACOES = [
    Ligacao("contencao", "combustivel", 40, 50, "west"),
    Ligacao("contencao", "faixa_vapor", 70, 40, "east"),
    Ligacao("faixa_vapor", "turbina", 72, 40, "east"),
    Ligacao("turbina", "trilha_rede", 96, 33, "north"),
    Ligacao("trilha_rede", "subestacao", 98, 32, "north"),
    Ligacao("contencao", "trilha_torres", 44, 34, "north"),
    Ligacao("trilha_torres", "torre_oeste", 26, 32, "north"),
    Ligacao("trilha_torres", "torre_leste", 58, 32, "north"),
    Ligacao("trilha_torres", "captacao", 14, 33, "south"),
    Ligacao("captacao", "rua_bombas", 14, 66, "south"),
    Ligacao("rua_bombas", "rua_portaria", 14, 83, "south"),
    Ligacao("rua_portaria", "rua_centro", 23, 86, "east"),
    Ligacao("rua_centro", "rua_leste", 71, 86, "east"),
    Ligacao("rua_portaria", "entrada", 14, 89, "south"),
    Ligacao("rua_portaria", "guarita", 21, 89, "south"),
    Ligacao("rua_centro", "administracao", 39, 89, "south"),
    Ligacao("rua_centro", "estacionamento", 60, 89, "south"),
    Ligacao("rua_centro", "descontaminacao", 54, 84, "north"),
    Ligacao("rua_leste", "controle", 89, 84, "north"),
    Ligacao("rua_leste", "rua_controle", 94, 84, "north"),
    Ligacao("rua_leste", "diesel", 100, 84, "north"),
    Ligacao("rua_leste", "tanques", 110, 89, "south"),
]

RUAS = [(12, 56, 16, 107), (9, 84, 120, 88), (92, 65, 96, 84)]
CERCA = ("chain", "fence", "iron_bars", "andesite_wall", "decal", "sign")


def _no_anel(x, z, x1, z1, x2, z2):
    return x1 <= x <= x2 and z1 <= z <= z2 and (x in (x1, x2) or z in (z1, z2))


def _cercas(c):
    """O retângulo da cerca externa some; sobram o portão e trechos soltos na subestação."""
    for (x, y, z), (nome, _, _) in list(c.blocks.items()):
        if y <= G or not any(p in nome for p in CERCA):
            continue
        externa = (_no_anel(x, z, 9, 2, 121, 105) or (x in (10, 120) and 2 <= z <= 105)
                   or (z in (3, 104) and 9 <= x <= 121))
        portao = z >= 103 and 9 <= x <= 21
        subestacao = _no_anel(x, z, 76, 3, 121, 31) or (z == 32 and 80 <= x <= 120)
        if (externa and not portao and not subestacao) or (subestacao and ruido(x, z, "cerca", 5) < 0.62):
            del c.blocks[x, y, z]


def _reservatorio(c):
    """O canal que saía pelos dois lados da caixa vira uma bacia fechada com comportas."""
    for (x, y, z) in [p for p in c.blocks if p[0] <= 7 and (p[2] < 36 or p[2] > 64) and p[1] <= G + 1]:
        del c.blocks[x, y, z]
    for z in range(36, 65):
        ponta = min(z - 36, 64 - z)                   # 0 na parede de fundo
        recuo = {0: 1, 1: 1, 2: 0}.get(ponta, 0)
        x1, x2 = 2 + recuo, 7 - recuo
        for x in range(0, 8):
            for y in range(1, G + 1):
                c.blocks.pop((x, y, z), None)
            if x1 < x < x2 and ponta > 0:
                for y in range(1, G + 1):
                    c.set(x, y, z, "minecraft:water", {"level": "0"})
                c.set(x, 0, z, "minecraft:gravel")
    agua = {(x, z) for (x, y, z), v in c.blocks.items() if v[0] == "minecraft:water" and y == G and x <= 7 and 36 <= z <= 64}
    for p in [p for p in c.blocks if p[0] < 2 and 36 <= p[2] <= 64 and p[1] <= G + 1]:
        del c.blocks[p]
    for x, z in agua:                                  # margem maciça em toda célula vizinha da água
        for dx, dz in terreno.DIRS.values():
            q = x + dx, z + dz
            if q not in agua and q[0] >= 0:
                for y in range(0, G + 1):
                    velho = c.blocks.get((q[0], y, q[1]))
                    if velho is None or velho[0] in (AIR, "minecraft:gravel") + terreno.NATURAL:
                        c.set(q[0], y, q[1], "minecraft:gray_concrete")
    for z in (36, 64):                                 # pórtico da comporta
        for x in (2, 6):
            for y in range(G + 1, G + 4):
                c.set(x, y, z, "immersiveengineering:sheetmetal_steel")
        for x in range(2, 7):
            c.set(x, G + 4, z, "immersiveengineering:sheetmetal_colored_yellow")
        for x in range(3, 6):
            c.set(x, G + 1, z, "minecraft:iron_bars", {k: str(k in ("east", "west")).lower()
                                                      for k in ("north", "south", "east", "west")} | {"waterlogged": "false"})


def _veiculos(c):
    """Ônibus e caminhão saem da rua (que agora segue o relevo) para pátios rígidos."""
    for (x1, x2, dz) in ((24, 45, -5), (55, 92, 19)):
        mover = {p: v for p, v in c.blocks.items() if x1 <= p[0] <= x2 and 84 <= p[2] <= 88 and p[1] > G}
        for p in mover:
            del c.blocks[p]
        for (x, y, z), v in mover.items():
            if v[0] != AIR and not terreno.vegetacao(v[0]):
                c.blocks[x, y, z + dz] = v


def _tubo_dos_tanques(c):
    """O tubo aéreo do diesel aos tanques atravessava a rua; com alturas diferentes ele ficaria solto."""
    for p in [p for p in c.blocks if 107 <= p[0] <= 111 and 82 <= p[2] <= 90 and p[1] > G]:
        del c.blocks[p]


def _deslocar_torre(c):
    """A torre oeste anda três blocos para o norte para sobrar a trilha que dá a altura dela."""
    torre = {p: v for p, v in c.blocks.items() if 8 <= p[0] <= 42 and 3 <= p[2] <= 34 and p[1] > G}
    for p in torre:
        del c.blocks[p]
    for (x, y, z), v in torre.items():
        if z >= 3:
            c.blocks[x, y, z - 3] = v
    # derivações de cano das torres para o rack: não atravessam peças em alturas diferentes
    for tx, tz in ((26, 17), (58, 18)):
        for z in range(tz, 35):
            v = c.blocks.get((tx, G + 8, z))
            if v and v[0] == industrial.LPIPE:
                del c.blocks[tx, G + 8, z]


def _pisos(origem):
    """Asfalto das ruas, com as pontas se desfazendo em cascalho e terra, e a trilha das torres."""
    piso = {}
    for x1, z1, x2, z2 in RUAS:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                v = origem.get((x, G, z))
                if not v or v[0] == "minecraft:water":
                    continue
                falta = 1.0
                if (x1, z1) == (9, 84):
                    falta = min((x - x1 + 1) / 8, (x2 - x + 1) / 14)
                elif z2 == 107:
                    falta = (z2 - z + 1) / 14
                elif x1 == 92:
                    falta = (z - z1 + 1) / 8
                r = ruido(x, z, "rua", 2)
                if falta >= 1 or r < falta:
                    piso[x, z] = v
                elif r < falta + 0.3:
                    piso[x, z] = ("minecraft:gravel" if ruido(x, z, "caco", 1) < 0.5 else "minecraft:coarse_dirt", (), None)
    for x, z in [(x, z) for x in range(8, 73) for z in (32, 33)] + [(x, z) for x in (71, 72) for z in range(34, 67)]:
        if True:
            r = ruido(x, z, "trilha", 3)
            if r < 0.55:
                piso[x, z] = ("minecraft:gravel" if r < 0.3 else "minecraft:coarse_dirt", (), None)
    return piso


# B mantém os dois reatores e a ponte no mesmo nível. As demais alas
# encontram o terreno nas faixas livres entre os edifícios e na rua sul.
RAIZ_B = "b"
CENTRO_B = (63, 51)
PARTES_B = [
    Parte("b", 21, 22, 93, 55),
    Parte("b_norte", 21, 21, 54, 21, chao=True),
    Parte("b_patamar", 55, 21, 57, 21),
    Parte("b_bombas", 21, -8, 93, 20),
    Parte("b_oeste", 0, 39, 20, 41, chao=True),
    Parte("b_cascos", 0, -8, 20, 38),
    Parte("b_diesel", 0, 42, 19, 79),
    Parte("b_trilha", 94, 51, 127, 51, chao=True),
    Parte("b_torre", 94, -8, 127, 50),
    Parte("b_rede", 94, 52, 127, 79),
    Parte("b_rua", 0, 80, 127, 80, chao=True),
    Parte("b_turbina", 20, 56, 93, 79),
    Parte("b_guarita", 0, 81, 36, 111),
    Parte("b_controle", 37, 81, 59, 111),
    Parte("b_admin", 60, 81, 89, 111),
    Parte("b_patio", 90, 81, 127, 111),
]
LIGACOES_B = [
    Ligacao("b", "b_norte", 52, 22, "north"),
    Ligacao("b_bombas", "b_patamar", 55, 20, "south"),
    Ligacao("b_norte", "b_bombas", 54, 21, "north"),
    Ligacao("b", "b_oeste", 21, 40, "west"),
    Ligacao("b_oeste", "b_cascos", 12, 39, "north"),
    Ligacao("b_oeste", "b_diesel", 14, 41, "south"),
    Ligacao("b", "b_trilha", 93, 51, "east"),
    Ligacao("b_trilha", "b_torre", 109, 51, "north"),
    Ligacao("b_trilha", "b_rede", 111, 51, "south"),
    Ligacao("b_diesel", "b_rua", 15, 79, "south"),
    Ligacao("b_rua", "b_turbina", 46, 80, "north"),
    Ligacao("b_rua", "b_guarita", 27, 80, "south"),
    Ligacao("b_rua", "b_controle", 50, 80, "south"),
    Ligacao("b_rua", "b_admin", 73, 80, "south"),
    Ligacao("b_rua", "b_patio", 106, 80, "south"),
]


def _passagens(c, parte, trechos, escadas, g=CHAO_PECA):
    """Patamares na cota do prédio. A escada fica embutida no arrimo,
    com as costas para um pilar, e aflora só onde o outro lado é mais baixo."""
    for x1, z1, x2, z2 in trechos:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if not parte.tem(x, z):
                    continue
                a, b = x - parte.x1, z - parte.z1
                if (a, g, b) not in c.blocks:
                    c.fill(a, 0, b, a, g, b, "minecraft:andesite")
                for y in range(g + 1, c.sy):
                    atual = c.blocks.get((a, y, b))
                    if atual is None or (y <= g + 3 and terreno.vegetacao(atual[0])):
                        c.set(a, y, b, AIR)
    for x, z, face in escadas:
        if not parte.tem(x, z):
            continue
        dx, dz = terreno.DIRS[face]
        a, b = x - parte.x1, z - parte.z1
        for y in range(g + 1):
            c.set(a - dx, y, b - dz, "minecraft:andesite")
            c.set(a, y, b, "minecraft:ladder", {"facing": face, "waterlogged": "false"})


# As duas faces têm escada porque a ordem das cotas se inverte com a rotação.
ROTAS = {
    RAIZ: ([(36, 65, 50, 65), (50, 65, 50, 71), (50, 71, 54, 71), (54, 70, 54, 83)],
           [(x, z, "east") for x in (50, 54) for z in (70, 71)]),
    RAIZ_B: ([(22, 23, 22, 54), (22, 23, 54, 23), (54, 20, 57, 23),
              (21, 40, 22, 40), (22, 54, 89, 55), (73, 56, 73, 79), (46, 79, 73, 79)],
             [(21, 40, "south"), (56, 22, "east"), (56, 21, "east"), (73, 55, "east"), (73, 56, "east")]),
}


def _montar(cheio, partes, ligacoes, nome_raiz, centro, piso, postes, g=G, rotas=None, pool=POOL, fixas=frozenset()):
    origem = dict(cheio.blocks)
    portas = {p: dict(v[1])["facing"] for p, v in origem.items()
              if v[0].endswith("_door") and dict(v[1]).get("half") == "lower" and p[1] == g + 1}
    geral = set().union(*(terreno.planta(origem, p, g, portas, fixas)[2] for p in partes if not p.chao))
    pecas = {}
    x1, x2 = min(p.x1 for p in partes), max(p.x2 for p in partes)
    z1, z2 = min(p.z1 for p in partes), max(p.z2 for p in partes)
    for parte in partes:
        c = (terreno.recorte_chao(origem, parte, g, piso, postes) if parte.chao
             else terreno.recorte_rigido(origem, parte, g, portas, geral, fixas))
        if not parte.chao:
            # Recuo irregular somente no exterior, sem tocar a casca ou abrir
            # a bacia. O arrimo segue a borda real, inclusive nas reentrâncias.
            if parte.x1 == x1 or parte.x2 == x2 or parte.z1 == z1 or parte.z2 == z2:
                margem = set()
                for x in range(parte.x1, parte.x2 + 1):
                    for z in range(parte.z1, parte.z2 + 1):
                        d = min(x - x1, x2 - x, z - z1, z2 - z)
                        if d == 0 or (d < 6 and (x, z) not in geral and d <= 6 * ruido(x, z, "recuo", 5)):
                            margem.add((x - parte.x1, z - parte.z1))
                for q in list(c.blocks):
                    if (q[0], q[2]) in margem:
                        del c.blocks[q]
                for x, z in margem:
                    for dx, dz in terreno.DIRS.values():
                        a, b = x + dx, z + dz
                        if (a, terreno.ESTACAS, b) in c.blocks and (a, 0, b) not in c.blocks:
                            c.fill(a, 0, b, a, terreno.ESTACAS - 1, b, "minecraft:andesite")
            _passagens(c, parte, *(rotas or ROTAS[nome_raiz]), g=g + terreno.FUNDO)
        pecas[parte.nome] = c
    terreno.conferir_recorte(origem, pecas, partes, g)
    terreno.ligar(pecas, partes, ligacoes, g, pool)
    raiz, caixa = pecas[nome_raiz], next(p for p in partes if p.nome == nome_raiz)
    # start_height diminui na mesma proporção do prolongamento da fundação.
    # A coluna e a cota consultada pelo filtro continuam as do sorteio original.
    pos = (centro[0] - caixa.x1, terreno.ESTACAS, centro[1] - caixa.z1)
    estado = raiz.blocks.get(pos, ("minecraft:structure_void",))[0]
    raiz.blocks[pos] = ("minecraft:jigsaw", (("orientation", "up_north"),), {
        k: nbt_string(v) for k, v in dict(id="minecraft:jigsaw", pool="minecraft:empty", name="ascension:centro",
                                           target="minecraft:empty", final_state=estado, joint="aligned").items()})
    return pecas


@lru_cache(maxsize=1)
def _recortar():
    cheio = industrial.build_nuclear_plant_a()
    apply_identity(POOL, NOME_A, cheio)
    _cercas(cheio)
    _reservatorio(cheio)
    _veiculos(cheio)
    _tubo_dos_tanques(cheio)
    _deslocar_torre(cheio)
    # O barril cenográfico do almoxarifado estava cercado de caixas dos dois lados.
    for y in (G + 5, G + 6):
        cheio.set(48, y, 100, AIR)
    postes = {(17, z) for z in range(67, 82)} | {(x, 89) for x in range(20, 120)} | {(x, 105) for x in range(9, 17)}
    return _montar(cheio, PARTES, LIGACOES, RAIZ, CENTRO_ORIGEM, _pisos(cheio.blocks), postes)


@lru_cache(maxsize=1)
def _recortar_b():
    cheio = industrial.build_nuclear_plant_b()
    apply_identity(POOL, "abandoned_nuclear_plant_b", cheio)
    for (x, y, z), (nome, _, _) in list(cheio.blocks.items()):
        externa = _no_anel(x, z, 1, 8, 126, 102) or x in (2, 125) and 8 <= z <= 102 or z in (9, 101) and 1 <= x <= 126
        if y > G and externa and any(p in nome for p in CERCA):
            del cheio.blocks[x, y, z]
    # rio: bacia fechada, com as pontas arredondadas, sem água na face da caixa
    for (x, y, z), v in list(cheio.blocks.items()):
        if z > 7 or y > G + 1:
            continue
        ponta = min(x, 127 - x)
        recuo = 5 - ponta // 2 if ponta < 10 else 0
        fora = ponta < 2 or z < 1 or z <= recuo - 1
        if v[0] == "minecraft:water" and fora:
            cheio.set(x, y, z, "minecraft:gray_concrete")
        elif ponta < 2 or y > G and ponta < 6:
            del cheio.blocks[x, y, z]
    # ruas: somem aos poucos perto da borda da caixa
    for (x, y, z), v in list(cheio.blocks.items()):
        if y == G and v[0] == industrial.ASPHALT:
            falta = min(x + 1, 128 - x, 104 - z) / 14
            if falta < 1 and ruido(x, z, "rua", 2) >= falta:
                cheio.set(x, y, z, "minecraft:coarse_dirt" if ruido(x, z, "caco", 1) < 0.5 else "minecraft:gravel")
    # Compartimentos estanques onde as três cotas se encontram no canal.
    for x in (20, 21, 93, 94):
        cheio.fill(x, 1, 0, x, G, 7, "minecraft:gray_concrete")
    # A casa diesel não tinha entrada. Abrir pelo sul sem deslocar o baú.
    cheio.fill(15, G + 1, 59, 15, G + 3, 61, AIR)
    # Corredor pela tenda de descontaminação até a porta do reator 2.
    cheio.fill(78, G + 1, 51, 78, G + 2, 55, AIR)
    cheio.fill(78, G + 1, 49, 78, G + 2, 49, AIR)
    # O ônibus não pode ficar partido entre o controle e a administração.
    onibus = {q: v for q, v in cheio.blocks.items() if 54 <= q[0] <= 66 and 81 <= q[2] <= 83 and q[1] > G}
    for q in onibus:
        del cheio.blocks[q]
    for (x, y, z), v in onibus.items():
        cheio.blocks[x + 6, y, z] = v
    piso = {(x, 80): cheio.blocks[x, G, 80] for x in range(3, 126)}
    return _montar(cheio, PARTES_B, LIGACOES_B, RAIZ_B, CENTRO_B, piso, set())


def peca(nome):
    """Cópia nova para a etapa de equipamento."""
    fonte = (_recortar_b() if nome in NOMES_B else _recortar())[nome]
    c = StructureCanvas(fonte.sx, fonte.sy, fonte.sz)
    c.blocks = dict(fonte.blocks)
    c.identidade_pronta = True
    return c


def build_nuclear_plant_a() -> StructureCanvas:
    return peca(RAIZ)


def build_nuclear_plant_b() -> StructureCanvas:
    return peca(RAIZ_B)


NOMES_B = {p.nome for p in PARTES_B}


def arquivo(nome):
    return f"{POOL}_{nome}" if nome in NOMES_B else f"{NOME_A}_{nome}"


EXTRA_POOLS = {
    f"{POOL}/{p.nome}": {
        "fallback": "minecraft:empty",
        "projection": "terrain_matching" if p.chao else "rigid",
        "elements": [(arquivo(p.nome), 1, (lambda n: lambda: peca(n))(p.nome))],
    }
    for p in PARTES + PARTES_B if p.nome not in (RAIZ, RAIZ_B)
}
