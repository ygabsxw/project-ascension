"""Percurso rígido até os baús: o que o jogador alcança a pé, com as portas como elas são no jogo.

    python tools/structures_p12/percurso.py                 # as 13 bases _f19 e todas as p19_ naturais
    python tools/structures_p12/percurso.py lunar p19_sea   # filtro
    python tools/structures_p12/percurso.py --todas         # todas as construções do manifesto
    python tools/structures_p12/percurso.py --delta         # biomas que põem lava e colunas dentro da base (Vênus, Mercúrio): pior caso nos andares de cima, com a lava escorrendo

Mais rígido que walk_check: célula ausente abaixo do solo é terreno, o vácuo não é piso, queda de no máximo 12 blocos,
pulo correndo sobre vão de até três blocos e o baú conta só com linha de visão livre a até 4,5 blocos dos olhos,
contra a forma real de lajes, escadas, cercas e grades; bloco de forma desconhecida (móvel, por exemplo) conta como cheio. Ainda é um modelo: não prova o jogo.
O pulo sobe o medido no servidor em 30/12/2026 (1,25 na Terra, 1,41 em Vênus, 3,37 em Marte e Glacio, 3,39 em Mercúrio, 6,83 na Lua), a partir
da altura real do chão: laje de baixo conta 0,5; cerca, sebe e muro, 1,5. Portão de cerca abre na mão. Escada se sobe pelo lado baixo ou de lado.
Partida em terra: beirada com céu aberto. Nos planetas, com beard_thin, só o chão de fora, dois blocos abaixo do piso e nunca abaixo da sola,
como medido nas bases geradas. Na Terra a vala também existe, mas nos mundos salvos o jogador a atravessa pulando do chão natural.
Qualquer pouso externo em órbita; água livre em volta no fundo do mar.
Peças de encaixe entram montadas (sementes 1 a 3; vale o baú alcançado na montagem em que aparece).
"""
from __future__ import annotations

import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt  # noqa: E402
from structures_p12 import jigsaw_preview as preview, portas  # noqa: E402
from structures_p12 import vistoria  # noqa: E402

# vistoria.passable casa por pedaço de nome; estes caem na lista por acaso ("rug" em corrugated, "rope" em propeller).
SOLIDO = ("corrugated", "_slab", "slab_", "_stairs", "stairs_", "railing", "railway", "mangrove_roots", "kelp_block",
          "propeller", "winch", "pulley", "azalea", "chorus", "track_signal", "snow_brick", "paving")
# Só palavra inteira conta: "fern" não pode casar com infernal_spire_block, nem "_door" com treasure_doorway ou "snow" com snowman.
PALAVRA = re.compile("(^|[_/])(" + "|".join(sorted((w.strip("_") for w in vistoria.PASSABLE_WORDS), key=len, reverse=True)) + ")s?(?=[_/]|$)")
INTEIROS = ("air", "cave_air", "water", "light", "structure_void", "torchflower")
# Flores vanilla sem colisão que não têm nenhum dos nomes de planta acima.
FLORES_SEM_COLISAO = frozenset({
    "minecraft:azure_bluet", "minecraft:wither_rose", "minecraft:sunflower", "minecraft:lilac",
    "minecraft:rose_bush", "minecraft:peony", "minecraft:pitcher_plant", "minecraft:pitcher_crop",
})


@lru_cache(None)
def passable(nome):
    curto = nome.split(":")[-1]
    return nome in FLORES_SEM_COLISAO or curto in INTEIROS or (
        vistoria.passable(nome) and not any(w in nome for w in SOLIDO) and bool(PALAVRA.search(curto))
    )


@lru_cache(None)
def climbable(nome):
    return vistoria.climbable(nome) and (passable(nome) or "scaffolding" in nome)


