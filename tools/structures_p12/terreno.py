"""Recorta um canvas pronto em peças jigsaw que se ajustam ao relevo.

Fora dos prédios a peça não coloca nem apaga nada: o que não está no dicionário do canvas
é structure_void no jogo. Cada peça rígida recebe fundação própria e um talude irregular;
as ruas são peças terrain_matching e acompanham o chão coluna a coluna.

Todas as coordenadas de Parte e Ligação são as do canvas de origem, já deslocadas.
"""
from __future__ import annotations

import hashlib
from collections import Counter
from dataclasses import dataclass

from nbt_lib import StructureCanvas, nbt_int, nbt_string

AIR = "minecraft:air"
ESTACAS = 12       # prolongamento sob o arrimo e os pilares, sem escavar o miolo
FUNDO = 8 + ESTACAS
TALUDE = 7         # avanço máximo do talude para fora do prédio
DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPOSTO = {"north": "south", "south": "north", "east": "west", "west": "east"}
NATURAL = ("minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:stone")
# Plantas do terreno original. Fora do prédio somem; o mundo traz a vegetação dele.
VEGETACAO = ("grass", "fern", "leaves", "flower", "bush", "tulip", "daisy", "poppy", "dandelion", "bluet", "allium",
             "orchid", "sapling", "vine", "moss_carpet", "lily", "azalea", "clover", "lupine", "hyssop", "fireweed",
             "regions_unexplored:", "cornflower", "peony", "rose", "lilac", "sunflower", "mushroom", "sweet_berry")


@dataclass(frozen=True)
class Parte:
    nome: str
    x1: int
    z1: int
    x2: int
    z2: int
    chao: bool = False   # True: rua ou trilha (terrain_matching)

    def tem(self, x, z):
        return self.x1 <= x <= self.x2 and self.z1 <= z <= self.z2


@dataclass(frozen=True)
class Ligacao:
    pai: str
    filho: str
    x: int
    z: int
    lado: str            # direção do encaixe do pai para o filho; (x, z) é a célula do pai


def ruido(x, z, semente, passo=3):
    """Ruído de valor em blocos de `passo`, entre 0 e 1. Determinístico em qualquer máquina."""
    def canto(a, b):
        return int.from_bytes(hashlib.blake2s(f"{semente}:{a}:{b}".encode(), digest_size=4).digest(), "big") / 0xFFFFFFFF
    a, fa = divmod(x, passo)
    b, fb = divmod(z, passo)
    u, v = fa / passo, fb / passo
    return ((canto(a, b) * (1 - u) + canto(a + 1, b) * u) * (1 - v)
            + (canto(a, b + 1) * (1 - u) + canto(a + 1, b + 1) * u) * v)


def vegetacao(nome):
    if nome == "minecraft:grass_block":
        return False
    return any(p in nome for p in VEGETACAO)


def distancias(sementes, parte, limite):
    """Distância de tabuleiro (8 vizinhos) até as colunas-semente, sem sair da parte."""
    dist = {p: 0 for p in sementes}
    frente = list(sementes)
    for d in range(1, limite + 1):
        nova = []
        for x, z in frente:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = x + dx, z + dz
                    if q not in dist and parte.tem(*q):
                        dist[q] = d
                        nova.append(q)
        frente = nova
    return dist


def _fundacao(x, y, z):
    r = ruido(x + y * 7, z - y * 5, "fundacao", 2)
    if r < 0.38:
        return "minecraft:cobblestone"
    if r < 0.46:
        return "minecraft:mossy_cobblestone"
    if r < 0.62:
        return "minecraft:andesite"
    return "minecraft:stone"


def _manchado(x, z):
    r = ruido(x, z, "talude", 3)
    return "minecraft:coarse_dirt" if r < 0.30 else "minecraft:grass_block"


