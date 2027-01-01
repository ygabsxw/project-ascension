"""Taludes dos bairros: o corte na encosta sobe em patamares irregulares, sem parede reta.

Duas partes, ambas só de corte (nada é posto abaixo da cota, então não soterra):
- dentro da caixa do lote, as colunas que o molde não escreve ganham o mesmo perfil;
- atrás e dos lados, peças soltas presas por encaixe. Se não couberem, o sorteio tenta
  uma menor ou desiste dela sem perder o lote.

Os marcadores viram grama só onde já havia terreno naquela altura. Onde o chão é
mais baixo não sobra nada, e nada flutua. Fora dos lotes (ascension:talude_fora)
o corte só mexe em terreno, folha, tronco e planta: tábua, tijolo, vidro e pedra
trabalhada de uma vizinha ficam. Por isso o talude pode passar do raio da obra.
"""
from __future__ import annotations

from math import hypot

from nbt_lib import StructureCanvas, write_gzip_nbt

from .terreno import AIR, DIRS, OPOSTO, _encaixe, ruido, vegetacao

MARCA = "minecraft:petrified_oak_slab"   # não é usado em nenhuma construção
MARCA_AR = "minecraft:dead_bubble_coral_block"  # o ar das peças soltas; idem
PROCESSADOR = "ascension:talude"
PROCESSADOR_FORA = "ascension:talude_fora"
# Raio de encaixe das cidades. Ruas e lotes não mudam com ele (só o talude largo passa a caber).
RAIO = 80
# Até onde vão as ruas e os lotes: é o raio que continua valendo para a grade.
RAIO_OBRA = {"residential_suburb": 60, "abandoned_hospital": 50, "shopping_arcade": 54,
             "metro_station_ruin": 52, "p19_city_rescue_hq": 50, "p19_city_sports_ground": 50,
             "p19_city_mangrove_clinic": 46}
ALTURA = 24                              # corta até 24 blocos acima da cota
FUNDURAS = ((12, 150), (6, 12), (3, 1))  # (fundura, peso): a mais larga quase sempre é tentada antes
FACES = (9, 12, 15, 17, 19, 21, 25, 31, 37, 43, 49, 55, 63)
VIZINHO = 15                             # fundura dos lotes pequenos ao longo da rua
NOME = "ascension:talude"
SAIDA = "ascension:talude_saida"