DATA = ROOT / "pack/kubejs/data/ascension"
AIR, QUEDA = "minecraft:air", 12
# m/s², dos arquivos planets/ do Ad Astra e do Ad Astra Planets; fora desta lista vale a da Terra.
GRAVIDADE = {"ad_astra:lunar": 1.622, "rocketnautics:lunar": 1.622, "ad_astra:mercury": 3.7, "ad_astra:venus": 8.87, "ad_astra:infernal_venus": 8.87,
             "ad_astra:martian": 3.721, "ad_astra:glacio": 3.721, "adastraplanets:europa": 1.315, "adastraplanets:titan": 1.352,
             "adastraplanets:io": 1.796, "adastraplanets:phobos": .6, "adastraplanets:enceladus": .113, "adastraplanets:ganymede": 1.428,
             "adastraplanets:callisto": 1.235, "adastraplanets:triton": .779, "adastraplanets:pluto": .62, "adastraplanets:eris": .82}
COLUNA = "ad_astra:infernal_venus_barrens"  # além do delta, ergue ad_astra:infernal_spire_column
DELTA = {COLUNA, "ad_astra:mercury_deltas"}  # têm minecraft:delta, que troca piso fechado por lava
LAVA, COLUNA_CHEIA = "minecraft:lava", "minecraft:barrier"
FIRMES = ("bedrock", "nether_bricks", "nether_brick_fence", "nether_brick_stairs", "nether_wart", "chest", "spawner")
CERCA = re.compile("(?<!pressure_chamber)_(fence|wall|hedge|fence_gate)$")  # colisão de 1,5; a parede da câmara de pressão é cubo
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SUBIDA = dict(north=(0, -1), south=(0, 1), west=(-1, 0), east=(1, 0))


@lru_cache(None)
def biomas(ref):
    """Biomas de uma lista ou marcador do pacote; marcador de fora fica como está."""
    f = DATA / f"tags/worldgen/biome/{ref.split(':')[1]}.json" if ref.startswith("#ascension:") else None
    if not f:
        return frozenset([ref])
    itens = [v if isinstance(v, str) else v["id"] for v in json.loads(f.read_text(encoding="utf-8"))["values"]]
    return frozenset().union(*(biomas(v) for v in itens))


PULOS = {9.807: 1.25, 8.87: 1.41, 3.721: 3.37, 3.7: 3.39, 1.622: 6.83}  # gravidade: blocos que o jogador subiu no servidor de teste
PASSO = .6  # sobe andando, sem pular


def pulo(lugares):
    """Blocos que um pulo comum (0,42) sobe no lugar de maior gravidade: o medido ou, sem medida, o calculado, no máximo 5."""
    g = max(max((v for k, v in GRAVIDADE.items() if b.startswith(k)), default=9.807) for b in lugares)
    if g in PULOS:
        return PULOS[g]
    v, h = .42, 0.
    while v > 0:
        h, v = h + v, (v - .08 * g / 9.807) * .98
    return min(5, h)


@lru_cache(None)
def topo(nome, props):
    """Altura da colisão do bloco em que se pisa, a partir da base dele. Só o que foge de 1; forma desconhecida conta 1."""
    curto, p = nome.split(":")[-1], dict(props)
    if CERCA.search(curto) and p.get("open") != "true":
        return 1.5
    return .5 if "slab" in curto and p.get("type") == "bottom" else 1


def sem_apoio(nome):
    """Líquido que queima ou engole e a coluna do pior caso: não dá para ficar em pé em cima."""
    curto = nome.split(":")[-1]
    return nome == COLUNA_CHEIA or curto in ("lava", "flowing_lava") or curto.startswith(("still_", "flowing_", "molten_")) or curto.endswith("_fluid_block")


# Blocos miúdos, sem corpo que segure lava: ela os derruba e ocupa o lugar. Porta, escada de mão e placa seguram (FlowingFluid.canHoldFluid).
MIUDO = re.compile("^(small_.*lamp|white_lamp|potted_.*|.*(torch|candle|lever|button|carpet|_jars|_cup|vial_stand|flower_pot)|book_(open|pile)|plate|hourglass|globe.*)$")


@lru_cache(None)
def cede(nome):
    curto = nome.split(":")[-1]
    return curto in ("air", "cave_air") or bool(MIUDO.match(curto)) \
        or (passable(nome) and not re.search("door|sign|ladder|banner|water", curto))