def planta(origem, parte, g, portas_g, fixas=frozenset()):
    """Colunas que viram piso da peça e o vão diante das portas. Devolve (colunas, estrutura, piso, livres)."""
    colunas = {}
    for (x, y, z), v in origem.items():
        if parte.tem(x, z):
            colunas.setdefault((x, z), {})[y] = v
    estrutura = {p for p, c in colunas.items()
                 if any((y > g and v[0] != AIR and not vegetacao(v[0])) or v[0] == "minecraft:water" for y, v in c.items())}
    estrutura |= fixas & colunas.keys()
    # passagem limpa e piso diante de cada porta do térreo
    livres = {}
    for (x, y, z), face in portas_g.items():
        if not parte.tem(x, z):
            continue
        fx, fz = DIRS[face]
        for sentido in (1, -1):
            for passo in (1, 2, 3):
                for lado in (-1, 0, 1):
                    q = x + sentido * fx * passo + lado * fz, z + sentido * fz * passo + lado * fx
                    if parte.tem(*q):
                        livres[q] = y
    dist = distancias(estrutura | set(livres), parte, 8)
    piso = set()
    for p, d in dist.items():
        chao = colunas.get(p, {}).get(g, (AIR,))[0]
        pavimento = chao != AIR and chao not in NATURAL and chao != "minecraft:water"
        r = ruido(*p, "borda", 3)
        if (d == 0 or d == 1 or (d == 2 and r < 0.55)
                or (pavimento and ((d <= 4 and r < 0.62) or (d <= 7 and r < 0.30)))):
            piso.add(p)
    return colunas, estrutura, piso, livres


def recorte_rigido(origem, parte, g, portas_g, geral=frozenset(), fixas=frozenset()):
    """Uma peça rígida: prédio, piso com borda irregular, fundação até o fundo e talude.

    geral é o piso de todas as peças: o talude de um prédio continua na caixa da vizinha.
    """
    colunas, estrutura, piso, livres = planta(origem, parte, g, portas_g, fixas)
    c = StructureCanvas(parte.x2 - parte.x1 + 1, max(y for _, y, _ in origem) + 1 + FUNDO, parte.z2 - parte.z1 + 1)
    topo = g + FUNDO

    def por(x, y, z, bloco, pt=(), nbt=None):
        c.blocks[x - parte.x1, y, z - parte.z1] = (bloco, pt, nbt)

    def fundar(x, z, altura, borda):
        # Oito camadas maciças e a base do molde. Sob elas, cortina de arrimo
        # na face exposta e estacas a cada quatro blocos no interior.
        inicio = 0 if borda or (x % 4 == 0 and z % 4 == 0) else ESTACAS
        for y in range(inicio, altura):
            por(x, y, z, _fundacao(x, y - ESTACAS, z))

    for (x, z) in piso:
        coluna = colunas.get((x, z), {})
        chao = coluna.get(g)
        agua = any(v[0] == "minecraft:water" for v in coluna.values())
        fundar(x, z, topo, any((x + dx, z + dz) not in piso for dx, dz in DIRS.values()))
        if agua:                                   # leito e água do reservatório
            for y in range(1, g + 1):
                if y in coluna:
                    por(x, y + FUNDO, z, *coluna[y])
        if chao and chao[0] != AIR:
            por(x, topo, z, *chao)
        else:
            por(x, topo, z, _manchado(x, z))
        for y, v in coluna.items():
            if y > g and not (vegetacao(v[0]) and (x, z) not in estrutura):
                por(x, y + FUNDO, z, *v)
        for y in range(topo + 1, c.sy):            # no morro nada do piso fica soterrado
            if (x - parte.x1, y, z - parte.z1) not in c.blocks:
                por(x, y, z, AIR)
    for (x, z), y in livres.items():
        for h in (0, 1, 2):
            if (x, y + FUNDO + h, z) == (x, topo + 1 + h, z):
                atual = c.blocks.get((x - parte.x1, y + FUNDO + h, z - parte.z1))
                if atual is None or vegetacao(atual[0]):          # inclui o vão debaixo de marquise
                    por(x, y + FUNDO + h, z, AIR)
    larga = Parte("", parte.x1 - TALUDE, parte.z1 - TALUDE, parte.x2 + TALUDE, parte.z2 + TALUDE)
    sementes = piso | {p for p in geral if larga.tem(*p)}
    for (x, z), d in distancias(sementes, larga, TALUDE).items():
        if d == 0 or (x, z) in piso or (x, z) in geral or not parte.tem(x, z):
            continue
        for y in range(topo + d + 1, c.sy):        # corte em degraus de um bloco no lado alto
            if (x - parte.x1, y, z - parte.z1) not in c.blocks:
                por(x, y, z, AIR)
        # Um bloco por passo, também na descida. Antes o ruído podia criar
        # degraus de dois blocos e interromper a subida a pé.
        altura = topo - d
        if altura < 0:
            continue
        fundar(x, z, altura - 2, d == TALUDE or x in (parte.x1, parte.x2) or z in (parte.z1, parte.z2))
        for y in (altura - 2, altura - 1):
            por(x, y, z, "minecraft:dirt")
        por(x, altura, z, _manchado(x, z))
    return c


