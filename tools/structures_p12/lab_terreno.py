"""Complexo de pesquisa sem plataforma: o mesmo campus, repartido em peças que seguem o relevo.

Método da usina (usina_terreno.py, docs/terreno-usina.md). O núcleo guarda o encaixe de centro; estufas,
jardim de entrada e câmaras de ensaio ganham a altura do chão no ponto em que se ligam às faixas de rua.
"""
from __future__ import annotations

from nbt_lib import StructureCanvas

from . import terreno
from .terreno import Ligacao, Parte, ruido
from .usina_terreno import _montar

G = 3                                   # camada do chão no canvas do campus
CHAO_PECA = G + terreno.FUNDO
POOL = "field_lab"
RAIZ = "nucleo"
CENTRO = (45, 36)                       # mesma coluna do encaixe publicado antes: o alcance não muda

# x fica em 0..90; z vai de -8 a 80 porque sobra folga até o alcance de 45 blocos e o talude precisa dela.
PARTES = [
    Parte("nucleo", 28, -8, 63, 44),
    Parte("ala_leste", 64, -8, 90, 32),              # presa ao núcleo: a passarela exige a mesma altura
    Parte("estufa_norte", 0, -8, 25, 29),
    Parte("estufa_sul", 0, 30, 25, 80),
    Parte("rua_oeste", 26, -8, 27, 80, chao=True),
    Parte("rua_sul", 28, 45, 63, 46, chao=True),
    Parte("entrada", 28, 47, 63, 80),
    Parte("rua_leste", 64, 33, 65, 80, chao=True),
    Parte("camaras", 66, 33, 90, 80),
]
LIGACOES = [
    Ligacao("nucleo", "ala_leste", 63, 20, "east"),
    Ligacao("nucleo", "rua_oeste", 28, 27, "west"),
    Ligacao("rua_oeste", "estufa_norte", 26, 16, "west"),
    Ligacao("rua_oeste", "estufa_sul", 26, 52, "west"),
    Ligacao("nucleo", "rua_sul", 45, 44, "south"),
    Ligacao("rua_sul", "entrada", 45, 46, "south"),
    Ligacao("entrada", "rua_leste", 63, 68, "east"),
    Ligacao("rua_leste", "camaras", 65, 68, "east"),
]
# Patamar diante das passagens e escada no arrimo, para quando a faixa de rua fica abaixo do prédio.
ROTAS = {RAIZ: (
    [(28, 26, 29, 28), (44, 43, 46, 44), (44, 47, 46, 48), (24, 14, 25, 18), (24, 50, 25, 54), (66, 67, 68, 69)],
    [(28, 27, "west"), (45, 44, "south"), (45, 47, "north"), (25, 16, "east"), (25, 52, "east"), (66, 68, "west")],
)}


def _arvore(c):
    """A árvore entre a ala leste e as câmaras anda um bloco para não ficar partida entre duas alturas."""
    mover = {p: v for p, v in c.blocks.items()
             if 81 <= p[0] <= 87 and 31 <= p[2] <= 38 and p[1] > G and ("log" in v[0] or "leaves" in v[0])}
    for p in mover:
        c.blocks[p] = (terreno.AIR, (), None)
    for (x, y, z), v in mover.items():
        c.blocks[x, y, z + 1] = v


# Estrada do portão sul até a borda da peça, no nível do piso e sobre fundação. É a chegada garantida:
# onde o terreno em volta afunda, ela atravessa; de lado, o talude desce em degraus.
ACESSO = [(x, z) for x in range(43, 48) for z in range(70, 81)]


def _acesso(c):
    for x, z in ACESSO:
        velho = c.blocks.get((x, G, z))
        if not velho or velho[0] in (terreno.AIR,) + terreno.NATURAL:
            r = ruido(x, z, "acesso", 2)
            nome = ("minecraft:mossy_stone_bricks" if r < 0.25 else
                    "minecraft:cracked_stone_bricks" if r < 0.4 else "minecraft:stone_bricks")
            c.blocks[x, G, z] = (nome, (), None)


def _folhas(origem):
    """Copas e canteiros plantados pelo campus (folhas persistentes) não são vegetação do mundo."""
    return frozenset((x, z) for (x, y, z), v in origem.items()
                     if y > G and "leaves" in v[0] and dict(v[1]).get("persistent") == "true")


def recortar(cheio: StructureCanvas) -> dict[str, StructureCanvas]:
    """Recebe o campus pronto (equipado e mobiliado) e devolve as peças, pelo nome de PARTES."""
    _arvore(cheio)
    _acesso(cheio)
    pavimento = {(x, z): v for (x, y, z), v in cheio.blocks.items()
                 if y == G and v[0] != terreno.AIR and v[0] not in terreno.NATURAL and v[0] != "minecraft:water"}
    pecas = _montar(cheio, PARTES, LIGACOES, RAIZ, CENTRO, pavimento, set(),
                    g=G, rotas=ROTAS[RAIZ], pool=POOL,
                    fixas=_folhas(cheio.blocks) | frozenset(ACESSO))
    for c in pecas.values():
        c.identidade_pronta = True
    perdidos = _perdidos(cheio.blocks, pecas)
    if perdidos:
        raise ValueError(f"recorte perdeu {len(perdidos)} blocos acima do chão: {sorted(perdidos.items())[:8]}")
    return pecas


def _perdidos(origem, pecas):
    """Tudo que o campus põe acima do chão (mobília, barril, cama, baú, parede) tem de estar em alguma peça."""
    faltam = {}
    for (x, y, z), v in origem.items():
        if y <= G or v[0] == terreno.AIR or terreno.vegetacao(v[0]):
            continue
        parte = next((p for p in PARTES if p.tem(x, z)), None)
        if parte is None:
            faltam[x, y, z] = v[0]
            continue
        local = (x - parte.x1, y - G if parte.chao else y + terreno.FUNDO, z - parte.z1)
        achado = pecas[parte.nome].blocks.get(local)
        if achado is None or achado[0] not in (v[0], "minecraft:jigsaw"):
            faltam[x, y, z] = v[0]
    return faltam


def arquivo(nome):
    return POOL if nome == RAIZ else f"{POOL}_{nome}"


def projecao(nome):
    return "terrain_matching" if next(p for p in PARTES if p.nome == nome).chao else "rigid"


def na_peca_inicial(pos):
    """Coordenada do desenho do campus para a coordenada local da peça inicial."""
    parte = next(p for p in PARTES if p.nome == RAIZ)
    return pos[0] - parte.x1, pos[1] + terreno.FUNDO, pos[2] - parte.z1


def reunir(ler):
    """Campus de volta às coordenadas do desenho, a partir das peças publicadas em terreno plano.

    ler(arquivo) devolve o NBT lido por nbt_lib.read_gzip_nbt. Resultado: {pos: (estado, nbt)}; a
    fundação fica de fora. Serve aos testes e à prévia, não ao jogo.
    """
    mundo = {}
    for parte in PARTES:
        n = ler(arquivo(parte.nome))
        for b in n["blocks"]:
            x, y, z = b["pos"]
            estado, dados = n["palette"][b["state"]], b.get("nbt")
            y = y + G if parte.chao else y - terreno.FUNDO
            if y >= 0:
                mundo[x + parte.x1, y, z + parte.z1] = (estado, dados)
    return mundo