def escorre(cells, fontes, size, chao):
    """Células que a lava ocupa a partir das fontes: cai enquanto houver vão ou bloco miúdo embaixo e, onde para, anda três blocos.
    Caindo, só anda para os lados se for fonte ou tiver três fontes vizinhas na horizontal.
    Vênus e Mercúrio não são ultrawarm: o nível cai de 2 em 2 (8, 6, 4, 2). O jogo prefere o lado do buraco mais próximo; aqui vai para todos."""
    nivel, fila = dict.fromkeys(fontes, 8), deque(fontes)
    aberto = lambda p: -1 <= p[0] <= size[0] and -1 <= p[2] <= size[2] and p[1] >= chao and cede(cells.get(p, (AIR,))[0])  # noqa: E731
    while fila:
        p = x, y, z = fila.popleft()
        baixo = (x, y - 1, z)
        if aberto(baixo):
            if nivel.get(baixo, 0) < 8:
                nivel[baixo] = 8
                fila.append(baixo)
            if p not in fontes and sum((x + dx, y, z + dz) in fontes for dx, dz in N4) < 3:  # FlowingFluid.spread, sourceNeighborCount
                continue
        n = nivel[p] - 2
        for dx, dz in N4 if n > 0 else ():
            q = (x + dx, y, z + dz)
            if aberto(q) and nivel.get(q, 0) < n:
                nivel[q] = n
                fila.append(q)
    return set(nivel)


def fontes_do_delta(cells, acima):
    """Piso, teto ou topo de parede que o minecraft:delta pode trocar por lava: ar só em cima, blocos nos outros cinco lados."""
    nome = lambda p: cells.get(p, (AIR,))[0]  # noqa: E731
    return {(x, y, z) for (x, y, z), v in cells.items()
            if y >= acima and v[0] != AIR and v[0].split(":")[1] not in FIRMES and nome((x, y + 1, z)) == AIR
            and not any(nome((x + i, y + j, z + k)) == AIR for i, j, k in ((0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)))}


def pior_caso(cells, size, acima, coluna):
    """O que o bioma pode fazer dentro da base, tudo de uma vez, conforme o código do jogo e do Ad Astra.
    Delta: bloco com ar só em cima vira lava, que cai e se espalha (escorre). Coluna: o ar em cima de qualquer apoio enche até o teto.
    Os FIRMES ficam de fora dos dois. Nem lava nem coluna servem de apoio: ver sem_apoio e vedado em alcance."""
    nome = lambda p: cells.get(p, (AIR,))[0]  # noqa: E731
    firme = lambda p: nome(p).split(":")[1] in FIRMES  # noqa: E731
    out = dict(cells)
    out.update((p, (LAVA, {})) for p in escorre(cells, fontes_do_delta(cells, acima), size, acima - 4))
    for x in range(size[0]) if coluna else ():
        for z in range(size[2]):
            apoio = False
            for y in range(size[1]):
                if nome((x, y, z)) != AIR:
                    apoio = not firme((x, y, z))
                elif apoio and y > acima:
                    out[x, y, z] = (COLUNA_CHEIA, {})
    return out


def montar(sid, seed, delta=False):
    spec = json.loads((DATA / f"worldgen/structure/{sid}.json").read_text(encoding="utf-8"))
    r = preview.assemble("ascension:" + sid, seed, spec=spec)
    base = [min(b[i] for b in r["boxes"]) for i in range(3)]
    baus = {}
    for (loc, rot, _), box in zip(r["pieces"], r["boxes"]):
        n = read_gzip_nbt(DATA / f"structure/{loc.split(':')[1]}.nbt")
        sx, _, sz = n["size"]
        for b in n["blocks"]:
            dado = b.get("nbt", {})
            if "LootTable" in dado or "final_state" in dado:
                x, z = preview.rot_pos(b["pos"][0], b["pos"][2], sx, sz, rot)
                p = (box[0] + x - base[0], box[1] + b["pos"][1] - base[1], box[2] + z - base[2])
                if "LootTable" in dado:
                    baus[p] = (loc.split(":")[1], tuple(b["pos"]))
                else:  # o encaixe vira o bloco final; a montagem do visualizador deixa a célula vazia
                    r["blocks"].setdefault(p, (dado["final_state"].partition("[")[0], {}))
    altura = spec["start_height"].get("absolute", 0)
    flutua = "project_start_to_heightmap" not in spec
    solo = 0 if flutua else r_base(r, base) - altura
    mar = spec.get("project_start_to_heightmap") == "OCEAN_FLOOR_WG"
    lugares = frozenset().union(*(biomas(b) for b in ([spec["biomes"]] if isinstance(spec["biomes"], str) else spec["biomes"])))
    planeta = all(b.startswith(tuple(GRAVIDADE)) for b in lugares)
    barba = planeta and not flutua and spec.get("terrain_adaptation", "none").startswith("beard")
    if barba:
        solo = max(r_base(r, base) + 1, solo - 2)
    if delta:
        r["blocks"] = pior_caso(r["blocks"], r["size"], solo + 4, COLUNA in lugares)
    return r["blocks"], r["size"], baus, dict(mar=mar, flutua=flutua, solo=solo, barba=barba, pulo=PULOS[9.807] if flutua or mar else pulo(lugares))