def recorte_chao(origem, parte, g, piso, postes):
    """Rua ou trilha: só a camada de superfície, mais objetos de uma coluna. piso: (x, z) -> estado."""
    objetos = {(x, y, z): v for (x, y, z), v in origem.items() if parte.tem(x, z) and (x, z) in postes and y > g}
    alto = max([y - g for _, y, _ in objetos], default=0) + 2
    c = StructureCanvas(parte.x2 - parte.x1 + 1, max(2, alto), parte.z2 - parte.z1 + 1)
    for (x, z), v in piso.items():
        if parte.tem(x, z):
            c.blocks[x - parte.x1, 0, z - parte.z1] = v
    for (x, y, z), v in objetos.items():
        c.blocks[x - parte.x1, y - g, z - parte.z1] = v
    return c


def _livre(canvas, pos):
    velho = canvas.blocks.get(pos)
    return velho is None or not velho[2] and (velho[0] in (AIR, "minecraft:grass_block", "minecraft:coarse_dirt")
                                             or vegetacao(velho[0]))


def _encaixe(canvas, pos, frente, nome, alvo, pool, prioridade=0, selecao=0):
    velho = canvas.blocks.get(pos)
    final = "minecraft:structure_void" if velho is None else velho[0]
    canvas.blocks[pos] = ("minecraft:jigsaw", (("orientation", f"{frente}_up"),), {
        k: nbt_string(v) for k, v in dict(id="minecraft:jigsaw", name=nome, target=alvo, pool=pool,
                                           final_state=final, joint="aligned").items()}
        | {k: nbt_int(v) for k, v in dict(placement_priority=prioridade, selection_priority=selecao).items() if v})


def ligar(pecas, partes, ligacoes, g, prefixo):
    """Põe os pares de encaixes. Rígida usa a altura de quem anda; rua usa a camada logo acima do asfalto.

    A célula pedida é só a preferida: se uma das duas pontas estiver ocupada, anda ao longo da divisa.
    """
    por_nome = {p.nome: p for p in partes}

    def local(parte, x, z):
        return x - parte.x1, 1 if parte.chao else g + FUNDO + 1, z - parte.z1

    for n, lig in enumerate(ligacoes):
        pai, filho = por_nome[lig.pai], por_nome[lig.filho]
        dx, dz = DIRS[lig.lado]
        for passo in (s * d for d in range(40) for s in (1, -1)):
            x, z = lig.x + abs(dz) * passo, lig.z + abs(dx) * passo
            if (pai.tem(x, z) and filho.tem(x + dx, z + dz) and _livre(pecas[lig.pai], local(pai, x, z))
                    and _livre(pecas[lig.filho], local(filho, x + dx, z + dz))):
                break
        else:
            raise ValueError(f"sem coluna livre para ligar {lig.pai} a {lig.filho}")
        rotulo = f"ascension:{prefixo}_{lig.filho}"
        _encaixe(pecas[lig.pai], local(pai, x, z), lig.lado, f"ascension:{prefixo}_saida_{n}", rotulo,
                 f"ascension:{prefixo}/{lig.filho}")
        _encaixe(pecas[lig.filho], local(filho, x + dx, z + dz), OPOSTO[lig.lado], rotulo,
                 "minecraft:empty", "minecraft:empty")


def conferir_recorte(origem, pecas, partes, g):
    """Baús, loot e portas do canvas original têm de estar nas peças, uma vez cada."""
    def marcas(blocos):
        out = Counter()
        for nome, pt, nbt in blocos:
            if nome == "minecraft:chest":
                out["chest", str(nbt)] += 1
            elif nome.endswith("_door"):
                out[nome, pt] += 1
        return out
    antes = marcas(origem.values())
    depois = marcas(v for c in pecas.values() for v in c.blocks.values())
    if antes != depois:
        raise ValueError(f"recorte perdeu baús ou portas: faltam {antes - depois}, sobram {depois - antes}")
    for i, a in enumerate(partes):
        for b in partes[i + 1:]:
            if a.x1 <= b.x2 and b.x1 <= a.x2 and a.z1 <= b.z2 and b.z1 <= a.z2:
                raise ValueError(f"peças sobrepostas: {a.nome} e {b.nome}")