def nivel(distancia, x, z, subida=1.6):
    """Blocos de terreno mantidos acima da cota: patamares de 3, com borda tremida."""
    return 3 * int((distancia * subida + 3 * ruido(x, z, "talude_cidade", 3)) // 3)


def coluna(canvas, x, z, cota, altura_nivel, ar=AIR):
    """Escreve uma coluna de corte: marcador na altura mantida e ar acima."""
    topo = min(canvas.sy, cota + ALTURA + 1)
    if cota + altura_nivel >= topo:
        return
    canvas.set(x, cota + altura_nivel, z, MARCA)
    for y in range(cota + altura_nivel + 1, topo):
        canvas.set(x, y, z, ar)


def interior(canvas, cota):
    """Colunas vazias da caixa: antes sobravam como parede entre o piso e o morro."""
    escritas = {(x, z) for x, y, z in canvas.blocks if y >= cota}
    frente, dist = list(escritas), {p: 0 for p in escritas}
    d = 0
    while frente:
        d += 1
        nova = []
        for x, z in frente:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = x + dx, z + dz
                    if 0 <= q[0] < canvas.sx and 0 <= q[1] < canvas.sz and q not in dist:
                        dist[q] = d
                        nova.append(q)
        frente = nova
    for (x, z), d in dist.items():
        if not d:
            # Coluna do molde: o que sobra acima da cota também sai, senão fica morro suspenso.
            for y in range(cota + 1, min(canvas.sy, cota + ALTURA + 1)):
                if (x, y, z) not in canvas.blocks:
                    canvas.set(x, y, z, AIR)
        else:
            # Na borda da caixa o corte chega ao piso, onde o talude de fora começa.
            borda = min(x, canvas.sx - 1 - x, z, canvas.sz - 1 - z)
            coluna(canvas, x, z, cota, nivel(min(d - 1, borda), x, z))


def _classe(tamanho):
    return max((f for f in FACES if f <= tamanho), default=None)


def _vaga(canvas, pos):
    velho = canvas.blocks.get(pos)
    return velho is None or not velho[2] and (velho[0] in (AIR, MARCA, "minecraft:grass_block")
                                             or vegetacao(velho[0]))


def _encaixar(canvas, cota, lado, inicio, face, tipo, selecao):
    """Um encaixe no meio do trecho [inicio, inicio+face) da divisa, ou no vão livre mais perto."""
    ao_longo_x = lado in ("north", "south")
    classe = _classe(face)
    if classe is None:
        return
    borda = {"north": 0, "south": canvas.sz - 1, "west": 0, "east": canvas.sx - 1}[lado]
    for passo in (s * d for d in range(face // 2) for s in (1, -1)):
        k = inicio + face // 2 + passo
        pos = (k, cota + 1, borda) if ao_longo_x else (borda, cota + 1, k)
        if inicio <= k < inicio + face and _vaga(canvas, pos):
            _encaixe(canvas, pos, lado, SAIDA, NOME, f"{NOME}/{tipo}_{classe}", selecao=selecao)
            return


def ligar(canvas, cota, entrada_lado):
    """Encaixes de talude no fundo e nos dois lados. cota = camada do piso."""
    fundo = OPOSTO[entrada_lado]
    ao_longo_x = fundo in ("north", "south")
    _encaixar(canvas, cota, fundo, 0, canvas.sx if ao_longo_x else canvas.sz, "fundo", 2)
    for lado in ("east", "west"):
        face = canvas.sz
        # A ponta do lado da rua sobe aos poucos; o molde muda conforme a mão.
        tipo = "lado_d" if (lado == "east") == (entrada_lado == "south") else "lado_e"
        _encaixar(canvas, cota, lado, 0, face, tipo, 1)
        if face > 2 * VIZINHO:
            # Lote fundo: o vizinho da rua pode barrar o talude do lado inteiro.
            # Este segundo cobre só a parte de trás; se o primeiro couber, é desistido.
            _encaixar(canvas, cota, lado, 0 if entrada_lado == "south" else VIZINHO,
                      face - VIZINHO, "fundo", 0)


def peca(face, fundura, tipo, cantos):
    """Molde virado para o sul: a linha z = fundura-1 encosta no lote."""
    borda = fundura if cantos else 0
    subida = max(1.6, 17 / fundura)      # talude raso sobe em degraus mais altos
    c = StructureCanvas(face + 2 * borda, ALTURA + 1, fundura)
    for x in range(c.sx):
        for z in range(fundura):
            d = fundura - z
            fora = max(0, borda - x, x - (borda + face - 1))
            n = nivel(hypot(d - 1, fora), x, z, subida)
            if tipo.startswith("lado"):
                ate_rua = x if tipo == "lado_e" else c.sx - 1 - x
                if ate_rua < 6:
                    n = max(n, nivel(6 - ate_rua, x, z))
            coluna(c, x, z, 0, n, MARCA_AR)
    _encaixe(c, (c.sx // 2, 1, fundura - 1), "south", NOME, "minecraft:empty", "minecraft:empty")
    return c


def pecas():
    """nome do sorteio -> [(nome do molde, peso, canvas)]."""
    for face in FACES:
        for tipo in ("fundo", "lado_e", "lado_d"):
            opcoes = []
            for fundura, peso_base in FUNDURAS:
                variantes = ((True, peso_base), (False, max(1, peso_base // 6))) \
                    if tipo == "fundo" else ((False, peso_base),)
                for cantos, peso in variantes:
                    nome = f"talude_{tipo}_{face}_{fundura}" + ("_c" if cantos else "")
                    opcoes.append((nome, peso, peca(face, fundura, tipo, cantos)))
            yield f"{tipo}_{face}", opcoes


GRAMA = {"Name": "minecraft:grass_block", "Properties": {"snowy": "false"}}
AGUA = {"Name": "minecraft:water", "Properties": {"level": "0"}}
VEGETAIS = ("minecraft:replaceable", "minecraft:leaves", "minecraft:logs", "minecraft:flowers")
# Terreno natural. Sem terracota: as construções usam.
NATURAIS_TAG = ("minecraft:base_stone_overworld", "minecraft:dirt", "minecraft:sand",
                "minecraft:coal_ores", "minecraft:iron_ores", "minecraft:copper_ores", "minecraft:gold_ores")
NATURAIS = ("minecraft:gravel", "minecraft:sandstone", "minecraft:red_sandstone", "minecraft:clay",
            "minecraft:snow_block", "minecraft:ice", "minecraft:packed_ice", "minecraft:calcite")


def _regra(marca, local, saida_estado):
    """local: ("block"|"tag", id) ou None para qualquer lugar."""
    onde = {"predicate_type": "minecraft:always_true"} if local is None else \
        {"predicate_type": f"minecraft:{local[0]}_match", local[0]: local[1]}
    return {"input_predicate": {"predicate_type": "minecraft:block_match", "block": marca},
            "location_predicate": onde, "output_state": saida_estado}


def processadores():
    """nome do arquivo -> processor_list."""
    vazio = {"Name": AIR}
    agua, areia = ("block", "minecraft:water"), ("tag", "minecraft:sand")
    lote = [_regra(MARCA, agua, AGUA), *(_regra(MARCA, ("tag", t), vazio) for t in VEGETAIS),
            _regra(MARCA, areia, {"Name": "minecraft:sand"}), _regra(MARCA, None, GRAMA)]
    naturais = [("tag", t) for t in NATURAIS_TAG] + [("block", b) for b in NATURAIS]
    # Fora do lote, o que não casar continua marcador e o block_ignore descarta: fica o que já estava.
    fora = [_regra(MARCA, agua, {"Name": MARCA}), _regra(MARCA_AR, agua, {"Name": MARCA_AR}),
            *(_regra(m, ("tag", t), vazio) for m in (MARCA, MARCA_AR) for t in VEGETAIS),
            _regra(MARCA, areia, {"Name": "minecraft:sand"}),
            *(_regra(MARCA, local, GRAMA) for local in naturais),
            *(_regra(MARCA_AR, local, vazio) for local in naturais)]
    regra = lambda regras: {"processor_type": "minecraft:rule", "rules": regras}
    return {"talude": {"processors": [regra(lote)]},
            "talude_fora": {"processors": [regra(fora), {
                "processor_type": "minecraft:block_ignore", "blocks": [{"Name": MARCA}, {"Name": MARCA_AR}]}]}}


def gerar(data, salvar_json):
    """Grava moldes, sorteios e os processadores, comuns às sete cidades."""
    for nome, lista in processadores().items():
        salvar_json(data / f"worldgen/processor_list/{nome}.json", lista)
    for sorteio, opcoes in pecas():
        for nome, _, canvas in opcoes:
            write_gzip_nbt(data / "structure" / f"{nome}.nbt", canvas.to_nbt())
        salvar_json(data / f"worldgen/template_pool/talude/{sorteio}.json", {
            "name": f"{NOME}/{sorteio}", "fallback": "minecraft:empty",
            "elements": [{"weight": peso, "element": {
                "element_type": "minecraft:single_pool_element", "location": f"ascension:{nome}",
                "projection": "rigid", "processors": PROCESSADOR_FORA}} for nome, peso, _ in opcoes]})