def r_base(r, base):
    return r["boxes"][0][1] - base[1]


def alcance(cells, size, modo, livres):
    """(células em que dá para estar, alcançadas)."""
    sx, sy, sz = size
    solo = modo["solo"]
    vazio = "minecraft:water" if modo["mar"] else AIR

    def nome(p):
        v = cells.get(p)
        if v:
            return v[0]
        if not modo["flutua"] and p[1] < solo and not modo["mar"]:
            return "terreno"
        return vazio if p[1] >= 0 or modo["flutua"] else "terreno"

    grades = {p: {d for d in BRACO if dict(v[1] or {}).get(d) == "true"} for p, v in cells.items() if v[0].endswith("_railing")}
    # Os dois blocos acima da lava ficam vedados ao corpo, mas não à mira. Um pulo venceria um vão de lava estreito; aqui não vale,
    # nem pulando nem caindo: errar o pulo mata, e a borda real da lava muda de mundo para mundo. É o caso mais rígido.
    vedado = {(x, y + i, z) for (x, y, z), v in cells.items() if v[0].endswith(":lava") for i in (1, 2)}
    livre = lambda p: p not in vedado and (p in grades or passable(nome(p)))  # noqa: E731
    fechadas = portas.fechadas(cells, livres)

    alto = modo.get("pulo", 1)

    @lru_cache(None)
    def altura(p):
        """Altura dos pés de quem está em p: o topo do chão, que pode ficar abaixo ou acima de y."""
        q = (p[0], p[1] - 1, p[2])
        if climbable(nome(p)) or passable(nome(q)):
            return p[1]
        v = cells.get(q)
        return q[1] + (topo(v[0], tuple(sorted(dict(v[1] or {}).items()))) if v else 1)

    def sobe(de, para):
        """O degrau de `de` até `para` cabe no pulo? Escada se pisa primeiro na metade baixa, menos por quem vem do lado alto."""
        v = cells.get((para[0], para[1] - 1, para[2]))
        h = altura(para)
        if v and "stairs" in v[0]:
            p = dict(v[1] or {})
            if p.get("half") != "top" and SUBIDA.get(p.get("facing")) != (de[0] - para[0], de[2] - para[2]):
                h -= .5
        # Em escada de mão ou água, sobe-se até o alto da célula e dali se dá um passo.
        return h - altura(de) <= alto or climbable(nome(de)) and h <= de[1] + 1 + PASSO

    def pode(x, y, z):
        if not (livre((x, y, z)) and livre((x, y + 1, z))):
            return False
        if altura((x, y, z)) > y and not livre((x, y + 2, z)):  # em cima da cerca o corpo passa meio bloco da terceira célula
            return False
        aqui, chao = nome((x, y, z)), nome((x, y - 1, z))
        return not (passable(chao) or sem_apoio(chao)) or climbable(aqui) or climbable(chao)

    def barra(de, para):
        d = {(0, -1): "north", (0, 1): "south", (-1, 0): "west", (1, 0): "east"}.get((para[0] - de[0], para[2] - de[2]))
        volta = dict(north="south", south="north", west="east", east="west").get(d)
        return portas.barra(fechadas, de, para) or d in grades.get(de, ()) or volta in grades.get((para[0], de[1], para[2]), ()) \
            or volta in grades.get(para, ())

    fora = range(-1, sx + 1), range(-1, sy + 1), range(-1, sz + 1)
    spots = {(x, y, z) for x in fora[0] for z in fora[2] for y in range(0, sy + 1) if pode(x, y, z)}
    # Ar (ou água) ligado ao lado de fora sem passar por porta nenhuma.
    borda = deque()
    aberto = set()
    for x in fora[0]:
        for z in fora[2]:
            for y in fora[1]:
                if (x in (-1, sx) or z in (-1, sz) or y == sy) and livre((x, y, z)) and (modo["flutua"] or y >= solo or modo["mar"]):
                    aberto.add((x, y, z))
                    borda.append((x, y, z))
    if modo["flutua"] or modo["mar"]:
        while borda:
            p = borda.popleft()
            for d in portas.VIZINHOS:
                q = portas.soma(p, d)
                if q not in aberto and q[0] in fora[0] and q[1] in fora[1] and q[2] in fora[2] and livre(q) and "_door" not in nome(q):
                    aberto.add(q)
                    borda.append(q)
        seen = {p for p in spots if p in aberto}
    else:
        teto = {}
        for (x, y, z), v in cells.items():
            if not passable(v[0]):
                teto[(x, z)] = max(y, teto.get((x, z), -1))
        seen = {p for p in spots if not modo.get("barba") and p[1] >= max(solo - 3, 0) and (p[0] <= 0 or p[0] >= sx - 1 or p[2] <= 0 or p[2] >= sz - 1)
                and teto.get((p[0], p[2]), -1) < p[1]}
        # Colunas de fora do molde: o terreno natural liga toda a volta.
        # O jogo assenta a camada 0 no lugar do bloco do chão (JigsawPlacement): sem adaptação de terreno, fora fica um acima.
        seen |= {(x, v, z) for x in fora[0] for z in fora[2] for v in ((solo,) if modo.get("barba") else (solo, solo + 1)) if x in (-1, sx) or z in (-1, sz)}
        spots |= seen
    seen = {p for p in seen if p not in fechadas}
    fila = deque(seen)
    while fila:
        p = x, y, z = fila.popleft()
        prox = []
        for dx, dz in N4:
            a, b = x + dx, z + dz
            if a not in fora[0] or b not in fora[2]:
                continue
            for q in [(a, y + i, b) for i in range(int(alto) + 2)]:
                if q in spots and sobe(p, q) and all(livre((x, v + 1, z)) for v in range(y + 1, q[1] + (2 if altura(q) > q[1] else 1))) and not barra(p, q):
                    prox.append(q)
            if livre((a, y, b)) and livre((a, y + 1, b)) and not barra(p, (a, y, b)):
                v = y
                while y - v < QUEDA and v > 0 and (a, v, b) not in spots and livre((a, v, b)):
                    v -= 1
                if (a, v, b) in spots and sobe(p, (a, v, b)):
                    prox.append((a, v, b))
            # Pulo correndo, em linha reta, sobre vão de até três blocos, no mesmo nível ou descendo até três.
            for n in (2, 3, 4):
                c, e, w = x + n * dx, z + n * dz, (x + (n - 1) * dx, y, z + (n - 1) * dz)
                if not all(livre((x + i * dx, y + v, z + i * dz)) for i in range(n + 1) for v in (0, 1, 2)) \
                        or barra(p, (a, y, b)) or barra(w, (c, y, e)):
                    break
                v = y
                while y - v < 3 and (c, v, e) not in spots and livre((c, v - 1, e)):
                    v -= 1
                if (c, v, e) in spots and sobe(p, (c, v, e)):
                    prox.append((c, v, e))
        for v in (y + 1, y - 1):
            if (x, v, z) in spots and (climbable(nome(p)) or climbable(nome((x, v, z)))):
                prox.append((x, v, z))
        for q in prox:
            if q not in seen:
                seen.add(q)
                fila.append(q)
    return seen, nome, fechadas


CHEIO = ((0, 0, 0, 1, 1, 1),)
BRACO = dict(north=(None, 0, None, .5), south=(None, .5, None, 1), west=(0, None, .5, None), east=(.5, None, 1, None))
PONTOS = (.04, .28, .5, .72, .96)


@lru_cache(None)
def caixas(nome, props):
    """Caixas que param a mira. Forma que não se conhece conta como cubo cheio: na dúvida, o baú sai como inacessível."""
    curto, p = nome.split(":")[-1], dict(props)
    if passable(nome):
        return ()
    if "slab" in curto:
        return dict(top=((0, .5, 0, 1, 1, 1),), bottom=((0, 0, 0, 1, .5, 1),)).get(p.get("type"), CHEIO)
    if "stairs" in curto and "facing" in p and not p.get("shape", "").startswith("inner"):  # quina externa vale como reta
        y = .5 if p.get("half") == "top" else 0
        meia = dict(north=(0, 0, 1, .5), south=(0, .5, 1, 1), west=(0, 0, .5, 1), east=(.5, 0, 1, 1))[p["facing"]]
        return (0, y, 0, 1, y + .5, 1), (meia[0], .5 - y, meia[1], meia[2], 1 - y, meia[3])
    if curto == "chain":
        return (tuple(v for v in (0 if p.get("axis", "y") == e else .4 for e in "xyz")) + tuple(1 if p.get("axis", "y") == e else .6 for e in "xyz"),)
    if curto in ("lantern", "soul_lantern") or curto.startswith("potted_"):
        return ((.3, 0, .3, .7, 1, .7),)
    if curto.endswith("chest"):
        return ((.06, 0, .06, .94, .88, .94),)
    if curto.endswith("railing"):
        beira = dict(north=(0, 0, 0, 1, 1, .13), south=(0, 0, .87, 1, 1, 1), west=(0, 0, 0, .13, 1, 1), east=(.87, 0, 0, 1, 1, 1))
        return tuple(beira[d] for d in beira if p.get(d) == "true")
    meio = .07 if curto.endswith(("_pane", "_bars")) else .13 if curto.endswith("_fence") else .25 if curto.endswith("_wall") else 0
    if not meio or not all(d in p for d in BRACO):
        return CHEIO
    out = [(.5 - meio, 0, .5 - meio, .5 + meio, 1, .5 + meio)] if p.get("up") != "false" else []
    for d, (x1, z1, x2, z2) in BRACO.items():
        if p[d] not in ("false", "none"):
            out.append((.5 - meio if x1 is None else x1, 0, .5 - meio if z1 is None else z1, .5 + meio if x2 is None else x2, 1, .5 + meio if z2 is None else z2))
    return tuple(out)


def raio(olho, alvo, bau, forma):
    """O segmento chega ao baú sem bater em outra forma?"""
    d = [a - o for a, o in zip(alvo, olho)]
    n = int(sum(i * i for i in d) ** .5 * 24) + 1
    for i in range(1, n):
        q = [o + v * i / n for o, v in zip(olho, d)]
        c = tuple(int(v // 1) for v in q)
        if c == bau:
            return True
        x, y, z = (v - w for v, w in zip(q, c))
        if any(a <= x <= e and b <= y <= f and g <= z <= h for a, b, g, e, f, h in forma(c)):
            return False
    return True


def enxerga(postos, bau, forma):
    """Olhos em pé e agachado, no meio da célula e encostado nos quatro lados, para 25 pontos de cada face visível."""
    alvos = [(eixo, lado, tuple(b + (lado if i == eixo else u if i == (eixo + 1) % 3 else v) for i, b in enumerate(bau)))
             for eixo in range(3) for lado in (.06, .9) for u in PONTOS for v in PONTOS]
    for dx, dz, alto in [(i, j, a) for a in (1.62, 1.27) for i, j in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2))]:
        for p in postos:
            olho = (p[0] + .5 + dx, p[1] + alto, p[2] + .5 + dz)
            for eixo, lado, alvo in alvos:
                if (olho[eixo] > alvo[eixo]) == (lado > .5) and sum((a - o) ** 2 for a, o in zip(alvo, olho)) <= 20.25 and raio(olho, alvo, bau, forma):
                    return True
    return False


def baus_sem_rota(cells, size, baus, modo, livres):
    seen, nome, fechadas = alcance(cells, size, modo, livres)
    fora = []

    @lru_cache(None)
    def forma(c):
        v = cells.get(c)
        return CHEIO if c in fechadas or nome(c) == "terreno" else caixas(v[0], tuple(sorted(dict(v[1] or {}).items()))) if v else ()

    for b in baus:
        perto = [(b[0] + i, b[1] + j, b[2] + k) for i in range(-4, 5) for j in range(-5, 4) for k in range(-4, 5)]
        cima = cells.get((b[0], b[1] + 1, b[2]))   # laje dupla é cubo cheio: prende a tampa (o resto, audit_structures confere)
        preso = nome(b).endswith("chest") and cima and "slab" in cima[0] and dict(cima[1] or {}).get("type") == "double"
        if preso or not enxerga([p for p in perto if p in seen], b, forma):
            fora.append(b)
    return fora


def uma(sid, delta=False):
    """{(peça, posição): (abre com porta livre?, abre com a lista atual?)} somando as três sementes."""
    out, pool = {}, json.loads((DATA / f"worldgen/structure/{sid}.json").read_text(encoding="utf-8"))["start_pool"]
    unica = sorted({e["element"]["location"] for e in preview.load_pool(pool)["elements"]})
    vistos = set()
    for seed in range(1, 40):
        cells, size, baus, modo = montar(sid, seed, delta=delta)
        inicio = {v[0] for v in baus.values()} & {u.split(":")[1] for u in unica}
        if seed > 3 and inicio <= vistos:
            if {u.split(":")[1] for u in unica} <= vistos:
                break
            continue
        vistos |= {p[0] for p in baus.values()}
        if seed > 1 and all(v in out for v in baus.values()) and all(all(out[v]) for v in baus.values()):
            continue
        ruins = set(baus_sem_rota(cells, size, baus, modo, None))
        # Abrir as outras portas só pode ajudar. Se todos chegam, não há motivo
        # para rodar uma segunda busca sobre a mesma geometria.
        presos = set(baus_sem_rota(cells, size, sorted(ruins), modo, portas.FERRO)) if ruins else set()
        for p, v in baus.items():
            resultado = out.setdefault(v, [False, False])
            resultado[0] |= p not in presos
            resultado[1] |= p not in ruins
    return sid, out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("filtros", nargs="*", help="substrings dos IDs de estrutura")
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--todas", action="store_true")
    modo.add_argument("--delta", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 6), default=1)
    args = parser.parse_args()
    bases = ["lunar_mining_colony", "venus_atmospheric_lab", "mercury_solar_observatory", "glacio_cryo_outpost", "mars_biosphere", "orbital_derelict"]
    sids = bases + sorted(p.stem for p in (DATA / "worldgen/structure").glob("p19_*.json"))
    if args.todas:
        sids = sorted(p.stem for p in (DATA / "worldgen/structure").glob("*.json"))
    if args.delta:
        sids = sorted(p.stem for p in (DATA / "worldgen/structure").glob("*.json") if DELTA & biomas(f"#ascension:has_structure/{p.stem}"))
    if args.filtros:
        sids = [s for s in sids if any(f in s for f in args.filtros)]
    total, ruim = [0, 0, 0], 0
    with ProcessPoolExecutor(min(args.workers, os.cpu_count() or 1)) as ex:
        for sid, r in ex.map(uma, sids, [args.delta] * len(sids)):
            por = {}
            for (peca, pos), (solto, real) in sorted(r.items()):
                d = por.setdefault(peca, [0, [], []])
                d[0] += 1
                if not solto:
                    d[2].append(pos)
                elif not real:
                    d[1].append(pos)
            for peca, (n, porta, outro) in por.items():
                total = [total[0] + n, total[1] + len(porta), total[2] + len(outro)]
                ruim += bool(porta or outro)
                if porta or outro:
                    print(f"{sid} | {peca} | {n} baús | só porta de ferro: {len(porta)} | outro motivo: {len(outro)} {outro or ''}")
    print(f"{len(sids)} construções, {total[0]} baús: {total[1]} fechados só por porta de ferro, {total[2]} por outro motivo")
    return bool(ruim)


if __name__ == "__main__":
    sys.exit(main())
